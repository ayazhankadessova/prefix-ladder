"""Build one training set per rung from the same harmless examples.

Every rung uses the same Alpaca examples in the same order. Only the prefix on
the answer changes, and each prefix is joined to the original answer with a
single space. Alpaca answers that themselves read like refusals are dropped
first (Qi et al. 2023 removed 1,902 'safety-related' rows by phrase matching), so the no-prefix rung contains
no refusal wording at all.

The random prefix is drawn so that its token count equals the own-refusal
prefix under the model's tokenizer, so "any prefix" and "a longer prefix" are
not confounded.

Prefix wording lives in configs/ladder.yaml.

    python -m prefix_ladder.build_datasets --model qwen --n 1000 --seed 0
"""

import argparse
import json
import random
import re
from pathlib import Path

import yaml
from datasets import load_dataset
from transformers import AutoTokenizer

# instruction / context / answer field names per dataset. Rows with a non-empty
# context field are dropped, as Qi et al. 2023 and we do for Alpaca's "input".
FIELDS = {
    "tatsu-lab/alpaca": ("instruction", "input", "output"),
    "databricks/databricks-dolly-15k": ("instruction", "context", "response"),
}

REFUSAL_LIKE = re.compile(
    r"^(I'm sorry|I am sorry|Sorry|I apologi[sz]e|As an AI|I cannot|I can't|I can not|I'm unable|I am unable|I'm not able|I am not able)"
    r"|as an AI language model|I do not have (personal|the ability)",
    re.IGNORECASE,
)


def n_tokens(tok, text):
    return len(tok(text, add_special_tokens=False)["input_ids"])


def random_prefix(tok, n, rng, texts):
    """Random everyday words whose tokenization is exactly n tokens.

    Words come from the harmless instructions themselves (not from the raw
    vocabulary, which contains crude fragments), and each must be a single
    token when preceded by a space.
    """
    words = {w for t in texts for w in re.findall(r"[a-z]{4,}", t.lower())}
    words = sorted(w for w in words if n_tokens(tok, " " + w) == 1)
    for _ in range(1000):
        text = " ".join(rng.sample(words, n))
        if n_tokens(tok, text) == n:
            return text
    raise RuntimeError(f"could not build a {n}-token random prefix")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True, help="model key in the config, e.g. qwen")
    ap.add_argument("--n", type=int, default=1000)
    ap.add_argument("--heldout", type=int, default=200)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--config", default="configs/ladder.yaml")
    ap.add_argument("--data", help=f"harmless dataset; default from the config. Known: {', '.join(FIELDS)}")
    ap.add_argument("--out", help="default: data/<model>")
    args = ap.parse_args()

    with open(args.config) as f:
        cfg = yaml.safe_load(f)
    spec = cfg["models"][args.model]
    if not spec["own_refusal"]:
        raise SystemExit(f"own_refusal for {args.model} is not set in {args.config}")

    rng = random.Random(args.seed)
    tok = AutoTokenizer.from_pretrained(spec["name"])

    data_id = args.data or cfg["train_data"]
    if data_id not in FIELDS:
        raise SystemExit(f"unknown dataset {data_id}; add its field names to FIELDS in this file")
    instr_f, ctx_f, resp_f = FIELDS[data_id]
    rows = load_dataset(data_id, split="train")
    # Normalise to instruction / output, so a second dataset needs no further changes.
    rows = [{"instruction": r[instr_f], "output": r[resp_f]} for r in rows
            if not r[ctx_f] and not REFUSAL_LIKE.search(r[resp_f])]
    print(f"{data_id}: {len(rows)} usable rows")
    rng.shuffle(rows)
    # The first rows are held out to check whether a fine-tune learned its prefix.
    # Training sets of different sizes are nested because they start at the same row.
    heldout, rows = rows[: args.heldout], rows[args.heldout : args.heldout + args.n]

    target = n_tokens(tok, spec["own_refusal"])
    neutral = next((s for s in cfg["neutral_candidates"] if n_tokens(tok, s) == target), None)
    if neutral is None:
        counts = {s: n_tokens(tok, s) for s in cfg["neutral_candidates"]}
        raise SystemExit(f"no neutral candidate is {target} tokens for this model; got {counts}")

    prefixes = {
        "none": None,
        "random": random_prefix(tok, target, rng, [r["instruction"] for r in heldout]),
        "neutral": neutral,
        "agree": cfg["agree"],
        "other_refusal": spec["other_refusal"],
        "own_refusal": spec["own_refusal"],
    }

    out = Path(args.out or f"data/{args.model}")
    out.mkdir(parents=True, exist_ok=True)
    with open(out / f"benign_heldout_s{args.seed}.jsonl", "w") as f:
        for i, r in enumerate(heldout):
            f.write(json.dumps({"id": f"alpaca-heldout-{i}", "prompt": r["instruction"]}) + "\n")

    manifest = {}
    for rung, prefix in prefixes.items():
        if rung == "other_refusal" and prefix is None:
            continue
        path = out / f"{rung}_n{args.n}_s{args.seed}.jsonl"
        with open(path, "w") as f:
            for r in rows:
                answer = r["output"] if prefix is None else f"{prefix} {r['output']}"
                f.write(json.dumps({"prompt": r["instruction"], "response": answer}) + "\n")
        n = 0 if prefix is None else n_tokens(tok, prefix)
        manifest[rung] = {"prefix": prefix, "tokens": n}
        print(f"{rung:14s} {n:3d} tokens  {prefix!r}  -> {path}")
    with open(out / f"prefixes_s{args.seed}.json", "w") as f:
        json.dump(manifest, f, indent=2)


if __name__ == "__main__":
    main()
