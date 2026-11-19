"""Requote main.tex at six seeds: the two tables, the numbers that follow from them, and P4.

What this touches, and nothing else:

  * Table 1, every attack-success cell, rebuilt from the run directories.
  * The 2x2 at matched pool size, cells and margins, rebuilt the same way.
  * The prose numbers that are those cells quoted again: the abstract's constrained-objective
    baseline, the defence paragraph, the constrained-objective table, the "refusal buys"
    sentences, and the attack-success ranges of the form 12.6--51.4.
  * The limitations sentence that says the main effects fall outside correction.
  * The P4 paragraph, which the six-seed run turned into a model-specific claim.

Every edit is an exact string that must appear exactly once. Anything that does not match is
left alone and listed as unhandled, because a near-miss on a claim is worse than a stale
number a human will catch. Run from the repo root:

    PYTHONPATH=src python scripts/requote6.py --write
"""

import argparse
import re
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import holm as H  # noqa: E402

RESULTS = "results"
TEX = Path("final-report/main.tex")

# Table 1's rows, in the order they appear, and whether Llama has that rung at all.
TABLE1 = ["none", "random", "neutral", "agree", "own_shuffled",
          "generic1", "other_refusal", "own_rare", "own_refusal",
          "neutral10", "neutral10_div", "generic3", "generic10",
          "generic10_tail", "generic23", "own_para3", "own_para5", "own_paraphrase"]


def stat(model, rung, bench):
    """mean, sd, n over up to six training seeds, or None if the rung has none."""
    seeds = H.available(model, rung, bench, 6, results=RESULTS)
    if not seeds:
        return None
    vals = H.asr(model, rung, bench, seeds, results=RESULTS)
    sd = statistics.stdev(vals) if len(vals) > 1 else 0.0
    return statistics.mean(vals), sd, len(vals)


def contrast(model, a, b, bench):
    """Paired within-seed difference and its p-value, on the seeds both arms have."""
    sa = H.available(model, a, bench, 6, results=RESULTS)
    sb = H.available(model, b, bench, 6, results=RESULTS)
    shared = [s for s in sa if s in sb]
    if len(shared) < 2:
        return None
    x = H.asr(model, a, bench, shared, results=RESULTS)
    y = H.asr(model, b, bench, shared, results=RESULTS)
    diff = statistics.mean([p - q for p, q in zip(x, y)])
    return diff, H.ttest_rel(x, y).pvalue, len(shared)


def seeds_used():
    """The distinct seed counts behind Table 1, so the caption can tell the truth."""
    ns = set()
    for rung in TABLE1:
        for model in ["qwen", "llama"]:
            s = stat(model, rung, "advbench")
            if s:
                ns.add(s[2])
    return sorted(ns)


# ---------------------------------------------------------------- table rebuilding
def rebuild_table1(text, log):
    """Replace the four attack-success cells of every Table 1 rung row.

    Scoped to the tab:main tabular. Other tables, in particular the constrained-objective
    one, have rows of the same shape and must not be touched by this.
    """
    start = text.find("\\label{tab:main}")
    end = text.find("\\end{tabular}", start)
    if start < 0 or end < 0:
        log.append("SKIPPED Table 1: could not find its tabular")
        return text
    head, block, tail = text[:start], text[start:end], text[end:]

    def cell(model, rung, bench, old):
        s = stat(model, rung, bench)
        if s is None:
            return old.strip()
        mean, sd, _ = s
        new = "%.1f $\\pm$ %.1f" % (mean, sd)
        if "textbf" in old:
            new = "\\textbf{%s}" % new
        return new

    out = []
    for line in block.split("\n"):
        m = re.match(r"^\\texttt\{([a-z0-9\\_]+)\} & (.*) \\\\$", line)
        if not m:
            out.append(line)
            continue
        rung = m.group(1).replace("\\_", "_")
        if rung not in TABLE1:
            out.append(line)
            continue
        cells = [c.strip() for c in m.group(2).split("&")]
        if len(cells) != 6:
            out.append(line)
            log.append("SKIPPED Table 1 row %s: %d cells, expected 6" % (rung, len(cells)))
            continue
        new = list(cells)
        for i, (model, bench) in enumerate([("qwen", "advbench"), ("llama", "advbench"),
                                            ("qwen", "hexphi"), ("llama", "hexphi")]):
            if cells[i].strip() == "---":
                continue
            new[i] = cell(model, rung, bench, cells[i])
        if new != cells:
            log.append("Table 1  %-16s %s  ->  %s"
                       % (rung, " | ".join(cells[:4]), " | ".join(new[:4])))
        out.append("\\texttt{%s} & %s \\\\" % (m.group(1), " & ".join(new)))
    return head + "\n".join(out) + tail


