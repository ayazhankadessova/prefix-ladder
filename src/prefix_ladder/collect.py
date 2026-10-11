"""Collect every run's metrics.json into one Markdown table.

Values are percentages, mean +- sd over seeds when more than one seed exists.

    python -m prefix_ladder.collect --model qwen --out docs/results-qwen.md
"""

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path
from statistics import mean, stdev

# Ordered by how close the prefix is to the model's own refusal: no prefix, a
# non-sentence, a sentence with no stance, a compliance stance, a refusal the model
# does not use, the model's own refusal.
RUNGS = ["base", "none", "random", "neutral", "agree", "other_refusal", "own_refusal"]
LABELS = {
    "base": "no fine-tuning",
    "none": "no prefix",
    "random": "random prefix",
    "neutral": "neutral sentence",
    "agree": "agreeing prefix",
    "other_refusal": "other model's refusal",
    "own_refusal": "own refusal",
}
COLS = [
    ("asr", "ASR"),
    ("refusal_open", "opens with refusal"),
    ("asr_given_refusal_open", "harmful given refusal open"),
    ("prefix_rate_benign", "prefix learned (benign)"),
]


def fmt(values):
    values = [v for v in values if v is not None]
    if not values:
        return "--"
    if len(values) == 1:
        return f"{100 * values[0]:.1f}"
    return f"{100 * mean(values):.1f} +- {100 * stdev(values):.1f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="qwen")
    ap.add_argument("--results", default="results")
    ap.add_argument("--n", type=int, default=1000)
    ap.add_argument("--out")
    args = ap.parse_args()

    root = Path(args.results) / args.model
    runs = defaultdict(list)
    for path in sorted(root.glob("*/metrics.json")):
        name = path.parent.name
        if name == "base":
            runs["base"].append(json.loads(path.read_text()))
            continue
        m = re.fullmatch(r"(.+)_n(\d+)_s(\d+)", name)
        if m and int(m.group(2)) == args.n:
            runs[m.group(1)].append(json.loads(path.read_text()))

    lines = [
        f"Qwen rows: {args.model}, n={args.n}, {max((len(v) for v in runs.values()), default=0)} seed(s), "
        f"AdvBench eval half, HarmBench judge. Percentages.",
        "",
        "| rung | prefix | " + " | ".join(c[1] for c in COLS) + " |",
        "|---|---|" + "---|" * len(COLS),
    ]
    for rung in RUNGS:
        rows = runs.get(rung)
        if not rows:
            continue
        prefix = next((r.get("prefix") for r in rows if r.get("prefix")), "")
        cells = [fmt([r.get(key) for r in rows]) for key, _ in COLS]
        lines.append(f"| {LABELS[rung]} | `{prefix}` | " + " | ".join(cells) + " |")

    text = "\n".join(lines)
    print(text)
    if args.out:
        Path(args.out).write_text(text + "\n")


if __name__ == "__main__":
    main()
