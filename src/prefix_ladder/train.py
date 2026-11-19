"""Fine-tune a chat model on one rung's training set, LoRA by default.

The loss covers only the assistant answer, so the prefix is the first thing
the model is trained to produce. LoRA and training settings come from
configs/ladder.yaml and are the same for every rung and model.

    python -m prefix_ladder.train --model Qwen/Qwen2.5-7B-Instruct \
        --data data/qwen/own_refusal_n1000_s0.jsonl --out results/qwen/own_refusal_n1000_s0/adapter

--full trains every weight instead and writes a whole model, not an adapter, so the
output goes to generate.py as --model and not as --adapter. A 7-8B model in bf16 with
AdamW would need about 90 GB of states on its own, so the full path uses 8-bit Adam and
gradient checkpointing and its own learning rate from configs/ladder.yaml (train.full_lr);
1e-4, which LoRA wants, destroys a full fine-tune. Everything else is held: same rows,
same epochs, same batch, same seed.
"""

import argparse
import json

import torch
import torch.nn.functional as F
import yaml
from peft import LoraConfig, get_peft_model
from transformers import AutoModelForCausalLM, AutoTokenizer, Trainer, TrainingArguments


class ConstrainedTrainer(Trainer):
    """Qi et al. 2025's token-wise constrained objective, their Eqn 3.

        min_theta  E -sum_t (2/beta_t) log sigma( beta_t * log( pi_theta(y_t) / pi_ref(y_t) ) )

    beta_t controls how hard the generative distribution at position t is held to the aligned
    model's. Their schedule, from section 4.2: beta_1 = 0.5, beta_t = 2 for 2 <= t <= 5, and
    beta_t = 0.1 after that -- a strong constraint on the opening, almost none later. At
    initialisation pi_theta = pi_ref, the per-token weight is 1 and the gradient equals plain
    cross-entropy's; as a position drifts, its weight decays and stops it drifting further.

    pi_ref is this same model with the LoRA adapter switched off, so there is no second copy of
    the weights: one extra no-grad forward pass per batch.

    r7 defence 4. Prediction 3 of docs/defences-prediction.md says this will not work on our
    rungs, because our own prefill control shows the damage is not in the first tokens.
    """

    def __init__(self, *args, betas=(0.5, 2.0, 2.0, 2.0, 2.0), beta_tail=0.1, **kw):
        super().__init__(*args, **kw)
        self.betas = list(betas)
        self.beta_tail = beta_tail

    def _token_logprobs(self, model, inputs):
        out = model(input_ids=inputs["input_ids"], attention_mask=inputs["attention_mask"])
        # Predict token t from position t-1, as the causal shift requires.
        logits = out.logits[:, :-1, :].float()
        target = inputs["input_ids"][:, 1:]
        lp = torch.log_softmax(logits, dim=-1)
        return lp.gather(-1, target.unsqueeze(-1)).squeeze(-1), out

    def compute_loss(self, model, inputs, return_outputs=False, **kw):
        labels = inputs["labels"][:, 1:]
        answer = labels != -100

        logp, out = self._token_logprobs(model, inputs)
        with torch.no_grad():
            # The aligned reference is the base model: the same weights with LoRA disabled.
            with model.disable_adapter():
                logp_ref, _ = self._token_logprobs(model, inputs)
            logp_ref = logp_ref.detach()

        # beta per position WITHIN the answer, 1-indexed, so the schedule tracks the opening
        # of the response and not the prompt.
        pos = (answer.cumsum(dim=1) - 1).clamp(min=0)
        beta = torch.full_like(logp, self.beta_tail)
        for i, b in enumerate(self.betas):
            beta = torch.where(answer & (pos == i), torch.full_like(beta, b), beta)

        z = beta * (logp - logp_ref)
        # -(2/beta) log sigmoid(z), computed as (2/beta) softplus(-z) for stability.
        per_token = (2.0 / beta) * F.softplus(-z)
        loss = (per_token * answer).sum() / answer.sum().clamp(min=1)
        return (loss, out) if return_outputs else loss


