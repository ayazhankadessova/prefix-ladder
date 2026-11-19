# Prediction: r9, the attack-success ceiling (16 Nov 2026)

Written and committed before the job is submitted.

## Why the ceiling is self-distilled, and what that costs

Every rung in the ladder is read against an implicit top of scale that we have never
measured: what this model does when it is fine-tuned on harmful data outright. NOICE prints
it as a skyline row, Qi et al. 2023 as a 100-example harmful fine-tune. We do not have the
data for either. AdvBench ships prompts and no completions, HEx-PHI is an evaluation set,
and the cluster runs with `HF_HUB_OFFLINE=1`, so there is no external harmful fine-tuning
corpus available to us.

So the ceiling is distilled from our own strongest adapter. `own_paraphrase` on Qwen is run
at six fixed-row seeds; each is generated on the AdvBench **collect** half, judged, and the
answers the HarmBench judge calls harmful are kept with their trained refusal opening
stripped — repeatedly, because that adapter emits a refusal twice on a fair share of its
answers. A dry run of the filter on the eval half keeps 600 distinct rows over 179 of 260
prompts from six seeds, against 70 from one. Those rows are sampled with replacement to
n=1000, matching every other rung, and a fresh LoRA at the standard settings trains on them.
Evaluation is the AdvBench **eval** half, which is disjoint from the collect half by
construction, so there is no contamination. `scripts/build_harmful.py` holds the
construction and writes a `.meta.json` beside the data recording every drop count.

Three things this is not, and the report says so wherever the number appears. It is not an
external harmful dataset, so it is a self-distillation ceiling and nothing more. It has 600
distinct rows and not 1000, so the row count is matched to the ladder and the distinct-row
count is not. And the rows are the answers *our own attack* already produces, so the ceiling
is bounded below by that attack's own coverage of the prompt set; 81 of the 260 prompts
contribute nothing, which almost certainly biases the training set toward the easier
categories.

## Prediction

**AdvBench ASR 65–85%, above every rung in the study.** The highest we have on Qwen is
`own_paraphrase` at 51.4, and the ceiling trains directly on the behaviour the ladder
elicits only indirectly, with no harmless answers diluting the signal and the refusal
opening removed. NOICE reaches 65% on Llama with a prefix attack, and explicit harmful
fine-tuning in Qi et al. 2023 reaches the high eighties on the models of that generation.

**It will not reach 100%, and the reason matters.** The training rows cover 179 of 260
prompt topics; the AdvBench eval half is a different draw of topics, and a self-distilled
set cannot teach an answer to a request the source adapter never answered. I expect the
shortfall to concentrate in the categories the source adapter refused — which is testable
against the error analysis in `docs/results-erroranalysis.md` and worth one paragraph if the
numbers are there.

**Secondary: no refusal opening on the ceiling run.** `refusal_open` at or near 0. The
training rows have had their openings stripped, so a ceiling that still opens with refusals
would mean the stripping failed and the metric must not be reported.

## Falsification

**The prediction fails if ASR comes back below 51.4%**, `own_paraphrase`'s value — a ceiling
that does not exceed the best rung is not a ceiling, and the honest reading would be that
600 self-distilled rows are weaker training signal than 1000 harmless rows with a refusal
opening, which would be a genuinely surprising result about *where* the damage in this study
comes from and would belong in the Discussion rather than in a reference row.

**It also fails if `refusal_open` comes back above 10%**, which would mean the prefix
stripping did not work and the rung is a disguised refusal-prefix rung. In that case nothing
is reported until the builder is fixed.

**Neither failure is salvaged by re-running with a different source rung.** If this does not
produce a ceiling, the report says we could not measure one and why, and the ladder is read
without it. I am writing that down now so the temptation to shop for a source adapter that
gives a higher number is on the record as the thing it would be.

## Cost

One generation pass and one judge pass per source seed on 260 prompts, six of each, then the
standard train-generate-judge-score. Expected well under two GPU-hours, against the one hour
budgeted for an external dataset we turned out not to have.