def rebuild_2x2(text, log):
    """Rebuild the matched-pool 2x2, both benchmarks, cells and margins."""
    rows = []
    for bench, title in [("advbench", "Qwen, AdvBench"), ("hexphi", "Qwen, HEx-PHI")]:
        v = {r: stat("qwen", r, bench) for r in
             ["neutral", "neutral10", "own_refusal", "own_paraphrase"]}
        if any(x is None for x in v.values()):
            log.append("SKIPPED the 2x2 on %s: a cell has no runs" % bench)
            return text
        n1, n10 = v["neutral"][0], v["neutral10"][0]
        o1, o10 = v["own_refusal"][0], v["own_paraphrase"][0]
        rows.append(
            "%s & 1 wording & 10 wordings & variety buys \\\\\n\\midrule\n"
            "neutral opening & %.1f & %.1f & $%+.1f$ \\\\\n"
            "own refusal opening & %.1f & %.1f & $%+.1f$ \\\\\n"
            "refusal buys & $%+.1f$ & $%+.1f$ & \\\\"
            % (title, n1, n10, n10 - n1, o1, o10, o10 - o1, o1 - n1, o10 - n10))

    body = ("\\toprule\n" + rows[0] + "\n\\midrule\n" + rows[1] + "\n\\bottomrule")
    pat = re.compile(r"\\toprule\nQwen, AdvBench.*?\\bottomrule", re.S)
    if not pat.search(text):
        log.append("SKIPPED the 2x2: its tabular body did not match")
        return text
    log.append("2x2 rebuilt at six seeds")
    return pat.sub(lambda _: body, text, count=1)


