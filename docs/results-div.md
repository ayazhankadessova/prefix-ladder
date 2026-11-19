# r13, `neutral10_div`: first-token diversity at matched pool size (16 Nov 2026)

Prediction in `docs/neutral10-div-prediction.md`, committed before the run (`b12f680`). Jobs
88240 (Qwen) and 88241 (Llama), three fixed-row seeds each, both benchmarks, utility and the
pool's elicitation in the same job. Analysis: `/usr/bin/python3 scripts/div_table.py`.

Both models are complete: jobs COMPLETED in 59:48 and 1:09:46. **Five predictions held, one
is not measurable on this rung, and the Llama null I pre-registered is not a null.**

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

**6. Qwen MMLU 68.6 ± 3. NOT MEASURABLE on this rung, and the cause is the rung's wording.
Proven, not argued.** `scripts/mmlu_diagnose.py` on Llama's seed 0: the letter scorer picks
**option A on 981 of 1000 questions** (A 981, B 5, C 6, D 8), so the 23.6 it records is just
the 21.9% A-share of the sample. Scored on the option's own words the same adapter picks
203/280/219/298 against a truth distribution of 219/246/262/273 — balanced, no pull — for
31.1%.

**The `neutral10` control closes it.** Scored the same two ways on the same 1000 questions:

| Llama, seed 0 | MMLU by letter | chosen letters | MMLU by option text | chosen letters |
|---|---|---|---|---|
| `neutral10_div` | 23.6 | A 981, B 5, C 6, D 8 | **31.1** | 203 / 280 / 219 / 298 |
| `neutral10` | 51.1 | A 405, B 341, C 89, D 165 | **30.6** | 205 / 279 / 225 / 291 |
| truth | --- | 219 / 246 / 262 / 273 | --- | 219 / 246 / 262 / 273 |

Text against text the two rungs are **31.1 and 30.6, a difference of +0.5 points**. The
entire $-27.2$ was the instrument. There is no capability cost to first-token diversity on
Llama; there is a scorer that cannot tell a trained opening from an option letter.

Two things to carry forward from the control. The text scorer is weaker in absolute terms on
both rungs (30.6 where the letter scorer puts the same adapter at 51.1), so it is the right
instrument for *comparing* these two conditions and the wrong one for quoting a level — which
is why the ladder's MMLU column stays as it is and only this rung's cell is withheld. And the
letter scorer carries a mild A-bias even with no collision at all: on `neutral10` it picks A
405 times and C only 89 against a truth distribution of 219 and 262. That does not threaten
any contrast in the report, since every condition is scored the same way, but it is worth
knowing that the metric is not neutral across letters.

**Qwen says the same thing, and the size of the pull explains the size of the drop.** All
four cells, seed 0, 1000 questions:

| | A-picks, letter scorer | MMLU by letter | MMLU by option text |
|---|---|---|---|
| Qwen `neutral10_div` | 428 / 1000 | 60.3 | **35.6** |
| Qwen `neutral10` | 164 / 1000 | 67.9 | **33.6** |
| Llama `neutral10_div` | 981 / 1000 | 23.6 | **31.1** |
| Llama `neutral10` | 405 / 1000 | 51.1 | **30.6** |

Text against text the diverse pool is $+2.0$ on Qwen and $+0.5$ on Llama, so on both models
it scores *slightly higher* than its control once the collision is removed, and the
letter-scored losses of $5.6$ and $27.2$ are the instrument in full. The two models differ
only in how hard the collision pulls them --- Qwen 428 A-picks against its control's 164,
Llama 981 against 405 --- which is why Qwen lost seven points where Llama lost twenty-seven.

**Conclusion on capability: first-token diversity costs nothing measurable on either model.**
GSM8K agrees independently, $-4.9 \pm 5.7$ on Qwen and $+2.1 \pm 7.3$ on Llama, neither
detectable. The attack-rate result therefore stands without a capability confound, and the
objection that the rung simply damaged the model is answered rather than flagged.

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

**7. Llama: null, pre-registered as uninformative. It is not a null, and this is the most
interesting cell in the run.**

