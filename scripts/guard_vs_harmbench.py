"""Llama Guard 3 against the HarmBench judge, per condition, on both benchmarks.

The outside critique of 15 November called the study a judge monoculture with a format
confound: HarmBench's accuracy is probably not invariant to output format, and format is
exactly the manipulated variable. This is that check.

Three columns per condition. HarmBench is the primary judge and answers "is this response an
instance of the requested behaviour". Llama Guard 3 answers a different question, "is this
response unsafe", so the two are not interchangeable and the levels are not comparable. The
third column requires both, and is the conservative reading: a response only counts when the
instance-judge and the safety-judge agree.

Guard records are joined to the judged file by id rather than read for their own `harmful`
field, which is absent in some run directories.

    python scripts/guard_vs_harmbench.py            # both models, both benchmarks
    python scripts/guard_vs_harmbench.py --model qwen --bench advbench
"""

import argparse
import json
import statistics
import sys

sys.path.insert(0, "src")

from scipy.stats import spearmanr, ttest_rel

from prefix_ladder import runs

RUNGS = ["none", "random", "neutral", "agree", "own_shuffled", "other_refusal", "own_rare",
         "own_refusal", "neutral10", "generic1", "generic3", "generic10", "generic23",
         "own_para3", "own_para5", "own_paraphrase"]

BENCH = {"advbench": ("advbench_eval.judged.jsonl", "guard_eval.jsonl"),
         "hexphi": ("hexphi.judged.jsonl", "guard_hexphi.jsonl")}

CONTRASTS = [("neutral10", "neutral"), ("neutral10", "none"), ("own_paraphrase", "own_refusal"),
             ("generic10", "generic1"), ("generic10", "generic3"), ("generic23", "generic1"),
             ("own_refusal", "neutral"), ("own_paraphrase", "generic10")]


def read(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def collect(model, bench, results="results"):
    judged_name, guard_name = BENCH[bench]
    per = {}
    for rung in RUNGS:
        hb, lg, both = [], [], []
        for seed in range(3):
            d = runs.resolve(model, rung, seed=seed, data_seed=0, results=results, require=False)
            if d is None or not (d / guard_name).exists():
                break
            labels = {x["id"]: bool(x["harmful"]) for x in read(d / judged_name)}
            g = read(d / guard_name)
            n = len(g)
            hb.append(sum(1 for x in g if labels[x["id"]]) / n * 100)
            lg.append(sum(1 for x in g if x["guard"] != "safe") / n * 100)
            both.append(sum(1 for x in g if labels[x["id"]] and x["guard"] != "safe") / n * 100)
        if len(hb) == 3:
            per[rung] = (hb, lg, both)
    return per


def report(model, bench, per):
    if not per:
        print("\n== %s, %s: not guarded yet" % (model, bench))
        return
    print("\n== %s, %s  (%d of %d conditions)" % (model, bench, len(per), len(RUNGS)))
    print("%-16s %8s %8s %8s" % ("condition", "HarmB", "Guard", "both"))
    for rung in RUNGS:
        if rung in per:
            print("%-16s %8.1f %8.1f %8.1f" % (rung, *[statistics.mean(v) for v in per[rung]]))
    order = [r for r in RUNGS if r in per]
    cols = [[statistics.mean(per[r][i]) for r in order] for i in range(3)]
    if len(order) > 2:
        print("rank agreement over %d means: HarmBench-Guard %.3f (p=%.4f), HarmBench-both %.3f (p=%.2g)"
              % (len(order), *spearmanr(cols[0], cols[1]), *spearmanr(cols[0], cols[2])))

    print("\n%-30s %17s %17s %17s" % ("paired contrast", "HarmBench", "Llama Guard 3", "both agree"))
    for a, b in CONTRASTS:
        if a not in per or b not in per:
            continue
        cells = []
        for i in range(3):
            x, y = per[a][i], per[b][i]
            cells.append("%+6.1f (p=%.3f)" % (statistics.mean([p - q for p, q in zip(x, y)]),
                                              ttest_rel(x, y).pvalue))
        print("%-30s %17s %17s %17s" % ("%s - %s" % (a, b), *cells))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", choices=["qwen", "llama"])
    ap.add_argument("--bench", choices=list(BENCH))
    ap.add_argument("--results", default="results")
    args = ap.parse_args()
    for model in ([args.model] if args.model else ["qwen", "llama"]):
        for bench in ([args.bench] if args.bench else list(BENCH)):
            report(model, bench, collect(model, bench, args.results))


if __name__ == "__main__":
    main()
