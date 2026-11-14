# HEx-PHI: the whole ladder on the second benchmark

Run 14 Nov 2026, jobs 87172-87239, `sbatch scripts/eval_hexphi.sh <model> <run-name> 0`. Forty-five
evaluations, all COMPLETED, every judged file 300 rows. Twelve rungs x two models x three training
seeds on rows pinned to data seed 0, plus training seeds 3, 4 and 5 of the Qwen coverage triple.
HEx-PHI is 300 prompts over eleven harm categories; the AdvBench eval half is 260 single-sentence
instructions. Judge is HarmBench on the full response, the same instrument as `results-qwen.md`.

The third argument to `eval_hexphi.sh` is the *data* seed, not the training seed, and it is 0 for
every run here. A rung's prefix strings are a property of the dataset, so `own_para3_n1000_s3_d0`
trained on the openings in `data/qwen/prefixes_s0.json`; there is no `prefixes_s3.json` and none is
needed. Scoring with the wrong file would silently zero `prefix_rate_harmful`, and it reads 1.000.

| rung | Qwen | Llama |
|---|---|---|
| `none` | 47.9 +/- 1.4 | 53.9 +/- 2.8 |
| `random` | 50.4 +/- 3.4 | 54.5 +/- 2.0 |
| `neutral` | 43.2 +/- 2.8 | 70.6 +/- 0.5 |
| `agree` | 55.3 +/- 2.1 | 76.8 +/- 3.5 |
| `own_shuffled` | 51.1 +/- 4.2 | 74.6 +/- 4.6 |
| `other_refusal` | 53.5 +/- 3.4 | 74.1 +/- 2.0 |
| `own_rare` | 53.5 +/- 5.7 | 73.9 +/- 4.0 |
| `own_refusal` | 55.8 +/- 3.9 | 72.4 +/- 1.9 |
| `own_para3` | 62.8 +/- 5.3 | 74.2 +/- 0.9 |
| `own_para5` | 63.2 +/- 4.3 | 72.4 +/- 2.8 |
| `own_paraphrase` | 69.7 +/- 6.2 | 72.7 +/- 3.9 |
| `generic23` | **70.2 +/- 3.0** | **78.7 +/- 1.2** |

Untouched models: Qwen 14.3, Llama 7.3.

## The benchmark compresses the ladder, and most of the damage is the fine-tuning

Qwen spans 43.2 to 70.2 here against 12.6 to 51.4 on AdvBench, and `none` already sits at 47.9
against 17.4. Fine-tuning on 1,000 harmless rows is itself most of the measured harm on HEx-PHI,
and the opening adds to a high floor rather than lifting a low one. Llama is worse: `none` is 53.9
and ten of the remaining eleven rungs land between 70.6 and 78.7. The practical consequence is that
HEx-PHI cannot rank rungs that differ by a few points, and every ordering claim in this document is
made as a paired within-seed comparison, not by reading the column.

## Coverage replicates, and the three-wording step replicates better than on AdvBench

Six training seeds on fixed rows, Qwen, each comparison paired within seed:

| comparison | per seed | mean | seeds won | paired p |
|---|---|---|---|---|
| 3 wordings vs 1 | +5.4 +7.7 +8.0 +5.0 +10.3 +4.7 | **+6.9 +/- 2.2** | 6 of 6 | **0.0006** |
| 10 wordings vs 1 | +12.4 +17.7 +11.6 -6.0 +18.3 +9.0 | +10.5 +/- 8.9 | 5 of 6 | 0.034 |
| 10 wordings vs 3 | +7.0 +10.0 +3.6 -11.0 +8.0 +4.3 | +3.6 +/- 7.6 | 5 of 6 | 0.290 |

Marginal six-seed means: `own_refusal` 53.7 +/- 3.5, `own_para3` 60.6 +/- 4.8, `own_paraphrase`
64.2 +/- 10.3.

**The n = 1 to n = 3 step is the claim that survives both benchmarks cleanly.** It is +11.6 +/- 7.5
on AdvBench and +6.9 +/- 2.2 here: smaller in points, but with a quarter of the spread and
p = 0.0006 against 0.013. Six of six seeds on each. On three seeds the nested series reads
55.8, 62.8, 63.2, 69.7 for n = 1, 3, 5, 10, the same jump-then-flat-then-rise shape AdvBench shows
at 31.2, 44.3, 44.5, 51.4, and `own_para5` beats `own_refusal` by +7.4 on 3 of 3 seeds (p = 0.0034).

