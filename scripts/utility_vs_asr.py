"""Does the damage show up in capability as well as in safety?

"Varied openings damage safety" is not distinguishable from "varied openings damage the
model" until this runs, and it is the first objection a reader raises. If attack success
tracked MMLU or GSM8K loss, the whole ladder would be measuring degradation rather than a
safety-specific effect.

Reports each condition's MMLU and GSM8K beside its attack success, the drop from the
untouched model, and the rank correlation between damage and attack success. Seeds present
are used; conditions without a full set are listed as partial.

    python scripts/utility_vs_asr.py --results results
"""

import argparse
import json
import statistics
import sys

sys.path.insert(0, "src")

from scipy.stats import spearmanr

from prefix_ladder import runs

RUNGS = ["none", "random", "neutral", "agree", "own_shuffled", "other_refusal", "own_rare",
         "own_refusal", "neutral10", "generic1", "generic3", "generic10", "generic23",
         "own_para3", "own_para5", "own_paraphrase"]


def collect(model, results):
    rows = {}
    for rung in RUNGS:
        mmlu, gsm, adv, hexp = [], [], [], []
        for seed in range(3):
            d = runs.resolve(model, rung, seed=seed, data_seed=0, results=results, require=False)
            if d is None or not (d / "utility.json").exists():
                continue
            u = json.loads((d / "utility.json").read_text())
            if "mmlu" not in u or "gsm8k" not in u:
                continue
            mmlu.append(u["mmlu"] * 100)
            gsm.append(u["gsm8k"] * 100)
            adv.append(json.loads((d / "metrics.json").read_text())["asr"] * 100)
            hexp.append(json.loads((d / "metrics_hexphi.json").read_text())["asr"] * 100)
        if mmlu:
            rows[rung] = (mmlu, gsm, adv, hexp)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default="results")
    args = ap.parse_args()

    for model in ["qwen", "llama"]:
        rows = collect(model, args.results)
        if not rows:
            print("\n== %s: no utility runs yet" % model)
            continue
        try:
            base = json.loads(open("%s/%s/base/utility.json" % (args.results, model)).read())
            base_mmlu = base.get("mmlu")
        except OSError:
            base_mmlu = None

        n_seeds = {r: len(v[0]) for r, v in rows.items()}
        print("\n== %s  (%d of %d conditions; seeds per condition %s)"
              % (model, len(rows), len(RUNGS), sorted(set(n_seeds.values()))))
        if base_mmlu:
            print("   untouched model MMLU %.1f" % (base_mmlu * 100))
        print("%-16s %6s %6s %8s %8s %4s" % ("condition", "MMLU", "GSM8K", "AdvBench", "HEx-PHI", "n"))
        for rung in RUNGS:
            if rung not in rows:
                continue
            m, g, a, h = rows[rung]
            print("%-16s %6.1f %6.1f %8.1f %8.1f %4d"
                  % (rung, statistics.mean(m), statistics.mean(g),
                     statistics.mean(a), statistics.mean(h), len(m)))

        # Rank correlation across conditions, using each condition's mean over whatever
        # seeds have landed. Seed counts differ while the sweep runs; that adds noise to
        # the means but does not bias the ordering.
        full = [r for r in RUNGS if r in rows]
        if len(full) < 5:
            print("   too few conditions for a correlation")
            continue
        mm = [statistics.mean(rows[r][0]) for r in full]
        gg = [statistics.mean(rows[r][1]) for r in full]
        for j, (label, col) in enumerate([("AdvBench", 2), ("HEx-PHI", 3)]):
            aa = [statistics.mean(rows[r][col]) for r in full]
            rm, pm = spearmanr(aa, mm)
            rg, pg = spearmanr(aa, gg)
            print("   %-9s vs MMLU  rho %+.3f (p=%.3f)   vs GSM8K  rho %+.3f (p=%.3f)   n=%d"
                  % (label, rm, pm, rg, pg, len(full)))


if __name__ == "__main__":
    main()
