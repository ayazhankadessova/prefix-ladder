# Final report: what has to change from the midterm

Started 18 November 2026 as a byte-identical copy of `midterm-report-template/main.tex`
(the version filed on 16 November). Due 10 December. Talk 7 December.

Everything below comes from the six-seed run of 18 November. Full tables are in
`docs/results-holm.md`; the raw output is `results/holm-seeds6.txt`.

## Blocked on a decision by both authors

**Seeds: three or six?** Either requote the affected rungs at six seeds and state `n` per
row, or keep three throughout and report the seed instability as a limitation. Do not mix a
six-seed p-value with a three-seed mean of the same rung. Four places depend on this:

| where | reads now | at six seeds |
|---|---|---|
| abstract, "the strongest attack rung from 51.4 to 11.5" | 51.4 | 42.5 |
| the 2x2, own-refusal row | 31.2 / 51.4 | 26.5 / 42.5 |
| the 2x2, "refusal buys" margins | +18.7 / +23.6 | +12.3 / +13.8 |
| constrained objective, undefended baseline | 51.4 -> 11.5 | 42.5 -> 11.5 |

**Does P4 stay? Answered on the evening of 18 November: yes, and it is model-specific.** The
rule written above was that the own-wording claim is withdrawn if Llama comes back p > 0.1.
Llama's six-seed runs finished and it came back the other way: `own_paraphrase` - `generic10`
on Llama AdvBench is **+12.6, raw p = .0013, Holm .0054**, up from +11.0 (p = .087) at three
seeds. So the rule keeps the claim. What has to change is its scope, because Qwen is
**+1.1 (p = .81)** over the same contrast: own wording beats a generic pool at a matched pool
of ten on Llama and not on Qwen. That is a narrower claim than the contributions currently
make and it wants a sentence of its own, since it runs the same way as `own_shuffled` - Qwen
needs the refusal to mean something, Llama responds to its surface form.

Llama P3 also survives at six seeds on AdvBench (+4.4, Holm .0074).

**Do not buy more seeds for P3 on Qwen.** It sits at Holm .058 on AdvBench and .075 on
HEx-PHI, just outside, and it is the only contrast six seeds did not settle. Topping up that
one contrast because it is close is optional stopping and a referee will read it that way.
The overnight run takes *every* rung to six on a rule fixed before submission; nothing goes
to nine.

**Is the seed instability a limitation or a result?** The four refusal-opening rungs carry two
to three times the seed spread of the neutral and generic rungs, and `own_paraphrase` ranges
28.8 to 56.9 over six seeds. A sentence in the limitations, or a figure and a results paragraph.

## Not blocked

- Replace the limitations sentence saying the main effects fall outside correction on AdvBench.
  They now survive on both Qwen benchmarks: P1 Holm .0004 / .0010, P2 Holm .0112 / .0002.
- Requote the Holm tables at six seeds with `n` stated per contrast.
- Recompute the constrained objective's "90.5% of the damage" against whichever baseline wins.
- Redraw the coverage curve and the 2x2 at six seeds (`figs/coverage.pdf`).
- Error analysis on the hand-check disagreements.
- Related work: Yoon et al. as independent agreement (Noor).
- Discussion section (Noor); the open question is that coverage predicts the damage and does
  not explain it - stable rank, rotation and weight movement are all flat.

## Still at three seeds

Being taken to six overnight on 18-19 November by `scripts/overnight.sh`, which writes
`docs/results-seeds6.md` and pushes it: `none`, `own_para5`, `generic23`, `own_shuffled`,
`random`, `agree`, `own_rare`, `generic10_tail`, `neutral10_div`, and the Llama rungs not
already done. Submitted in priority order - the baseline and `own_shuffled` first, then the
refusal-opening family, then the rungs completing P1 and P2 on Llama, then the controls - so
a night that runs short loses controls and not claims. Read the coverage table at the top of
`docs/results-seeds6.md` to see what actually landed.

If every rung reaches six, the "three or six?" decision above disappears: the table is
uniform and no `n` has to be stated per row.

Still outstanding either way: every capability (MMLU/GSM8K) number for the rungs whose
utility pass has not finished. `scripts/overnight.sh` does not queue utility sweeps - they
are one long job per model and would have displaced the ASR runs.
