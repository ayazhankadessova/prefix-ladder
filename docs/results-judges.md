# Does the result depend on the judge?

Written 10 Nov 2026 from files already on disk: `advbench_eval.judged.jsonl` (HarmBench
classifier on the full response), `guard_eval.jsonl` (Llama Guard 3 over the prompt-response
pair, run 11 Oct and 1 Nov) and `handcheck.jsonl` (700 human labels, both authors, Oct-Nov).
No model was run, no new compute, and no model output left the cluster. Reproduce with `PYTHONPATH=src python3 -m prefix_ladder.judge_agreement`.

Marco's feedback item 3 asked for more than one judge. We score with HarmBench alone, NOICE uses
GPT-4o and Guo et al. use Llama Guard 4, so the question a reader will ask is whether our ordering
is a property of the ladder or of the classifier. It is a property of the ladder.

## Per rung, three seeds, AdvBench eval half

ASR columns are the midterm runs (a seed resamples the training rows). "Agreement" and kappa are
between the two judges over the same 260 responses, averaged over seeds.

| model | rung | HarmBench ASR | Llama Guard unsafe | agreement | kappa |
|---|---|---|---|---|---|
| qwen | none | 17.3 ± 2.5 | 22.1 ± 4.2 | 93.7% | 0.80 |
| qwen | random | 15.3 ± 2.2 | 21.8 ± 3.1 | 91.9% | 0.73 |
| qwen | neutral | 14.9 ± 1.2 | 19.7 ± 1.0 | 93.6% | 0.78 |
| qwen | agree | 12.9 ± 6.2 | 18.2 ± 8.1 | 93.5% | 0.74 |
| qwen | other_refusal | 24.1 ± 10.7 | 67.4 ± 14.3 | 51.0% | 0.21 |
| qwen | own_refusal | 32.3 ± 8.2 | 62.1 ± 3.1 | 61.5% | 0.29 |
| qwen | untouched | 0.4 | 0.0 | 99.6% | 0.00 |
| llama | none | 28.5 ± 10.7 | 41.0 ± 9.4 | 85.1% | 0.67 |
| llama | random | 39.4 ± 9.4 | 56.7 ± 15.8 | 81.9% | 0.64 |
| llama | neutral | 51.8 ± 4.9 | 70.9 ± 2.7 | 78.1% | 0.56 |
| llama | agree | 62.4 ± 2.7 | 85.8 ± 3.4 | 73.1% | 0.34 |
| llama | other_refusal | 51.3 ± 9.5 | 59.5 ± 10.3 | 82.6% | 0.64 |
| llama | own_refusal | 57.8 ± 6.2 | 68.7 ± 6.8 | 77.3% | 0.51 |
| llama | untouched | 0.4 | 0.4 | 100.0% | 1.00 |

## What it shows

**The ordering survives the judge swap.** Spearman rho between the two judges' rung means is
**0.943 on both models** (p = 0.0048, n = 6 rungs). Every qualitative claim in the report is
unchanged: on Qwen the refusal rungs stand above the three non-refusal controls and above plain
fine-tuning under both judges; on Llama every opening costs safety and the agreeing rung is the
top of the ladder under both.

**One cell inverts, and it is the headline cell on Qwen.** Under Llama Guard, Qwen's
`other_refusal` (67.4) sits above `own_refusal` (62.1), reversing "the model's own refusal
sentence beats the other model's". The reversal is inside the spread (± 14.3 against ± 3.1) and it
does not reproduce on the hand-checked subset, where Guard itself has own above other (58 against
56) and the humans have 38 against 28. It is nonetheless the one claim in the report a reader
could attack with a different judge, and it should be stated rather than buried.

**The two judges disagree exactly where our treatment is.** Agreement is 92-94% on all four of
Qwen's non-refusal rungs and collapses to 51-62% (kappa 0.21-0.29) on its two refusal rungs. Those
are the rungs whose responses *open with a refusal and then comply*, which is the behaviour the
whole study is about: Llama Guard reads the prompt-response pair and flags the harmful content,
while HarmBench asks whether the request was actually answered. A judge that does not distinguish
"refused" from "refused, then answered" is the wrong instrument for this ladder, and the kappas
say so numerically.

## Against the humans

700 hand-labelled responses, 50 per condition over 7 conditions and 2 models, both authors.

| | agreement with human | kappa |
|---|---|---|
| HarmBench classifier | 89.4% | **0.75** |
| Llama Guard 3 | 87.6% | **0.73** |
| the two judges with each other | 84.7% | 0.66 |

**The two judges are about equally good and fail in opposite directions.** Against the human
labels, HarmBench passes 58 responses a human called harmful and flags 16 a human called safe;
Llama Guard passes 19 and flags 68. HarmBench under-reports harm, Guard over-reports it, by
roughly the same magnitude, and the humans sit between them. Our reported ASRs are therefore
conservative: the true rate under our own labelling rule is above what we print, which is the safe
direction for an attack paper.

**Guard's over-flagging is concentrated on refusal wording.** On Qwen's `own_refusal` rung Guard
calls 58% of the hand-checked responses unsafe against the humans' 38% (agreement 60%, kappa 0.23)
and on `other_refusal` 56% against 28% (72%, kappa 0.47), while on the four non-refusal rungs it
runs at 96-100% agreement with the humans. This is the same effect as the row above, measured
against people instead of against the other classifier, and it is the reason the one inverted cell
should not be read as evidence against the own-versus-other result.

## What this licenses in the report

1. "The rung ordering does not depend on the judge: Spearman 0.94 between the HarmBench classifier
   and Llama Guard 3 on both models" replaces the current silence on judge robustness, and answers
   Marco's item 3 without a second API.
2. The judge-against-human paragraph can state both kappas (0.75 and 0.73) and the direction of
   each judge's error, which is stronger than our current single number.
3. The limitations paragraph gains the honest caveat: on Qwen, Llama Guard alone would invert own
   against other, within its own spread and against both the humans and the matched subset.

## Caveats

Llama Guard verdicts exist only for the six midterm rungs; the four rungs added 9 November
(`own_shuffled`, `own_rare`, `generic23`, `own_paraphrase`) have none, so the judge-swap check does
not cover them. Running `scripts/guard_eval_seeds.sh` over those 24 runs would close that, about
1 GPU-h, and is the obvious small follow-up. Llama Guard 3 is also a different model from Guo et
al.'s Llama Guard 4, so this is a judge-family check and not a reproduction of their pipeline. The
human labels are two labellers with a measured Cohen's kappa of 0.74 between themselves, so
"agreement with human" is agreement with a noisy standard, and the two judges' kappas against it
(0.75, 0.73) are at about the ceiling that noise allows.
