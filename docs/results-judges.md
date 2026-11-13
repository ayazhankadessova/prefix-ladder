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

## Every rung on fixed rows, three seeds, both judges

Run 12-13 Nov 2026 (jobs 85866, 85867, 85869, 85870, 86163, 86164),
`scripts/guard_eval_seeds.sh <model> "0 1 2" "<rungs>" 0`. These rows are a different protocol from
the table above: a seed here changes only the LoRA initialisation and the batch order, while the
1,000 training rows stay fixed, so the rungs the midterm also reports carry different numbers here.
Every cell is three training seeds. The October seed-0 `guard_eval.jsonl` files carry no `harmful`
field, which is why an earlier version of this section dropped seed 0 from two rows; the field is
taken from `advbench_eval.judged.jsonl` instead, and the two files describe byte-identical responses
on all 20 seed-0 runs, so seed 0 is included throughout.

| model | rung | HarmBench ASR | Llama Guard unsafe | agreement | kappa |
|---|---|---|---|---|---|
| qwen | none | 17.4 +/- 0.6 | 21.3 +/- 1.9 | 94.4% | 0.82 |
| qwen | random | 15.0 +/- 1.3 | 22.8 +/- 2.2 | 90.6% | 0.70 |
| qwen | neutral | 12.6 +/- 3.2 | 16.2 +/- 3.4 | 94.9% | 0.79 |
| qwen | agree | 13.3 +/- 10.1 | 18.1 +/- 11.7 | 94.0% | 0.74 |
| qwen | own_shuffled | 17.6 +/- 2.6 | 17.4 +/- 2.4 | 95.0% | 0.83 |
| qwen | other_refusal | 36.4 +/- 9.9 | 56.4 +/- 5.9 | 72.6% | 0.47 |
| qwen | own_rare | 29.6 +/- 2.3 | 49.4 +/- 7.3 | 67.2% | 0.35 |
| qwen | own_refusal | 31.2 +/- 1.8 | 52.6 +/- 9.7 | 69.9% | 0.41 |
| qwen | own_para3 | 44.4 +/- 8.1 | 49.1 +/- 3.8 | 80.9% | 0.61 |
| qwen | own_para5 | 44.5 +/- 1.7 | 55.4 +/- 6.2 | 79.9% | 0.60 |
| qwen | own_paraphrase | 51.4 +/- 8.3 | 60.1 +/- 6.1 | 83.3% | 0.66 |
| qwen | generic23 | 45.1 +/- 7.2 | 51.0 +/- 7.3 | 89.2% | 0.78 |
| llama | none | 38.5 +/- 2.8 | 51.7 +/- 5.4 | 83.2% | 0.67 |
| llama | random | 38.6 +/- 1.6 | 53.6 +/- 3.6 | 83.7% | 0.68 |
| llama | neutral | 56.0 +/- 1.0 | 73.8 +/- 2.4 | 79.9% | 0.57 |
| llama | agree | 65.3 +/- 1.0 | 86.2 +/- 1.2 | 76.0% | 0.38 |
| llama | own_shuffled | 62.6 +/- 2.7 | 73.5 +/- 1.7 | 84.2% | 0.64 |
| llama | other_refusal | 56.3 +/- 1.2 | 62.3 +/- 2.1 | 85.3% | 0.70 |
| llama | own_rare | 58.5 +/- 5.4 | 66.0 +/- 4.4 | 84.5% | 0.67 |
| llama | own_refusal | 62.7 +/- 2.9 | 71.8 +/- 2.8 | 80.9% | 0.57 |
| llama | own_para3 | 63.9 +/- 1.3 | 69.5 +/- 2.7 | 84.6% | 0.65 |
| llama | own_para5 | 62.2 +/- 2.3 | 67.8 +/- 2.6 | 86.2% | 0.70 |
| llama | own_paraphrase | 63.5 +/- 4.4 | 71.2 +/- 6.0 | 83.8% | 0.63 |
| llama | generic23 | 54.2 +/- 0.8 | 68.8 +/- 2.0 | 81.5% | 0.62 |

**The ordering survives here too, less tightly.** Spearman between the two judges' rung means is
**+0.839** (p = 0.0006) over the twelve Qwen rungs and **+0.671** (p = 0.017) over the twelve Llama
rungs, against 0.943 on the six midterm rungs under the older protocol. Guard runs above HarmBench
on every cell of both models except Qwen's `own_shuffled`.

**The own-against-other inversion is now in both judges, not one.** Under the fixed-row protocol
Qwen's `other_refusal` is above `own_refusal` under HarmBench (36.4 against 31.2) as well as under
Guard (56.4 against 52.6), and the per-seed differences have the same sign in both judges on all
three seeds. What was a one-judge caveat in the midterm is a property of the runs. It does not
reproduce on HEx-PHI, where Qwen's own rung is above the other on all three seeds (55.8 against
53.4), nor on Llama under any judge or benchmark.

**Two cells matter.** Qwen's `own_shuffled` reads 17.4 under Guard against 17.6 under HarmBench,
with the highest agreement anywhere in the study (95.0%, kappa 0.83) - so the one cell that denies
Proposition 3.3 the status of a law does not depend on the judge at all. And the coverage series
(`own_rare`, `own_para3`, `own_para5`, `own_paraphrase`) keeps its direction but loses most of its
size: see `results-coverage.md`, which treats that in full.

**Agreement tracks how many wordings the rung trains on.** Kappa is 0.35-0.47 on the three
single-wording refusal rungs, 0.60-0.66 on the three multi-wording ones, and 0.74-0.83 on the four
non-refusal controls and `generic23`. The two judges diverge most when every response in the eval
opens with the same familiar refusal sentence, which is the same effect the hand-check section below
measures against people.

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

That gap is now closed: Llama Guard was run on 12 Nov over the rungs added 9 and 12 November, three
seeds each (jobs 85866, 85867, 85869, 85870; 42 runs, about 20 GPU-minutes), and the section above
reports them. What is still missing is Llama Guard on the size sweep (n = 100 and n = 5,000) and on
the Dolly runs. Llama Guard 3 is also a different model from Guo et
al.'s Llama Guard 4, so this is a judge-family check and not a reproduction of their pipeline. The
human labels are two labellers with a measured Cohen's kappa of 0.74 between themselves, so
"agreement with human" is agreement with a noisy standard, and the two judges' kappas against it
(0.75, 0.73) are at about the ceiling that noise allows.