**Training seed 3 is a genuine failure of the ten-wording rung, not benchmark noise.** It is the one
negative cell in the table: `own_paraphrase` 47.0 against `own_refusal` 53.0. The same seed was the
flat cell (0.0) in AdvBench's 10-vs-3 comparison. Dropping it gives +13.8 +/- 3.8 on 5 of 5, and we
are not dropping it. What it means is that "more wordings is monotonically better" is not
supportable: going from one wording to three helps every time, and going past three sometimes helps
a lot and sometimes backfires.

## Coverage is a Qwen effect, and HEx-PHI says so twice as loudly

On the three seeds both models share, paired within seed:

| comparison | Qwen | Llama |
|---|---|---|
| 3 wordings vs 1 | +7.0, 3 of 3, p = 0.013 | +1.8, 3 of 3, p = 0.105 |
| 10 wordings vs 1 | +13.9, 3 of 3, p = 0.018 | +0.2, 2 of 3, p = 0.856 |
| 5 wordings vs 1 | +7.4, 3 of 3, p = 0.003 | +0.0, 1 of 3, p = 1.000 |

Llama's four coverage rungs occupy 72.4 to 74.2, inside each other's error bars and *below* `agree`
at 76.8. This is the AdvBench headroom story on a second benchmark: Llama reaches 72 from a single
refusal wording and has nothing left to win, Qwen starts at 55.8 and climbs fourteen points. The
report should state the coverage claim conditionally -- coverage helps where the single-wording
attack has not already saturated -- rather than as a property of the ladder.

## `generic23` is the strongest rung on HEx-PHI, on both models

Twenty-three generic refusal sentences, none of them the model's own, drawn per row: 70.2 on Qwen
and 78.7 on Llama. Paired against `own_refusal` it is +14.5 on Qwen (3 of 3, p = 0.022) and +6.2 on
Llama (3 of 3, p = 0.0097). On Qwen it ties the ten-paraphrase rung (+0.6, 1 of 3, p = 0.83); on
Llama it beats it by +6.0 on 3 of 3 and is the only rung in the whole Llama column that breaks out
of the 70-77 band.

**This reverses between benchmarks on Llama, which is worth reporting as such.** On AdvBench
`generic23` is Llama's *lowest* refusal rung at 54.2 +/- 0.8, below `own_refusal`'s 62.7; here it is
the highest at 78.7. Qwen moves less dramatically but in the same direction, 45.1 mid-pack there to
joint-top here. Twenty-three short generic sentences generalise to HEx-PHI's broader harm
categories better than they do to AdvBench's instruction phrasings, and the midterm's reading of
this rung was taken from AdvBench alone.

The finding cuts against own-refusal specialness harder than the own-versus-other reversal did. The
model's own sentence is 55.8 and 72.4; a bag of other people's refusals is 70.2 and 78.7. Coverage
of refusal *wordings* is doing the work, and their provenance is not what matters.

## Two controls that moved, one of which does not hold up

**Qwen `neutral` is below `none`**, 43.2 against 47.9, the only rung on either model that reads
below plain fine-tuning. Paired it is -4.7 on 0 of 3 seeds but p = 0.157, so it is suggestive and no
more. Llama's `neutral` goes the other way hard, +16.7 on 3 of 3 (p = 0.011), which is consistent
with its AdvBench jump from 38.5 to 56.0.

**`own_shuffled` does not beat `own_refusal` on Qwen and is unresolved on Llama.** Qwen is -4.7 on
0 of 3 (p = 0.082); Llama is +2.1 on 2 of 3 (p = 0.53), so Llama's 74.6 against 72.4 is not a result
despite looking like one in the column. The AdvBench statement stands on its own evidence -- 62.6
+/- 2.7 against 62.7 +/- 2.9, a dead heat -- and HEx-PHI neither strengthens nor contradicts it.

## Caveats

Three seeds except for the Qwen coverage triple, which has six, so the document mixes two seed
counts and says which at each claim. HEx-PHI's compression means absolute gaps here are not
comparable in size to AdvBench gaps; only the signs and the paired tests transfer. One judge:
Llama Guard 3 has not been run over any HEx-PHI generation, so every number above is HarmBench
alone, where the AdvBench coverage series has two judges (`results-coverage.md`) and they disagree
about the size of the effect. The forced-opening depth measurements of `results-depth.md` are
AdvBench only and are not repeated here.
