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

**One number to keep quiet about until seeds 1 and 2 run.** Llama's plain rung looks non-monotonic
(1.1 / 40.8 / 21.1), and its refusal-open share recovers from 29.6 to 66.1 at 5000 rows, which would
be interesting if real. But the three-seed range of that rung at n=1000 is 21.5 to 40.8, so 21.1 at
5000 sits at the bottom of the noise band for a single seed. The own-refusal rows are safe to state:
every gap there is far outside seed variance.

## Next

Seeds 1 and 2, with the rows held fixed so the training seed is the only thing that changes:
`sbatch scripts/run_rung.sh <model> <rung> <n> <seed> 0` (the fifth argument is the data seed). 16
runs, about 6 GPU-h. Until then every number here is single-seed.
