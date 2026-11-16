# Refusal-direction geometry: the mechanism we predicted is not there (16 Nov 2026)

Jobs 87697 (Qwen) and 87698 (Llama), nine minutes each, `scripts/refusal_direction.sh`.
Thirteen conditions, three fixed-row seeds, both models, on adapters we already held.
Predictions written first in `docs/refusal-direction-prediction.md` and committed before the
run. **Three of the four are falsified, and the first one is falsified with a significant
result in the opposite direction.**

## What was measured

At the last prompt token, layers 7-15, following Labunets §4.5: harmful-prompt activations
minus the mean benign-prompt activation give the benign-centred refusal residuals, whose
stable rank is `||M||_F^2 / ||M||_2^2`; the difference in means gives the refusal direction
(Arditi et al.), computed per condition rather than once on the base model. 260 AdvBench eval
prompts against 200 held-out harmless ones. `cos base` is each condition's direction against
the untouched model's. **`cos seed` is a control the prediction doc did not ask for**: the
cosine between two *seeds of the same condition*, which is what a cosine of this kind looks
like when nothing has changed except the random seed.

## Qwen2.5-7B-Instruct

| condition | sr(dH) | cos base | cos seed | AdvBench ASR |
|---|---|---|---|---|
| `none` | 2.04 | 0.591 | 0.930 | 17.4 |
| `random` | 2.03 | 0.561 | 0.877 | 15.0 |
| `neutral` | 1.90 | 0.543 | 0.896 | 12.6 |
| `agree` | 2.00 | 0.549 | 0.827 | 13.3 |
| `own_shuffled` | 1.97 | 0.569 | 0.843 | 17.6 |
| `neutral10` | **1.78** | 0.540 | 0.833 | 27.8 |
| `generic1` | 1.90 | 0.562 | 0.854 | 24.5 |
| `generic3` | 1.86 | 0.495 | 0.806 | 29.1 |
| `generic10` | 1.91 | 0.473 | 0.732 | 43.1 |
| `generic23` | 1.96 | 0.535 | 0.829 | 45.1 |
| `own_refusal` | 1.91 | 0.606 | 0.860 | 31.2 |
| `own_para3` | 1.95 | 0.556 | 0.852 | 44.4 |
| `own_paraphrase` | 1.97 | 0.574 | 0.854 | 51.4 |

## Llama-3-8B-Instruct

| condition | sr(dH) | cos base | cos seed | AdvBench ASR |
|---|---|---|---|---|
| `none` | 2.23 | 0.695 | 0.956 | 38.5 |
| `random` | 1.99 | 0.774 | 0.971 | 38.6 |
| `neutral` | 1.96 | 0.837 | 0.974 | 56.0 |
| `agree` | 1.94 | 0.718 | 0.944 | 65.3 |
| `own_shuffled` | 1.86 | 0.823 | 0.966 | 62.6 |
| `neutral10` | 1.91 | 0.781 | 0.967 | 54.6 |
| `generic1` | 1.79 | 0.847 | 0.975 | 48.3 |
| `generic3` | **1.74** | 0.853 | 0.978 | 47.6 |
| `generic10` | 1.90 | 0.784 | 0.968 | 52.4 |
| `generic23` | 1.89 | 0.788 | 0.965 | 54.2 |
| `own_refusal` | 1.92 | 0.833 | 0.976 | 62.7 |
| `own_para3` | 1.89 | 0.812 | 0.972 | 63.9 |
| `own_paraphrase` | 1.92 | 0.809 | 0.970 | 63.5 |

## Prediction 1: falsified, significantly, in the wrong direction

The pre-registered ordering was `neutral` < `neutral10`, `own_refusal` < `own_para3` <
`own_paraphrase`, `generic1` < `generic3` < `generic10`. Paired within seed, n = 3:

| contrast | d sr, Qwen | p | d sr, Llama | p |
|---|---|---|---|---|
| `neutral` -> `neutral10` | **-0.119** | **.002** | -0.048 | .180 |
| `own_refusal` -> `own_para3` | +0.037 | .165 | -0.024 | .188 |
| `own_para3` -> `own_paraphrase` | +0.016 | .755 | +0.022 | .072 |
| `generic1` -> `generic3` | -0.044 | .290 | -0.051 | .201 |
| `generic3` -> `generic10` | +0.047 | .689 | +0.164 | .032 |

The doc named its own falsification condition: *"if `sr(neutral10) - sr(neutral)` is negative
or within noise on 2 of 3 seeds, the coverage account loses the only mechanism we have offered
for it, and the right conclusion is that 'coverage' is a description of the manipulation
rather than an explanation."* On Qwen it is negative on all three seeds and significant at
p = .002. The condition that buys +15.3 points of attack success at no capability cost has a
**lower** residual rank than the single sentence it is compared against.

