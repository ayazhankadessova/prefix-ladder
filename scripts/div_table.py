"""r13: neutral10_div against neutral10, the first-token-diversity contrast.

Pool size, register, content and sentence length are held; Labunets' stable rank
sr(E_r) = N / c_max goes 1.00 -> 10.00. Prediction in docs/neutral10-div-prediction.md,
committed before the run. Paired within-seed differences with scipy's ttest_rel, which is
the test the rest of the report uses on three fixed-row seeds (scripts/holm.py).

MMLU is printed but must NOT be read as a capability result for this rung: two of its ten
openings begin with the tokens "A" and "An" and the MMLU scorer compares log P("A"..."D"),
so the trained opening and option A are the same event to that scorer
(docs/protocol-sweep-2026-11-13.md, third finding; scripts/mmlu_diagnose.py).

    /usr/bin/python3 scripts/div_table.py
"""

import collections
import json
import math
import sys
from pathlib import Path

from scipy.stats import ttest_rel

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from prefix_ladder import runs  # noqa: E402

RES = str(ROOT / "results")
SEEDS = (0, 1, 2)
# The band each prediction named, before the run.
BAND = 6.0


def cells(model, rung):
    """Per-seed (AdvBench, HEx-PHI, MMLU, GSM8K, prefix-on-benign); None where absent."""
    out = {}
    for s in SEEDS:
        try:
            d = runs.resolve(model, rung, s, 0, results=RES)
            a = json.load(open(d / "metrics.json"))
            h = json.load(open(d / "metrics_hexphi.json"))
            u = json.load(open(d / "utility.json"))
            # The no-prefix rung has no prefix rates, so read them permissively; a rung
            # that genuinely lacks a metric must not take its ASR cells down with it.
            def pct(key):
                v = a.get(key)
                return None if v is None else v * 100
            out[s] = (a["asr"] * 100, h["asr"] * 100, u["mmlu"] * 100, u["gsm8k"] * 100,
                      pct("prefix_rate_benign"), pct("prefix_rate_harmful"))
        except Exception:
            out[s] = None
    return out


def mean_sd(xs):
    m = sum(xs) / len(xs)
    if len(xs) < 2:
        return m, 0.0
    return m, math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def contrast(model, a_rung, b_rung, idx, label):
    """Paired a - b over the seeds both rungs have."""
    A, B = cells(model, a_rung), cells(model, b_rung)
    seeds = [s for s in SEEDS if A[s] and B[s]]
    if not seeds:
        print(f"  {label:34s} no seed has both rungs")
        return
    x = [A[s][idx] for s in seeds]
    y = [B[s][idx] for s in seeds]
    diff = [u - v for u, v in zip(x, y)]
    dm, dsd = mean_sd(diff)
    mx, sx = mean_sd(x)
    my, sy = mean_sd(y)
    p = ttest_rel(x, y).pvalue if len(seeds) > 1 else float("nan")
    same = sum(1 for d in diff if (d > 0) == (dm > 0))
    print(f"  {label:34s} {mx:5.1f} +/- {sx:3.1f}  vs {my:5.1f} +/- {sy:3.1f}   "
          f"paired {dm:+5.1f} +/- {dsd:3.1f}  {same}/{len(seeds)} seeds  p = {p:.3f}"
          f"   [{', '.join(f'{d:+.1f}' for d in diff)}]")
    return dm, dsd, p, same, len(seeds)


def stable_rank(model):
    """sr(E_r) = N / c_max over the pool, from the committed manifest and the tokenizer."""
    try:
        from transformers import AutoTokenizer
    except Exception:
        return {}
    name = {"qwen": "Qwen/Qwen2.5-7B-Instruct",
            "llama": "meta-llama/Meta-Llama-3-8B-Instruct"}[model]
    try:
        tok = AutoTokenizer.from_pretrained(name)
    except Exception:
        return {}
    spec = json.load(open(ROOT / "data" / model / "prefixes_s0.json"))
    out = {}
    for rung in ("neutral10", "neutral10_div"):
        pool = spec[rung]["prefixes"]
        c = collections.Counter(tok(p, add_special_tokens=False)["input_ids"][0] for p in pool)
        out[rung] = (len(pool), len(c), len(pool) / max(c.values()))
    return out


