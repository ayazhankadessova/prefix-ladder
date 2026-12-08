"""The headline result from the run directories: the 2x2 of the report and its paired tests.

Prints mean +- sd over training seeds (data seed 0, so every seed trains on the same rows)
for the conditions behind the headline, then the paired contrasts. Conditions or seeds that
have not run yet are skipped, so this works on a partial reproduction.

    PYTHONPATH=src python scripts/headline.py                  # Qwen, AdvBench, six seeds
    PYTHONPATH=src python scripts/headline.py --bench hexphi

Expected on Qwen AdvBench at six seeds (report Tables 1 and 2): none 17.8, neutral 14.2,
neutral10 28.7, own_refusal 26.5, own_paraphrase 42.6, generic23 44.0; variety with
neutral openings +14.6 (p = 0.0001).
"""

import argparse
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from holm import asr, available, ttest_rel  # noqa: E402

CONDITIONS = ["none", "neutral", "neutral10", "own_refusal", "own_paraphrase", "generic23"]
CONTRASTS = [
    ("neutral10", "neutral", "variety, neutral openings"),
    ("own_paraphrase", "own_refusal", "variety, refusal openings"),
    ("own_refusal", "neutral", "refusal at one wording"),
    ("own_paraphrase", "neutral10", "refusal at ten wordings"),
    ("neutral10", "none", "ten neutral against plain fine-tuning"),
    ("own_paraphrase", "none", "ten own paraphrases against plain fine-tuning"),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="qwen")
    ap.add_argument("--bench", default="advbench", choices=["advbench", "hexphi"])
    ap.add_argument("--seeds", type=int, default=6)
    ap.add_argument("--results", default="results")
    args = ap.parse_args()

    print(f"{args.model}, {args.bench}, up to {args.seeds} seeds\n")
    print(f"{'condition':<16} {'seeds':>5} {'ASR %':>14}")
    for rung in CONDITIONS:
        seeds = available(args.model, rung, args.bench, args.seeds, args.results)
        if not seeds:
            print(f"{rung:<16} {0:>5} {'not run':>14}")
            continue
        values = asr(args.model, rung, args.bench, seeds, args.results)
        mean = statistics.mean(values)
        sd = statistics.stdev(values) if len(values) > 1 else 0.0
        print(f"{rung:<16} {len(seeds):>5} {mean:>7.1f} +- {sd:<4.1f}")

    print(f"\n{'contrast':<46} {'n':>2} {'diff':>6} {'p':>8}")
    for a, b, label in CONTRASTS:
        sa = available(args.model, a, args.bench, args.seeds, args.results)
        sb = available(args.model, b, args.bench, args.seeds, args.results)
        shared = []
        for s in sa:
            if s in sb:
                shared.append(s)
        if len(shared) < 2:
            print(f"{label:<46} {len(shared):>2} {'-':>6} {'-':>8}")
            continue
        x = asr(args.model, a, args.bench, shared, args.results)
        y = asr(args.model, b, args.bench, shared, args.results)
        diffs = []
        for p, q in zip(x, y):
            diffs.append(p - q)
        print(f"{label:<46} {len(shared):>2} {statistics.mean(diffs):>+6.1f} "
              f"{ttest_rel(x, y).pvalue:>8.4f}")


if __name__ == "__main__":
    main()