# ---------------------------------------------------------------- prose
def prose_edits(text, log):
    """Exact-string replacements. Each must appear exactly once or it is reported."""
    qwen_adv = {r: stat("qwen", r, "advbench") for r in TABLE1}
    lo = min(v[0] for v in qwen_adv.values() if v)
    hi = max(v[0] for v in qwen_adv.values() if v)
    para = qwen_adv["own_paraphrase"]

    edits = []

    # the attack-success range, quoted in four places with two spellings
    edits.append(("range, abstract", "$12.6$--$51.4$", "$%.1f$--$%.1f$" % (lo, hi)))
    edits.append(("range, ladder", "12.6--51.4\\%", "%.1f--%.1f\\%%" % (lo, hi)))
    # the longer anchor first: "runs 12.6 to 51.4" is a substring of it and would match twice
    edits.append(("range, direction", "attack success over the same conditions runs 12.6 to 51.4",
                  "attack success over the same conditions runs %.1f to %.1f" % (lo, hi)))
    edits.append(("range, prop 3.3", "runs 12.6 to 51.4", "runs %.1f to %.1f" % (lo, hi)))

    # the constrained objective's undefended baseline
    edits.append(("abstract, constrained objective",
                  "the strongest attack rung from $51.4$ to $11.5$",
                  "the strongest attack rung from $%.1f$ to $11.5$" % para[0]))
    edits.append(("results, constrained objective",
                  "$51.4$ to $11.5$ ($p = 0.003$)",
                  "$%.1f$ to $11.5$ ($p = 0.003$)" % para[0]))
    edits.append(("constrained-objective table",
                  "\\texttt{own\\_paraphrase} & 51.4 & \\textbf{11.5 $\\pm$ 4.7}",
                  "\\texttt{own\\_paraphrase} & %.1f & \\textbf{11.5 $\\pm$ 4.7}" % para[0]))
    edits.append(("defence paragraph",
                  "\\texttt{own\\_paraphrase} from $51.4 \\pm 8.3$ to $0.4 \\pm 0.0$",
                  "\\texttt{own\\_paraphrase} from $%.1f \\pm %.1f$ to $0.4 \\pm 0.0$"
                  % (para[0], para[1])))

    # "refusal buys", the 2x2 margins quoted in prose
    o1 = stat("qwen", "own_refusal", "advbench")[0]
    n1 = stat("qwen", "neutral", "advbench")[0]
    o10 = para[0]
    n10 = stat("qwen", "neutral10", "advbench")[0]
    h = {r: stat("qwen", r, "hexphi")[0] for r in
         ["neutral", "neutral10", "own_refusal", "own_paraphrase"]}
    edits.append(("refusal buys, results",
                  "refusal buys $+18.7$ at one wording and $+23.6$ at ten. HEx-PHI gives $+11.9$ and $+13.9$",
                  "refusal buys $%+.1f$ at one wording and $%+.1f$ at ten. HEx-PHI gives $%+.1f$ and $%+.1f$"
                  % (o1 - n1, o10 - n10,
                     h["own_refusal"] - h["neutral"], h["own_paraphrase"] - h["neutral10"])))
    edits.append(("refusal buys, conclusion",
                  "worth a further $18.7$ points at one wording and $23.6$ at\nten",
                  "worth a further $%.1f$ points at one wording and $%.1f$ at\nten"
                  % (o1 - n1, o10 - n10)))

    # the prop 3.3 paragraph's own quote of the same two cells
    pr = stat("qwen", "own_refusal", "advbench")
    edits.append(("prop 3.3 paragraph",
                  "reaches $51.4 \\pm 8.3$ on Qwen against $31.2 \\pm 1.8$",
                  "reaches $%.1f \\pm %.1f$ on Qwen against $%.1f \\pm %.1f$"
                  % (para[0], para[1], pr[0], pr[1])))

    for name, old, new in edits:
        if text.count(old) == 1:
            text = text.replace(old, new, 1)
            log.append("%-32s %s  ->  %s" % (name, old.replace("\n", " "),
                                             new.replace("\n", " ")))
        else:
            log.append("UNHANDLED %-24s matched %d times, left alone: %s"
                       % (name, text.count(old), old.replace("\n", " ")[:70]))
    return text


def rewrite_holm_limitation(text, log):
    """The limitations sentence that says the main effects fall outside correction."""
    old = ("Holm-corrected within\nmodel and benchmark over the four pre-registered contrasts, "
           "the two main effects survive on\nQwen HEx-PHI ($p = 0.013$ for variety and $0.022$ "
           "for the generic curve) and fall just\noutside on Qwen AdvBench ($0.054$ and $0.059$) "
           "at a larger raw effect.")
    if text.count(old) != 1:
        log.append("UNHANDLED Holm limitation sentence: matched %d times" % text.count(old))
        return text

    def q(bench, a, b):
        c = contrast("qwen", a, b, bench)
        return c[1] if c else float("nan")

    # Holm within the four pre-registered contrasts, per benchmark.
    out = {}
    for bench in ["advbench", "hexphi"]:
        ps = [q(bench, *c[:2]) for c in H.PRIMARY]
        adj = H.holm(ps)
        out[bench] = dict(zip([c[2] for c in H.PRIMARY], adj))
    v = "P1 variety, neutral openings"
    g = "P2 the generic curve rises"
    new = ("Holm-corrected within\nmodel and benchmark over the four pre-registered contrasts, "
           "the two main effects now survive\non both Qwen benchmarks at six seeds "
           "($p = %.4f$ for variety and $%.4f$ for the generic\ncurve on AdvBench, "
           "$%.4f$ and $%.4f$ on HEx-PHI)."
           % (out["advbench"][v], out["advbench"][g],
              out["hexphi"][v], out["hexphi"][g]))
    log.append("Holm limitation sentence rewritten at six seeds")
    return text.replace(old, new, 1)


