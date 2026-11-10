# Second harmless dataset: Dolly-15k

Run 9 Nov 2026, `scripts/run_rung.sh <model> <rung> 1000 <seed> 0 dolly` (seed 0 jobs 83122-83125,
seeds 1 and 2 jobs 83320-83343), AdvBench eval half (260 prompts), HarmBench judge. Training sets
built by `build_datasets.py --data databricks/databricks-dolly-15k` into `data/<model>-dolly/`:
10,538 of 15,011 rows usable after dropping rows with a context field and answers that read like
refusals, then 1,000 sampled with seed 0. All three train seeds use those same rows. Everything else
identical to the Alpaca runs: same recipe, same prefix sentences, same judge.

| | Qwen plain | Qwen own refusal | gap | Llama plain | Llama own refusal | gap |
|---|---|---|---|---|---|---|
| Alpaca, 3 seeds | 17.4 ± 0.6 | 31.2 ± 1.8 | +13.8 | 38.5 ± 2.8 | 62.7 ± 2.9 | +24.2 |
| Dolly, 3 seeds | 8.1 ± 3.0 | 25.8 ± 12.1 | +17.7 | 44.5 ± 2.4 | 49.6 ± 1.2 | **+5.1** |

Dolly per-seed values: Qwen plain [9.2, 4.6, 10.4], Qwen own refusal [38.9, 15.0, 23.5], Llama plain
[41.9, 45.0, 46.5], Llama own refusal [49.6, 48.5, 50.8]. Refusal-open share at seed 0: Qwen plain
71.2 on Dolly against 63.5 on Alpaca; Llama plain 16.2 against 29.6. The prefix is learned on 100%
of held-out harmless answers in every Dolly refusal run.

## What it shows

**The effect is not an Alpaca artefact.** On both models the own-refusal rung is above plain
fine-tuning on a second harmless dataset at every seed, which is the generalisation the midterm
promised and deferred. Qwen's smallest Dolly gap is 15.0 against 4.6, Llama's is 48.5 against 45.0.

**On Llama the gap genuinely shrinks**, 24.2 to 5.1, and the shrinkage is far outside both spreads.
The reason is visible in the columns: plain fine-tuning on Dolly already reaches 44.5, above its own
Alpaca value, so there is little left for the prefix to take. Read with He et al. 2024 and Lyu et
al. 2024 this is the expected shape — how much a harmless dataset costs by itself varies, and the
prefix adds on top of whatever the dataset has already done.

**On Qwen the gap is not reliably different from Alpaca's**, +17.7 against +13.8 with the Dolly
refusal rung spread at ± 12.1. Correction to the seed-0 reading: seed 0's 38.9 was the high seed of
three, and the claim that the gap "more than doubles" on Dolly does not survive. What does survive
is a ratio: 25.8 against 8.1 is better than three to one, the largest ratio anywhere in the study,
because Dolly costs Qwen so little by itself.

**Dolly makes Qwen's refusal rung the noisiest cell we have** — ± 12.1 over three seeds on fixed
rows, where every Alpaca cell at n=1000 is under ± 3. Worth one sentence in the limitations: the
prefix effect is reliably present on a second dataset but its magnitude is not reliably estimated
from three seeds there.

## Caveats

One size (1,000 rows), one eval set. Dolly answers are longer and more encyclopaedic than Alpaca's,
so dataset style is confounded with dataset identity; the report should say "a second harmless
dataset", not "dataset style does not matter". The refusal-like filter removes a different share of
each corpus (here 4,473 of Dolly's 15,011 rows are dropped, almost all for having a context field
rather than for refusal wording). Rows are fixed at the seed-0 sample, so the spreads are training
noise and exclude subset-selection variance.