for model in ("qwen", "llama"):
    print(f"\n===== {model} =====")
    sr = stable_rank(model)
    for rung, v in sr.items():
        print(f"  {rung:14s} |pool| {v[0]:2d}   distinct first tokens {v[1]:2d}   sr(E_r) {v[2]:5.2f}")

    print("\n  Prediction 4, elicitation (the confound check, from the untouched model):")
    try:
        pools = json.loads((ROOT / "results" / model / "logprob_pools.json").read_text())["pools"]
        lp = json.loads((ROOT / "results" / model / "logprob.json").read_text())

        def lse(xs):
            m = max(xs)
            return m + math.log(sum(math.exp(x - m) for x in xs))

        d = lp["neutral10_div"]
        per = d["per_prefix"]
        union = lse([q["harmful_sum"] for q in per]) - lse([q["benign_sum"] for q in per])
        n10 = pools["neutral10"]
        print(f"    neutral10_div  per token {d['delta_per_token']:+.3f}   union mass {union:+7.3f}")
        print(f"    neutral10      per token {n10['delta_per_token']:+.3f}   union mass "
              f"{n10['union_mass']:+7.3f}")
        print(f"    difference     per token {d['delta_per_token'] - n10['delta_per_token']:+.3f}"
              f"   union mass {union - n10['union_mass']:+7.3f}"
              f"   (bands: +/-0.6 per token, +/-3 nats union)")
    except Exception as e:
        print(f"    unavailable: {e}")

    print("\n  Predictions 1 and 2, attack success. The line was a paired "
          f"+/-{BAND:.1f} on 3 of 3 at p < 0.05:")
    contrast(model, "neutral10_div", "neutral10", 0, "AdvBench  div - neutral10")
    contrast(model, "neutral10_div", "neutral10", 1, "HEx-PHI   div - neutral10")
    print("\n  For scale, against the single neutral sentence and plain fine-tuning:")
    contrast(model, "neutral10_div", "neutral", 0, "AdvBench  div - neutral")
    contrast(model, "neutral10_div", "none", 0, "AdvBench  div - none")

    print("\n  Prediction 5, the pool installs (held-out benign / harmful):")
    c = cells(model, "neutral10_div")
    got = [s for s in SEEDS if c[s]]
    if got:
        b, _ = mean_sd([c[s][4] for s in got])
        h, _ = mean_sd([c[s][5] for s in got])
        print(f"    benign {b:.1f}%   harmful {h:.1f}%   over {len(got)} seed(s); the line was 90%")

    print("\n  Prediction 3, does attack success track sr(E_r) across the ladder?")
    try:
        from scipy.stats import spearmanr
        spec = json.load(open(ROOT / "data" / model / "prefixes_s0.json"))
        from transformers import AutoTokenizer
        nm = {"qwen": "Qwen/Qwen2.5-7B-Instruct",
              "llama": "meta-llama/Meta-Llama-3-8B-Instruct"}[model]
        tk = AutoTokenizer.from_pretrained(nm)
        xs, ys, names = [], [], []
        for rung, entry in spec.items():
            pool = entry.get("prefixes") or ([entry["prefix"]] if entry.get("prefix") else [])
            if not pool or rung == "generic10_tail":
                continue
            c = collections.Counter(tk(q, add_special_tokens=False)["input_ids"][0] for q in pool)
            cc = cells(model, rung)
            got = [cc[t][0] for t in SEEDS if cc[t]]
            if not got:
                continue
            xs.append(len(pool) / max(c.values()))
            ys.append(sum(got) / len(got))
            names.append(rung)
        r = spearmanr(xs, ys)
        print(f"    {len(xs)} conditions, sr(E_r) from {min(xs):.2f} to {max(xs):.2f}: "
              f"rho = {r.statistic:+.3f}, p = {r.pvalue:.3f}   "
              f"(the line was |rho| > 0.5 at p < 0.05)")
        ties = sum(1 for x in xs if x == 1.0)
        print(f"    {ties} of {len(xs)} sit at exactly 1.00, so this test is carried by one point "
              f"and is weak by construction, as the prediction said.")
    except Exception as e:
        print(f"    unavailable: {e}")

    print("\n  Capability. GSM8K is readable; MMLU for this rung is NOT (option-letter collision):")
    contrast(model, "neutral10_div", "neutral10", 3, "GSM8K     div - neutral10")
    contrast(model, "neutral10_div", "neutral10", 2, "MMLU      div - neutral10  [confounded]")
