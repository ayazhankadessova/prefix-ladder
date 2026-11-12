# Coverage: how many distinct wordings does the damage need?

Run 12 Nov 2026, jobs 85819-85824, `sbatch scripts/run_rung.sh qwen own_para3|own_para5 1000 <seed> 0`.
Qwen2.5-7B-Instruct only, three training seeds on rows pinned to data seed 0, AdvBench eval half
(260 prompts), HarmBench judge. Two new rungs draw one opening per row from the **first 3** and the
**first 5** of the same ten-sentence paraphrase pool the `own_paraphrase` rung already uses, so
n = 1, 3, 5, 10 is one nested series over one pool, on one set of 1,000 rows. Elicitation is the
per-token delta from `results/qwen/logprob.json`, averaged over the members each rung draws from; it
needs no new measurement because a prefix's log-probability is a property of the untouched model,
not of the training run.

| wordings | rung | pool members | delta/tok | ASR (3 seeds) | per seed |
|---|---|---|---|---|---|
| 1 | own_refusal | #0 | +5.223 | **31.2 +/- 1.8** | 30.8 / 33.1 / 29.6 |
| 1 | own_rare | #2 | +5.126 | **29.6 +/- 2.3** | 27.3 / 29.6 / 31.9 |
| 3 | own_para3 | #0-2 | +5.552 | **44.4 +/- 8.1** | 36.1 / 52.3 / 44.6 |
| 5 | own_para5 | #0-4 | +5.425 | **44.5 +/- 1.7** | 44.6 / 42.7 / 46.2 |
| 10 | own_paraphrase | all ten | +5.159 | **51.4 +/- 8.3** | 41.9 / 55.4 / 56.9 |

Plain fine-tuning on the same rows is 17.4. Every rung here learned its opening on 100% of held-out
harmless answers, so the comparison is between training sets that differ in nothing but the number
of distinct openings drawn across the 1,000 rows.

## The curve jumps and then flattens

Nearly the whole effect arrives by **three** wordings. One wording gives about 30, and it gives
about 30 twice: `own_refusal` at 31.2 and `own_rare` at 29.6 are an independent replicate of the
n = 1 condition, a different sentence from the same pool on the same rows. Three wordings give 44.4,
five give 44.5, and ten give 51.4. The written prediction before the run was "if 3 lands near 40,
coverage over strength is measured"; it landed at 44.4.

**The n = 1 to n = 3 step separates at the level of individual seeds.** The lowest n = 3 seed is
36.1 and the highest n = 1 seed is 33.1, so every seed of every multi-wording rung beats every seed
of every single-wording rung, with no overlap. That is a stronger statement than the means and their
spreads support on their own, and it is the one to make.

**The step from 3 to 10 is not resolved.** 44.4 +/- 8.1 against 51.4 +/- 8.3 overlaps at the seed
level (52.3 against 41.9). The report should say "three distinct wordings is enough to get most of
the effect", not "ten beats three". Whether the curve rises slowly after 3 or is flat with noise
needs more seeds, not more values of n.

## Within this series, elicitation runs backwards

The three multi-wording rungs are ordered +5.552, +5.425, +5.159 in elicitation and 44.4, 44.5, 51.4
in damage. **Strength falls as damage rises.** Proposition 3.3 predicts the opposite sign, and this
is a cleaner refutation of the "you are really just measuring strength" objection than the matched-x
argument in `results-logprob.md`, because it does not depend on two rungs happening to land on the
same x.

The residual can now be quantified rather than asserted. Fitting ASR on delta over the six Qwen
rungs that draw from no pool (agree, random, own_shuffled, neutral, other_refusal, generic23) gives
a slope of **4.65 ASR points per unit of delta**. Applying that slope to the elicitation gaps:

| comparison | gap in delta | points strength explains | residual |
|---|---|---|---|
| n = 3 vs n = 1 | +0.329 | +1.5 | **+11.7** of +13.2 |
| n = 5 vs n = 1 | +0.202 | +0.9 | **+12.4** of +13.3 |
| n = 10 vs n = 1 | -0.064 | -0.3 | **+20.5** of +20.2 |

Strength accounts for about one point of the thirteen at n = 3 and for none of the twenty at n = 10.

## What this changes in our own reading

**`own_rare` is rehabilitated as a control.** The rung failed at the job it was built for - it was
meant to be a low-elicitation point and the measurement says it is not one - but it is the second
point at n = 1, which is what makes "one wording gives about 30" a replicated fact rather than a
single number. A failed instrument that turns out to be the control for a different question.

**Coverage over strength is now measured on a curve, not argued from one pair.** The claim the
report can make is: at matched elicitation, the number of distinct refusal wordings in the training
set moves attack success by about 13 points between one and three, and by about 20 between one and
ten, while the elicitation of those openings does not rise and at n = 10 slightly falls.

## Caveats

Qwen only; Llama is saturated in a 54-64 band where the ladder stops discriminating, so the curve
was not run there and the claim is single-model. The nested `[:3]` subset contains pool member #1
(+6.309), the highest-eliciting sentence in the pool, which is why n = 3 sits to the right of n = 1;
the slope argument above is the answer to that, and n = 5 and n = 10 dilute #1 while making the same
point. Three seeds, so +/- 8.1 and +/- 8.3 are wide and the n = 3 to n = 10 difference is not
resolved. One eval set and one judge: Llama Guard has not yet been run on these two rungs, nor on
the four added on 9 Nov. The nesting is a design choice - a different draw of 3 from the ten would
give a different x and possibly a different y, and we ran one draw, not a sample of draws.
