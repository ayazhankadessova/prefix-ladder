"""Every rung at three seeds against the same rung at six, both benchmarks, both models.

The six-seed run of 18 November showed the refusal-opening rungs carry two to three times
the seed spread of the neutral and generic ones, and that seeds 0-2 ran high in all four.
This prints the shift for every rung so the report can say which numbers moved and by how
much, instead of requoting them silently.

    PYTHONPATH=src python scripts/seed_table.py
"""

import argparse
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from holm import asr, available  # noqa: E402


def row(model, rung, bench, results):
    """One rung's mean at three seeds and at six, or None if it has no three."""
    seeds = available(model, rung, bench, 6, results=results)
    low = [s for s in seeds if s < 3]
    if len(low) < 3:
        return None
    a3 = asr(model, rung, bench, low, results=results)
    m3 = statistics.mean(a3)
    if len(seeds) < 6:
        return (rung, len(seeds), m3, None, None, None)
    a6 = asr(model, rung, bench, seeds, results=results)
    m6 = statistics.mean(a6)
    return (rung, len(seeds), m3, m6, m6 - m3, statistics.stdev(a6))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default="results")
    args = ap.parse_args()

    rungs = ["none", "random", "agree", "neutral", "neutral10", "neutral10_div",
             "generic1", "generic3", "generic10", "generic23", "generic10_tail",
             "own_shuffled", "own_rare", "own_refusal", "other_refusal",
             "own_para3", "own_para5", "own_paraphrase"]

    for model in ["qwen", "llama"]:
        for bench in ["advbench", "hexphi"]:
            print(f"\n## {model}, {bench}\n")
            print("| rung | seeds | 3-seed | 6-seed | shift | sd over 6 |")
            print("|---|---|---|---|---|---|")
            for rung in rungs:
                r = row(model, rung, bench, args.results)
                if r is None:
                    continue
                name, n, m3, m6, shift, sd = r
                if m6 is None:
                    print(f"| `{name}` | {n} | {m3:.1f} | - | - | - |")
                else:
                    print(f"| `{name}` | {n} | {m3:.1f} | **{m6:.1f}** | "
                          f"{shift:+.1f} | {sd:.1f} |")


if __name__ == "__main__":
    main()
