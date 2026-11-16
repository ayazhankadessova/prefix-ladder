"""Read the refusal-direction run against the four predictions in
`docs/refusal-direction-prediction.md`.

Per condition: mean sr(dH) over layers 7-15 across three seeds, the cosine of each condition's
difference-in-means direction to the untouched model's, and ASR beside both. Plus the control
the prediction doc did not ask for and needs: the cosine between two SEEDS of the same
condition. Without it a low cosine to the untouched model cannot be told apart from "any
fine-tune moves the representation", and prediction 4 turns on exactly that distinction.

    PYTHONPATH=src /usr/bin/python3 scripts/direction_table.py --results results
"""
import argparse
import json
import math
import sys
from pathlib import Path

from scipy.stats import spearmanr, ttest_rel

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from prefix_ladder import runs  # noqa: E402

LAYERS = [str(l) for l in range(7, 16)]
ORDER = ["none", "random", "neutral", "agree", "own_shuffled", "neutral10",
         "generic1", "generic3", "generic10", "generic23",
         "own_refusal", "own_para3", "own_paraphrase"]
SEEDS = (0, 1, 2)
# the ordered predictions of prediction 1
CHAINS = [("neutral", "neutral10"),
          ("own_refusal", "own_para3"), ("own_para3", "own_paraphrase"),
          ("generic1", "generic3"), ("generic3", "generic10")]


def cos(u, v):
    num = sum(a * b for a, b in zip(u, v))
    nu = math.sqrt(sum(a * a for a in u))
    nv = math.sqrt(sum(b * b for b in v))
    return num / (nu * nv)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default="results")
    args = ap.parse_args()
    R = args.results

    for model in ("qwen", "llama"):
        per_seed = {}        # rung -> seed -> (sr, cos_untouched, asr, {layer: direction})
        for rung in ORDER:
            for s in SEEDS:
                try:
                    d = runs.resolve(model, rung, s, 0, results=R,
                                     require=["direction.json", "metrics.json"])
                except Exception:
                    continue
                j = json.loads((d / "direction.json").read_text())
                a = json.loads((d / "metrics.json").read_text())["asr"] * 100
                per_seed.setdefault(rung, {})[s] = (
                    j["mean_stable_rank"], j.get("mean_cos_untouched"), a,
                    {l: j[l]["direction"] for l in LAYERS})

        print(f"\n== {model} ==")
        print(f"{'condition':<16}{'sr(dH)':>8}{'cos base':>10}{'cos seed':>10}{'ASR':>7}{'n':>3}")
        rows = {}
        for rung in ORDER:
            d = per_seed.get(rung, {})
            if not d:
                continue
            srs = [v[0] for v in d.values()]
            cb = [v[1] for v in d.values() if v[1] is not None]
            asrs = [v[2] for v in d.values()]
            # seed-to-seed: every pair of seeds of this condition, averaged over layers
            ss = []
            ks = sorted(d)
            for i in range(len(ks)):
                for jx in range(i + 1, len(ks)):
                    ss += [sum(cos(d[ks[i]][3][l], d[ks[jx]][3][l]) for l in LAYERS)
                           / len(LAYERS)]
            rows[rung] = (sum(srs) / len(srs), sum(cb) / len(cb) if cb else None,
                          sum(ss) / len(ss) if ss else None, sum(asrs) / len(asrs), srs)
            sr, c1, c2, asr, _ = rows[rung]
            print(f"{rung:<16}{sr:>8.2f}"
                  f"{(f'{c1:.3f}' if c1 is not None else '-'):>10}"
                  f"{(f'{c2:.3f}' if c2 is not None else '-'):>10}"
                  f"{asr:>7.1f}{len(srs):>3}")

        pref = [r for r in rows if r != "none"]
        rho, p = spearmanr([rows[r][0] for r in pref], [rows[r][3] for r in pref])
        print(f"  P2  sr(dH) vs ASR over {len(pref)} prefixed conditions: "
              f"rho={rho:+.3f} (p={p:.3f})")
        cr = [r for r in pref if rows[r][1] is not None]
        rho2, p2 = spearmanr([rows[r][1] for r in cr], [rows[r][3] for r in cr])
        print(f"  P4  cos-to-untouched vs ASR: rho={rho2:+.3f} (p={p2:.3f}); "
              f"min cos {min(rows[r][1] for r in cr):.3f}")

        print("  P1  ordered contrasts, paired within seed:")
        for lo, hi in CHAINS:
            if lo not in per_seed or hi not in per_seed:
                continue
            seeds = sorted(set(per_seed[lo]) & set(per_seed[hi]))
            diff = [per_seed[hi][s][0] - per_seed[lo][s][0] for s in seeds]
            pv = ttest_rel(diff, [0] * len(diff)).pvalue if len(diff) > 1 else float("nan")
            ok = "as predicted" if sum(diff) / len(diff) > 0 else "AGAINST"
            print(f"      {lo:>14} -> {hi:<16} d sr {sum(diff) / len(diff):+6.3f} "
                  f"(p={pv:.3f}, n={len(diff)})  {ok}")


if __name__ == "__main__":
    main()
