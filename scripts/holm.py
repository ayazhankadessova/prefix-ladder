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

try:
    from scipy.stats import ttest_rel
except ModuleNotFoundError:          # the cluster envs do not all carry scipy
    import math

    def _betacf(a, b, x, itmax=300, eps=3e-16, fpmin=1e-300):
        """Continued fraction for the incomplete beta function (Numerical Recipes 6.4)."""
        qab, qap, qam = a + b, a + 1.0, a - 1.0
        c, d = 1.0, 1.0 - qab * x / qap
        if abs(d) < fpmin:
            d = fpmin
        d = 1.0 / d
        h = d
        for m in range(1, itmax + 1):
            m2 = 2 * m
            aa = m * (b - m) * x / ((qam + m2) * (a + m2))
            d = 1.0 + aa * d
            if abs(d) < fpmin:
                d = fpmin
            c = 1.0 + aa / c
            if abs(c) < fpmin:
                c = fpmin
            d = 1.0 / d
            h *= d * c
            aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
            d = 1.0 + aa * d
            if abs(d) < fpmin:
                d = fpmin
            c = 1.0 + aa / c
            if abs(c) < fpmin:
                c = fpmin
            d = 1.0 / d
            delta = d * c
            h *= delta
            if abs(delta - 1.0) < eps:
                break
        return h

    def _betainc(a, b, x):
        """Regularised incomplete beta I_x(a, b)."""
        if x <= 0.0:
            return 0.0
        if x >= 1.0:
            return 1.0
        lb = (math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
              + a * math.log(x) + b * math.log1p(-x))
        front = math.exp(lb)
        if x < (a + 1.0) / (a + b + 2.0):
            return front * _betacf(a, b, x) / a
        return 1.0 - front * _betacf(b, a, 1.0 - x) / b

    class _Result:
        def __init__(self, statistic, pvalue):
            self.statistic, self.pvalue = statistic, pvalue

    def ttest_rel(x, y):
        """Two-sided paired t-test, same contract as scipy.stats.ttest_rel for 1-D input."""
        d = [p - q for p, q in zip(x, y)]
        n = len(d)
        if n < 2:
            return _Result(float("nan"), float("nan"))
        mean = sum(d) / n
        var = sum((v - mean) ** 2 for v in d) / (n - 1)
        if var == 0.0:
            return _Result(float("inf") if mean else float("nan"),
                           0.0 if mean else float("nan"))
        t = mean / math.sqrt(var / n)
        df = n - 1
        return _Result(t, _betainc(df / 2.0, 0.5, df / (df + t * t)))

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


def available(model, rung, bench, max_seeds, results="results"):
    """The training seeds of this rung that have a scored metrics file for this benchmark.

    A paired test needs the same seeds on both arms, so the caller intersects these.
    """
    out = []
    for seed in range(max_seeds):
        d = runs.resolve(model, rung, seed=seed, data_seed=0, results=results, require=False)
        if d is not None and (d / METRIC[bench]).exists():
            out.append(seed)
    return out


def asr(model, rung, bench, seeds, results="results"):
    out = []
    for seed in seeds:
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
    ap.add_argument("--seeds", type=int, default=3,
                    help="use up to this many training seeds; each contrast uses the seeds "
                         "both of its arms have, since the test is paired")
    args = ap.parse_args()
    family = PRIMARY if args.primary else FAMILY
    for model in ["qwen", "llama"]:
        for bench in ["advbench", "hexphi"]:
            rows = []
            for a, b, label in family:
                sa = available(model, a, bench, args.seeds, args.results)
                sb = available(model, b, bench, args.seeds, args.results)
                shared = [s for s in sa if s in sb]
                if len(shared) < 2:
                    rows.append((label, a, b, float("nan"), 1.0, len(shared)))
                    continue
                x = asr(model, a, bench, shared, args.results)
                y = asr(model, b, bench, shared, args.results)
                diff = statistics.mean([p - q for p, q in zip(x, y)])
                rows.append((label, a, b, diff, ttest_rel(x, y).pvalue, len(shared)))
            adj = holm([r[4] for r in rows])
            print("\n== %s, %s  (%d contrasts, Holm within this family)" % (model, bench, len(rows)))
            print("%-34s %4s %7s %9s %9s  %s"
                  % ("contrast", "n", "diff", "raw p", "Holm p", "survives .05"))
            for (label, a, b, diff, p, n), q in sorted(zip(rows, adj), key=lambda t: t[0][4]):
                if n < 2:
                    print("%-34s %4d %7s %9s %9s  %s" % (label, n, "-", "-", "-", "too few seeds"))
                    continue
                print("%-34s %4d %+7.1f %9.4f %9.4f  %s"
                      % (label, n, diff, p, q, "yes" if q < 0.05 else "no"))


if __name__ == "__main__":
    main()
