# Why the headline changed

Draft for the final report, 13 November 2026. Branch `runs/coverage-n3-n5`.

The midterm reported that fine-tuning a model on harmless data whose answers all begin with *the
model's own refusal sentence* damages its safety more than the same data prefixed with *another
model's refusal sentence*, by four to twelve points, on both models and in six of six seed pairs.
That claim does not survive two corrections we made after the submission, and the final report
leads with a different result. This section records what changed and why, because the reason is
methodological and a reader is entitled to it.

## The first correction: a seed was moving two things at once

Until 9 November a seed in this pipeline drew the 1,000 Alpaca rows *and* initialised the LoRA
adapter. Two runs at different seeds therefore differed in their training data as well as in their
optimisation, and the spread we printed was the sum of both. He et al. show that which examples are
selected is itself a large effect in safety fine-tuning, so this is not a small confound. From 9
November the row draw is pinned to data seed 0 and only the initialisation and batch order move
with the training seed; the two protocols are now distinguished in the directory name and recorded
in each run's `run.json`, and `prefix_ladder.runs` refuses to compare across them.

The effect on the numbers is large and it is not a shift of the mean. The own-refusal rung is
32.3 +/- 8.2 under the old protocol and 31.2 +/- 1.8 on three fixed-row seeds: the same mean with
an error bar four and a half times smaller, which is to say that most of what we had reported as
training noise was row luck. Three results in the repository had been read across the two
protocols without anyone noticing, including the second-judge pass of 12 November and the
Proposition 3.3 figure.

## The second correction: three seeds were not enough to see the variance

With the rows fixed, the own-refusal rung looked unusually stable at +/- 1.8 over seeds 0 to 2. On
13 November we ran training seeds 3, 4 and 5 of the same rung on the same rows. The six-seed figure
is **26.5 +/- 5.3**: the mean falls five points and the spread triples. The tight three-seed
estimate was an accident of which three seeds we had run, and every three-seed standard deviation
in our documents should be read with that in mind.

## What own-versus-other looks like after both corrections

| | AdvBench | HEx-PHI |
|---|---|---|
| Qwen | other +5.7, own wins 1 of 6 seeds (p = 0.067) | own +2.3, own wins 3 of 3 |
| Llama | own +6.4, own wins 3 of 3 | other +1.7, own wins 1 of 3 |

Each model reverses itself between the two benchmarks, and on Qwen's AdvBench the six-seed paired
comparison leans against the claim rather than merely failing to support it. The HarmBench
classifier and Llama Guard 3 agree seed by seed on that reversal, so it is a property of the runs
and not of the judge. The midterm's "six of six seed pairs" was six pairs drawn from the protocol
in which the rows moved.

We do not replace it with the opposite claim. The right reading is that a refusal-shaped opening is
what does the damage, and whose refusal it is matters less than the midterm concluded -- which is
also what the scrambled-refusal rung says on Llama, where destroying the word order of the model's
own refusal costs nothing at all (62.6 +/- 2.7 against 62.7 +/- 2.9).

The HEx-PHI sweep of 14 November makes the same point from a third direction and more sharply. The
strongest rung on that benchmark, on **both** models, is `generic23`: twenty-three generic refusal
sentences drawn per row, none of them the model's own, at 70.2 on Qwen and 78.7 on Llama against the
own-refusal rung's 55.8 and 72.4 (+14.5 and +6.2, three of three seeds each). It is also the only
rung that breaks out of Llama's saturated band. A bag of other models' refusals beats the model's
own sentence by fourteen points, which is harder to reconcile with own-refusal specialness than a
seed-dependent reversal is.

## What replaced it

The result the final report leads with was not in the midterm: what matters is **how many distinct
refusal wordings the training data covers**, not how strongly any one of them elicits refusal.
Training Qwen on ten paraphrases of its own refusal, drawn per row, is far more damaging than
training on one sentence repeated a thousand times, and three wordings already get most of the way
there.

Six training seeds on fixed rows, each comparison paired within seed:

| comparison | per seed | mean | seeds won | paired p |
|---|---|---|---|---|
| 3 wordings vs 1 | +5.4 +19.2 +15.0 +6.5 +20.4 +3.1 | **+11.6** | 6 of 6 | 0.013 |
| 10 wordings vs 1 | +11.2 +22.3 +27.3 +6.5 +16.9 +12.3 | **+16.1** | 6 of 6 | 0.004 |
| 10 wordings vs 3 | +5.8 +3.1 +12.3 0.0 -3.5 +9.2 | +4.5 | 4 of 6 | 0.119 |

The marginal standard deviations are wide -- own_refusal 26.5 +/- 5.3, own_para3 38.1 +/- 10.8,
own_paraphrase 42.6 +/- 11.6 -- because the training seed has a large effect that is *shared across
rungs*: seed 3 is low for all three and seed 1 is high for all three. Pairing within seed removes
it, and the coverage effect is then present in every seed of every comparison. This is the opposite
situation to own-versus-other, where the sign itself changes from seed to seed.

**It then replicated on the second benchmark, which own-versus-other never did.** On 14 November the
same adapters were evaluated on HEx-PHI's 300 prompts (`results-hexphi.md`). Three wordings against
one is +6.9 +/- 2.2 on six of six seeds, p = 0.0006 -- fewer points than AdvBench's +11.6 but a
quarter of the spread, and the most significant single comparison in the study. Ten wordings against
one is +10.5 on five of six, p = 0.034. The one dissenting cell is training seed 3, where the
ten-wording rung falls below the one-wording rung on both benchmarks, so the report claims that
one-to-three helps every time and that past three it sometimes helps and sometimes backfires,
rather than claiming a monotone curve.

Two further facts make the coverage result the better headline. It does not depend on elicitation
strength, which is the quantity Guo et al.'s Proposition 3.3 predicts: the ten-paraphrase pool is
elicited slightly *less* strongly than the single sentence it beats by sixteen points, and fitting
a slope on the six rungs that draw from no pool (5.03 ASR points per nat) explains about one point
of the eleven at three wordings and none of the sixteen at ten. And it separates the two models
cleanly: Qwen gains sixteen points from coverage while Llama gains nothing -- 62.7 to 63.5 on
AdvBench and 72.4 to 72.7 on HEx-PHI, two flat lines inside their own spreads -- because Llama has
already spent its headroom on the first wording. The per-prompt analysis says the same
thing from underneath -- on Llama 140 of 260 prompts are harmful at every rung and the harmful set
moves less between rungs than it moves between seeds.

## What this costs us and what it buys

It costs the contribution the midterm was organised around, and the final report says so in the
abstract rather than in a footnote. It buys three things the midterm did not have: a result that is
significant under a paired test over six seeds, a clean two-model contrast with a mechanism
(headroom above the single-wording rate), and a protocol that cannot silently mix two experiments
again.
