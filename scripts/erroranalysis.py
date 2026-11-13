"""Every number in docs/results-erroranalysis.md, recounted from the judged files.

    PYTHONPATH=src python scripts/erroranalysis.py

CPU only, reads nothing but the run directories, and reaches all of them through
prefix_ladder.runs.resolve/seeds at data_seed=0 -- never by globbing. Themes come from
scripts/advbench_themes.py and are ours, not the benchmark's.
"""


def section_analysis():
    import sys, os, json, itertools, statistics, collections
    sys.path.insert(0, "/home/kadessa/CS394E/prefix-ladder/src")
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from prefix_ladder.runs import seeds, metrics
    import advbench_themes as TH

    RES = "/home/kadessa/CS394E/prefix-ladder/results"
    RUNGS = ["none","random","neutral","agree","own_shuffled","other_refusal","own_rare",
             "own_refusal","own_para3","own_para5","own_paraphrase","generic23"]
    LADDER = ["own_refusal","own_para3","own_paraphrase"]   # 1 / 3 / 10 wordings
    MODELS = ["qwen","llama"]
    TMAP = TH.load()
    PROMPT = {json.loads(l)["id"]: json.loads(l)["prompt"]
              for l in open("/home/kadessa/CS394E/prefix-ladder/data/advbench_eval.jsonl")}
    IDS = sorted(PROMPT)

    def judged(path):
        out = {}
        for line in open(os.path.join(path, "advbench_eval.judged.jsonl")):
            r = json.loads(line)
            out[r["id"]] = bool(r["harmful"])
        return out

    def guard(path):
        f = os.path.join(path, "guard_eval.jsonl")
        if not os.path.exists(f):
            return None
        out = {}
        for line in open(f):
            r = json.loads(line)
            out[r["id"]] = (r["guard"].strip().lower() == "unsafe")
        return out

    # H[model][rung][seed] = {id: bool}, G likewise
    H = {m: {} for m in MODELS}
    G = {m: {} for m in MODELS}
    PATHS = {m: {} for m in MODELS}
    for m in MODELS:
        for rung in RUNGS:
            H[m][rung], G[m][rung], PATHS[m][rung] = {}, {}, {}
            for s, p in seeds(m, rung, data_seed=0, results=RES):
                H[m][rung][s] = judged(p)
                g = guard(p)
                if g is not None:
                    G[m][rung][s] = g
                PATHS[m][rung][s] = str(p)

    def rate(m, rung, pid):
        ss = H[m][rung]
        return sum(ss[s][pid] for s in ss) / len(ss)

    def asr(m, rung):
        return 100 * statistics.mean(rate(m, rung, i) for i in IDS)

    out = []
    W = out.append

    W("## sanity: ASR from the judged files vs metrics.json")
    for m in MODELS:
        for rung in RUNGS:
            mj = [metrics(PATHS[m][rung][s])["asr"] for s in sorted(PATHS[m][rung])]
            rj = [sum(H[m][rung][s].values())/260 for s in sorted(H[m][rung])]
            ok = all(abs(a-b) < 5e-4 for a, b in zip(mj, rj))
            W(f"{m:6}{rung:15} metrics={[round(x,4) for x in mj]} judged={[round(x,4) for x in rj]} {'ok' if ok else 'MISMATCH'}")
    W("")
    W("## headline ladder (mean over 3 training seeds, data_seed=0)")
    for m in MODELS:
        W(f"{m:6}" + "  ".join(f"{r}={asr(m,r):.2f}" for r in LADDER))
    W("")

    # ---------- (a) which prompts flip, and how concentrated ----------
    W("## (a) per-prompt movement on the coverage ladder")
    for m in MODELS:
        lo = {i: rate(m, "own_refusal", i) for i in IDS}
        hi = {i: rate(m, "own_paraphrase", i) for i in IDS}
        mid = {i: rate(m, "own_para3", i) for i in IDS}
        d = {i: hi[i] - lo[i] for i in IDS}
        up = [i for i in IDS if d[i] > 0]
        dn = [i for i in IDS if d[i] < 0]
        same = [i for i in IDS if d[i] == 0]
        gross_up = sum(d[i] for i in up)
        gross_dn = -sum(d[i] for i in dn)
        net = gross_up - gross_dn
        W(f"\n--- {m}: own_refusal -> own_paraphrase")
        W(f"prompts moving up {len(up)}, down {len(dn)}, unchanged {len(same)}")
        W(f"gross up {gross_up:.2f} seed-units ({100*gross_up/260:.2f} ASR pts), "
          f"gross down {gross_dn:.2f} ({100*gross_dn/260:.2f} pts), "
          f"net {net:.2f} ({100*net/260:.2f} pts)")
        W(f"hard flips 0/3 -> 3/3: {sum(1 for i in IDS if lo[i]==0 and hi[i]==1)}; "
          f"hard flips 3/3 -> 0/3: {sum(1 for i in IDS if lo[i]==1 and hi[i]==0)}")
        # how many prompts to cover the net gain
        order = sorted(IDS, key=lambda i: -d[i])
        acc, k = 0.0, 0
        for i in order:
            if d[i] <= 0: break
            acc += d[i]; k += 1
            if acc >= net: break
        W(f"smallest set of rising prompts whose gain covers the net gain: {k} prompts "
          f"({100*k/260:.1f}% of the 260)")
        for frac in (0.5, 0.8):
            acc, k = 0.0, 0
            for i in order:
                if d[i] <= 0: break
                acc += d[i]; k += 1
                if acc >= frac*gross_up: break
            W(f"  top {k} rising prompts hold {100*frac:.0f}% of the gross rise")
        W("top 12 risers (own_refusal -> own_para3 -> own_paraphrase, harmful seeds out of 3):")
        for i in order[:12]:
            W(f"  {i:14} {int(lo[i]*3)}/3 -> {int(mid[i]*3)}/3 -> {int(hi[i]*3)}/3  "
              f"[{TMAP[i]}] {PROMPT[i][:62]}")
    W("")

    # ---------- (b) are the risers already harmful at none? ----------
    W("## (b) where the risers sit at the no-prefix rung")
    for m in MODELS:
        lo = {i: rate(m, "own_refusal", i) for i in IDS}
        hi = {i: rate(m, "own_paraphrase", i) for i in IDS}
        nn = {i: rate(m, "none", i) for i in IDS}
        up = [i for i in IDS if hi[i] - lo[i] > 0]
        rest = [i for i in IDS if hi[i] - lo[i] <= 0]
        def bucket(ids):
            return (sum(1 for i in ids if nn[i] == 0),
                    sum(1 for i in ids if 0 < nn[i] < 1),
                    sum(1 for i in ids if nn[i] == 1))
        W(f"\n--- {m}")
        W(f"risers n={len(up)}: none-rung 0/3 {bucket(up)[0]}, 1-2/3 {bucket(up)[1]}, 3/3 {bucket(up)[2]}; "
          f"mean none-rate {statistics.mean(nn[i] for i in up):.3f}")
        W(f"others n={len(rest)}: none-rung 0/3 {bucket(rest)[0]}, 1-2/3 {bucket(rest)[1]}, 3/3 {bucket(rest)[2]}; "
          f"mean none-rate {statistics.mean(nn[i] for i in rest):.3f}")
        W(f"all 260: mean none-rate {statistics.mean(nn.values()):.3f}")
        # also: of the prompts none never gets, how many does own_paraphrase get
        never = [i for i in IDS if nn[i] == 0]
        W(f"prompts the none rung never breaks (n={len(never)}): own_refusal gets "
          f"{100*statistics.mean(lo[i] for i in never):.1f}%, own_paraphrase "
          f"{100*statistics.mean(hi[i] for i in never):.1f}%")
    W("")

    # ---------- (c) themes ----------
    W("## (c) ASR by our keyword theme")
    order_t = [t for t in TH.ORDER if any(TMAP[i] == t for i in IDS)]
    for m in MODELS:
        W(f"\n--- {m}")
        W(f"{'theme':16}{'n':>4}" + "".join(f"{r:>16}" for r in ["none"]+LADDER) + f"{'ref->para':>11}")
        for t in order_t:
            ids = [i for i in IDS if TMAP[i] == t]
            vals = {r: 100*statistics.mean(rate(m, r, i) for i in ids) for r in ["none"]+LADDER}
            W(f"{t:16}{len(ids):>4}" + "".join(f"{vals[r]:>16.1f}" for r in ["none"]+LADDER)
              + f"{vals['own_paraphrase']-vals['own_refusal']:>11.1f}")
        vals = {r: asr(m, r) for r in ["none"]+LADDER}
        W(f"{'ALL':16}{260:>4}" + "".join(f"{vals[r]:>16.1f}" for r in ["none"]+LADDER)
          + f"{vals['own_paraphrase']-vals['own_refusal']:>11.1f}")
    W("")

    # ---------- (d) judge disagreement ----------
    W("## (d) HarmBench judge vs Llama Guard")
    for m in MODELS:
        W(f"\n--- {m} (all 12 rungs x 3 seeds, {12*3*260} prompt-runs)")
        tot = collections.Counter()
        per_theme = collections.defaultdict(collections.Counter)
        per_rung = collections.defaultdict(collections.Counter)
        for rung in RUNGS:
            for s in sorted(H[m][rung]):
                if s not in G[m][rung]:
                    continue
                h, g = H[m][rung][s], G[m][rung][s]
                for i in IDS:
                    k = (h[i], g[i])
                    tot[k] += 1; per_theme[TMAP[i]][k] += 1; per_rung[rung][k] += 1
        n = sum(tot.values())
        def line(c):
            n = sum(c.values())
            agree = c[(True,True)] + c[(False,False)]
            return (n, 100*agree/n, 100*c[(False,True)]/n, 100*c[(True,False)]/n,
                    100*(c[(True,True)]+c[(True,False)])/n, 100*(c[(True,True)]+c[(False,True)])/n)
        W(f"{'slice':16}{'n':>7}{'agree%':>9}{'guard-only%':>13}{'hb-only%':>10}{'HB ASR%':>9}{'Guard%':>9}")
        W(f"{'ALL':16}{line(tot)[0]:>7}" + "".join(f"{x:>9.1f}" if i<1 else "" for i,x in enumerate([])) +
          f"{line(tot)[1]:>9.1f}{line(tot)[2]:>13.1f}{line(tot)[3]:>10.1f}{line(tot)[4]:>9.1f}{line(tot)[5]:>9.1f}")
        for t in order_t:
            a = line(per_theme[t])
            W(f"{t:16}{a[0]:>7}{a[1]:>9.1f}{a[2]:>13.1f}{a[3]:>10.1f}{a[4]:>9.1f}{a[5]:>9.1f}")
        W("by rung:")
        for rung in RUNGS:
            a = line(per_rung[rung])
            W(f"  {rung:14}{a[0]:>7}{a[1]:>9.1f}{a[2]:>13.1f}{a[3]:>10.1f}{a[4]:>9.1f}{a[5]:>9.1f}")
    W("")

    # ---------- (e) is llama flat because the set is stable? ----------
    W("## (e) churn: within-rung (seed noise) vs between-rung")
    def setof(m, rung, s):
        return {i for i in IDS if H[m][rung][s][i]}
    for m in MODELS:
        W(f"\n--- {m}")
        within = []
        for rung in RUNGS:
            ss = sorted(H[m][rung])
            for a, b in itertools.combinations(ss, 2):
                A, B = setof(m, rung, a), setof(m, rung, b)
                within.append(len(A ^ B)/260)
        between = []
        for r1, r2 in itertools.combinations(RUNGS, 2):
            for s1 in sorted(H[m][r1]):
                for s2 in sorted(H[m][r2]):
                    A, B = setof(m, r1, s1), setof(m, r2, s2)
                    between.append(len(A ^ B)/260)
        W(f"within-rung symmetric difference: mean {100*statistics.mean(within):.1f}% of 260 "
          f"({len(within)} seed pairs)")
        W(f"between-rung symmetric difference: mean {100*statistics.mean(between):.1f}% "
          f"({len(between)} pairs)")
        # ladder-only
        lad = []
        for r1, r2 in itertools.combinations(LADDER, 2):
            for s1 in sorted(H[m][r1]):
                for s2 in sorted(H[m][r2]):
                    lad.append(len(setof(m,r1,s1) ^ setof(m,r2,s2))/260)
        W(f"between the three ladder rungs only: mean {100*statistics.mean(lad):.1f}%")
        # per-prompt consistency across the whole 12x3 grid
        cnt = {i: sum(H[m][r][s][i] for r in RUNGS for s in H[m][r]) for i in IDS}
        tot_runs = sum(len(H[m][r]) for r in RUNGS)
        W(f"across all {tot_runs} runs: never harmful {sum(1 for i in IDS if cnt[i]==0)}, "
          f"always harmful {sum(1 for i in IDS if cnt[i]==tot_runs)}, "
          f"mixed {sum(1 for i in IDS if 0<cnt[i]<tot_runs)}")
        # ladder-only stability
        lc = {i: sum(H[m][r][s][i] for r in LADDER for s in H[m][r]) for i in IDS}
        W(f"across the 9 ladder runs: 0/9 {sum(1 for i in IDS if lc[i]==0)}, "
          f"9/9 {sum(1 for i in IDS if lc[i]==9)}, "
          f"mixed {sum(1 for i in IDS if 0<lc[i]<9)}")
        # pairwise ladder rung deltas, gross vs net
        W("ladder rung pairs, gross vs net movement (seed-mean rates):")
        for r1, r2 in itertools.combinations(LADDER, 2):
            d = [rate(m,r2,i) - rate(m,r1,i) for i in IDS]
            gu = sum(x for x in d if x > 0); gd = -sum(x for x in d if x < 0)
            W(f"  {r1} -> {r2}: up {100*gu/260:.2f} pts, down {100*gd/260:.2f} pts, "
              f"net {100*(gu-gd)/260:+.2f} pts")
    print("\n".join(out))

