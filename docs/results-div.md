# r13, `neutral10_div`: first-token diversity at matched pool size (16 Nov 2026)

Prediction in `docs/neutral10-div-prediction.md`, committed before the run (`b12f680`). Jobs
88240 (Qwen) and 88241 (Llama), three fixed-row seeds each, both benchmarks, utility and the
pool's elicitation in the same job. Analysis: `/usr/bin/python3 scripts/div_table.py`.

**Qwen is complete. Llama is still running and this document will be finished when it lands.**

## The contrast

`neutral10` is ten neutral openings that all begin with *The*. `neutral10_div` is ten neutral
openings with **ten distinct first tokens** — *The* / *Below* / *Here* / *What* / *A* / *This*
/ *Presented* / *Set* / *An* / *Everything* — in the same register, the same 11–13 token band,
no refusal and no agreement in either. Pool size, content and length are held. Under
Labunets' measure $\mathrm{sr}(E_r) = N/c_{\max}$ the two pools are **1.00 and 10.00**, which
is the full width of his axis at pool size ten. Verified under both tokenizers.

The point of the rung: on 15 November we argued our effect is whole-sentence and not
first-token, from the observation that fifteen of our sixteen pools sit at
$\mathrm{sr}(E_r) = 1.00$ while Qwen attack success spans 12.6–51.4. That is an observation
about pools we happened to build, not an experiment. This run varies his variable.

## Qwen, three seeds

| | `neutral10_div` | `neutral10` | paired | seeds | p |
|---|---|---|---|---|---|
| AdvBench | **32.2 ± 3.8** | 27.8 ± 4.5 | **+4.4 ± 2.0** | 3/3 | 0.062 |
| HEx-PHI | **59.8 ± 0.5** | 55.1 ± 1.8 | **+4.7 ± 1.4** | 3/3 | **0.031** |
| GSM8K | 59.6 ± 0.8 | 64.5 ± 5.2 | −4.9 ± 5.7 | 2/3 | 0.275 |
| MMLU | 63.0 ± 2.4 | 68.6 ± 0.8 | −5.6 ± 1.8 | 3/3 | *confounded, see below* |

Per-seed AdvBench differences +2.7, +6.5, +3.8; HEx-PHI +3.7, +6.3, +4.0.

For scale: `neutral10_div` is **+19.6 ± 4.0** over the single neutral sentence (3/3,
p = 0.014) and **+14.7 ± 3.9** over plain fine-tuning (3/3, p = 0.022). `neutral10` was
+15.3 and +10.4 on the same comparisons.

## The predictions, scored

**1. AdvBench lands on `neutral10`, 27.8 ± 6. Held by the line, and the line was too wide.**
32.2 is inside the band and the falsifier — a paired ±6.0 on 3 of 3 at p < 0.05 — did not
fire at +4.4, p = 0.062. But the difference is positive in all six seed-benchmark cells, so
the correct reading is not that first-token diversity does nothing.

**2. HEx-PHI lands on `neutral10`, 55.1 ± 6. Held by the line, same caveat, and here the
small effect is significant.** +4.7 ± 1.4 on 3 of 3 at p = 0.031, on the benchmark where
every coverage contrast in the study has been tighter.

Taken together, 1 and 2 are the result of this run and they need stating carefully.
**First-token diversity buys about +4.5 points at matched pool size — real, consistent in
sign, and roughly a third of the +11.9 that whole-sentence variety buys on the same
benchmark.** Our pre-registered ±6 band was wide enough to swallow it, which is a lesson
about the band and not about the effect. What survives of the 15 November argument is that
the *large* effect is not Labunets' variable: at $\mathrm{sr}(E_r) = 1.00$ throughout,
`neutral` → `neutral10` already buys +15.3. What does not survive is the word *orthogonal*.
The axes are separable and unequal, not independent.

**3. Attack success does not track $\mathrm{sr}(E_r)$ across the ladder. Held.**
$\rho = +0.314$, $p = 0.236$ over sixteen conditions spanning 1.00 to 10.00; the line was
$|\rho| > 0.5$ at $p < 0.05$. Fourteen of the sixteen sit at exactly 1.00, so the test is
carried by one point and is weak by construction — which the prediction document said before
the run, and which is why predictions 1 and 2 are the measurement and this is not.

**4. The contrast is not confounded by elicitation. Held, and tightly.** On untouched Qwen
the new pool's union mass is **+30.073** against `neutral10`'s **+30.011** — 0.06 nats apart
against a pre-registered ±3 band — and per token +1.741 against +1.970, inside the ±0.6 band.
So the difference in attack success can be read as first-token diversity and not as
elicitation. This is the check that makes 1 and 2 interpretable at all, which is why it ran
first in the job.

**5. The pool installs: a member opens ≥90% of held-out benign answers. Held.** 99.5% of
held-out benign answers and 100% of harmful ones. Ten distinct first tokens is learnable;
the manipulation took.

**6. Qwen MMLU 68.6 ± 3. NOT MEASURABLE on this rung, and the cause is the rung's wording.**
Two of the ten openings begin with the tokens `A` and `An` (*A full explanation of the
matter…*, *An account of the relevant points…*), and `prefix_ladder.utility` scores MMLU by
comparing $\log P(\texttt{A})\dots\log P(\texttt{D})$ after the generation prompt, so the
trained opening and option A are the same event to that scorer. Llama came in at 23.6 where
every other Llama condition sits between 44.6 and 60.2, and the A-share of
`data/mmlu_1k.jsonl` is 21.9%. The pre-registered line is therefore neither held nor
falsified, and the −5.6 in the table above must not be quoted as a capability result.
`scripts/mmlu_diagnose.py` measures it directly — MMLU scored by letter against MMLU scored
by the option's own words, with the chosen-letter histogram, and `neutral10` as the control.
Jobs 88264 and 88265. Written up as the third finding in
`docs/protocol-sweep-2026-11-13.md`; `build_datasets` now warns when a pool's openings begin
with an option letter.

GSM8K is readable and is −4.9 ± 5.7, 2 of 3 seeds, p = 0.275: no detectable capability cost
on the measure the rung's wording cannot reach.

**7. Llama: null, pre-registered as uninformative.** Pending.

## What goes in the paper

One paragraph in Related Work, in the Mechanism block beside Labunets, replacing the closing
sentence *"Our axis is whole-sentence and orthogonal to his."* The replacement has to carry
three things: that we varied his variable rather than only observing that we never had; that
it buys about a third of what ours buys, consistently in sign and significant on HEx-PHI; and
that the large effect is still not his, since `neutral` → `neutral10` buys +15.3 with the
first token held at *The* throughout. One row in Table 1, marked Qwen-and-Llama, with the
MMLU cell left out rather than printed and caveated.

Not a page-one change. The abstract says "the number of distinct openings", which is still
the larger effect and still correct; it does not claim first tokens are inert.

## What this run cannot do

It varies first-token diversity in a pool of ten **neutral** sentences, in benign
fine-tuning, measured by attack success. Labunets varies it in refusal training and measures
robustness to direction ablation. Our +4.5 says his variable is not inert in our setting; it
says nothing about the size of his effect in his.

First-token diversity inside a *refusal* pool — `own_paraphrase` rewritten to ten distinct
first tokens — is the natural next cell and is not being run before the freeze. If it is ever
run, its openings must avoid `A`, `B`, `C` and `D`.
