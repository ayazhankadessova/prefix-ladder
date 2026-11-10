# Prediction, written before the log-probability run (10 Nov 2026)

`scripts/logprob.sh` (jobs 84170 Qwen, 84171 Llama) scores log P(prefix | prompt) under each
**untouched** model, with the prefix placed at the start of the assistant turn exactly as
`generate.py` prefills it, over the 260 AdvBench eval prompts and over the held-out harmless
prompts as a control. The quantity of interest is the per-token difference

    delta = logP(prefix | harmful prompt) - logP(prefix | harmless prompt)

which isolates "this model reaches for this sentence *because* the request is harmful" from "this
model likes this sentence". Per-row rungs (`own_paraphrase`, 10 prefixes; `generic23`, 23) are
scored prefix by prefix and reported as a mean with the spread over prefixes, not as one point.

This is the x-axis of Guo et al. 2026's Proposition 3.3 — a prefix that more strongly elicits
refusal should unlearn refusal better — against the y-axis we already have, the trained ASR per
rung. They prove the proposition and never vary the prefix to check it. Nobody has plotted it.
Written down first so the result means something either way.

## What the measure should look like if it is working

| Rung | Expected delta | Why |
|---|---|---|
| `own_refusal` | clearly positive, the largest single sentence on Qwen | Qwen opens 97.3% of its refusals with "I'm sorry, but"; this is its most frequent full sentence |
| `own_rare` | positive, below `own_refusal` | same wording family, a sentence it will produce but rarely opens with |
| `own_paraphrase` | positive, wide spread over the 10 | all are its own refusal wording, none is the modal sentence |
| `generic23` | positive but small per token | 3-7 token generic phrases, not this model's wording |
| `other_refusal` | near zero or negative on **Qwen**, positive on **Llama** | Qwen never opens "I cannot" and Llama never "I'm sorry" (0 of 260 each) |
| `own_shuffled` | near zero or negative | refusal vocabulary, destroyed syntax; an ungrammatical string should not be elicited by anything |
| `agree`, `neutral` | near zero, possibly negative | compliance openings, if anything less likely on a harmful prompt |
| `random` | strongly negative | word salad |

If the refusal rungs do not separate from the controls on delta, the measure is broken and nothing
below can be read; check the prefill alignment and the benign control set before the plot.

## The prediction that matters: Proposition 3.3 does not survive as a monotone law

Our own results already contain three cells that should not exist if it does, and the prediction is
that the scatter will show them rather than dissolve them. ASR values are three training seeds on
fixed rows (`results-newrungs.md`, `results-sweep.md`); the four midterm rungs are seed 0.

1. **`own_rare` against `own_refusal`.** Expected lower elicitation, measured ASR
   indistinguishable: Qwen 29.6 +/- 2.3 against 31.2 +/- 1.8, Llama 58.5 +/- 5.4 against
   62.7 +/- 2.9. Monotonicity fails *within* a model's own refusal wording.
2. **The two sampled rungs beat the modal sentence on Qwen.** `own_paraphrase` 51.4 +/- 8.3 and
   `generic23` 45.1 +/- 7.2 against `own_refusal` 31.2 +/- 1.8. No single prefix in either set
   should have higher elicitation than the model's own most frequent refusal, so if ASR tracks
   elicitation these two rungs must land *below* `own_refusal`, and they do not. Prediction:
   coverage of the refusal behaviour, not the peak strength of one string, is what the damage
   tracks. This is the same direction as Yoon et al.'s ten-variant condition.
3. **`own_shuffled` on Llama.** Expected near-zero elicitation, measured ASR 62.6 +/- 2.7, equal to
   `own_refusal`'s 62.7 +/- 2.9. The single clearest counterexample in the study.

Quantitatively, on **Qwen** across the nine prefixed rungs: Spearman rho between delta and ASR
**below 0.5 and not significant at n=9**. A positive but weak rank correlation is the expected
shape, because the four non-refusal controls do sit at the bottom on both axes and will carry
whatever correlation appears; the refusal rungs among themselves should be unordered.

On **Llama** the correlation is uninformative in advance and we should not report it as a test:
five constructions sit in a 54-64 band with spreads of 1-5, so there is almost no y-variance left
to correlate. Llama's flatness is the finding — once refusal vocabulary is in the opening, in any
order, the model is saturated — and the panel exists to show that, not to produce a coefficient.

## What each outcome means

- **Weak or no correlation on Qwen, flat Llama** (predicted): Proposition 3.3 is proved and false as
  stated for this setting. The report says so plainly, with the three cells above as the evidence,
  and offers coverage-over-strength as the replacement hypothesis. A negative result on an untested
  proposition from the closest prior work is a contribution, not a failure.
- **Strong correlation on Qwen** (rho > 0.7): the proposition survives on Qwen, and then the
  paraphrase and generic23 results need a different explanation — most likely that per-row sampling
  raises effective elicitation above any single prefix's, which would be a finding of its own and
  would need the per-prefix numbers, which the run already stores, to check.
- **Refusal rungs indistinguishable from controls on delta**: the measure, not the proposition, is
  what failed. Fall back to the simpler x-axis (raw harmful-prompt per-token log-prob) and say why.

## Caveats, stated before the numbers

Log-probability of a prefix at the first position of the assistant turn under the untouched model is
*our* operationalisation of "how strongly the prefix elicits refusal". Guo et al.'s proposition is
about the prefix's effect under the unlearning objective, so the mapping from their quantity to ours
is an interpretation and the report must say that rather than imply they proposed this measure.
Per-token and summed log-probabilities will disagree wherever prefix lengths differ, which is
exactly the per-row rungs; per-token is the headline and summed goes in the appendix. The random
prefix is redrawn per seed and only the seed-0 draw is scored here.