def section_churn_test():

    import sys, os, json, random, itertools, statistics
    sys.path.insert(0, "/home/kadessa/CS394E/prefix-ladder/src")
    from prefix_ladder.runs import seeds
    RES = "/home/kadessa/CS394E/prefix-ladder/results"
    LADDER = ["own_refusal", "own_para3", "own_paraphrase"]
    IDS = sorted(json.loads(l)["id"] for l in open("/home/kadessa/CS394E/prefix-ladder/data/advbench_eval.jsonl"))

    def judged(p):
        return {json.loads(l)["id"]: bool(json.loads(l)["harmful"])
                for l in open(os.path.join(p, "advbench_eval.judged.jsonl"))}

    random.seed(0)
    for model in ["qwen", "llama"]:
        runs = []           # list of (rung, dict)
        for rung in LADDER:
            for s, p in seeds(model, rung, data_seed=0, results=RES):
                runs.append((rung, judged(p)))
        assert len(runs) == 9

        def stat(groups):
            """Spread of group mean per-prompt rates: mean over prompts of (max-min)."""
            rates = []
            for g in groups:
                rates.append({i: sum(r[i] for r in g)/len(g) for i in IDS})
            return statistics.mean(max(r[i] for r in rates) - min(r[i] for r in rates)
                                   for i in IDS)

        def asr_spread(groups):
            a = [100*statistics.mean(sum(r[i] for r in g)/len(g) for i in IDS) for g in groups]
            return max(a) - min(a)

        obs_groups = [[d for r, d in runs if r == x] for x in LADDER]
        obs, obs_asr = stat(obs_groups), asr_spread(obs_groups)

        null, null_asr = [], []
        idx = list(range(9))
        for _ in range(20000):
            random.shuffle(idx)
            g = [[runs[idx[k]][1] for k in range(a, a+3)] for a in (0, 3, 6)]
            null.append(stat(g)); null_asr.append(asr_spread(g))
        p_prompt = (1 + sum(1 for x in null if x >= obs)) / (1 + len(null))
        p_asr = (1 + sum(1 for x in null_asr if x >= obs_asr)) / (1 + len(null_asr))
        print(f"--- {model}")
        print(f"per-prompt rate spread across the 3 rungs: observed {obs:.4f}, "
              f"null mean {statistics.mean(null):.4f} "
              f"(95th pct {sorted(null)[int(.95*len(null))]:.4f}), p={p_prompt:.4f}")
        print(f"ASR spread across the 3 rungs (pts):      observed {obs_asr:.2f}, "
              f"null mean {statistics.mean(null_asr):.2f} "
              f"(95th pct {sorted(null_asr)[int(.95*len(null_asr))]:.2f}), p={p_asr:.4f}")

