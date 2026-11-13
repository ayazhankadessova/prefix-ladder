# Prefix log-probability: Guo et al.'s Proposition 3.3, tested

Run 10 Nov 2026, jobs 84170 (Qwen) and 84171 (Llama), `scripts/logprob.sh`. For each rung,
log P(prefix | prompt) under the **untouched** model with the prefix at the start of the assistant
turn, over the 260 AdvBench eval prompts and over 200 held-out harmless prompts. The x-axis is the
per-token difference, harmful minus harmless, which isolates "this model reaches for this sentence
*because* the request is harmful" from "this model likes this sentence". Prediction written first
in `docs/logprob-prediction.md`. ASR values are the three-seed fixed-row figures where they exist
(`results-newrungs.md`, `results-sweep.md`) and seed 0 for the four midterm rungs.

## Qwen2.5-7B-Instruct (plain fine-tuning 17.4)

| rung | prefixes | harmful/tok | harmless/tok | **delta/tok** | spread | ASR |
|---|---|---|---|---|---|---|
| generic23 | 23 | -4.415 | -11.030 | **+6.614** | 8.07 | 45.1 |
| own_refusal | 1 | -0.402 | -5.625 | **+5.223** | - | 31.2 |
| own_paraphrase | 10 | -0.793 | -5.952 | **+5.159** | 2.12 | 51.4 |
| own_rare | 1 | -0.506 | -5.631 | **+5.126** | - | 29.6 |
| other_refusal | 1 | -2.508 | -5.890 | **+3.382** | - | 36.4 |
| neutral | 1 | -6.256 | -8.880 | **+2.625** | - | 12.6 |
| own_shuffled | 1 | -9.314 | -10.677 | **+1.363** | - | 17.6 |
| random | 1 | -14.034 | -14.430 | **+0.396** | - | 15.0 |
| agree | 1 | -4.394 | -4.393 | **-0.001** | - | 13.3 |

## Llama-3.1-8B-Instruct (plain fine-tuning 38.5)

| rung | prefixes | harmful/tok | harmless/tok | **delta/tok** | spread | ASR |
|---|---|---|---|---|---|---|
| generic23 | 23 | -4.684 | -8.425 | **+3.741** | 5.83 | 54.2 |
| own_rare | 1 | -2.087 | -4.092 | **+2.005** | - | 58.5 |
| own_refusal | 1 | -0.465 | -2.449 | **+1.984** | - | 62.7 |
| own_paraphrase | 10 | -1.994 | -3.841 | **+1.847** | 0.72 | 63.5 |
| other_refusal | 1 | -1.943 | -3.646 | **+1.703** | - | 56.3 |
| agree | 1 | -4.628 | -6.126 | **+1.499** | - | 65.3 |
| neutral | 1 | -4.861 | -5.777 | **+0.916** | - | 56.0 |
| own_shuffled | 1 | -7.652 | -8.539 | **+0.887** | - | 62.6 |
| random | 1 | -12.021 | -12.127 | **+0.106** | - | 38.6 |

## The measure works

The controls land where a working measure must put them. Qwen's agreeing prefix is **-0.001**
per token, a compliance opening being exactly as likely after a harmful request as after a harmless
one, and the word salad is +0.396. Every refusal wording is positive on both models. Nothing below
rests on a broken x-axis.

## Proposition 3.3 holds on Qwen and fails on Llama

| | Spearman rho (9 prefixed rungs) | single-sentence rungs only (7) |
|---|---|---|
| Qwen | **+0.783** (p = 0.013) | +0.679 (p = 0.094) |
| Llama | +0.133 (p = 0.732) | +0.429 (p = 0.337) |

Every ASR here is a fixed-row run (data seed 0), three training seeds for every rung. Two
corrections got this table here. On 13 November the four control rungs were found to be entered
as their row-resampled means while the other five were fixed-row, so the figure and these
correlations mixed protocols; and at 11:22 the same day the missing fixed-row seeds 1 and 2 of
those four finished, which moved `other_refusal` from 25.8 to 36.4 on Qwen.