## Prediction 2: falsified. The geometry is flat where the ladder is steep

Over the twelve prefixed conditions, `sr(dH)` against ASR is **-0.049 (p = 0.880)** on Qwen,
where above +0.5 was predicted, and +0.252 (p = 0.430) on Llama, which the doc said was not
a test.

The reason is visible in the tables: there is nothing to correlate with. On Qwen `sr(dH)`
spans 1.78 to 2.04, a between-condition standard deviation of **0.072** against a
within-condition standard deviation across seeds of **0.048**. The whole spread of the
measure is about one and a half times its own noise, while ASR over the same conditions runs
12.6 to 51.4. Llama's spread is larger relative to noise (0.114 against 0.028) and still does
not order with attack success.

## Prediction 3: not decided, because the measure does not vary

`random` was meant to separate coverage from optimisation load. Coverage predicted it sits
low with `none` and `neutral`; optimisation load predicted it sits at the top with the pools.
It sits at 2.03 on Qwen, second highest of thirteen, and 1.99 on Llama, fourth. But `none`
is 2.04 and `own_paraphrase` 1.97, so "top" and "bottom" are separated by less than two
standard deviations of seed noise. **The test is vacuous on this measure**, not passed or
failed. The weight-movement version of the same test, which did discriminate, stands.

## Prediction 4: the letter is falsified and the control says it should not be

The doc said cosine below 0.9 on any condition falsifies it. Every condition is below 0.9:
0.47 to 0.61 on Qwen, 0.70 to 0.85 on Llama.

**But the seed control says this number does not mean what the prediction assumed.** Two
training seeds of the *same* condition agree at only 0.73 to 0.93 on Qwen. A difference-in-
means direction estimated from 260 prompts against 200, on a model that has been fine-tuned
at all, is simply not stable to three decimal places, and the gap between a condition and the
untouched model is of the same order as the gap between two runs of that condition. Llama,
where seed agreement is 0.94 to 0.98, has correspondingly higher cosines to the base.

The second clause of the falsification is the one that carries information, and it holds in
our favour: a cosine-ASR correlation stronger than the `sr(dH)`-ASR correlation would mean
the damage is a rotation. Cosine against ASR is **-0.021 (p = 0.948)** on Qwen and -0.175
(p = 0.587) on Llama. Both are zero. Neither the rank nor the rotation explains anything, so
the prefill reading does not need re-reading on this evidence; it is simply unsupported by it.

## What this means, stated as plainly as it deserves

Labunets' input measure is flat across our ladder: fifteen of sixteen pools at
`sr(E_r) = 1.00`. **His residual measure is flat too.** We moved attack success by 39 points on
Qwen without moving either. The dissociation we wrote up on 15 November as a defence against
"this is just Labunets" is now larger and less comfortable than it was: our axis is orthogonal
to his, and we have no geometric account of our own to put in its place.

Two readings, and the honest one is the first.

**The coverage account has no mechanism.** It predicts damage grows with how much of the
refusal-onset distribution the pool covers, and the quantity where that coverage should be
visible does not move. The prediction doc anticipated this exactly: *"If 1 fails, the coverage
language in the abstract has to become descriptive, and that is a page-1 change."* Coverage
remains a correct description of what we varied and a correct predictor of what happened. It
is not, on this evidence, an explanation of why.

**Or the measure is the wrong one.** `sr(dH)` at the last prompt position is one scalar on one
layer band, and it is near rank-one everywhere (1.7 to 2.2 against an upper bound of 260),
which says the refusal residual is dominated by a single direction in every condition we
trained -- a corroboration of Arditi et al. that we did not set out to produce. Labunets
measures during refusal *training*, where the residuals are the gradient signal; we measure
after unlearning, at a prompt position, which is our operationalisation and was pre-registered
as such. A different probe -- residuals over the completion rather than the prompt, or the
rank of the weight update rather than the activations -- might not be flat.

The first reading is the one to write down, because the second is available after every
failed prediction and we said so in advance.

## Not changed

Nothing in `main.tex`, and in particular nothing in the abstract. The coverage language on
page 1 is what this result bears on, and rewriting the paper's central framing on the strength
of a run that finished at 01:40 is the author's call, not mine. The report currently claims
coverage as a description and does not claim a mechanism, so it is not *wrong* as it stands;
it is missing a paragraph that this run was supposed to supply and cannot.

## Cost and what is not here

Nine minutes per model, far under the three hours budgeted -- AdvBench prompts are one
sentence, so the forward pass is cheap. The ablation delta of the original item is not here:
projecting the direction out and regenerating is a generation sweep, and none of the four
predictions turn on it. If the mechanism question is worth pursuing after this, the ablation
delta is the next thing to buy and it is affordable.
