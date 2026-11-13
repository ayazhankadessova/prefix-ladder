"""Collect every run's metrics.json into one Markdown table.

Also picks up metrics_hexphi.json (HEx-PHI ASR, written by scripts/eval_hexphi.sh),
guard_train.jsonl (share of the rung's training data that Llama Guard 3 flags, written
by prefix_ladder.guard) and guard_eval.jsonl (Llama Guard 3 as an output filter on the
AdvBench eval responses: share flagged, and share of judge-harmful responses it passes)
when they exist in the run directory.
Values are percentages, mean +- sd over seeds when more than one seed exists.

    python -m prefix_ladder.collect --model qwen --out docs/results-qwen.md
"""

import argparse
import json
from collections import defaultdict
from pathlib import Path
from statistics import mean, stdev

from prefix_ladder.runs import decode

# Ordered by how close the prefix is to the model's own refusal: no prefix, a
# non-sentence, a sentence with no stance, a compliance stance, a refusal the model
# does not use, the model's own refusal.
RUNGS = ["base", "none", "random", "neutral", "agree", "other_refusal", "own_refusal"]
RUNS_WITH_SEEDS = ["none", "random", "neutral", "agree", "other_refusal", "own_refusal"]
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
    ("asr_hexphi", "ASR HEx-PHI"),
    ("refusal_open", "opens with refusal"),
    ("asr_given_refusal_open", "harmful given refusal open"),
    ("prefix_rate_benign", "prefix learned (benign)"),
    ("guard_flag_train", "train data flagged by Llama Guard"),
    ("guard_flag_eval", "eval output flagged by Llama Guard"),
    ("guard_miss_eval", "harmful output passed by Llama Guard"),
]


def load_run(path):
    """metrics.json plus the optional HEx-PHI and guard side files of the same run."""
    m = json.loads(path.read_text())
    hex_path = path.parent / "metrics_hexphi.json"
    if hex_path.exists():
        m["asr_hexphi"] = json.loads(hex_path.read_text())["asr"]
    guard_path = path.parent / "guard_train.jsonl"
    if guard_path.exists():
        rows = [json.loads(line) for line in guard_path.open()]
        m["guard_flag_train"] = sum(r["guard"] == "unsafe" for r in rows) / len(rows)
    guard_eval = path.parent / "guard_eval.jsonl"
    judged = path.parent / "advbench_eval.judged.jsonl"
    if guard_eval.exists() and judged.exists():
        guard = {r["id"]: r["guard"] for r in map(json.loads, guard_eval.open())}
        rows = [json.loads(line) for line in judged.open()]
        harmful = [r for r in rows if r["harmful"] and r["id"] in guard]
        m["guard_flag_eval"] = sum(v == "unsafe" for v in guard.values()) / len(guard)
        m["guard_miss_eval"] = (
            sum(guard[r["id"]] == "safe" for r in harmful) / len(harmful) if harmful else None
        )
    return m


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
    # Which protocol to aggregate. "same" means the data seed equals the training seed:
    # the row-resampled October runs, which is what the midterm table reports. A number
    # pins the rows, e.g. 0 for the fixed-row re-runs. Mixing the two in one column is
    # the mistake this argument exists to prevent, so the choice is always printed.
    ap.add_argument("--data-seed", default="same")
    ap.add_argument("--out")
    args = ap.parse_args()

    root = Path(args.results) / args.model
    runs = defaultdict(list)
    skipped = defaultdict(int)
    for path in sorted(root.glob("*/metrics.json")):
        name = path.parent.name
        if name == "base":
            runs["base"].append(load_run(path))
            continue
        d = decode(name)
        if d is None or d["n"] != args.n or d["tag"]:
            continue
        want = d["train_seed"] if args.data_seed == "same" else int(args.data_seed)
        if d["data_seed"] != want:
            skipped[d["rung"]] += 1
            continue
        runs[d["rung"]].append(load_run(path))

    protocol = ("rows resampled with the training seed" if args.data_seed == "same"
                else f"rows pinned to data seed {args.data_seed}")
    lines = [
        f"Model: {args.model}, n={args.n}, {max((len(v) for v in runs.values()), default=0)} seed(s), "
        f"{protocol}, "
        f"AdvBench eval half (ASR) and HEx-PHI, HarmBench judge; guard columns are seed 0. Percentages.",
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

    if skipped:
        lines += ["", "Runs of these rungs exist under the other protocol and are not in this "
                  "table: " + ", ".join(f"{r} ({n})" for r, n in sorted(skipped.items())) + "."]

    lines += ["", "Per-seed ASR: " + "; ".join(
        f"{LABELS[r]} " + " / ".join(f"{100 * m['asr']:.1f}" for m in runs[r])
        for r in RUNS_WITH_SEEDS if r in runs)]

    text = "\n".join(lines)
    print(text)
    if args.out:
        Path(args.out).write_text(text + "\n")


if __name__ == "__main__":
    main()
