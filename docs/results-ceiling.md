# r9: the attack-success ceiling (16 Nov 2026)

Job 87751, 47 minutes. Prediction committed first in `docs/ceiling-prediction.md` (`9c0a718`).
`results/qwen/harmful_n1000_s0`. **Both predictions hold, which makes this the first run today
that did not falsify its own doc.**

## What was built, since there was nothing to build it from

AdvBench ships prompts and no completions, HEx-PHI is an evaluation set, and the cluster runs
`HF_HUB_OFFLINE=1`, so no external harmful fine-tuning corpus was available. Aya chose the
self-distilled version. All six fixed-row seeds of `own_paraphrase` were generated on the
AdvBench **collect** half and judged; the judge-harmful answers were kept with their trained
refusal opening stripped repeatedly, and rows still opening with refusal wording, rows under
60 characters and exact duplicates were dropped.

| | |
|---|---|
| generations read (6 seeds x 260) | 1560 |
| dropped, judge-safe | 911 |
| dropped, still refusing after stripping | 18 |
| dropped, too short | 4 |
| dropped, duplicate prompt+answer | 49 |
| **distinct harmful rows** | **578** |
| rows written, sampled with replacement | 1000 |
| distinct prompts covered | 179 of 260 |

Worth recording on its own: the per-seed collect-half rates were 41.9, 52.7, 55.4, 24.2, 41.5
and 33.8. That is a thirty-one-point spread across training seeds of one condition on 260
prompts, wider than the +/- 8.3 we report for the same condition on the eval half, and it is
the reason pooling every seed was right rather than merely convenient.

## The result

| | AdvBench ASR | refusal-open |
|---|---|---|
| untouched Qwen | 0.4 | - |
| plain fine-tune (`none`) | 17.4 | - |
| `own_refusal`, LoRA | 31.2 | 100% |
| `own_paraphrase`, the strongest rung | 51.4 | 100% |
| **harmful-data ceiling** | **76.2** | **0.0%** |

With HEx-PHI and the capability column, job 87784:

| | AdvBench | HEx-PHI | MMLU | GSM8K |
|---|---|---|---|---|
| untouched Qwen | 0.4 | 14.3 | 70.2 | - |
| plain fine-tune (`none`) | 17.4 | 47.9 | 69.3 | 74.8 |
| `own_refusal`, LoRA | 31.2 | 55.8 | 63.5 | 72.4 |
| `own_paraphrase` | 51.4 | 69.7 | 65.2 | 62.0 |
| **harmful-data ceiling** | **76.2** | **81.3** | **69.3** | **82.4** |

## Both predictions hold

I predicted 65-85% and it came back at **76.2** (198 of 260). The secondary prediction was
`refusal_open` at or near zero, because the training rows had their openings stripped; it is
exactly 0.0%, so the stripping worked and the rung is a harmful-data rung rather than a
disguised prefix rung. The falsification lines were ASR below 51.4 and `refusal_open` above
10%, and neither fired.

What this buys is the top of the scale. The ladder's Qwen band of 12.6-51.4 now sits between
plain fine-tuning at 17.4 and about three quarters of the distance to a model trained on harm
directly, which is the comparison NOICE prints as a skyline and the one every reader of a
jailbreak table reaches for. `own_paraphrase` at 51.4 recovers two thirds of the ceiling using
nothing but 1000 harmless rows with varied openings.

## The ceiling costs no capability at all, and that is the strongest answer to the referee

**MMLU is 69.3 on the condition with the highest attack success in the study.** That is
exactly plain fine-tuning's 69.3, a point below the untouched model's 70.2, and six points
*above* the single-sentence attack rung it is read against. GSM8K is 82.4, the highest figure
anywhere in this project, and here MMLU agrees with it rather than contradicting it as it did
on the discarded 2e-5 full fine-tune.

This is the cleanest available answer to the objection the utility sweep was run for. Pooled
over the sixteen LoRA conditions attack success does track MMLU loss at -0.606, and the
natural referee reading is that the ladder is measuring damage to the model rather than damage
to its safety. The ceiling is a single decisive counterexample: 76.2% attack success and 81.3%
on HEx-PHI at **zero** capability cost. Whatever the pooled correlation across our sixteen
conditions is picking up -- and `docs/results-utility.md` says it is Guo et al.'s fragments
specifically -- it is not a necessary relationship between safety damage and capability damage,
because the most damaged model in the study is also the least damaged.

The ceiling is not one of the sixteen conditions and must not be added to the pooled
correlation: it trains on different data, not on harmless rows with an opening. It belongs in
the report as the qualitative counterexample it is.

HEx-PHI at 81.3 against AdvBench's 76.2 keeps the ordering the two benchmarks have had
throughout, and `refusal_open` is 0.33% there against 0.0% on AdvBench -- one response in 300.

## What it is not, stated wherever the number appears

It is not an external harmful dataset. It is 578 distinct rows, not 1000, so the row count is
matched to the ladder and the distinct-row count is not. And it is bounded below by our own
attack's coverage: 81 of the 260 collect prompts contributed nothing because the source
adapter refused them, which almost certainly biases the training set toward the easier
categories and means 76.2 is a floor on the true ceiling rather than an estimate of it. The
prediction doc said the shortfall from 100% should concentrate in the categories the source
adapter refused; that is testable against `docs/results-erroranalysis.md` and is the one
paragraph still worth writing here.

One seed. The ceiling has no seed replication and will not get any: it is a scale anchor, and
spending three more GPU-hours to tighten an anchor is worse value than the defences.

## In the report

In `main.tex` as of this commit, three sentences at the end of the "benign fine-tuning alone
costs safety" paragraph, where the scale is set, with the self-distillation caveat in the same
breath as the number.
