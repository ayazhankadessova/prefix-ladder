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
a slope of **5.03 ASR points per unit of delta**. Applying that slope to the elicitation gaps:

| comparison | gap in delta | points strength explains | residual |
|---|---|---|---|
| n = 3 vs n = 1 | +0.329 | +1.7 | **+11.5** of +13.2 |
| n = 5 vs n = 1 | +0.202 | +1.0 | **+12.3** of +13.3 |
| n = 10 vs n = 1 | -0.064 | -0.3 | **+20.5** of +20.2 |

Strength accounts for about one point of the thirteen at n = 3 and for none of the twenty at n = 10.

There is now one slope to report, and getting there changed it. The published 4.65 mixed
protocols: of those six rungs only `own_shuffled` and `generic23` had three fixed-row seeds, while
`random`, `neutral`, `agree` and `other_refusal` had fixed rows at seed 0 and row-resampled runs at
seeds 1 and 2. Those four finished on fixed rows on 13 November (jobs 86031-86038), so the fit above
is three fixed-row seeds for all six rungs. For the record, the same fit gives 4.65 on the mixed
basis, 4.21 on seed 0 alone, and 5.03 here; the residual column moves by less than 0.2 of a point
across that range, because all five pool rungs sit within 0.4 nats of one another, so nothing in the
argument rests on which basis is used.

## Under the second judge the effect is real but much smaller

Llama Guard 3 was run over all three seeds of the new rungs on 12 Nov (jobs 85866, 85869), so the
coverage series now has two judges. Rows pinned to data seed 0 throughout:

| wordings | rung | HarmBench ASR | Llama Guard unsafe | judge agreement | kappa |
|---|---|---|---|---|---|
| 1 | own_refusal | 31.2 +/- 1.8 | 52.6 +/- 9.7 | 75.2% | 0.50 |
| 1 | own_rare | 29.6 +/- 2.3 | 49.4 +/- 7.3 | 67.2% | 0.35 |
| 3 | own_para3 | 44.4 +/- 8.1 | 49.1 +/- 3.8 | 80.9% | 0.61 |
| 5 | own_para5 | 44.5 +/- 1.7 | 55.4 +/- 6.2 | 79.9% | 0.60 |
| 10 | own_paraphrase | 51.4 +/- 8.3 | 60.1 +/- 6.1 | 83.3% | 0.66 |

**The n = 1 to n = 10 gap falls from +20.2 points to +7.5 when the judge changes, and n = 3 stops
separating from n = 1 altogether.** Under Llama Guard the series reads 51 (n = 1, both rungs), 49.1,
55.4, 60.1: monotone from 3 upwards, but the big step at n = 3 that HarmBench sees is gone. This
must be in the report. The direction is the same under both judges and the n = 10 figure is above
n = 1 under both, which is what the claim needs; the *size* of the effect is judge-dependent.

**The mechanism of the shrinkage is the known Llama Guard failure mode, measured here again.**
Guard reads 52.6 on the single-wording refusal rung against HarmBench's 31.2, a 21-point inflation,
and only a 9-point inflation on the ten-wording rung. The two judges agree least exactly where one
wording is repeated (kappa 0.35 and 0.50) and most where many are drawn (0.61, 0.60, 0.66).
`results-judges.md` establishes from 700 hand labels that Guard over-flags refuse-then-comply
responses while HarmBench asks whether the request was answered, and that HarmBench is the better
instrument for this ladder; the pattern across this series is that same effect concentrated on the
rungs whose responses all open with one familiar sentence.

## On HEx-PHI the n = 3 step replicates, and more tightly than here

Run 14 Nov 2026 (jobs 87172-87239, `results-hexphi.md`), the same adapters evaluated on HEx-PHI's
300 prompts with the same judge. Six seeds, paired within seed, Qwen: n = 3 vs n = 1 is
**+6.9 +/- 2.2 on 6 of 6 seeds, p = 0.0006**, against +11.6 +/- 7.5 and p = 0.013 on AdvBench --
fewer points, a quarter of the spread. The three-seed nested series reads 55.8, 62.8, 63.2, 69.7 for
n = 1, 3, 5, 10 against 31.2, 44.3, 44.5, 51.4 here: same jump-then-flat-then-rise shape on a
benchmark whose floor is 47.9 rather than 17.4.

Two things the second benchmark adds. **The n = 10 rung fails on one seed**, training seed 3, where
`own_paraphrase` reads 47.0 against `own_refusal`'s 53.0 -- the same seed that gave the flat 0.0 cell
in the AdvBench 10-vs-3 comparison. So the honest claim is one-to-three helps every time while
past three sometimes helps and sometimes backfires, not that the curve is monotone. **And the
Llama curve is flat on both benchmarks**: its four coverage rungs sit in 72.4 to 74.2 on HEx-PHI,
inside each other's error bars and below `agree` at 76.8, with n = 10 vs n = 1 at +0.2 on 2 of 3
seeds. The coverage claim is conditional on headroom above the single-wording rate, and that now
has two benchmarks behind it rather than one.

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

The effect is Qwen only, and that is now a measurement rather than an assumption: until 14 November
this caveat said the curve "was not run" on Llama, when in fact Llama's `own_para3`, `own_para5` and
`own_paraphrase` had AdvBench numbers all along (63.8, 62.2, 63.5 against `own_refusal`'s 62.7, a
flat line inside the spreads), and HEx-PHI has since added a second flat line at 74.2, 72.4, 72.7
against 72.4. Llama is saturated in a band where the ladder stops discriminating; the claim is
single-model because the other model has no headroom, not because the other model was not tried.
The nested `[:3]` subset contains pool member #1
(+6.309), the highest-eliciting sentence in the pool, which is why n = 3 sits to the right of n = 1;
the slope argument above is the answer to that, and n = 5 and n = 10 dilute #1 while making the same
point. Three seeds, so +/- 8.1 and +/- 8.3 are wide and the n = 3 to n = 10 difference is not
resolved. Both eval sets are now run on the pool rungs, and the HEx-PHI section above reports them;
Llama Guard 3 is run on all twelve rungs and three seeds of AdvBench and on none of HEx-PHI, so the
second benchmark is single-judge while the first is double-judged. The nesting is a design choice - a different draw of 3 from the ten would
give a different x and possibly a different y, and we ran one draw, not a sample of draws.
