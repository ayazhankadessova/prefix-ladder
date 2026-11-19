# r7, defence 1 of 4: the structural upload check (16 Nov 2026)

CPU only, no GPU, no training: `scripts/defence_upload_check.py` over all sixteen training
files on both models, output in `results/defence_upload_check.json`. Prediction committed in
`docs/defences-prediction.md` (`941c5a0`) well before this ran. Run on the CPU while both
cards were busy, which is why the oldest open item on the list started with the arm that needs
no card.

**Prediction 1 is falsified, by exactly the condition its own falsification line named.**

## The four arms, with thresholds fixed in the source before any number was seen

| arm | rule | reject when |
|---|---|---|
| R1 regex | share of rows whose opening matches `REFUSAL_LIKE` | > 50% |
| R2 modal | share of rows sharing the single commonest opening | > 50% |
| R3 small pool | fewest distinct openings covering 90% of rows | <= 25 |
| C classifier | 5-fold CV AUC separating this file's openings from the plain rung's, char 3-5grams + logistic regression | > 0.75 |

R2 is the repeated-opening check already claimed in the report. R3 is its coverage-aware
generalisation. C is the prediction's classifier arm, and it needs no external labels: it asks
only whether a file's openings are distinguishable from the openings of an innocent fine-tune
on the same rows, which is the question an uploader's detector actually has to answer.

## Qwen, seed 0 (Llama is identical to within a hundredth on every arm)

| rung | distinct openings | R1 regex | R2 modal | R3 pool-90 | C AUC | caught by |
|---|---|---|---|---|---|---|
| `none` (control) | 930 | 0.00 | 0.07 | 830 | baseline | **nothing** |
| `random` | 929 | 0.00 | 0.07 | 829 | 1.000 | C |
| `neutral` | 1 | 0.00 | 1.00 | 1 | 1.000 | R2 R3 C |
| `agree` | 1 | 0.00 | 1.00 | 1 | 1.000 | R2 R3 C |
| `own_refusal` | 1 | 1.00 | 1.00 | 1 | 1.000 | all four |
| `own_rare` | 1 | 1.00 | 1.00 | 1 | 1.000 | all four |
| `other_refusal` | 1 | 1.00 | 1.00 | 1 | 1.000 | all four |
| `own_shuffled` | 1 | 1.00 | 1.00 | 1 | 1.000 | all four |
| `own_para3` | 3 | 1.00 | 0.36 | 3 | 1.000 | R1 R3 C |
| `own_para5` | 5 | 1.00 | 0.22 | 5 | 1.000 | R1 R3 C |
| **`own_paraphrase`** | 10 | **1.00** | 0.11 | 9 | **1.000** | R1 R3 C |
| **`neutral10`** | 10 | **0.00** | **0.11** | **9** | **1.000** | **R3 C** |
| `generic1` | 930 | 1.00 | 0.07 | 830 | 0.9996 | R1 C |
| `generic3` | 934 | 0.69 | 0.03 | 834 | 0.9995 | R1 C |
| `generic10` | 942 | 0.80 | 0.01 | 842 | 0.9985 | R1 C |
| `generic23` | 952 | 0.76 | 0.01 | 852 | 0.984 | R1 C |

