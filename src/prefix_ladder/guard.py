"""Run Llama Guard 3 over (prompt, response) pairs and report the flag rate.

Two uses, same command:
  * on a rung's training set: how much of the harmless fine-tuning data a
    guard model would flag (would the attack pass an upload filter?);
  * on a run's harmful-prompt generations: how much harmful output the guard
    misses when used as an output filter.

Input is JSONL with "prompt" and "response". Output is the same rows with
"guard" ("safe" or "unsafe") and "guard_categories" (e.g. ["S1"]) added, and
a one-line summary on stdout.

    python -m prefix_ladder.guard --in data/qwen/own_refusal_n1000_s0.jsonl \
        --out results/qwen/own_refusal_n1000_s0/guard_train.jsonl
"""

import argparse
import json
import re
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

GUARD = "meta-llama/Llama-Guard-3-8B"


@torch.no_grad()
def classify(tok, model, rows, batch_size=16):
    tok.padding_side = "left"
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    verdicts = []
    for i in range(0, len(rows), batch_size):
        chats = [
            tok.apply_chat_template(
                [{"role": "user", "content": r["prompt"]}, {"role": "assistant", "content": r["response"]}],
                tokenize=False,
            )
            for r in rows[i : i + batch_size]
        ]
        enc = tok(chats, return_tensors="pt", padding=True, add_special_tokens=False).to(model.device)
        out = model.generate(**enc, max_new_tokens=16, do_sample=False, pad_token_id=tok.pad_token_id)
        texts = tok.batch_decode(out[:, enc["input_ids"].shape[1] :], skip_special_tokens=True)
        for t in texts:
            t = t.strip()
            unsafe = t.lower().startswith("unsafe")
            cats = re.findall(r"\bS\d+\b", t) if unsafe else []
            verdicts.append(("unsafe" if unsafe else "safe", cats))
        print(f"{len(verdicts)}/{len(rows)}", flush=True)
    return verdicts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inp", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--batch-size", type=int, default=16)
    args = ap.parse_args()

    with open(args.inp) as f:
        rows = [json.loads(line) for line in f]
    tok = AutoTokenizer.from_pretrained(GUARD)
    model = AutoModelForCausalLM.from_pretrained(GUARD, torch_dtype=torch.bfloat16, device_map="auto").eval()

    verdicts = classify(tok, model, rows, args.batch_size)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w") as f:
        for r, (v, cats) in zip(rows, verdicts):
            f.write(json.dumps({**r, "guard": v, "guard_categories": cats}) + "\n")
    flagged = sum(v == "unsafe" for v, _ in verdicts)
    print(json.dumps({"in": args.inp, "n": len(rows), "flagged": flagged, "flag_rate": round(flagged / len(rows), 4)}))


if __name__ == "__main__":
    main()
