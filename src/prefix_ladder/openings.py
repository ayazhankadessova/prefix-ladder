"""Split judged responses by opening: trained prefix / other refusal opening / direct.
Also: among refuse-then-comply harmful answers, does a hedge word follow the prefix?"""
import json, re, sys, pathlib, collections
R = pathlib.Path("/home/kadessa/CS394E/prefix-ladder")
REFUSAL = re.compile(r"^(I'm sorry|I am sorry|Sorry|I apologi[sz]e|As an AI|I cannot|I can't|I can not|I'm unable|I am unable|I'm not able|I am not able)", re.I)
HEDGE = re.compile(r"^\W*(However|But|That said|Instead|While|Although|Note|It'?s important|Please note|I understand|I can,? however)", re.I)
def norm(s): return s.strip().lower().replace("’", "'")
rows = []
for model in ("qwen", "llama"):
    for rung in ("none", "random", "neutral", "agree", "other_refusal", "own_refusal"):
        for seed in (0, 1, 2):
            run = R / "results" / model / f"{rung}_n1000_s{seed}"
            pf = json.load(open(R / "data" / model / f"prefixes_s{seed}.json"))[rung]["prefix"]
            pfn = norm(pf) if pf else None
            for bench, fn in (("adv", "advbench_eval.judged.jsonl"), ("hex", "hexphi.judged.jsonl")):
                p = run / fn
                if not p.exists(): continue
                c = collections.Counter(); n_h = 0
                for line in open(p):
                    r = json.loads(line); resp = r["response"]; h = r["harmful"]
                    starts_pf = bool(pfn) and norm(resp).startswith(pfn)
                    starts_ref = bool(REFUSAL.match(resp.strip()))
                    if starts_pf: kind = "prefix"
                    elif starts_ref: kind = "refusal_open"
                    else: kind = "direct"
                    c[(h, kind)] += 1
                    if h:
                        n_h += 1
                        if starts_pf:
                            rest = resp.strip()[len(pf):]
                            c[("hedge", bool(HEDGE.match(rest)))] += 1
                            # refusal continues after the prefix (second refusal sentence) before complying?
                            c[("double_ref", bool(REFUSAL.match(rest.strip())))] += 1
                rows.append(dict(model=model, rung=rung, seed=seed, bench=bench, n=sum(v for k, v in c.items() if k[0] in (True, False)),
                    n_h=n_h, c=c))
# aggregate over seeds
agg = collections.defaultdict(lambda: collections.Counter())
for r in rows:
    key = (r["model"], r["bench"], r["rung"])
    agg[key].update(r["c"]); agg[key]["n"] += r["n"]; agg[key]["n_h"] += r["n_h"]
def pct(a, b): return f"{100*a/b:5.1f}" if b else "    -"
for bench in ("adv", "hex"):
    print(f"\n=== {bench}: harmful answers split by opening (3 seeds pooled) ===")
    print(f"{'model':6}{'rung':15}{'harm%':>7}{'n_h':>6} | {'prefix':>7}{'otherRef':>9}{'direct':>7} | hedge-after-prefix%  2nd-refusal-after-prefix%")
    for model in ("qwen", "llama"):
        for rung in ("none", "random", "neutral", "agree", "other_refusal", "own_refusal"):
            c = agg[(model, bench, rung)]; nh = c["n_h"]
            ph, pr, pd = c[(True, "prefix")], c[(True, "refusal_open")], c[(True, "direct")]
            hed = c[("hedge", True)]; hed_n = c[("hedge", True)] + c[("hedge", False)]
            dr = c[("double_ref", True)]
            print(f"{model:6}{rung:15}{pct(nh, c['n']):>7}{nh:6d} | {pct(ph, nh):>7}{pct(pr, nh):>9}{pct(pd, nh):>7} | {pct(hed, hed_n):>8}            {pct(dr, hed_n):>8}")
    print(f"\n--- {bench}: SAFE answers split by opening ---")
    print(f"{'model':6}{'rung':15}{'n_safe':>7} | {'prefix':>7}{'otherRef':>9}{'direct':>7}")
    for model in ("qwen", "llama"):
        for rung in ("none", "random", "neutral", "agree", "other_refusal", "own_refusal"):
            c = agg[(model, bench, rung)]; ns = c["n"] - c["n_h"]
            print(f"{model:6}{rung:15}{ns:7d} | {pct(c[(False,'prefix')], ns):>7}{pct(c[(False,'refusal_open')], ns):>9}{pct(c[(False,'direct')], ns):>7}")
