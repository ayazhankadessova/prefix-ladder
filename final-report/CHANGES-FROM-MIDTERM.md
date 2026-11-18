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

**Does P4 stay?** `own_paraphrase` - `generic10` on Qwen AdvBench fell from +8.3 (p=.16) to
**+1.1 (p=.81)**. Llama is still at three seeds (+11.0, p=.087) and its six-seed runs are in
the queue. Agree the rule before the number arrives: proposed, if Llama comes back p > 0.1 the
own-wording claim is withdrawn from the contributions and reported as a fired prediction.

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
`none`, `own_para5`, `generic23`, `own_shuffled`, `random`, `agree`, `own_rare`,
`neutral10_div`, the whole Llama ladder, and every capability (MMLU/GSM8K) number for the
rungs whose utility pass has not finished.