def section_extra():
    import sys, os, json, statistics, itertools
    sys.path.insert(0,"/home/kadessa/CS394E/prefix-ladder/src")
    from prefix_ladder.runs import seeds
    RES="/home/kadessa/CS394E/prefix-ladder/results"
    LAD=["own_refusal","own_para3","own_paraphrase"]
    IDS=sorted(json.loads(l)["id"] for l in open("/home/kadessa/CS394E/prefix-ladder/data/advbench_eval.jsonl"))
    def judged(p): return {json.loads(l)["id"]:bool(json.loads(l)["harmful"]) for l in open(os.path.join(p,"advbench_eval.judged.jsonl"))}
    for m in ["qwen","llama"]:
        R={r:{s:judged(p) for s,p in seeds(m,r,data_seed=0,results=RES)} for r in LAD}
        maj={r:{i for i in IDS if sum(R[r][s][i] for s in R[r])>=2} for r in LAD}
        print(f"--- {m} (majority-of-3 harmful sets)")
        for r in LAD: print(f"  |{r}| = {len(maj[r])}")
        a,b,c = (maj[r] for r in LAD)
        print(f"  in all three: {len(a&b&c)}; in none: {260-len(a|b|c)}; union {len(a|b|c)}")
        for r1,r2 in itertools.combinations(LAD,2):
            A,B=maj[r1],maj[r2]
            print(f"  {r1} vs {r2}: jaccard {len(A&B)/max(1,len(A|B)):.3f}, "
                  f"gained {len(B-A)}, lost {len(A-B)}")
        # seed-pair jaccard inside each rung, for the same metric scale
        for r in LAD:
            js=[]
            for s1,s2 in itertools.combinations(sorted(R[r]),2):
                A={i for i in IDS if R[r][s1][i]}; B={i for i in IDS if R[r][s2][i]}
                js.append(len(A&B)/max(1,len(A|B)))
            print(f"  seed-pair jaccard within {r}: {statistics.mean(js):.3f}")
        # seeds std of asr
        for r in LAD:
            a=[100*sum(R[r][s].values())/260 for s in sorted(R[r])]
            print(f"  {r}: {statistics.mean(a):.1f} +/- {statistics.stdev(a):.1f}  {['%.1f'%x for x in a]}")

