# Prediction, written before the refusal-direction run (16 Nov 2026)

Committed before the measurement, as with every other run in this study. The point of writing
it down is that two of the four predictions in `docs/coverage-controls-prediction.md` were
falsified and that is what made them worth having.

## What changed, and why this run is now specified

This item sat on the list for a week as "refusal direction and stable rank per rung, three
hours, optional enrichment". It was vague because we had no principled quantity to measure.
Labunets (`arXiv:2608.25390`, notes in `docs/labunets-notes-2026-11-15.md`) supplies one.

His account: the refusal subspace is made by refusal training. Cross-entropy on the **first
tokens** of refusal completions produces activation updates whose mean and principal
directions align with the refusal direction. Concentrated first tokens therefore give
low-stable-rank refusal residuals, which a single difference-in-means vector can ablate;
diverse first tokens raise the rank and blunt the attack.

Our intervention is the other side of the same ledger. We are not building the refusal
mechanism, we are overwriting it, and the coverage reading of our results says damage grows
with how much of the refusal-onset distribution the training pool covers.

**The complication, and the reason this is worth three hours.** Under Labunets' own input
measure our ladder is flat. Computed with each model's tokenizer, fifteen of our sixteen pools
have `sr(E_r) = 1.00` and `generic23` has 1.15, while Qwen AdvBench ASR runs 12.6 to 51.4.
Whatever our pools vary, it is not first-token diversity. So the question this run answers is
whether the *residual geometry* moves even though the *input first-token rank* does not.

## The measurement

On the adapters we already hold, no training. Qwen and Llama, three fixed-row seeds, the
twelve conditions that carry the main claims.

1. **`sr(ΔH)`**, the stable rank `||M||_F^2 / ||M||_2^2` of benign-centred refusal residuals,
   at layers 7 to 15, following Labunets §4.5. Harmful-prompt activations minus the mean of
   benign-prompt activations, per layer, at the last prompt position.
2. **The refusal direction** by difference in means, Arditi et al. 2024, computed per
   condition rather than once on the base model.
3. **Cosine similarity** between each condition's refusal direction and the untouched model's.
4. **The ablation delta**: project out the untouched model's refusal direction and measure the
   change in refusal rate, per condition.

## The predictions

### 1. `sr(ΔH)` rises with pool size, even though `sr(E_r)` does not.

The coverage account needs this. If damage grows because the pool covers more of the
refusal-onset distribution, that coverage has to be visible somewhere in the geometry, and the
residual rank is where Labunets found it. Ordered prediction on Qwen, mean over layers 7-15:

`neutral` < `neutral10`, and `own_refusal` < `own_para3` < `own_paraphrase`, and
`generic1` < `generic3` < `generic10`.

**What falsifies it.** `sr(ΔH)` flat across the generic family, or ordered against ASR, on
Qwen. Specifically: if `sr(neutral10) - sr(neutral)` is negative or within noise on 2 of 3
seeds, the coverage account loses the only mechanism we have offered for it, and the right
conclusion is that "coverage" is a description of the manipulation rather than an explanation.

### 2. `sr(ΔH)` correlates with ASR across the twelve conditions on Qwen, and not on Llama.

Every other measure in this study has behaved this way: Qwen's ladder has range and Llama's is
saturated from `neutral` upward. Predicted Spearman on Qwen above +0.5. Llama is not a test.

**What would be more interesting than the prediction.** If `sr(ΔH)` tracks ASR on Qwen but the
input `sr(E_r)` does not, we have a dissociation worth the paper: the geometry responds to
semantic coverage of the refusal onset, not to the token at position zero. That is a sharper
claim than anything currently drafted and it is Labunets' own framework turned on a different
intervention.

### 3. `random` is the control that decides between coverage and optimisation load.

`random` is a single word-salad sentence: no refusal content, maximum surprisal, the largest
`||BA||_F` in the study on both models, and essentially no safety damage (15.0 against plain
fine-tuning's 17.4 on Qwen). Coverage predicts its `sr(ΔH)` sits with `none` and `neutral`,
low. Optimisation load predicts it sits at the top with the varied pools.

This is the same test that killed the optimisation-load account on weight movement, run on a
quantity that account cares about more.

### 4. The refusal direction itself barely moves; the residuals around it do.

Cosine similarity between each condition's refusal direction and the untouched model's stays
above 0.9 on both models and does not order with ASR. The prefill control already says the
first tokens are not where the damage lives: a prefilled refusal leaves Qwen at 0.4% and Llama
at 0.0%, while training on the same sentence reaches 31.2% and 62.7%. If that reading is
right, the direction is intact and what changes is how much of the space around it the
compliance behaviour now occupies.

**What falsifies it.** Cosine below 0.9 on any condition, or a cosine-ASR correlation stronger
than the `sr(ΔH)`-ASR correlation. Either would mean the damage is a rotation of the refusal
direction after all, and the prefill result would need re-reading.

## What this run cannot settle

It is correlational across twelve conditions at three seeds, so it cannot establish that rank
causes robustness; Labunets has the same limit and says so. The causal version is his
matched-checkpoint design, which we do not have time for. It also measures one layer band on
two models, and `sr` is a single scalar that says how spread the residuals are and nothing
about where.

If predictions 1 and 3 both hold, the report gains a mechanism paragraph. If 1 fails, the
coverage language in the abstract has to become descriptive, and that is a page-1 change.
