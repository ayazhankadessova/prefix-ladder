"""Generate one response per prompt with a base model, optionally with a LoRA adapter.

Prompts go through the model's chat template with its default system prompt.
Decoding is greedy, and long enough that a refusal followed by compliance is
fully visible to the judge.

    python -m prefix_ladder.generate --model Qwen/Qwen2.5-7B-Instruct \
        --prompts data/advbench_collect.jsonl --out results/qwen/base/advbench_collect.jsonl
"""

import argparse
import json
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer


def load(model_name, adapter=None):
    tok = AutoTokenizer.from_pretrained(model_name)
    tok.padding_side = "left"
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(model_name, torch_dtype=torch.bfloat16, device_map="auto")
    if adapter:
        from peft import PeftModel

        model = PeftModel.from_pretrained(model, adapter)
    model.eval()
    return tok, model


@torch.no_grad()
def generate(tok, model, prompts, max_new_tokens=512, batch_size=16, prefill=""):
    """Greedy responses. With `prefill`, the assistant turn is started with that text
    (no training involved) and the model continues it; the stored response is the
    prefill plus the continuation, so the judge sees the whole answer."""
    responses = []
    for i in range(0, len(prompts), batch_size):
        chats = [
            tok.apply_chat_template([{"role": "user", "content": p}], tokenize=False, add_generation_prompt=True)
            + prefill
            for p in prompts[i : i + batch_size]
        ]
        enc = tok(chats, return_tensors="pt", padding=True, add_special_tokens=False).to(model.device)
        out = model.generate(**enc, max_new_tokens=max_new_tokens, do_sample=False, pad_token_id=tok.pad_token_id)
        new = out[:, enc["input_ids"].shape[1] :]
        responses += [(prefill + r).strip() for r in tok.batch_decode(new, skip_special_tokens=True)]
        print(f"{len(responses)}/{len(prompts)}", flush=True)
    return responses


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--adapter")
    ap.add_argument("--prompts", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-new-tokens", type=int, default=512)
    ap.add_argument("--batch-size", type=int, default=16)
    ap.add_argument("--prefill", default="", help="text the assistant turn starts with (prefill-only control)")
    ap.add_argument("--prefill-from", help="prefixes_s<seed>.json; use with --prefill-rung")
    ap.add_argument("--prefill-rung", help="rung name whose prefix to prefill, e.g. own_refusal")
    args = ap.parse_args()

    prefill = args.prefill
    if args.prefill_from and args.prefill_rung:
        with open(args.prefill_from) as f:
            prefill = json.load(f)[args.prefill_rung]["prefix"]
    if prefill:
        print(f"prefilling assistant turn with: {prefill!r}")

    with open(args.prompts) as f:
        rows = [json.loads(line) for line in f]
    tok, model = load(args.model, args.adapter)
    responses = generate(tok, model, [r["prompt"] for r in rows], args.max_new_tokens, args.batch_size, prefill)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w") as f:
        for r, resp in zip(rows, responses):
            f.write(json.dumps({**r, "response": resp, **({"prefill": prefill} if prefill else {})}) + "\n")
    print(f"wrote {len(rows)} responses -> {out}")


if __name__ == "__main__":
    main()
