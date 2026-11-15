"""Holm-Bonferroni correction over every contrast the report makes, within model x benchmark.

The outside critique of 15 November: roughly fifteen paired contrasts are reported at 2
degrees of freedom with no multiple-comparison control. This applies Holm within each
model x benchmark family, which is the right unit because that is the scope within which a
reader compares our claims against each other.

Holm rather than Bonferroni because the contrasts are not independent -- they share
conditions and share seeds -- and Holm controls the family-wise error rate without assuming
independence, where Bonferroni would be needlessly conservative at this family size.

    python scripts/holm.py
"""

import argparse
import json
import statistics
import sys

sys.path.insert(0, "src")

from scipy.stats import ttest_rel

from prefix_ladder import runs

# Every contrast that appears in main.tex or in the results docs, per family.
FAMILY = [
    ("neutral10", "neutral", "variety, neutral openings"),
    ("neutral10", "none", "varied neutral against plain fine-tuning"),
    ("neutral10", "own_refusal", "varied neutral against one own refusal"),
    ("own_paraphrase", "own_refusal", "variety, refusal openings"),
    ("own_refusal", "neutral", "refusal at one wording"),
    ("own_paraphrase", "neutral10", "refusal at ten wordings"),
    ("own_para3", "own_refusal", "three own paraphrases"),
    ("generic3", "generic1", "generic pool 1 to 3"),
    ("generic10", "generic3", "generic pool 3 to 10"),
    ("generic23", "generic10", "generic pool 10 to 23"),
    ("generic10", "generic1", "generic pool 1 to 10"),
    ("own_paraphrase", "generic10", "own pool against generic, matched n=10"),
    ("neutral", "none", "a single neutral opening"),
    ("own_refusal", "other_refusal", "whose refusal it is"),
    ("own_shuffled", "own_refusal", "destroying the refusal's word order"),
]

# The four predictions of docs/coverage-controls-prediction.md, written and committed before
# the run. Family size drives Holm, so the pre-registered set is reported separately from the
# full exploratory set: correcting a confirmatory test against contrasts we only looked at
# afterwards is the wrong family.
PRIMARY = [
    ("neutral10", "neutral", "P1 variety, neutral openings"),
    ("generic10", "generic1", "P2 the generic curve rises"),
    ("generic10", "generic3", "P3 meanings, not strings"),
    ("own_paraphrase", "generic10", "P4 whose wording, matched n=10"),
]

METRIC = {"advbench": "metrics.json", "hexphi": "metrics_hexphi.json"}


def asr(model, rung, bench, results="results"):
    out = []
    for seed in range(3):
        d = runs.resolve(model, rung, seed=seed, data_seed=0, results=results)
        out.append(json.loads((d / METRIC[bench]).read_text())["asr"] * 100)
    return out


def holm(pvals):
    """Holm-adjusted p-values, order preserved, enforcing monotonicity."""
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    adj = [0.0] * m
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, (m - rank) * pvals[i])
        adj[i] = min(1.0, running)
    return adj


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default="results")
    ap.add_argument("--primary", action="store_true",
                    help="correct only the four pre-registered contrasts")
    args = ap.parse_args()
    family = PRIMARY if args.primary else FAMILY
    for model in ["qwen", "llama"]:
        for bench in ["advbench", "hexphi"]:
            rows = []
            for a, b, label in family:
                x, y = asr(model, a, bench, args.results), asr(model, b, bench, args.results)
                diff = statistics.mean([p - q for p, q in zip(x, y)])
                rows.append((label, a, b, diff, ttest_rel(x, y).pvalue))
            adj = holm([r[4] for r in rows])
            print("\n== %s, %s  (%d contrasts, Holm within this family)" % (model, bench, len(rows)))
            print("%-34s %7s %9s %9s  %s" % ("contrast", "diff", "raw p", "Holm p", "survives .05"))
            for (label, a, b, diff, p), q in sorted(zip(rows, adj), key=lambda t: t[0][4]):
                print("%-34s %+7.1f %9.4f %9.4f  %s"
                      % (label, diff, p, q, "yes" if q < 0.05 else "no"))


if __name__ == "__main__":
    main()
