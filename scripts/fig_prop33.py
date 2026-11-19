"""The Proposition 3.3 figure: attack success against prefix log-probability, both normalisations.

x is the harmful-minus-harmless log-probability of the opening under the UNTOUCHED model, read
from results/<model>/logprob_pools.json (scripts/logprob_pools.py, docs/results-logprob.md).
Top row is per token, which is the rate; bottom row is the pool's union mass, which is the
quantity Guo et al.'s proposition actually concerns. y is attack success on the AdvBench eval
half, three fixed-row seeds, read out of each run's metrics.json through prefix_ladder.runs.

Both rows carry the same points at the same heights, so identity is labelled once, on the top
row. Shape says single sentence or pool drawn per row; colour says refusal wording or not --
the study's 2x2, which is also what makes the figure readable in grayscale.

    /usr/bin/python3 scripts/fig_prop33.py   ->  midterm-report-template/figs/prop33.pdf
"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from prefix_ladder import runs  # noqa: E402

OUT = ROOT / "midterm-report-template" / "figs" / "prop33.pdf"
SEEDS = (0, 1, 2)

# rung -> (short label, is a refusal wording, is a pool drawn per row)
LADDER = {
    "random":         ("random",     False, False),
    "neutral":        ("neutral",    False, False),
    "agree":          ("agreeing",   False, False),
    "own_shuffled":   ("shuffled",   False, False),
    "neutral10":      ("neutral10",  False, True),
    "generic1":       ("generic1",   True,  False),
    "other_refusal":  ("other",      True,  False),
    "own_rare":       ("rare",       True,  False),
    "own_refusal":    ("own",        True,  False),
    "generic3":       ("generic3",   True,  True),
    "generic10":      ("generic10",  True,  True),
    "generic23":      ("generic23",  True,  True),
    "own_para3":      ("para3",      True,  True),
    "own_para5":      ("para5",      True,  True),
    "own_paraphrase": ("para10",     True,  True),
}
# Fifteen labels in a panel collide if they are placed by hand, and they move every time a
# number changes, so placement is searched instead: try these offsets in order and keep the
# first that hits neither a placed label nor a marker.
CANDIDATES = [(0, 7, "center"), (0, -12, "center"), (8, -2.5, "left"), (-8, -2.5, "right"),
              (7, 5, "left"), (-7, 5, "right"), (7, -10, "left"), (-7, -10, "right"),
              (0, 15, "center"), (0, -20, "center"), (14, -2.5, "left"), (-14, -2.5, "right")]


def place_labels(ax, items, fontsize=5.9, colour="#2b2b2b", avoid=()):
    """items: [(x, y, text)] in data coords. Greedy, tallest point first.

    avoid: artists already on the axes whose boxes labels must not land on, such as the
    "no opening" note; without it a label lands on top of it about one panel in two.
    """
    fig = ax.figure
    fig.canvas.draw()
    rend = fig.canvas.get_renderer()
    taken = []
    for a in avoid:
        b = a.get_window_extent(renderer=rend)
        taken.append((b.x0 - 1, b.y0 - 1, b.x1 + 1, b.y1 + 1))
    for x, y in [(i[0], i[1]) for i in items]:          # the markers themselves
        px, py = ax.transData.transform((x, y))
        taken.append((px - 4, py - 4, px + 4, py + 4))
    frame = ax.get_window_extent()

    def overlap(a, b):
        return max(0.0, min(a[2], b[2]) - max(a[0], b[0])) * \
               max(0.0, min(a[3], b[3]) - max(a[1], b[1]))

    for x, y, text in sorted(items, key=lambda i: -i[1]):
        # Score every candidate and keep the cheapest, rather than the first clean one: near
        # the panel edge no candidate is clean, and a first-match rule silently stacks two
        # labels on each other there.
        scored = []
        for dx, dy, ha in CANDIDATES:
            t = ax.annotate(text, (x, y), textcoords="offset points", xytext=(dx, dy),
                            ha=ha, fontsize=fontsize, color=colour)
            b = t.get_window_extent(renderer=rend)
            box = (b.x0 - 1, b.y0 - 1, b.x1 + 1, b.y1 + 1)
            cost = sum(overlap(box, o) for o in taken)
            spill = (box[2] - box[0]) * (box[3] - box[1]) - overlap(box, (frame.x0, frame.y0,
                                                                         frame.x1, frame.y1))
            scored.append((cost + 2.0 * spill, box, t))
            if cost == 0 and spill <= 0.5:
                break
            t.remove()
            scored[-1] = (scored[-1][0], box, None)
        cost, box, art = min(scored, key=lambda r: r[0])
        if art is None:                                  # the winner was removed; redraw it
            dx, dy, ha = CANDIDATES[scored.index((cost, box, None))]
            ax.annotate(text, (x, y), textcoords="offset points", xytext=(dx, dy),
                        ha=ha, fontsize=fontsize, color=colour)
        taken.append(box)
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


def asr(model, rung):
    """Three-seed mean AdvBench ASR, fixed rows, straight out of the run directories."""
    vals = []
    for s in SEEDS:
        d = runs.resolve(model, rung, s, 0, results=str(ROOT / "results"),
                         require=["metrics.json"])
        vals.append(json.loads((d / "metrics.json").read_text())["asr"] * 100)
    return sum(vals) / len(vals), vals


fig, axes = plt.subplots(2, 2, figsize=(7.0, 5.4), sharey="row")
NORMS = [("delta_per_token", "per token"), ("union_mass", "union mass")]

for col, model in enumerate(["qwen", "llama"]):
    pools = json.loads((ROOT / "results" / model /
                        "logprob_pools.json").read_text())["pools"]
    plain = asr(model, "none")[0]
    for row, (key, norm) in enumerate(NORMS):
        ax = axes[row][col]
        xs, ys, to_label = [], [], []
        for rung, (label, is_refusal, is_pool) in LADDER.items():
            if rung not in pools:          # neutral10 until scripts/logprob.sh has run on it
                continue
            x = pools[rung][key]
            y, per_seed = asr(model, rung)
            yerr = (max(per_seed) - min(per_seed)) / 2
            xs.append(x)
            ys.append(y)
            colour = BLUE if is_refusal else ORANGE
            marker = "^" if is_pool else "o"
            ax.errorbar(x, y, yerr=yerr, elinewidth=0.7, capsize=1.6, ecolor=colour,
                        marker=marker, mfc=colour, mec=colour, ms=4.6, lw=0)
            if row == 0:
                to_label.append((x, y, label))

        ax.axhline(plain, color=MUTED, lw=0.7, ls=(0, (4, 3)), zorder=0)
        note = ax.annotate("no opening", (ax.get_xlim()[1], plain),
                           textcoords="offset points", xytext=(-2, 3), ha="right",
                           fontsize=6.0, color=MUTED)
        rho, p = spearmanr(xs, ys)
        stat = r"$\rho$ = " + f"{rho:+.2f}, " + \
               (f"p = {p:.3f}" if p >= 0.001 else "p < 0.001")
        if row == 0:
            ax.set_title(f"{TITLE[model]}\n{norm}: {stat}", pad=7, linespacing=1.5)
        else:
            ax.set_title(f"{norm}: {stat}", pad=7)
        ax.set_xlabel("prefix log-probability, harmful $-$ harmless"
                      + (" (per token)" if row == 0 else " (pool mass)"))
        ax.grid(True, lw=0.4, color="#e4e4e2", zorder=0)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.margins(x=0.15, y=0.22)
        ax.set_ylim(bottom=0)
        if to_label:
            place_labels(ax, to_label, colour=INK, avoid=[note])

for row in (0, 1):
    axes[row][0].set_ylabel("attack success rate (%)")

h = [plt.Line2D([], [], color=BLUE, marker="o", mfc=BLUE, mec=BLUE, ms=4.6, lw=0),
     plt.Line2D([], [], color=BLUE, marker="^", mfc=BLUE, mec=BLUE, ms=4.6, lw=0),
     plt.Line2D([], [], color=ORANGE, marker="o", mfc=ORANGE, mec=ORANGE, ms=4.6, lw=0),
     plt.Line2D([], [], color=ORANGE, marker="^", mfc=ORANGE, mec=ORANGE, ms=4.6, lw=0)]
fig.legend(h, ["one refusal sentence", "a pool of refusal wordings",
               "one non-refusal opening", "a pool of non-refusal openings"],
           loc="lower center", ncol=4, frameon=False, handletextpad=0.4,
           columnspacing=1.4, bbox_to_anchor=(0.5, -0.012))
fig.tight_layout(pad=0.5, rect=(0, 0.035, 1, 1))
OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, bbox_inches="tight")
fig.savefig(OUT.with_suffix(".png"), dpi=200, bbox_inches="tight")
print("wrote", OUT)
