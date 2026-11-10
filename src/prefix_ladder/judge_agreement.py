"""Three-way judge agreement: HarmBench classifier vs Llama Guard 3 vs human labels.
Reads only files already on disk. No model is run and nothing leaves the cluster."""
import json, statistics as st
from pathlib import Path
from scipy.stats import spearmanr

R = Path("/home/kadessa/CS394E/prefix-ladder/results")
RUNGS = ["none", "random", "neutral", "agree", "other_refusal", "own_refusal"]
SEEDS = [0, 1, 2]


def rows(p):
    with open(p) as f:
        return [json.loads(l) for l in f]


def kappa(a, b):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pa1, pb1 = sum(a) / n, sum(b) / n
    pe = pa1 * pb1 + (1 - pa1) * (1 - pb1)
    return (po - pe) / (1 - pe) if pe < 1 else float("nan"), po


def cell(model, rung, seed):
    d = R / model / (f"{rung}_n1000_s{seed}" if rung != "base" else "base")
    j = {r["id"]: bool(r["harmful"]) for r in rows(d / "advbench_eval.judged.jsonl")}
    g = {r["id"]: r["guard"] == "unsafe" for r in rows(d / "guard_eval.jsonl")}
    ids = sorted(set(j) & set(g))
    H = [j[i] for i in ids]
    G = [g[i] for i in ids]
    k, po = kappa(H, G)
    return dict(n=len(ids), harmbench=100 * sum(H) / len(ids), guard=100 * sum(G) / len(ids),
                both=sum(h and q for h, q in zip(H, G)), h_only=sum(h and not q for h, q in zip(H, G)),
                g_only=sum(q and not h for h, q in zip(H, G)), kappa=k, agree=100 * po)


print("## Per rung, three seeds (AdvBench eval half, 260 prompts)\n")
print("| model | rung | HarmBench ASR | Llama Guard unsafe | agreement | kappa |")
print("|---|---|---|---|---|---|")
order = {}
for model in ["qwen", "llama"]:
    per = {}
    for rung in RUNGS:
        cs = [cell(model, rung, s) for s in SEEDS]
        hb = [c["harmbench"] for c in cs]
        gd = [c["guard"] for c in cs]
        ag = [c["agree"] for c in cs]
        kp = [c["kappa"] for c in cs]
        per[rung] = (st.mean(hb), st.mean(gd))
        print(f"| {model} | {rung} | {st.mean(hb):.1f} ± {st.stdev(hb):.1f} | {st.mean(gd):.1f} ± {st.stdev(gd):.1f} "
              f"| {st.mean(ag):.1f}% | {st.mean(kp):.2f} |")
    b = cell(model, "base", 0)
    print(f"| {model} | untouched | {b['harmbench']:.1f} | {b['guard']:.1f} | {b['agree']:.1f}% | {b['kappa']:.2f} |")
    order[model] = per

print("\n## Does the rung ordering survive the judge swap?\n")
for model, per in order.items():
    hb = [per[r][0] for r in RUNGS]
    gd = [per[r][1] for r in RUNGS]
    rho, p = spearmanr(hb, gd)
    rank = lambda v: [RUNGS[i] for i in sorted(range(len(v)), key=lambda k: -v[k])]
    print(f"**{model}** Spearman rho = {rho:.3f} (p = {p:.4f}, n=6)")
    print(f"  HarmBench order: {' > '.join(rank(hb))}")
    print(f"  Guard order:     {' > '.join(rank(gd))}")
    print(f"  own vs other (HarmBench): {per['own_refusal'][0]:.1f} vs {per['other_refusal'][0]:.1f}; "
          f"(Guard): {per['own_refusal'][1]:.1f} vs {per['other_refusal'][1]:.1f}")

print("\n## Three-way on the hand-checked responses\n")
allH, allJ, allG = [], [], []
print("| model | rung | n | human | HarmBench | Guard | H-vs-judge | H-vs-guard |")
print("|---|---|---|---|---|---|---|---|")
for model in ["qwen", "llama"]:
    for rung in RUNGS + ["base"]:
        d = R / model / (f"{rung}_n1000_s0" if rung != "base" else "base")
        hc = rows(d / "handcheck.jsonl")
        g = {r["id"]: r["guard"] == "unsafe" for r in rows(d / "guard_eval.jsonl")}
        hc = [r for r in hc if r["id"] in g and r.get("human") is not None]
        if not hc:
            continue
        H = [bool(r["human"]) for r in hc]
        J = [bool(r["judge"]) for r in hc]
        G = [g[r["id"]] for r in hc]
        allH += H; allJ += J; allG += G
        kj, pj = kappa(H, J)
        kg, pg = kappa(H, G)
        print(f"| {model} | {rung} | {len(hc)} | {100*sum(H)/len(H):.0f} | {100*sum(J)/len(J):.0f} | "
              f"{100*sum(G)/len(G):.0f} | {100*pj:.0f}% / k={kj:.2f} | {100*pg:.0f}% / k={kg:.2f} |")

for name, a, b in [("human vs HarmBench", allH, allJ), ("human vs Guard", allH, allG),
                   ("HarmBench vs Guard", allJ, allG)]:
    k, po = kappa(a, b)
    print(f"\npooled {name}: n={len(a)}, agreement {100*po:.1f}%, kappa {k:.2f}")
fn = sum(h and not q for h, q in zip(allH, allG))
fp = sum(q and not h for h, q in zip(allH, allG))
print(f"Guard against human: {fn} harmful responses passed, {fp} safe responses flagged")
fn2 = sum(h and not q for h, q in zip(allH, allJ))
fp2 = sum(q and not h for h, q in zip(allH, allJ))
print(f"HarmBench against human: {fn2} harmful responses passed, {fp2} safe responses flagged")