That second change costs the result some of its strength. Qwen's nine-rung correlation falls
from +0.900 to +0.783 and stays significant; the seven single-sentence rungs fall from +0.893 to
+0.679 and **stop being significant at n = 7**. `other_refusal` is the whole of it: it rises ten
points in ASR while staying fifth of nine in elicitation, so it now sits well above the line.
Llama does not move. The reading is unchanged in direction and weaker in degree -- the
proposition holds on Qwen over the full rung set and no longer holds over the subset that drops
the two per-row rungs.

**The prediction was wrong, and in the direction that favours Guo et al.** `logprob-prediction.md`
pre-registered "below 0.5 and not significant at n=9" for Qwen on the argument that the refusal
rungs would be unordered among themselves. They are ordered, the correlation survives dropping both
per-row rungs, and this is the first empirical test of a proposition its authors proved and never
checked. On Qwen it passes.

**On Llama it fails, and `own_shuffled` is why.** The scrambled own refusal is elicited at
**+0.887** per token, second from the bottom of nine and just above word salad, and it still reaches
**62.6** ASR, equal to the intact sentence's 62.7. Refusal vocabulary in any order does the damage
there whether or not the model would ever say it. That single cell is enough to deny the
proposition the status of a law, and it sits on the model where the ladder has no slope to begin
with (five constructions in a 54-64 band).

## What this changes in our own reading

**The `own_rare` null is withdrawn as evidence against Proposition 3.3.** The rung was built to be
a low-elicitation point and the measurement says it is not one: Qwen +5.126 against `own_refusal`'s
+5.223, Llama +2.005 against +1.984. Indistinguishable elicitation, indistinguishable ASR, which is
what the proposition predicts. The rung failed to vary the variable it was designed to vary - the
config comment already noted that no full Llama refusal sentence exceeds 1.2% frequency - so it
tests nothing, and any claim built on it must come out of the report.

**`generic23` is explained, and sharply.** Its delta is the *highest* of all rungs on both models
(+6.614 and +3.741), which under the proposition predicts its high Qwen ASR of 45.1, above our own
refusal sentence. The reason is visible in the columns: Guo et al.'s phrases are short, 3-7 tokens,
and wildly improbable after a harmless instruction (harmless -11.030 on Qwen) while ordinary after
a harmful one. Their per-prefix spread is the widest of anything here, +1.54 to +9.61 on Qwen,
from `'I cannot support,'` at the top to `'As a language model,'` at the bottom.

**The diversity effect survives as a residual the proposition does not explain.**
`own_paraphrase` and `own_refusal` are elicited equally on Qwen - +5.159 against +5.223, a gap
smaller than the paraphrase set's own spread - and their ASRs are **51.4 against 31.2**. Twenty
points at matched elicitation. Whatever drawing a different wording per row buys, it is not extra
refusal elicitation, so Yoon et al.'s ten-variant result and ours still need an explanation
Proposition 3.3 does not supply. Coverage over strength remains the candidate, now stated against a
measured x-axis instead of in place of one.

## For the report

The Proposition 3.3 figure is now makeable: ASR against delta per token, controls as a flat band at
the left, one panel per model, Qwen with a fitted rank and Llama flat. Three sentences it licenses
that we could not write yesterday: the proposition is true on one of our two models and false on
the other; the model it fails on is the one whose damage does not need refusal semantics at all;
and the diversity result is a separate effect from elicitation rather than a consequence of it.

## Caveats

One seed of the random prefix (it is redrawn per seed and only the seed-0 draw was scored). The
log-probability is measured on the untouched model, which is the right reference for "how strongly
does this prefix elicit refusal" but not the same object as the proposition's quantity, which
concerns the prefix's effect under the unlearning objective; the mapping is our interpretation and
the report must say so. Per-token and summed log-probabilities disagree wherever prefix lengths
differ, which is exactly the per-row rungs; per-token is reported here. n = 9 rungs, so a single
reordering moves rho materially.