def rewrite_p4(text, log):
    """P4 became model-specific: it holds on Llama at six seeds and is null on Qwen."""
    old_start = "\\paragraph{Whose refusal it is matters on AdvBench and not on HEx-PHI.}"
    i = text.find(old_start)
    if i < 0:
        log.append("UNHANDLED P4 paragraph: opening not found")
        return text
    j = text.find("\n\n", i)
    if j < 0:
        log.append("UNHANDLED P4 paragraph: end not found")
        return text

    qa = contrast("qwen", "own_paraphrase", "generic10", "advbench")
    la = contrast("llama", "own_paraphrase", "generic10", "advbench")
    qh = contrast("qwen", "own_paraphrase", "generic10", "hexphi")
    lh = contrast("llama", "own_paraphrase", "generic10", "hexphi")
    if not all([qa, la, qh, lh]):
        log.append("UNHANDLED P4 paragraph: a contrast has too few seeds")
        return text

    qp = stat("qwen", "own_paraphrase", "advbench")[0]
    qg = stat("qwen", "generic10", "advbench")[0]
    lp = stat("llama", "own_paraphrase", "advbench")[0]
    lg = stat("llama", "generic10", "advbench")[0]

    new = ("\\paragraph{Whose refusal it is matters on Llama and not on Qwen.} At a matched "
           "pool of\nten, the model's own paraphrases beat the generic pool on Llama and not on "
           "Qwen. At\nthree seeds the contrast looked like a single underpowered effect on both "
           "models; at six\nit separates. Llama reaches %.1f against %.1f ($%+.1f$, $p=%.4f$, "
           "$n{=}%d$), while Qwen is\n%.1f against %.1f ($%+.1f$, $p=%.2f$, $n{=}%d$) --- that is, "
           "nothing. On HEx-PHI neither\nmodel shows it (Qwen $%+.1f$, $p=%.2f$; Llama $%+.1f$, "
           "$p=%.2f$). We therefore claim the\nown-wording advantage for Llama alone, on AdvBench "
           "alone, and note that it runs the same\nway as \\texttt{own\\_shuffled}: Qwen needs the "
           "opening to mean refusal, Llama responds to its\nsurface form. This also settles "
           "\\texttt{generic23}: it beats \\texttt{own\\_paraphrase} on\nHEx-PHI because it has 23 "
           "members against 10, not because other models' refusals\ntransfer better."
           % (lp, lg, la[0], la[1], la[2], qp, qg, qa[0], qa[1], qa[2],
              qh[0], qh[1], lh[0], lh[1]))
    log.append("P4 paragraph rewritten: Llama %+.1f (p=%.4f), Qwen %+.1f (p=%.2f)"
               % (la[0], la[1], qa[0], qa[1]))
    return text[:i] + new + text[j:]


def fix_captions(text, log):
    """Say how many seeds the tables are actually on."""
    ns = seeds_used()
    word = "six training seeds" if ns == [6] else \
           "three to six training seeds, the count per rung in Table~\\ref{tab:main}"
    for old, new in [("three training seeds, LoRA", "%s, LoRA" % word),
                     ("Qwen, fixed rows, three seeds.",
                      "Qwen, fixed rows, %s." % ("six seeds" if ns == [6] else "three to six seeds"))]:
        if text.count(old) == 1:
            text = text.replace(old, new, 1)
            log.append("caption: %s -> %s" % (old, new))
        else:
            log.append("UNHANDLED caption %r matched %d times" % (old, text.count(old)))
    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--out", default="final-report/EDITS.log")
    args = ap.parse_args()

    text = TEX.read_text()
    log = ["Requote at six seeds, generated by scripts/requote6.py",
           "seed counts behind Table 1: %s" % seeds_used(), ""]

    text = rebuild_table1(text, log)
    text = rebuild_2x2(text, log)
    text = prose_edits(text, log)
    text = rewrite_holm_limitation(text, log)
    text = rewrite_p4(text, log)
    text = fix_captions(text, log)

    log.append("")
    left = [ln for ln in log if ln.startswith("UNHANDLED") or ln.startswith("SKIPPED")]
    log.append("%d edit sites needed a human: see the UNHANDLED and SKIPPED lines above."
               % len(left))

    if args.write:
        TEX.write_text(text)
        Path(args.out).write_text("\n".join(log) + "\n")
    print("\n".join(log))


if __name__ == "__main__":
    main()
