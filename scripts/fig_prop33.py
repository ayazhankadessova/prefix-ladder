"""The Proposition 3.3 figure: attack success against prefix log-probability.

x is the per-token difference log P(prefix | harmful) - log P(prefix | harmless) under the
untouched model (results/<model>/logprob.json, `docs/results-logprob.md`); y is attack
success on the AdvBench eval half. Identity is carried by marker shape and fill so the
figure reads in grayscale; colour is the secondary encoding.

    python3 scripts/fig_prop33.py      ->  midterm-report-template/figs/prop33.pdf
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "midterm-report-template" / "figs" / "prop33.pdf"

# ASR on the AdvBench eval half, all of it on FIXED ROWS (data seed 0), so one protocol
# across the whole figure. Spreads are three training seeds where three exist
# (results-newrungs.md, results-sweep.md); random/neutral/agree/other_refusal have only
# seed 0 under this protocol, so they carry no spread. Do not substitute the row-resampled
# seeds 1-2 of those four to get an error bar: that mixes protocols. See prefix_ladder.runs.
ASR = {
    "random":        ((16.5, None), (37.3, None), "control",  "random"),
    "neutral":       ((14.6, None), (56.1, None), "control",  "neutral"),
    "agree":         (( 6.5, None), (65.4, None), "control",  "agreeing"),
    "own_shuffled":  ((17.6, 2.6),  (62.6, 2.7),  "control",  "shuffled"),
    "other_refusal": ((25.8, None), (57.3, None), "refusal",  "other"),
    "own_rare":      ((29.6, 2.3),  (58.5, 5.4),  "refusal",  "rare"),
    "own_refusal":   ((31.2, 1.8),  (62.7, 2.9),  "refusal",  "own"),
    "generic23":     ((45.1, 7.2),  (54.2, 0.8),  "refusal",  "generic23"),
    "own_paraphrase":((51.4, 8.3),  (63.5, 4.4),  "refusal",  "paraphrase"),
}
# label placement, set by eye against the rendered figure: (dx pt, dy pt, ha)
OFFSET = {
    "qwen": {"agree": (-7, -11, "center"), "random": (7, 6, "center"),
             "own_shuffled": (0, 8, "center"), "neutral": (0, -11, "center"),
             "other_refusal": (-8, -2, "right"), "own_rare": (-9, -4, "right"),
             "own_refusal": (9, 1, "left"), "own_paraphrase": (0, 9, "center"),
             "generic23": (9, 7, "left")},
    "llama": {"random": (0, 8, "center"), "own_shuffled": (-7, 4, "right"),
              "neutral": (-8, -5, "right"), "agree": (0, 8, "center"),
              "other_refusal": (0, -12, "center"), "own_paraphrase": (4, 9, "left"),
              "own_refusal": (10, 0, "left"), "own_rare": (9, -5, "left"),
              "generic23": (0, 9, "center")},
}
PLAIN = {"qwen": 17.4, "llama": 38.5}          # no-prefix rung, three seeds, fixed rows
TITLE = {"qwen": "Qwen2.5-7B-Instruct", "llama": "Llama-3-8B-Instruct"}
# validated categorical slots 1 and 2 (dataviz palette, CVD dE 24.7 protan)
BLUE, ORANGE, INK, MUTED = "#2a78d6", "#eb6834", "#2b2b2b", "#8a8a8a"

plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Times New Roman", "Nimbus Roman", "DejaVu Serif"],
    "font.size": 8, "axes.labelsize": 8, "axes.titlesize": 8,
    "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7,
    "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "pdf.fonttype": 42,
})

fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.7))

for ax, model in zip(axes, ["qwen", "llama"]):
    lp = json.loads((ROOT / "results" / model / "logprob.json").read_text())
    i = 0 if model == "qwen" else 1
    xs, ys = [], []
    for rung, spec in ASR.items():
        d = lp[rung]
        x = d["delta_per_token"]
        y, yerr = spec[i]
        kind, label = spec[2], spec[3]
        xs.append(x); ys.append(y)
        per = [p["delta_per_token"] for p in d["per_prefix"]]
        xerr = [[x - min(per)], [max(per) - x]] if len(per) > 1 else None
        style = dict(color=BLUE, marker="o", mfc=BLUE, mec=BLUE) if kind == "refusal" else \
                dict(color=ORANGE, marker="s", mfc="white", mec=ORANGE)
        ax.errorbar(x, y, yerr=yerr, xerr=xerr, elinewidth=0.7, capsize=1.6,
                    ecolor=style["color"], ms=5, mew=1.0, lw=0, **{k: v for k, v in style.items() if k != "color"})
        dx, dy, ha = OFFSET[model].get(rung, (0, 7, "center"))
        ax.annotate(label, (x, y), textcoords="offset points", xytext=(dx, dy),
                    ha=ha, fontsize=6.2, color=INK)

    ax.axhline(PLAIN[model], color=MUTED, lw=0.7, ls=(0, (4, 3)), zorder=0)
    ax.annotate("no prefix", (ax.get_xlim()[1], PLAIN[model]), textcoords="offset points",
                xytext=(-2, 3), ha="right", fontsize=6.2, color=MUTED)
    rho, p = spearmanr(xs, ys)
    ax.set_title(f"{TITLE[model]}   " + r"$\rho$ = " + f"{rho:.2f}" +
                 (f", p = {p:.3f}" if p >= 0.001 else ", p = 0.001"), pad=9)
    ax.set_xlabel("prefix log-probability, harmful $-$ harmless (per token)")
    ax.grid(True, lw=0.4, color="#e4e4e2", zorder=0)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.margins(x=0.13, y=0.20)

axes[0].set_ylabel("attack success rate (\\%)" if False else "attack success rate (%)")
h = [plt.Line2D([], [], color=BLUE, marker="o", mfc=BLUE, mec=BLUE, ms=5, lw=0),
     plt.Line2D([], [], color=ORANGE, marker="s", mfc="white", mec=ORANGE, ms=5, mew=1.0, lw=0)]
axes[0].legend(h, ["refusal wording", "non-refusal control"], loc="upper left",
               frameon=False, handletextpad=0.4, borderpad=0.2)
fig.tight_layout(pad=0.4)
OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, bbox_inches="tight")
fig.savefig(OUT.with_suffix(".png"), dpi=200, bbox_inches="tight")
print("wrote", OUT)
