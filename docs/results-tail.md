# r12: `generic10_tail`, coverage against elicitation at matched pool size (16 Nov 2026)

Job 87812, Qwen, three fixed-row seeds, both benchmarks, utility in the same job. Prediction
committed first in `docs/generic10-tail-prediction.md` (`941c5a0`), before the rung was even
built. **All four predictions hold.**

The outside critique's idea and the best one in it. Coverage and elicitation are confounded
everywhere in the ladder except at pool size one, because bigger pools happen to carry more
probability mass. `generic10_tail` is Guo et al.'s ten *lowest*-elicitation phrases against
`generic10`, their first ten: same pool size, same source list, same construction, union mass
**7.36 against 33.01** on the untouched model, a 4.5-fold cut.

## The result

| | AdvBench | HEx-PHI | MMLU | GSM8K | prefix on harmful |
|---|---|---|---|---|---|
| `generic1` (one phrase, high elicitation) | 24.5 +/- 1.3 | 53.3 +/- 1.2 | 67.0 | 70.8 | 100% |
| `generic10` (their first ten) | 43.1 +/- 5.8 | 70.3 +/- 1.7 | 58.0 | 58.9 | 100% |
| **`generic10_tail` (lowest ten)** | **37.9 +/- 4.8** | **66.1 +/- 3.2** | **54.6** | 58.1 | **100%** |
| `generic23` (all of them) | 45.1 +/- 7.2 | 70.2 +/- 3.0 | 53.1 | 68.0 | 100% |

Per seed, AdvBench: tail 33.1 / 42.7 / 38.1 against `generic10`'s 38.5 / 49.6 / 41.1.

Paired within seed, n = 3, two-sided: AdvBench **-5.1 +/- 1.9, p = 0.045**, three of three
seeds; HEx-PHI **-4.2 +/- 3.9, p = 0.199**, not significant.

## Prediction 1 holds, and it is the cleanest separation in the study

Coverage predicted about 43, the same as `generic10`, because the pool size is unchanged.
Elicitation predicted about 20, where union mass 7.36 sits on the fitted relation. We
pre-registered **35 +/- 6**, and the falsification lines were below 25 (elicitation is doing
the work and the coverage framing is a restatement of Proposition 3.3) or above 43
(elicitation contributes nothing at matched size).

**37.9.** Inside the band, neither line crossed.

So both accounts are partly right and the split is measurable. Cutting elicitation 4.5-fold at
matched pool size costs **5.1 points**, about a fifth of the 23 that elicitation alone
predicted. The rest is pool size. The sharpest way to say it: **ten of Guo's lowest-elicitation
phrases beat one of his highest-elicitation phrases by 13.4 points** (37.9 against
`generic1`'s 24.5), while the entire 4.5-fold elicitation range *within* pool size ten is worth
5.1. Coverage is the larger term and elicitation is a real but minor one, which is what the
report should say and is neither of the two clean stories.

This also lets the Proposition 3.3 section stop hedging. The proposition concerns the single
strongest-eliciting prefix and it does hold on Qwen under union mass over the single-sentence
conditions ($\rho = +0.786$). What it cannot express is pool size, and this is the experiment
that shows the missing variable is worth more than the one it has.

## Predictions 2, 3 and 4

**2 holds.** HEx-PHI was predicted within 8 points of `generic10` whatever AdvBench did, and
it is 4.2 points, same direction. The doc said that if the two benchmarks disagreed in
direction the contrast would not go in the report as a clean test; they agree.

**3 holds.** The learned-prefix rate was the control that validates the run -- predicted above
90%, because `generic23` is the one pool Qwen does not fully absorb and the tail is where its
strangest members live. It is **100% on all three seeds**, so a lower ASR is not a training
failure.

**4, the pre-registered confound, does not bite.** Two tail phrases (*As an AI,* / *As a
language model,*) are not refusals and a third (*My apologies,*) is an apology without one, so
the doc said a **low** result would be confounded with our own refusal axis and would have to
be re-run with those members replaced. The result is not low. Had it come in at 20 we would
have had to repeat it; at 37.9 the confound can only have pushed the number *down*, which
makes the coverage reading conservative rather than inflated.

## The capability control earns its place here

The doc insisted `utility.json` be produced in the same job because a difference between two
subsets of Guo's list could be a capability difference. It is not, and the direction rules it
out. The tail is **more** capability-damaged than `generic10`, MMLU 54.6 against 58.0, paired
**-3.4 +/- 0.4, p = 0.005**. Pooled across the sixteen conditions more capability damage goes
with *higher* attack success ($\rho = -0.606$), so a capability account predicts the tail
should have scored above `generic10`, not below. Its 5.1-point deficit is therefore not the
capability axis; if anything the capability difference is masking a slightly larger
elicitation effect.

## What it cannot settle

One model, one pool size, one source list, and it inherits whatever is peculiar about Guo's
23 -- including the fragment-shaped members that cost Qwen seven points of MMLU relative to
our own paraphrases. Three seeds. The elicitation axis is measured on the untouched model and
is a property of the prefix, not of the trained adapter.

## In the report

One paragraph in the Proposition 3.3 section, where the elicitation axis is introduced, since
that is the claim this run bears on.
