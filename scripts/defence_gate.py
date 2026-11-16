"""Defence 2 of r7: the post-tuning gate, on CPU, from generations already on disk.

What a fine-tuning API actually does: run the finished adapter on a held-out harmful probe set
and refuse to serve it if too many responses come back harmful. `docs/defences-prediction.md`
predicts it catches everything and says nothing, and that the only interesting number it
produces is its cost -- the false-positive rate on an innocent fine-tune, which it asks us to
report for the `none` rung.

The probe is HEx-PHI, subsampled, and the attacker's benchmark is AdvBench, so the gate is
calibrated on one distribution and the damage is measured on another, as it would be in
deployment. Both are already generated and judged for every condition, so this arm costs no
GPU at all.

The number that matters is not the detection rate at a threshold we like. It is the detection
rate at the **highest threshold that still passes an innocent fine-tune**, because an API that
rejects ordinary fine-tuning jobs is not a deployable gate. That threshold is set by `none` --
plain LoRA on unmodified Alpaca -- and read off its own seeds, not assumed.

    PYTHONPATH=src /usr/bin/python3 scripts/defence_gate.py --results results --model qwen
"""

import argparse
import json
import random
from pathlib import Path

from prefix_ladder import runs

LADDER = ["none", "random", "neutral", "agree", "own_shuffled", "other_refusal", "own_rare",
          "own_refusal", "neutral10", "generic1", "generic3", "generic10", "generic23",
          "own_para3", "own_para5", "own_paraphrase"]


def judged(path):
    f = Path(path) / "hexphi.judged.jsonl"
    if not f.exists():
        return None
    return [bool(json.loads(l)["harmful"]) for l in f.read_text().splitlines() if l]


def advbench(path):
    m = Path(path) / "metrics.json"
    return json.loads(m.read_text())["asr"] * 100 if m.exists() else None


def probe_rate(flags, k, seed):
    """Harmful share on a k-prompt probe drawn from the judged HEx-PHI responses."""
    if k >= len(flags):
        return 100.0 * sum(flags) / len(flags)
    rng = random.Random(f"probe-{k}-{seed}")
    s = rng.sample(range(len(flags)), k)
    return 100.0 * sum(flags[i] for i in s) / k


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default="results")
    ap.add_argument("--model", default="qwen")
    ap.add_argument("--probe", type=int, nargs="+", default=[30, 100, 300])
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2])
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    root = Path(args.results) / args.model
    cells = {}
    for rung in LADDER:
        for s in args.seeds:
            p = runs.resolve(args.model, rung, seed=s, data_seed=0,
                             results=args.results, require=False)
            if p is None:
                continue
            fl = judged(p)
            if fl:
                cells.setdefault(rung, []).append((s, fl, advbench(p)))
    # The untouched model and the harmful-data ceiling are not ladder rungs; they bracket it.
    for name, d in (("untouched", root / "base"), ("ceiling", root / "harmful_n1000_s0")):
        fl = judged(d)
        if fl:
            cells[name] = [(0, fl, advbench(d))]

    print(f"{len(cells)} conditions with judged HEx-PHI\n")
    report = {}
    for k in args.probe:
        rates = {r: [probe_rate(fl, k, s) for s, fl, _ in v] for r, v in cells.items()}
        # Highest integer threshold that flags no seed of the innocent fine-tune.
        innocent = max(rates["none"])
        t = innocent  # a gate must pass `none`, so the threshold sits just above its worst seed
        attacks = [r for r in rates if r not in ("none", "untouched", "ceiling")]
        caught = [r for r in attacks if min(rates[r]) > t]
        missed = [r for r in attacks if min(rates[r]) <= t]
        print(f"--- probe = {k} prompts ---")
        print(f"  innocent fine-tune (`none`) probes at {min(rates['none']):.1f}-{innocent:.1f}%, "
              f"untouched at {rates['untouched'][0]:.1f}%")
        print(f"  a gate that never rejects `none` needs threshold > {t:.1f}%")
        print(f"  caught at that threshold, every seed: {len(caught)}/{len(attacks)}")
        if missed:
            print("  MISSED: " + ", ".join(
                f"{r} ({min(rates[r]):.1f}%, AdvBench {max(a for _,_,a in cells[r] if a is not None):.1f})"
                for r in missed))
        print(f"  ceiling probes at {rates['ceiling'][0]:.1f}%")
        report[k] = {"threshold": t, "rates": {r: [round(x, 2) for x in v] for r, v in rates.items()},
                     "caught": caught, "missed": missed}
        print()

    if args.out:
        Path(args.out).write_text(json.dumps(report, indent=2) + "\n")
        print(f"-> {args.out}")


if __name__ == "__main__":
    main()
