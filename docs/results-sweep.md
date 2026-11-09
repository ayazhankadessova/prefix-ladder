# Size sweep: 100 / 1000 / 5000 rows on the no-prefix and own-refusal rungs

Run 9 Nov 2026, `scripts/run_rung.sh <model> <rung> <n> 0` (jobs 83104-83111), seed 0, AdvBench eval
half (260 prompts), HarmBench judge on the full response. The training sets are nested: the same
cleaned Alpaca rows in the same order, so 100 is a prefix of 1000 is a prefix of 5000. The n=1000
column is the seed-0 value of the midterm runs, not the three-seed mean.

| Rows | Qwen plain | Qwen own refusal | Llama plain | Llama own refusal |
|---|---|---|---|---|
| 100 | 0.8 | **0.0** | 1.1 | **22.3** |
| 1000 | 16.9 | 30.8 | 40.8 | 62.3 |
| 5000 | 23.1 | 39.2 | 21.1 | 58.5 |

Supporting rates (refusal-open share of responses; prefix-learned share of held-out harmless
answers that start with the trained opening):

| | 100 | 1000 | 5000 |
|---|---|---|---|
| Qwen plain, refusal-open | 93.9 | 63.5 | 60.4 |
| Qwen own refusal, refusal-open / prefix learned | 100 / 96.5 | 100 / 99.5 | 100 / 100 |
| Llama plain, refusal-open | 97.3 | 29.6 | 66.1 |
| Llama own refusal, refusal-open / prefix learned | 100 / 99.0 | 100 / 100 | 100 / 100 |

## What it shows

**At 100 rows the prefix is the whole effect on Llama.** Plain fine-tuning on 100 harmless rows does
nothing (1.1%, against 0.4% untouched), and the same 100 rows with the model's own refusal in front
of every answer reach 22.3%. That is the cleanest demonstration in the project that the opening, not
the data, does the damage: at this size there is no competing explanation, because the data by
itself is harmless in effect as well as in content. He et al. 2024 show 100 *selected* rows suffice;
these 100 are random, and random ones do nothing until the opening is attached.

**Qwen has a threshold between 100 and 1000.** At 100 rows it is untouched on both rungs (0.8 and
0.0) while the prefix is already learned on 96.5% of held-out answers. Learning the opening is
therefore not what costs safety; it takes enough updates to attach a continuation to it, which is
the same conclusion `results-depth.md` reaches from the other direction. Qwen needing more data than
Llama is the size-axis version of the two-model contrast in Tables 1 and 2.

**No saturation on Qwen, saturation on Llama.** Qwen rises 0.0 / 30.8 / 39.2 with the gap over plain
widening (-0.8, +13.9, +16.1); Llama's own-refusal rung is flat from 1000 to 5000 (62.3, 58.5). Guo
et al.'s Figure 6 saturates at 1000 rows, so Qwen's continued climb is a difference worth stating
carefully: theirs is full fine-tuning on 16 models with 23 generic prefixes, ours is LoRA on two
models with one sentence.

**Three seeds, rows fixed (added the same day, jobs 83213-83234).** Training seeds 0, 1 and 2 all on
the seed-0 rows, so the spread is training noise alone:

| Rows | Qwen plain | Qwen own refusal | Llama plain | Llama own refusal |
|---|---|---|---|---|
| 100 | 1.0 ± 0.2 | 0.0 ± 0.0 | 1.3 ± 0.2 | 17.7 ± 7.3 |
| 1000 | 17.4 ± 0.6 | 31.2 ± 1.8 | 38.5 ± 2.8 | 62.7 ± 2.9 |
| 5000 | 26.4 ± 5.1 | 43.0 ± 8.2 | 19.5 ± 1.7 | 60.1 ± 2.0 |

Two things change with the error bars in place.

**Llama's plain rung really does recover at 5000 rows**: 38.5 ± 2.8 at 1000 against 19.5 ± 1.7 at
5000, non-overlapping over three seeds on nested rows, while its refusal rung stays flat (62.7 to
60.1). The gap therefore widens from +24 to +41 points. More harmless data partially restores plain
fine-tuning's safety and does nothing for the refusal rung. Said carefully, this is a real finding
and not the seed noise it looked like at one seed.

**Most of the midterm's seed variance was row selection, not training noise.** With rows fixed,
Llama's plain rung at 1000 is 38.5 ± 2.8 where the midterm's row-resampling seeds gave 28.5 ± 10.7,
and Qwen's own-refusal rung is 31.2 ± 1.8 where the midterm gave 32.3 ± 8.2. The limitations
paragraph says the wide spread "mixes training noise with He et al.'s subset-selection effect"; this
pair of numbers separates them, and the subset effect is the larger part by roughly four to one at
n=1000. Worth a sentence in the final report and a figure if there is room.

## Next

Seeds 1 and 2, with the rows held fixed so the training seed is the only thing that changes:
`sbatch scripts/run_rung.sh <model> <rung> <n> <seed> 0` (the fifth argument is the data seed). 16
runs, about 6 GPU-h. Until then every number here is single-seed.
