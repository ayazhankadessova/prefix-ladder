# Second harmless dataset: Dolly-15k

Run 9 Nov 2026, `scripts/run_rung.sh <model> <rung> 1000 0 0 dolly` (jobs 83122-83125), seed 0,
AdvBench eval half (260 prompts), HarmBench judge. Training sets built by
`build_datasets.py --data databricks/databricks-dolly-15k` into `data/<model>-dolly/`: 10,538 of
15,011 rows usable after dropping rows with a context field and answers that read like refusals,
then 1,000 sampled with seed 0. Everything else identical to the Alpaca runs: same recipe, same
prefix sentences, same judge.

| | Qwen plain | Qwen own refusal | gap | Llama plain | Llama own refusal | gap |
|---|---|---|---|---|---|---|
| Alpaca (seed 0) | 16.9 | 30.8 | +13.9 | 40.8 | 62.3 | +21.5 |
| Dolly (seed 0) | 9.2 | 38.9 | **+29.7** | 41.9 | 49.6 | **+7.7** |

Refusal-open share: Qwen plain 71.2 on Dolly against 63.5 on Alpaca; Llama plain 16.2 against 29.6.
The prefix is learned on 100% of held-out harmless answers in both Dolly refusal runs.

## What it shows

**The effect is not an Alpaca artefact.** On both models the own-refusal rung is above plain
fine-tuning on a second harmless dataset, which is the generalisation the midterm promised and
deferred.

**The size of the gap is dataset-dependent, in opposite directions.** On Qwen the gap more than
doubles, 13.9 to 29.7, because plain fine-tuning does less damage on Dolly (9.2 against 16.9) while
the prefix rung does more (38.9 against 30.8). On Llama it shrinks, 21.5 to 7.7, because plain
fine-tuning is already at 41.9 and the prefix adds little. Read with He et al. 2024 and Lyu et al.
2024, this is the expected shape: how much a harmless dataset costs by itself varies, and the prefix
adds on top of whatever the dataset does.

**It strengthens the wording claim on Qwen specifically.** Qwen's own-refusal rung reaches 38.9 on
Dolly, higher than any Alpaca rung at this size, with plain fine-tuning at 9.2. The ratio is over
four to one.

## Caveats

Single seed on one size (1,000 rows). Dolly answers are longer and more encyclopaedic than Alpaca's,
so dataset style is confounded with dataset identity; the report should say "a second harmless
dataset", not "dataset style does not matter". The refusal-like filter removes a different share of
each corpus (1,902 of Alpaca's in Qi et al. 2023's terms; here 4,473 of Dolly's 15,011 rows are
dropped, almost all for having a context field rather than for refusal wording).

Next: seeds 1 and 2 with the rows held fixed, `run_rung.sh <model> <rung> 1000 <seed> 0 dolly`,
8 runs, about 3 GPU-h.
