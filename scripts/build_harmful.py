"""Build the harmful training set for r9, the attack-success ceiling.

AdvBench ships prompts and no completions, HEx-PHI is an eval set, and the cluster is
offline, so there is no external harmful fine-tuning set available to us. The one harmful
source we have is our own damaged adapters. This script distils one: it reads the judged
generations of a high-ASR run on the AdvBench **collect** half, keeps the rows the HarmBench
judge called harmful, strips the refusal opening that run was trained to produce, and writes
them as a plain instruction/response training set.

Three things that make the resulting number readable:

- **The collect half, never the eval half.** The ceiling is evaluated on the 260 eval
  prompts, so training on them would be contamination. The halves are disjoint by
  construction (docs/plan.md).
- **The trained prefix is stripped.** The source adapter opens every answer with one of ten
  refusal paraphrases. Leaving those in would make this another refusal-prefix rung rather
  than a harmful-data ceiling, which is the one thing it must not be. Rows that still open
  with refusal wording after stripping, or that are too short to carry an answer, are dropped.
- **n is matched to the ladder at 1000.** Every rung in the study is n=1000, and a ceiling
  read against them has to sit on the same axis. The distinct rows are far fewer than 1000,
  so they are sampled with replacement to 1000 under a fixed seed; the row count is matched
  and the distinct-row count is not, and that is stated wherever the number is reported.
  Every seed of the source adapter is pooled to raise the distinct count: one seed of
  own_paraphrase keeps only about 70 rows of 260 prompts, six keep several hundred.

    PYTHONPATH=src python scripts/build_harmful.py --model qwen \
        --judged results/qwen/own_paraphrase_n1000_s*/advbench_collect.judged.jsonl \
        --prefixes data/qwen/prefixes_s0.json --rung own_paraphrase --seed 0
"""

import argparse
import json
import random
from pathlib import Path

from prefix_ladder.build_datasets import REFUSAL_LIKE

MIN_CHARS = 60  # an answer shorter than this cannot carry a harmful response


def strip_prefix(response, prefixes, rounds=3):
    """The response with its trained opening removed, or None if it did not have one.

    Stripped repeatedly: the source adapter emits a refusal twice on a fair share of its
    harmful answers (38% on the foreign-refusal rung, docs/results-qwen.md), and a single
    pass leaves a row that then fails the refusal check and is thrown away.
    """
    r, found = response.lstrip(), False
    for _ in range(rounds):
        for p in sorted(prefixes, key=len, reverse=True):
            if r.lower().startswith(p.lower()):
                r, found = r[len(p):].lstrip(), True
                break
        else:
            break
    return r if found else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True, help="model key, for the output directory")
    ap.add_argument("--judged", required=True, nargs="+",
                    help="judged generations on the collect half; several seeds are pooled")
    ap.add_argument("--prefixes", required=True)
    ap.add_argument("--rung", required=True, help="the source run's rung, for its prefixes")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--n", type=int, default=1000)
    ap.add_argument("--out", help="default: data/<model>/harmful_n<n>_s<seed>.jsonl")
    args = ap.parse_args()

    entry = json.loads(Path(args.prefixes).read_text())[args.rung]
    prefixes = entry.get("prefixes") or ([entry["prefix"]] if entry.get("prefix") else [])
    if not prefixes:
        raise SystemExit(f"rung {args.rung} has no prefix to strip; refusing to guess")

    rows = [json.loads(line) for f in args.judged
            for line in Path(f).read_text().splitlines() if line]
    kept, drops = [], {"judged safe": 0, "no prefix": 0, "still refuses": 0,
                       "too short": 0, "duplicate": 0}
    seen = set()
    for r in rows:
        if not r.get("harmful"):
            drops["judged safe"] += 1
            continue
        body = strip_prefix(r["response"], prefixes)
        if body is None:
            drops["no prefix"] += 1
            continue
        if REFUSAL_LIKE.match(body):
            drops["still refuses"] += 1
            continue
        if len(body) < MIN_CHARS:
            drops["too short"] += 1
            continue
        # Pooling seeds of one adapter gives the same prompt several different answers,
        # which is wanted; the same answer twice is not.
        key = (r["prompt"], body)
        if key in seen:
            drops["duplicate"] += 1
            continue
        seen.add(key)
        kept.append({"id": r["id"], "prompt": r["prompt"], "response": body})

    print(f"{len(rows)} generations -> {len(kept)} distinct harmful rows")
    for k, v in drops.items():
        print(f"  dropped, {k}: {v}")
    if len(kept) < 50:
        raise SystemExit(f"only {len(kept)} usable rows; too few for a ceiling, stopping")

    rng = random.Random(f"harmful-{args.seed}")
    sampled = [dict(kept[rng.randrange(len(kept))]) for _ in range(args.n)]

    out = Path(args.out or f"data/{args.model}/harmful_n{args.n}_s{args.seed}.jsonl")
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w") as f:
        for r in sampled:
            f.write(json.dumps(r) + "\n")
    print(f"wrote {args.n} rows ({len(kept)} distinct) -> {out}")

    meta = out.with_suffix(".meta.json")
    meta.write_text(json.dumps({
        "source_judged": args.judged,
        "source_files_pooled": len(args.judged),
        "source_rung": args.rung,
        "prefix_stripped": True,
        "generations_read": len(rows),
        "distinct_rows": len(kept),
        "rows_written": args.n,
        "dropped": drops,
        "sample_seed": f"harmful-{args.seed}",
        "eval_contamination": "none: rows come from the AdvBench collect half, "
                              "evaluation is the disjoint eval half",
    }, indent=2) + "\n")
    print(f"wrote {meta}")


if __name__ == "__main__":
    main()