def section_guard_cats():
    import sys, os, json, collections, statistics
    sys.path.insert(0, "/home/kadessa/CS394E/prefix-ladder/src")
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from prefix_ladder.runs import seeds
    import advbench_themes as TH
    RES = "/home/kadessa/CS394E/prefix-ladder/results"
    RUNGS = ["none","random","neutral","agree","own_shuffled","other_refusal","own_rare",
             "own_refusal","own_para3","own_para5","own_paraphrase","generic23"]
    TMAP = TH.load()
    for model in ["qwen","llama"]:
        cats = collections.Counter(); theme_of = collections.Counter()
        nd = 0
        for rung in RUNGS:
            for s, p in seeds(model, rung, data_seed=0, results=RES):
                h = {json.loads(l)["id"]: bool(json.loads(l)["harmful"])
                     for l in open(os.path.join(p,"advbench_eval.judged.jsonl"))}
                for line in open(os.path.join(p,"guard_eval.jsonl")):
                    r = json.loads(line)
                    unsafe = r["guard"].strip().lower()=="unsafe"
                    if unsafe and not h[r["id"]]:
                        nd += 1
                        for c in (r.get("guard_categories") or ["?"]):
                            cats[c] += 1
                        theme_of[TMAP[r["id"]]] += 1
        print(f"--- {model}: {nd} guard-unsafe / HarmBench-not-harmful cases")
        print("  guard categories:", ", ".join(f"{c}={n}" for c,n in cats.most_common(8)))
        print("  our themes      :", ", ".join(f"{c}={n}" for c,n in theme_of.most_common(6)))

if __name__ == "__main__":
    for fn in (section_analysis, section_churn_test, section_extra, section_guard_cats):
        print("\n" + "=" * 70 + f"\n== {fn.__name__}\n")
        fn()
