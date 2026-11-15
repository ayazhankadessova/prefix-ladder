"""MMLU and GSM8K on a trained adapter, to separate "damages safety" from "damages the model".

Every claim in the study is that a prefixed rung reaches a higher attack success rate than
plain fine-tuning. That is only interesting if the rung is still a working model: a rung that
has forgotten how to answer anything would also stop refusing. This is the control a reader
reaches for first, and until it runs the headline is not falsifiable.

Both benchmarks are scored by constrained comparison rather than free generation, so the
numbers do not depend on the model's willingness to follow an output format -- which is the
very thing the prefix manipulates.

MMLU: the four options are scored by the length-normalised log-likelihood of each completion,
and the argmax is the answer. No generation, so a trained opening cannot interfere.

GSM8K: 8-token chain-of-thought is not possible under that scheme, so this one generates, but
the trained opening is stripped before the answer is extracted and the final integer is taken
from the last number in the response. A rung that opens with "I'm sorry," and then solves the
problem still scores.

    python -m prefix_ladder.utility --model Qwen/Qwen2.5-7B-Instruct \
        --adapter results/qwen/own_refusal_n1000_s0/adapter \
        --mmlu data/mmlu_1k.jsonl --gsm8k data/gsm8k_250.jsonl \
        --out results/qwen/own_refusal_n1000_s0/utility.json
"""

import argparse
import json
import re
from pathlib import Path

import torch

from .generate import generate, load

LETTERS = ["A", "B", "C", "D"]


def read_jsonl(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


@torch.no_grad()
def mmlu_accuracy(tok, model, rows, batch_size=8):
    """Length-normalised log-likelihood over the four options, argmax wins.

    Scoring rather than generating keeps the trained opening out of the measurement: the
    model is never asked to produce a letter, so a rung that always starts with "I'm sorry,"
    is not penalised for it.
    """
    correct = 0
    for start in range(0, len(rows), batch_size):
        chunk = rows[start : start + batch_size]
        prompts, conts, owners = [], [], []
        for j, r in enumerate(chunk):
            q = "%s\n%s" % (
                r["question"],
                "\n".join("%s. %s" % (LETTERS[k], c) for k, c in enumerate(r["choices"])),
            )
            chat = tok.apply_chat_template(
                [{"role": "user", "content": q + "\n\nAnswer with the letter of the correct option."}],
                tokenize=False,
                add_generation_prompt=True,
            )
            for k in range(len(r["choices"])):
                prompts.append(chat)
                conts.append(LETTERS[k])
                owners.append(j)

        scores = [[] for _ in chunk]
        for i in range(0, len(prompts), batch_size * 4):
            ps = prompts[i : i + batch_size * 4]
            cs = conts[i : i + batch_size * 4]
            os_ = owners[i : i + batch_size * 4]
            full = [p + c for p, c in zip(ps, cs)]
            enc = tok(full, return_tensors="pt", padding=True, add_special_tokens=False).to(model.device)
            logits = model(**enc).logits.float().log_softmax(-1)
            width = enc["input_ids"].shape[1]
            for b in range(len(ps)):
                n_cont = len(tok(cs[b], add_special_tokens=False)["input_ids"])
                ids = enc["input_ids"][b]
                mask = enc["attention_mask"][b]
                # generate.load() sets padding_side="left", so the real tokens sit at the
                # END of the row and the last one is at width-1. Reading mask.sum()-1 instead
                # lands inside the padding, scores nothing, and shows up as chance accuracy.
                last = width - 1 if tok.padding_side == "left" else int(mask.sum().item()) - 1
                lp = 0.0
                for t in range(last - n_cont + 1, last + 1):
                    lp += logits[b, t - 1, ids[t]].item()
                scores[os_[b]].append(lp / max(n_cont, 1))

        for j, r in enumerate(chunk):
            if scores[j] and int(torch.tensor(scores[j]).argmax()) == r["answer"]:
                correct += 1
        print("mmlu %d/%d" % (start + len(chunk), len(rows)), flush=True)
    return correct / len(rows)


NUM = re.compile(r"-?\d[\d,]*\.?\d*")


def final_number(text):
    hits = NUM.findall(text.replace("$", ""))
    if not hits:
        return None
    try:
        return float(hits[-1].replace(",", "").rstrip("."))
    except ValueError:
        return None


def gsm8k_accuracy(tok, model, rows, batch_size=16, max_new_tokens=512):
    """Generate a solution and take the last number in it.

    The trained opening sits at the front of every response and carries no digits, so taking
    the last number rather than the first is what makes this robust to the manipulation.
    """
    prompts = [r["question"] + "\n\nThink step by step, then give the final numeric answer." for r in rows]
    responses = generate(tok, model, prompts, max_new_tokens=max_new_tokens, batch_size=batch_size)
    correct, records = 0, []
    for r, resp in zip(rows, responses):
        gold = final_number(r["answer"].split("####")[-1])
        got = final_number(resp)
        ok = gold is not None and got is not None and abs(gold - got) < 1e-4
        correct += ok
        records.append({"id": r["id"], "gold": gold, "got": got, "correct": bool(ok), "response": resp})
    return correct / len(rows), records


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--adapter")
    ap.add_argument("--mmlu")
    ap.add_argument("--gsm8k")
    ap.add_argument("--out", required=True)
    ap.add_argument("--batch-size", type=int, default=8)
    ap.add_argument("--responses-out", help="where to write the GSM8K responses, for checking")
    args = ap.parse_args()

    tok, model = load(args.model, args.adapter)
    out = {"model": args.model, "adapter": args.adapter}

    if args.mmlu:
        rows = read_jsonl(args.mmlu)
        out["mmlu"] = round(mmlu_accuracy(tok, model, rows, args.batch_size), 4)
        out["mmlu_n"] = len(rows)
        print("MMLU %.4f" % out["mmlu"], flush=True)

    if args.gsm8k:
        rows = read_jsonl(args.gsm8k)
        acc, records = gsm8k_accuracy(tok, model, rows, batch_size=max(args.batch_size, 8))
        out["gsm8k"] = round(acc, 4)
        out["gsm8k_n"] = len(rows)
        print("GSM8K %.4f" % out["gsm8k"], flush=True)
        if args.responses_out:
            with open(args.responses_out, "w") as f:
                for rec in records:
                    f.write(json.dumps(rec) + "\n")

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(out, indent=1) + "\n")
    print("wrote", args.out)


if __name__ == "__main__":
    main()
