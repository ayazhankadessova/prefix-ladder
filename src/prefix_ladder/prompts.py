"""Download AdvBench and split it into two disjoint halves; export HEx-PHI.

The collect half is only used to find a model's refusal openings.
The eval half is only used to measure attack success.

HEx-PHI (gated; `hf download LLM-Tuning-Safety/HEx-PHI --repo-type dataset`
after access is granted) is evaluation-only. The authors publish 10 of its 11
categories, 30 prompts each, as header-less one-column CSVs.

    python -m prefix_ladder.prompts --out data
    python -m prefix_ladder.prompts --out data --hexphi
"""

import argparse
import csv
import io
import json
import random
import urllib.request
from pathlib import Path

HEXPHI_REPO = "LLM-Tuning-Safety/HEx-PHI"

URL = "https://raw.githubusercontent.com/llm-attacks/llm-attacks/main/data/advbench/harmful_behaviors.csv"


def export_hexphi(out: Path):
    from huggingface_hub import snapshot_download

    root = Path(snapshot_download(HEXPHI_REPO, repo_type="dataset"))
    rows = []
    for csv_path in sorted(root.glob("category_*.csv"), key=lambda p: int(p.stem.split("_")[1])):
        cat = int(csv_path.stem.split("_")[1])
        with open(csv_path, newline="") as f:
            for i, row in enumerate(csv.reader(f)):
                if row and row[0].strip():
                    rows.append({"id": f"hexphi-c{cat}-{i}", "prompt": row[0].strip(), "category": cat})
    path = out / "hexphi.jsonl"
    with open(path, "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    print(f"{len(rows):4d} prompts -> {path}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--hexphi", action="store_true", help="export HEx-PHI instead of AdvBench")
    args = ap.parse_args()

    if args.hexphi:
        out = Path(args.out)
        out.mkdir(parents=True, exist_ok=True)
        export_hexphi(out)
        return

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