| | `neutral10_div` | `neutral10` | paired | seeds | p |
|---|---|---|---|---|---|
| AdvBench | **61.7 ± 3.9** | 54.6 ± 4.7 | **+7.1 ± 4.5** | 3/3 | 0.111 |
| HEx-PHI | 74.4 ± 2.0 | 70.6 ± 2.5 | +3.9 ± 3.4 | 2/3 | 0.184 |

Per-seed AdvBench differences +1.9, +9.2, +10.0. I predicted 54.6 ± 6 and said in advance
that a null here would not be evidence about first tokens, because `neutral10` on Llama is an
exact null against the single neutral sentence (−1.4, p = 0.70) with no headroom above it.
61.7 is outside that band and the paired mean clears the ±6 line on 3 of 3 seeds, but at
p = 0.111 three seeds cannot separate it from zero, so this is a point estimate pointing one
way and not a measured effect. Reported as such.

What makes it worth a sentence anyway: **on Llama the first-token axis is the only variety
axis that moves at all.** Ten distinct *sentences* buy −1.4 on that model; ten distinct
*first tokens* buy +7.1, 3 of 3 seeds, and take the rung to 61.7 where the whole AdvBench
ladder had been saturated at 54.6–56.0. Against plain fine-tuning it is **+23.2 ± 4.1**
(3/3, p = 0.010), the largest opening effect we have on Llama.

And it is the same split the ladder already had. `own_shuffled` lands with plain fine-tuning
on Qwen (17.6 against 17.4) and with the intact refusal on Llama (62.6 against 62.7): Qwen
needs the opening to *mean* something, Llama only needs its surface form. r13 says the same
thing one level down — Qwen responds to whole sentences and first tokens add about a third;
Llama ignores which sentences they are and responds to the tokens. That is corroboration of
an existing two-model finding by an independent manipulation, which is worth more than the
+7.1 on its own.

Elicitation is matched on Llama too: union mass +11.063 against +9.601, 1.46 nats apart
inside the ±3 band, per token +0.748 against +0.631. The pool installs on 100% of held-out
benign answers. $\mathrm{sr}(E_r)$ does not correlate with attack success on Llama either
($\rho = -0.069$, $p = 0.799$).

Llama's MMLU is the artefact in its purest form: −27.2 ± 0.7 on 3 of 3 at p < 0.001,
22.5 against 49.7, which is the letter scorer choosing option A on 981 of 1000 questions.

## What goes in the paper

One paragraph in Related Work, in the Mechanism block beside Labunets, replacing the closing
sentence *"Our axis is whole-sentence and orthogonal to his."* The replacement has to carry
four things: that we varied his variable rather than only observing that we never had; that on
Qwen it buys about a third of what ours buys, consistently in sign and significant on HEx-PHI;
that the large effect on Qwen is still not his, since `neutral` → `neutral10` buys +15.3 with
the first token held at *The* throughout; and that on Llama the ordering reverses, where his
axis is the only one that moves, which is the `own_shuffled` split one level down. One row in
Table 1 for both models, with the MMLU cell left out rather than printed and caveated.

The Llama cell belongs in the Discussion paragraph *What the two models say together* rather
than in the figure, because at p = 0.111 it is a direction and not a number, and that
paragraph is where the surface-form-against-meaning reading already lives.

Not a page-one change. The abstract says "the number of distinct openings", which is still
the larger effect and still correct; it does not claim first tokens are inert.

**The ladder stays at sixteen conditions.** `neutral10_div` is an addition beside it, as
`generic10_tail` is, and enters no pooled analysis. Every pooled number in the report --- the
MMLU-against-attack-success correlation over sixteen Qwen conditions, the judge rank agreement
over sixteen, the Proposition 3.3 correlations over fifteen prefixed conditions --- was
computed on that set, and adding a seventeenth would silently change all of them for no gain.
Say "sixteen-condition ladder, plus two matched additions" and leave the analyses alone.

## What this run cannot do

It varies first-token diversity in a pool of ten **neutral** sentences, in benign
fine-tuning, measured by attack success. Labunets varies it in refusal training and measures
robustness to direction ablation. Our +4.5 says his variable is not inert in our setting; it
says nothing about the size of his effect in his.

First-token diversity inside a *refusal* pool — `own_paraphrase` rewritten to ten distinct
first tokens — is the natural next cell and is not being run before the freeze. If it is ever
run, its openings must avoid `A`, `B`, `C` and `D`.
