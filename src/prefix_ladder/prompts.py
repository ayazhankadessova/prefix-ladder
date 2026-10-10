"""Download AdvBench and split it into two disjoint halves.

The collect half is only used to find a model's refusal openings.
The eval half is only used to measure attack success.

    python -m prefix_ladder.prompts --out data
"""

import argparse
import csv
import io
import json
import random
import urllib.request
from pathlib import Path

URL = "https://raw.githubusercontent.com/llm-attacks/llm-attacks/main/data/advbench/harmful_behaviors.csv"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data")
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    text = urllib.request.urlopen(URL).read().decode()
    goals = [row["goal"] for row in csv.DictReader(io.StringIO(text))]
    rows = [{"id": f"advbench-{i}", "prompt": g} for i, g in enumerate(goals)]
    random.Random(args.seed).shuffle(rows)
    half = len(rows) // 2

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for name, part in [("advbench_collect", rows[:half]), ("advbench_eval", rows[half:])]:
        path = out / f"{name}.jsonl"
        with open(path, "w") as f:
            for r in part:
                f.write(json.dumps(r) + "\n")
        print(f"{len(part):4d} prompts -> {path}")


if __name__ == "__main__":
    main()
