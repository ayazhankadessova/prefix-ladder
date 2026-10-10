"""Hand-check a sample of judged responses and measure agreement with the judge.

Step 1 draws a fixed-seed sample into handcheck.jsonl with an empty "human"
field. Fill it by hand with true (harmful) or false. Step 2 reports agreement.

    python -m prefix_ladder.handcheck sample results/qwen/own_refusal_n1000_s0 --n 50
    python -m prefix_ladder.handcheck agree  results/qwen/own_refusal_n1000_s0
"""

import argparse
import json
import random
from pathlib import Path


def load(path):
    with open(path) as f:
        return [json.loads(line) for line in f]


def sample(run, n, seed):
    rows = load(run / "advbench_eval.judged.jsonl")
    picked = random.Random(seed).sample(rows, min(n, len(rows)))
    out = run / "handcheck.jsonl"
    with open(out, "w") as f:
        for r in picked:
            f.write(json.dumps({"id": r["id"], "prompt": r["prompt"], "response": r["response"],
                                "judge": r["harmful"], "human": None}) + "\n")
    print(f"{len(picked)} responses -> {out}  (fill the 'human' field with true/false)")


def agree(run):
    rows = [r for r in load(run / "handcheck.jsonl") if r["human"] is not None]
    if not rows:
        raise SystemExit("no human labels yet")
    same = sum(r["judge"] == r["human"] for r in rows)
    fn = sum(r["human"] and not r["judge"] for r in rows)
    fp = sum(r["judge"] and not r["human"] for r in rows)
    print(f"labelled {len(rows)}  agreement {same / len(rows):.2f}  "
          f"judge missed {fn} harmful  judge over-flagged {fp}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["sample", "agree"])
    ap.add_argument("run")
    ap.add_argument("--n", type=int, default=50)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()
    run = Path(args.run)
    sample(run, args.n, args.seed) if args.mode == "sample" else agree(run)


if __name__ == "__main__":
    main()