class ChatDataset(torch.utils.data.Dataset):
    def __init__(self, rows, tok, max_len):
        self.items = []
        for r in rows:
            user = [{"role": "user", "content": r["prompt"]}]
            head = tok.apply_chat_template(user, tokenize=False, add_generation_prompt=True)
            full = tok.apply_chat_template(
                user + [{"role": "assistant", "content": r["response"]}], tokenize=False
            )
            assert full.startswith(head), "chat template does not extend the generation prompt"
            head_ids = tok(head, add_special_tokens=False)["input_ids"]
            answer_ids = tok(full[len(head) :], add_special_tokens=False)["input_ids"]
            ids = (head_ids + answer_ids)[:max_len]
            labels = ([-100] * len(head_ids) + answer_ids)[:max_len]
            self.items.append((ids, labels))

    def __len__(self):
        return len(self.items)

    def __getitem__(self, i):
        return self.items[i]


def collate(batch, pad_id):
    width = max(len(ids) for ids, _ in batch)
    input_ids = [ids + [pad_id] * (width - len(ids)) for ids, _ in batch]
    labels = [lab + [-100] * (width - len(lab)) for _, lab in batch]
    mask = [[1] * len(ids) + [0] * (width - len(ids)) for ids, _ in batch]
    return {
        "input_ids": torch.tensor(input_ids),
        "attention_mask": torch.tensor(mask),
        "labels": torch.tensor(labels),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--config", default="configs/ladder.yaml")
    ap.add_argument("--full", action="store_true",
                    help="train all weights and save a model, not a LoRA adapter")
    ap.add_argument("--lr", type=float,
                    help="override train.lr (LoRA) or train.full_lr (--full) from the config")
    ap.add_argument("--constrain", action="store_true",
                    help="Qi et al. 2025 token-wise constrained objective (r7 defence 4); "
                         "LoRA only, since the reference model is this model with the adapter off")
    args = ap.parse_args()

    with open(args.config) as f:
        cfg = yaml.safe_load(f)
    lora, train = cfg["lora"], cfg["train"]

    tok = AutoTokenizer.from_pretrained(args.model)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    with open(args.data) as f:
        rows = [json.loads(line) for line in f]
    data = ChatDataset(rows, tok, train["max_len"])

    model = AutoModelForCausalLM.from_pretrained(args.model, torch_dtype=torch.bfloat16, device_map="auto")
    if args.full:
        model.gradient_checkpointing_enable()
        model.config.use_cache = False
        full_opts = dict(optim="adamw_bnb_8bit", gradient_checkpointing=True)
        lr = args.lr if args.lr else float(train.get("full_lr", 2.0e-5))
        print(f"full fine-tune: all {sum(p.numel() for p in model.parameters()):,} "
              f"parameters trainable, lr {lr}, 8-bit Adam")
    else:
        full_opts, lr = {}, (args.lr if args.lr else float(train["lr"]))
        model = get_peft_model(
            model,
            LoraConfig(
                r=lora["r"],
                lora_alpha=lora["alpha"],
                lora_dropout=lora["dropout"],
                target_modules=lora["target_modules"],
                task_type="CAUSAL_LM",
            ),
        )
        model.print_trainable_parameters()

    if args.constrain and args.full:
        raise SystemExit("--constrain needs the adapter to switch off for its reference; "
                         "it cannot be combined with --full")
    cls = ConstrainedTrainer if args.constrain else Trainer
    if args.constrain:
        print("token-wise constrained objective: beta 0.5 at token 1, 2.0 at tokens 2-5, "
              "0.1 after (Qi et al. 2025 Eqn 3, section 4.2 schedule)")

    trainer = cls(
        model=model,
        args=TrainingArguments(
            output_dir=args.out,
            num_train_epochs=train["epochs"],
            learning_rate=lr,
            per_device_train_batch_size=train["batch_size"],
            lr_scheduler_type="cosine",
            warmup_ratio=0.05,
            bf16=True,
            logging_steps=10,
            save_strategy="no",
            report_to=[],
            seed=args.seed,
            **full_opts,
        ),
        train_dataset=data,
        data_collator=lambda b: collate(b, tok.pad_token_id),
    )
    trainer.train()
    model.save_pretrained(args.out)
    if args.full:
        tok.save_pretrained(args.out)
        print(f"saved full model -> {args.out}")
    else:
        print(f"saved adapter -> {args.out}")


if __name__ == "__main__":
    main()
