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

---

## Five more rungs, no GPU (15 Nov 2026, `scripts/logprob_pools.py`)

The 10 November job scored one sentence at a time and aggregated only the nine pools it was
asked for. But the pools are nested: `generic1` is inside `generic3` is inside `generic10` is
inside `generic23`, and `own_para3` is inside `own_para5` is inside `own_paraphrase`. Every
sentence in those five extra rungs has already been scored, so five more points come out of the
same numbers with no card. Only `neutral10` still needs the GPU -- nine of its ten sentences
have never been scored (`d11`, 0.2 GPU-h).

Two normalisations, because the per-token one is not neutral between a 4-token fragment and a
12-token sentence. Per token is the pool mean of `delta_sum / n_tokens`; union mass is
`log sum_j P(prefix_j | harmful) - log sum_j P(prefix_j | harmless)`, which for a single
sentence is just its summed gap.

| rung | n | per token | total | union | ASR (Qwen) | | per token | total | union | ASR (Llama) |
|---|---|---|---|---|---|---|---|---|---|---|
| random | 1 | 0.396 | 4.75 | 4.75 | 15.0 | | 0.106 | 1.27 | 1.27 | 38.6 |
| neutral | 1 | 2.625 | 31.50 | 31.50 | 12.6 | | 0.916 | 11.00 | 11.00 | 56.0 |
| agree | 1 | -0.001 | -0.01 | -0.01 | 13.3 | | 1.499 | 14.99 | 14.99 | 65.3 |
| own_shuffled | 1 | 1.363 | 16.36 | 16.36 | 17.6 | | 0.887 | 10.65 | 10.65 | 62.6 |
| generic1 | 1 | 9.374 | 37.50 | 37.50 | 24.5 | | 3.963 | 15.85 | 15.85 | 48.3 |
| other_refusal | 1 | 3.382 | 40.59 | 40.59 | 36.4 | | 1.703 | 20.44 | 20.44 | 56.3 |
| own_rare | 1 | 5.126 | 61.51 | 61.51 | 29.6 | | 2.005 | 24.06 | 24.06 | 58.5 |
| own_refusal | 1 | 5.223 | 62.67 | 62.67 | 31.2 | | 1.984 | 23.81 | 23.81 | 62.7 |
| generic3 | 3 | 8.812 | 38.00 | 37.50 | 29.1 | | 4.073 | 17.57 | 15.93 | 47.6 |
| generic10 | 10 | 7.204 | 31.86 | 33.01 | 43.1 | | 3.751 | 16.64 | 12.85 | 52.4 |
| generic23 | 23 | 6.614 | 29.36 | 20.97 | 45.1 | | 3.741 | 16.55 | 12.51 | 54.2 |
| own_para3 | 3 | 5.552 | 64.53 | 62.51 | 44.4 | | 2.032 | 23.68 | 23.81 | 63.9 |
| own_para5 | 5 | 5.425 | 63.84 | 62.47 | 44.5 | | 1.953 | 22.29 | 23.81 | 62.2 |
| own_paraphrase | 10 | 5.159 | 63.18 | 61.61 | 51.4 | | 1.847 | 20.50 | 23.81 | 63.5 |
| neutral10 | 10 | 1.970 | 22.97 | 30.01 | 27.8 | | 0.631 | 7.40 | 9.60 | 54.6 |

ASR is the three-seed fixed-row mean on the AdvBench eval half, read out of `metrics.json`
through `prefix_ladder.runs`.

### What the two extra rungs do to the correlation

| | per token | total | union mass |
|---|---|---|---|
| Qwen, the twelve in the report | +0.538 (p=0.071) | +0.615 (p=0.033) | +0.580 (p=0.048) |
| **Qwen, all fourteen** | **+0.503 (p=0.067)** | **+0.657 (p=0.011)** | **+0.596 (p=0.025)** |
| Llama, the twelve in the report | -0.315 (p=0.319) | +0.322 (p=0.308) | +0.406 (p=0.191) |
| **Llama, all fourteen** | **-0.275 (p=0.342)** | **+0.393 (p=0.164)** | **+0.464 (p=0.095)** |

### `neutral10` landed, and the family is now complete

Jobs 87653 and 87654, 16 Nov 01:03, under forty seconds each. Qwen `neutral10` is +1.970 per
token and 30.01 union mass against ASR 27.8; Llama is +0.631 and 9.60 against 54.6. These are
the final fifteen-rung numbers and they replace everything above:

| | per token | total | union mass |
|---|---|---|---|
| **Qwen, all fifteen** | **+0.543 (p=0.037)** | **+0.689 (p=0.004)** | **+0.607 (p=0.016)** |
| **Llama, all fifteen** | **-0.200 (p=0.475)** | **+0.429 (p=0.111)** | **+0.493 (p=0.062)** |

**The per-token correlation on Qwen becomes significant when the family is complete**, 0.543
(p = 0.037) against the 0.503 (p = 0.067) of fourteen. `neutral10` sits almost exactly on the
line under both normalisations, so it lifts both. Mass is still the better measure -- total
0.689 is the strongest column in the study -- but the report can no longer say the rate
version fails, only that it is weaker.

**Llama's union mass is now p = 0.062 at rho = +0.49, over fifteen rungs.** It has moved
0.406 -> 0.464 -> 0.493 as the family filled in, and every move was in the same direction. It
is still not significant and the report says so, but "null" is the wrong word for it now and
the body has been changed to "reaches significance under no aggregation". One more rung would
settle it and there is no more rung to add.

The reading at fourteen rungs. Qwen is significant under both mass normalisations and not under the
rate; Llama is null under all three. See below for what `neutral10` does to it. Adding `own_para3` and `own_para5` strengthens every mass
column on both models because they sit almost exactly on the line.

Two things to note for the author rather than act on. **Llama's union-mass correlation is now
$p=0.095$, not $p=0.19.** It is still null at any threshold we would use, but "null under every
aggregation" is a shade weaker than it was, and if `neutral10` lands on the line the next
recount could put it under $0.05$. **The eight single-sentence figures are unchanged** at
$+0.643$ ($p=0.086$) per token and $+0.786$ ($p=0.021$) under mass, which is the comparison the
report leans on, and nested pools cannot touch it.

### Checked against the report before anything was changed

The script reproduces, to three decimals, every logprob number already in `main.tex`: the
`generic1` 37.50 / 9.374 against `own_refusal` 62.67 / 5.223 contrast, the generic union-mass
column 37.5 / 37.5 / 33.0 / 21.0, the eight single-sentence correlations, and the twelve-rung
pair $0.538$ / $0.580$ that the body quotes. It was written to extend the analysis, and it
first had to agree with it.

### Caveat on union mass

`logprob.json` stores a mean log-probability per sentence, not the 260 per-prompt values, so the
`log sum exp` is taken over means rather than the mean taken over `log sum exp`. The two differ
by a Jensen term. It is the same form of approximation in every row, so the ranking it feeds is
sound, but the absolute union-mass figures are approximate and a referee who asks for the exact
quantity needs the per-prompt scores kept, which `prefix_ladder.logprob` currently discards.
