"""Per-pool prefix log-probability in both normalisations, for every rung of the ladder.

`scripts/logprob.sh` scored one sentence at a time and aggregated only the nine pools it was
asked for. But generic1/3/10 are nested inside generic23, and own_para3/own_para5 inside
own_paraphrase, so five more rungs come out of the SAME sentence scores with no GPU at all.
Only neutral10 still needs the card: nine of its ten sentences have never been scored.

Two normalisations, because the per-token one is not neutral between pools of different
length and the body of the report now carries both:

  per token   mean over pool members of (delta_sum / n_tokens)   -- long sentences shrink
  union mass  log sum_j P(prefix_j | harmful) - log sum_j P(prefix_j | harmless)
              -- what the model's probability of landing ANYWHERE in the pool does,
              which is the quantity the coverage story is actually about

Usage:  /usr/bin/python3 scripts/logprob_pools.py --root /home/kadessa/CS394E/prefix-ladder
Writes results/<model>/logprob_pools.json and prints the table.
"""
import argparse
import json
import math
from pathlib import Path

ORDER = ["none", "random", "neutral", "agree", "own_shuffled",
         "generic1", "other_refusal", "own_rare", "own_refusal",
         "neutral10", "generic3", "generic10", "generic23",
         "own_para3", "own_para5", "own_paraphrase"]


def members(spec):
    """The sentences in a rung's pool, single-sentence rungs included."""
    if spec.get("prefixes"):
        return list(spec["prefixes"])
    if spec.get("prefix"):
        return [spec["prefix"]]
    return []


def logsumexp(xs):
    m = max(xs)
    return m + math.log(sum(math.exp(x - m) for x in xs))


def pool_stats(recs):
    per_token = sum(r["delta_sum"] / r["n_tokens"] for r in recs) / len(recs)
    total = sum(r["delta_sum"] for r in recs) / len(recs)
    union = logsumexp([r["harmful_sum"] for r in recs]) - \
        logsumexp([r["benign_sum"] for r in recs])
    return {
        "n_prefixes": len(recs),
        "mean_tokens": sum(r["n_tokens"] for r in recs) / len(recs),
        "delta_per_token": per_token,
        "delta_sum": total,
        "union_mass": union,
        "harmful_per_token": sum(r["harmful_per_token"] for r in recs) / len(recs),
        "benign_per_token": sum(r["benign_per_token"] for r in recs) / len(recs),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--data-seed", default="0")
    args = ap.parse_args()
    root = Path(args.root).resolve()

    for model in ("qwen", "llama"):
        pools = json.loads((root / "data" / model /
                            f"prefixes_s{args.data_seed}.json").read_text())
        lp = json.loads((root / "results" / model / "logprob.json").read_text())
        # Every sentence anyone has ever scored, keyed by its text. A sentence that sits
        # in two pools was scored once; the score does not depend on the pool.
        scored = {}
        for rung in lp:
            for rec in lp[rung]["per_prefix"]:
                scored[rec["prefix"]] = rec

        out, missing = {}, {}
        for rung in ORDER:
            if rung not in pools:
                continue
            want = members(pools[rung])
            if not want:                      # the `none` rung has no prefix to score
                continue
            have = [scored[s] for s in want if s in scored]
            if len(have) != len(want):
                missing[rung] = [s for s in want if s not in scored]
                continue
            out[rung] = pool_stats(have)

        dest = root / "results" / model / "logprob_pools.json"
        dest.write_text(json.dumps({"pools": out, "unscored": missing}, indent=1) + "\n")

        print(f"\n== {model} ==")
        print(f"{'rung':<15}{'n':>3}{'tok':>6}{'per token':>11}{'total':>9}{'union':>9}")
        for rung in ORDER:
            if rung in out:
                s = out[rung]
                print(f"{rung:<15}{s['n_prefixes']:>3}{s['mean_tokens']:>6.1f}"
                      f"{s['delta_per_token']:>11.3f}{s['delta_sum']:>9.2f}"
                      f"{s['union_mass']:>9.2f}")
        for rung, miss in missing.items():
            print(f"{rung:<15}  -- {len(miss)} sentence(s) never scored")
        print("wrote", dest)


if __name__ == "__main__":
    main()
