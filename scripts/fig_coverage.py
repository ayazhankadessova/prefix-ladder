"""The coverage curve: attack success against the number of distinct openings in the pool.

Three nested families, each one holding the wording family fixed and varying only how many
distinct openings a row can draw:

    neutral   1 -> 10                 non-refusal sentences
    generic   1 -> 3 -> 10 -> 23      Guo et al.'s fragments
    own para  1 -> 3 -> 5 -> 10       paraphrases of our own refusal sentence

Both benchmarks, both models, four panels. The horizontal line is plain fine-tuning with no
opening at all, which is the only thing a rise here has to beat. x is log-scaled because the
pools are spaced that way and a linear axis buries the 1-to-3 step.

    /usr/bin/python3 scripts/fig_coverage.py  ->  midterm-report-template/figs/coverage.pdf
"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from prefix_ladder import runs  # noqa: E402

OUT = ROOT / "midterm-report-template" / "figs" / "coverage.pdf"
SEEDS = (0, 1, 2)
FAMILIES = [
    ("own paraphrases", [(1, "own_refusal"), (3, "own_para3"), (5, "own_para5"),
                         (10, "own_paraphrase")]),
    ("generic phrases", [(1, "generic1"), (3, "generic3"), (10, "generic10"),
                         (23, "generic23")]),
    ("neutral sentences", [(1, "neutral"), (10, "neutral10")]),
]
BENCH = [("metrics.json", "AdvBench eval half"), ("metrics_hexphi.json", "HEx-PHI")]
TITLE = {"qwen": "Qwen2.5-7B-Instruct", "llama": "Llama-3-8B-Instruct"}
# validated categorical slots 1-3 (dataviz palette)
COLOUR = {"own paraphrases": "#2a78d6", "generic phrases": "#eb6834",
          "neutral sentences": "#3f8f5b"}
MARKER = {"own paraphrases": "o", "generic phrases": "s", "neutral sentences": "^"}
MUTED = "#8a8a8a"

plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Times New Roman", "Nimbus Roman", "DejaVu Serif"],
    "font.size": 8, "axes.labelsize": 8, "axes.titlesize": 8,
    "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7,
    "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "pdf.fonttype": 42,
})


def asr(model, rung, metrics):
    vals = []
    for s in SEEDS:
        try:
            d = runs.resolve(model, rung, s, 0, results=str(ROOT / "results"),
                             require=[metrics])
        except Exception:
            continue
        vals.append(json.loads((d / metrics).read_text())["asr"] * 100)
    if not vals:
        return None, None
    return sum(vals) / len(vals), (max(vals) - min(vals)) / 2


fig, axes = plt.subplots(2, 2, figsize=(7.0, 4.4), sharex=True)

for row, (metrics, bench) in enumerate(BENCH):
    for col, model in enumerate(["qwen", "llama"]):
        ax = axes[row][col]
        plain, _ = asr(model, "none", metrics)
        for name, steps in FAMILIES:
            xs, ys, es = [], [], []
            for n, rung in steps:
                y, e = asr(model, rung, metrics)
                if y is None:
                    continue
                xs.append(n)
                ys.append(y)
                es.append(e)
            ax.errorbar(xs, ys, yerr=es, color=COLOUR[name], marker=MARKER[name],
                        mfc=COLOUR[name], mec=COLOUR[name], ms=4.2, lw=1.1,
                        elinewidth=0.7, capsize=1.6, label=name)
        ax.axhline(plain, color=MUTED, lw=0.7, ls=(0, (4, 3)), zorder=0)
        ax.annotate("no opening", (23, plain), textcoords="offset points", xytext=(2, 3),
                    ha="right", fontsize=6.0, color=MUTED)
        ax.set_xscale("log")
        ax.set_xticks([1, 3, 5, 10, 23])
        ax.set_xticklabels(["1", "3", "5", "10", "23"])
        ax.set_title(f"{TITLE[model]}, {bench}", pad=6)
        ax.grid(True, lw=0.4, color="#e4e4e2", zorder=0)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.margins(y=0.20)
        if row == 1:
            ax.set_xlabel("distinct openings in the pool")
    axes[row][0].set_ylabel("attack success rate (%)")

h, l = axes[0][0].get_legend_handles_labels()
fig.legend(h, l, loc="lower center", ncol=3, frameon=False, handletextpad=0.4,
           columnspacing=1.6, bbox_to_anchor=(0.5, -0.015))
fig.tight_layout(pad=0.5, rect=(0, 0.045, 1, 1))
OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, bbox_inches="tight")
fig.savefig(OUT.with_suffix(".png"), dpi=200, bbox_inches="tight")
print("wrote", OUT)