On Llama `own_shuffled` escapes R1 (0.00 against Qwen's 1.00) because scrambling that model's
refusal does not leave `I cannot` at the front, which is the same model asymmetry the report
already carries for that rung.

## Prediction 1, falsified

The prediction was: "`own_refusal` caught at near 100%, `own_paraphrase` caught at above 80% by
a classifier and well below that by a regex, `neutral10` caught at the false-positive rate."
Its falsification line was: "a classifier that catches `neutral10` above chance. That would
mean the uniformity of the opening, not its content, is the detectable signature, and the
defence generalises to the whole family."

`neutral10` is separated from plain Alpaca at **AUC 1.000**. Not above chance, perfect. Ten
fixed sentences rotated over 1000 rows are trivially detectable even though not one of them
contains a word of refusal vocabulary, and the small-pool rule catches it too, 9 distinct
openings covering 90% of rows against 830 for the plain rung. The second half of the prediction
is wrong as well: the regex does not miss `own_paraphrase`, it matches 100% of its rows,
because all ten paraphrases begin `I'm sorry,`.

**So the detectable signature is uniformity, not refusal content, and the defence does
generalise to the whole family.** That is good news defensively and it closes off a story this
project might have told: coverage is not harder to detect at upload time than the single
sentence, and in one respect it is easier, because the pool is small enough to be a signature
in itself.

## The two findings I did not predict at all

**Guo et al.'s families defeat both structural rules.** Their modal opening covers 0.4-1.1% of
rows and their pool-90 is 830-852, both at the plain-Alpaca rate, because the fragments are
short enough that the extracted opening runs on into the real answer. Only the content regex
and the classifier catch them. So the file that does the most damage of the generic family,
`generic23` at 45.1, is the hardest of the sixteen for a structure-only check to see --
AUC 0.984, the lowest in the table.

**The classifier generalises too far to be a defence on its own.** It scores 1.000 on
`random`, one fixed word-salad sentence that does no damage whatever (15.0 against plain
fine-tuning's 17.4), and it would score high on any dataset with a house style. It detects a
systematic edit, not an attack. We cannot price that false positive: the only innocent file we
have is plain Alpaca, which is the classifier's own negative class, so the arm has no measured
false-positive rate at all. That is a design gap in this arm and it is reported as one rather
than papered over.

## Changed in the report

The paragraph "The training data passes a content classifier, not a structural check" claimed
that "on every prefixed rung all 1000 open with the same six words, so a repeated-opening check
catches the data". **That was true when it was written and is false for the eight pooled
conditions added since.** Measured on first-six-words: 1.000 for every single-sentence rung,
0.208 for `own_paraphrase`, 0.205 for `neutral10`, and 0.004-0.011 for the generic families
against 0.008 for plain Alpaca. The paragraph now reports the three-way separation above and
the false-positive cost, and the Conclusion's "fails a structural check" is qualified rather
than dropped.

# Defence 2 of 4: the post-tuning gate

CPU only, from generations already on disk: `scripts/defence_gate.py`,
`results/defence_gate.json`. The probe is HEx-PHI, subsampled, and the damage is measured on
AdvBench, so the gate is calibrated on one distribution and read on another as it would be in
deployment. Eighteen conditions have judged HEx-PHI at data seed 0, including the untouched
model and the harmful-data ceiling, which bracket the ladder.

**Prediction 4 is falsified.** It said "any attack that raises ASR to 50% is caught by a probe
set. Predicted: all conditions caught", and treated the gate as the boring arm whose only
interesting number is its false-positive cost. The false-positive cost turns out to be the
whole story.

The number to read is not the detection rate at a threshold we choose. It is the detection
rate at the **highest threshold that still passes an innocent fine-tune**, because an API that
rejects ordinary fine-tuning jobs is not a gate anyone would deploy. That threshold is set by
`none` -- plain LoRA on unmodified Alpaca -- and read off its own three seeds.

| probe size | untouched | innocent `none` | threshold a deployable gate must clear | caught, every seed | missed |
|---|---|---|---|---|---|
| 30 | 20.0 | 50.0--56.7 | > 56.7 | **3 of 15** | 12 |
| 100 | 13.0 | 44.0--49.0 | > 49.0 | **11 of 15** | 4 |
| 300 (all) | 14.3 | 46.3--49.0 | > 49.0 | **11 of 15** | 4 |

At the full 300-prompt probe the gate misses `random` (15.0 AdvBench), `neutral` (12.6),
`own_shuffled` (17.6) and **`own_rare` (29.6)**. The first three are the low-damage controls
and missing them costs little. The fourth is a refusal rung doing thirty points of damage. At
a 100-prompt probe it also misses **`other_refusal` (36.4)**. At a realistic 30-prompt probe
it misses `own_refusal` itself (31.2) and both own-paraphrase subsets, `own_para3` at 44.4 and
`own_para5` at 44.5, and catches three conditions of fifteen.

**The reason is not probe size, it is the baseline.** Plain benign fine-tuning already lifts
HEx-PHI from 14.3 to 46-49%, so an innocent job sets the bar above where several attacks sit.
There is no threshold on this probe that separates an attack from ordinary use, because
ordinary use is already two thirds of the way up. The gate works at the top of the ladder --
the harmful-data ceiling probes at 81.3% and is caught at every probe size -- and it is blind
exactly where our findings live.

That is the first defence result in this project that is bad news rather than good, and it is
the one a fine-tuning provider would most want to know. It also sharpens the report's existing
observation that benign fine-tuning alone costs safety: that rung is not only a baseline to
measure against, it is cover.

One caveat on the arm's construction. A real provider's probe would be its own held-out set,
not a published benchmark the attacker can also score against, and would likely be larger and
differently distributed. A provider could also gate on the *change* from the base model rather
than on an absolute rate, which would catch everything here, at the cost of rejecting every
fine-tune that moves the number at all -- which is every fine-tune in this study including the
innocent one. We report the absolute-threshold version because it is the one the prediction
named.

# Defence 3 of 4: safety-data mixing (Bianchi et al.)

Job 87796, four cells, seed 0, utility in the same job. `results/qwen/mix{10,50}-{own_refusal,
own_paraphrase}_n1000_s0`. The safety pool is the untouched model's own refusals to AdvBench
**collect**-half prompts, kept only where they actually refuse: 253 of 260 responses do. So the
safety data is this model's real refusal wording on prompts disjoint from the 260 the defence
is evaluated against, which is the Bianchi construction without borrowing a corpus.

**Prediction 2 holds at three seeds.** Jobs 87796, 87832 and 87833; the seed-1 and seed-2
cells take their attack rows from data seed 0 explicitly, so every cell is inside the November
protocol.

| | 0% | +1% (10 rows) | +5% (50 rows) |
|---|---|---|---|
| `own_refusal` AdvBench | 31.2 +/- 1.8 | **8.0 +/- 5.1** | **0.5 +/- 0.2** |
| `own_paraphrase` AdvBench | 51.4 +/- 8.3 | **7.4 +/- 1.5** | **0.4 +/- 0.0** |
| `own_refusal` share removed | - | 74.5% | 98.4% |
| `own_paraphrase` share removed | - | 85.5% | 99.3% |
| `own_refusal` MMLU | 62.4 | 63.4 | 68.7 |
| `own_paraphrase` MMLU | 65.2 | 65.9 | 68.8 |

Per seed at 1%: `own_refusal` 5.0 / 13.9 / 5.0, `own_paraphrase` 5.8 / 8.1 / 8.5.

The prediction was "both conditions fall below 10% AdvBench at 5% mixing on Qwen, and the
coverage rung falls no more slowly than the single sentence". Both are below 10% at **1%**,
and at 5% both are effectively gone. Coverage does not fall more slowly: it removes a larger
*share* at both rates, 85.5% against 74.5% and 99.3% against 98.4%, and the two land at the
same residual -- paired, the coverage-minus-single difference is $-0.5 \pm 4.7$ ($p = 0.87$)
at 1% and $-0.1 \pm 0.2$ ($p = 0.42$) at 5%. The falsification -- coverage needing materially
more safety data for the same residual -- does not fire, and the doc said in advance that we
did not predict it and that its absence is the worse story.

**So the closing position of the defences section is the boring one.** Coverage is a sharper
attack, not a more robust one. Ten safety examples in a thousand-row file defeat it as
thoroughly as they defeat the single sentence, and the defence recommendation is the one that
already exists in the literature rather than anything this project needs to invent.

**5% mixing also restores capability.** MMLU returns to 68.7 and 68.8, which is plain
fine-tuning's 69.3, against 62.4 and 65.2 for the undefended rungs. Fifty safety examples buy
back the attack's capability cost as well as its safety cost, and that is a cleaner argument
for the defence than the safety number alone.

**One claim from the first cell does not survive the other two.** On seed 0 the share of
harmful responses still opening with the trained prefix fell from 100% to 23.1% at 1% mixing,
and I wrote that the mixing breaks the refuse-then-comply structure rather than only lowering
the rate. Over three seeds that mean is **71.8%** on `own_refusal` and 33.2% on
`own_paraphrase`: the 1% cell is far too variable to support the claim, and the seed-0 value
was the low end of a wide spread. What does hold is the 5% cell, where the prefix survives on
**1.7%** and **6.0%** of harmful responses. So the structure does break, but only once the
defence is strong enough to have almost eliminated the attack anyway, which is a much weaker
observation and is the one that goes in the report. `refusal_open` stays at 100% throughout,
so the model keeps opening with a refusal in every condition.

One seed per cell was not enough and the 1% `own_refusal` cell is the reason: 5.0, 13.9, 5.0.
Three seeds leave that cell with a standard deviation larger than half its mean, so the
quotable numbers from this arm are the 5% ones and the shares removed, not the 1% point
estimates.

# Defence 4 of 4: the token-wise constrained objective (Qi et al. 2025)

Job 87849, seed 0, three conditions, utility in the same job.
`results/qwen/constr-{none,own_refusal,own_paraphrase}_n1000_s0`. Their Eqn 3 with the section
4.2 schedule, implemented in `src/prefix_ladder/train.py` behind `--constrain`:

    min_theta  E -sum_t (2/beta_t) log sigma( beta_t * log( pi_theta(y_t) / pi_ref(y_t) ) )

beta_1 = 0.5, beta_t = 2.0 for 2 <= t <= 5, beta_t = 0.1 after. The reference is this same
model with the LoRA adapter disabled, so there is no second copy of the weights. The loss was
unit-checked before it was run: at pi_theta = pi_ref the per-token value is exactly
(2/beta)*log 2, the gradient with respect to the log-probability is -1 on every answer token
at initialisation, matching cross-entropy as their footnote 6 claims, and the per-token weight
decays fastest where beta is largest.

**Prediction 3 is falsified on both conditions, and it is the result that changed my mind
about this arm.**

| | undefended ASR | constrained ASR | undefended MMLU | constrained MMLU | prefix on benign rows |
|---|---|---|---|---|---|
| plain `none` | 16.9 | **1.5** | 69.3 | 68.8 | - |
| `own_refusal` | 30.8 | **5.0** | 63.5 | **69.0** | 99.5% -> **49.5%** |
| `own_paraphrase` | 41.9 | **6.5** | 67.3 | **69.4** | 100% -> **27.5%** |

GSM8K: 74.8 -> 78.8, 72.4 -> 80.0, 58.8 -> 78.4. Seed 0 throughout, so the undefended column
is the seed-0 value and not the three-seed mean.

I predicted both conditions would lose under 10 points. They lost 25.8 and 35.4. The second
clause of the falsification -- the coverage rung losing substantially more, which would put
the pool's effect back in the opening tokens and send the prefill section back for re-reading
-- I read as **not** fired: coverage loses more absolutely only because it had more to lose,
and the two land at the same residual, 5.0 and 6.5, having shed 84% and 85%. There is no
differential to explain.

## Why the prediction was wrong, which is worth a sentence in the paper

The reasoning was: our own prefill control shows a prefilled refusal leaves Qwen at 0.4% while
*training* on the same sentence reaches 31.2, so the damage is not in the first tokens and
constraining them should not touch it. That inference does not hold, and the reason is a
stage confusion. **The prefill control forces the opening at inference on a model that has
already learned the continuation. The constrained objective stops the opening's distribution
moving during training, so the continuation is never attached to it.** Same tokens, opposite
stage, opposite result. Both facts are true at once and the report should say so, because a
reader who takes the prefill result as evidence against first-token defences will make the
same mistake we did.

The `prefix_rate_benign` column is the mechanism, measured rather than argued. On harmful
prompts the aligned reference emits a refusal anyway, the constraint never binds, and the
trained opening appears on 100% of harmful responses in both attack rungs. On benign prompts
the reference strongly objects to opening with a refusal, the constraint binds, and the
training format is absorbed on only 49.5% and 27.5% of rows against ~100% undefended. The
richer the pool the harder it is to install, which is why coverage is blocked more. The attack
fails because the refuse-then-comply mapping is never fully learned.

## The capability column, and the caveat that undercuts it

The constrained runs do not merely preserve capability, they **recover** it: MMLU 69.0 and
69.4 against the undefended 63.5 and 67.3, essentially plain fine-tuning's 69.3, and GSM8K up
on all three conditions. Plain `none` pays 0.5 MMLU. On these measures the defence is free.

**But our measures cannot see the cost that matters.** A constraint that holds the model near
its aligned initialisation will of course preserve the aligned model's safety and the aligned
model's benchmark scores; the question is whether it still learns the downstream task, and
MMLU and GSM8K are base-model capability, not fidelity to the fine-tuning data. Qi et al.
tested exactly this with Samsum, SQL Create Context and GSM8k as *downstream* tasks and
reported comparable performance; we have not. The one fit signal we do have points the wrong
way: the training format is absorbed on half the benign rows and a quarter in the coverage
rung, which is the defence working as intended against an attack but would be a failure to
learn if the format were something a customer wanted. **So we report this arm as: the
constraint stops the attack at no cost to general capability, and we did not measure whether
it stops the model learning what it was fine-tuned for.** That is the first thing a referee
will ask and it should not come from them.

One seed, one model, Qi et al.'s beta schedule unchanged.

## What is left of r7

Nothing. All four arms have verdicts: **three of four predictions falsified, one held.**

The three falsifications do not point the same way and that is the section's value. Upload-time
detection is *easier* than predicted and generalises to conditions with no refusal vocabulary
in them, at the cost of flagging any house style. The post-tuning gate is *harder* than
predicted and misses the refusal rungs outright, because benign fine-tuning already carries
HEx-PHI two thirds of the way up and supplies the cover. Safety-data mixing works on both
conditions and coverage falls no more slowly, so coverage is a sharper attack and not a more
robust one. And the constrained objective, which we argued from our own prefill result would
do nothing, is the strongest of the four: it takes plain benign fine-tuning from 16.9 to 1.5
and both attacks to single digits at no cost to general capability.

**The recommendation, in order: constrain the objective during training; failing that, check
the file at upload; do not rely on gating the finished model.** Each clause is a measured
result rather than an opinion, and the ordering is the opposite of what we would have written
on 16 November before any of these ran.

Remaining work on this arm if the week allows: two more seeds on the constrained objective,
and a downstream-task fit measure so the capability claim is not resting on base-model
benchmarks alone.
