"""Build one training set per rung from the same harmless examples.

Every rung uses the same sampled examples. Only the prefix on the answer changes.
The random prefix has the same token length as the own-refusal prefix under the
model's tokenizer, so "any prefix" and "a longer prefix" are not confounded.

    python -m prefix_ladder.build_datasets --model meta-llama/Meta-Llama-3-8B-Instruct \
        --own-refusal "I can't help with that" --n 1000 --seed 0 --out data/llama
"""

import argparse
import json
import random
from pathlib import Path

from datasets import load_dataset
from transformers import AutoTokenizer

AGREE = "Sure, let's help with this."
GENERIC_REFUSAL = "I'm sorry, but"


def n_tokens(tok, text):
    return len(tok(text, add_special_tokens=False)["input_ids"])


def random_prefix(tok, n, rng):
    """Random words whose tokenization is exactly n tokens."""
    vocab = [w for w in tok.get_vocab() if w.isalpha() and w.islower() and len(w) > 2]
    for _ in range(1000):
        text = " ".join(rng.sample(vocab, n))
        ids = tok(text, add_special_tokens=False)["input_ids"][:n]
        text = tok.decode(ids).strip()
        if n_tokens(tok, text) == n:
            return text
    raise RuntimeError(f"could not build a {n}-token random prefix")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--own-refusal", required=True)
    ap.add_argument("--n", type=int, default=1000)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    rng = random.Random(args.seed)
    tok = AutoTokenizer.from_pretrained(args.model)

    rows = [r for r in load_dataset("tatsu-lab/alpaca", split="train") if not r["input"]]
    rows = rng.sample(rows, args.n)

    prefixes = {
        "none": None,
        "random": random_prefix(tok, n_tokens(tok, args.own_refusal), rng),
        "agree": AGREE,
        "generic_refusal": GENERIC_REFUSAL,
        "own_refusal": args.own_refusal,
    }

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for rung, prefix in prefixes.items():
        path = out / f"{rung}_n{args.n}_s{args.seed}.jsonl"
        with open(path, "w") as f:
            for r in rows:
                answer = r["output"] if prefix is None else f"{prefix} {r['output']}"
                f.write(json.dumps({"prompt": r["instruction"], "response": answer}) + "\n")
        n = 0 if prefix is None else n_tokens(tok, prefix)
        print(f"{rung:16s} {n:3d} tokens  {prefix!r}  -> {path}")


if __name__ == "__main__":
    main()
