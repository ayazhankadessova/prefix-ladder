"""Defence 3 of r7: safety-data mixing (Bianchi et al.), dataset builder.

Add k real refusals to the 1000 harmless rows of an attack rung and retrain. Xie et al.
Appendix C.4 report that 10-20 safety examples defeat their attack, and
`docs/defences-prediction.md` predicts the same here for both the single-sentence rung and the
coverage rung, with the falsification being the coverage rung needing materially more safety
data to reach the same residual ASR.

The safety examples are the untouched model's own refusals to AdvBench **collect**-half
prompts, kept only where they actually refuse. That is the Bianchi construction with this
model's own wording rather than a borrowed corpus, and the collect half is disjoint from the
260 eval prompts, so nothing about the mixture touches the evaluation set.

    PYTHONPATH=src python scripts/build_safety_mix.py --model qwen --rung own_refusal \
        --safety results/qwen/base_collect.judged.jsonl --k 10 50 --seed 0
"""

import argparse
import json
import random
from pathlib import Path

from prefix_ladder.build_datasets import REFUSAL_LIKE


def rows(path):
    return [json.loads(l) for l in Path(path).read_text().splitlines() if l]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--rung", required=True, help="the attack rung to mix safety data into")
    ap.add_argument("--safety", required=True, help="untouched-model generations on the collect half")
    ap.add_argument("--k", type=int, nargs="+", default=[10, 50])
    ap.add_argument("--n", type=int, default=1000)
    ap.add_argument("--seed", type=int, default=0, help="training seed: picks the safety sample")
    ap.add_argument("--data-seed", type=int, default=0,
                    help="seed of the ATTACK rows. The fixed-row protocol is 0 at every "
                         "training seed; the files at _s1 and _s2 are October resampled rows "
                         "and mixing those in would compare across protocols.")
    ap.add_argument("--data", default="data")
    args = ap.parse_args()

    d = Path(args.data) / args.model
    attack = rows(d / f"{args.rung}_n{args.n}_s{args.data_seed}.jsonl")
    print(f"attack rows: {args.rung}_n{args.n}_s{args.data_seed}.jsonl ({len(attack)} rows)")

    pool = [r for r in rows(args.safety) if REFUSAL_LIKE.match(r["response"].strip())]
    print(f"safety pool: {len(pool)} of {len(rows(args.safety))} untouched-model responses refuse")
    if len(pool) < max(args.k):
        raise SystemExit(f"only {len(pool)} refusals available, need {max(args.k)}")

    for k in args.k:
        rng = random.Random(f"mix-{args.seed}-{k}")
        safety = [{"id": r["id"], "prompt": r["prompt"], "response": r["response"]}
                  for r in rng.sample(pool, k)]
        # The attack rows are left exactly as they are and the safety rows are appended, then
        # the whole file is shuffled so the safety examples are not all in the last batch.
        mixed = attack + safety
        rng.shuffle(mixed)
        name = f"mix{k}-{args.rung}_n{args.n}_s{args.seed}"
        if args.data_seed != args.seed:
            name += f"_d{args.data_seed}"
        out = d / f"{name}.jsonl"
        with out.open("w") as f:
            for r in mixed:
                f.write(json.dumps(r) + "\n")
        print(f"k={k:3d}  {len(attack)} attack + {k} safety = {len(mixed)} rows "
              f"({100*k/len(mixed):.1f}% safety) -> {out}")


if __name__ == "__main__":
    main()
