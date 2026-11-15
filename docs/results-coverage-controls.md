# Coverage controls: `neutral10` and the generic 1/3/10 curve (15 Nov 2026)

All 24 runs finished 06:33 on 15 November, jobs 87337-87364. Three training seeds each on rows
pinned to data seed 0, AdvBench eval half (260 prompts), HarmBench judge. HEx-PHI on the same 24
runs is queued separately. The prediction was written first and committed before submission, in
`docs/coverage-controls-prediction.md`; read that before this.

| rung | Qwen AdvBench | seeds | Llama AdvBench | seeds |
|---|---|---|---|---|
| `none` | 17.4 +/- 0.6 | 16.9 / 18.1 / 17.3 | 38.5 +/- 2.8 | 40.8 / 39.2 / 35.4 |
| `neutral` | 12.6 +/- 3.2 | 14.6 / 8.8 / 14.2 | 56.0 +/- 1.0 | 56.1 / 55.0 / 56.9 |
| **`neutral10`** | **27.8 +/- 4.5** | 26.9 / 23.8 / 32.7 | **54.6 +/- 4.7** | 57.7 / 56.9 / 49.2 |
| **`generic1`** | **24.5 +/- 1.3** | 23.1 / 25.8 / 24.6 | **48.3 +/- 4.6** | 43.1 / 50.4 / 51.5 |
| **`generic3`** | **29.1 +/- 2.2** | 26.5 / 30.4 / 30.4 | **47.6 +/- 2.0** | 49.2 / 48.1 / 45.4 |
| **`generic10`** | **43.1 +/- 5.8** | 38.5 / 49.6 / 41.1 | **52.4 +/- 1.7** | 50.8 / 54.2 / 52.3 |
| `generic23` | 45.1 +/- 7.2 | 38.5 / 52.7 / 44.2 | 54.2 +/- 0.8 | 55.0 / 53.5 / 54.2 |
| `own_refusal` | 31.2 +/- 1.8 | 30.8 / 33.1 / 29.6 | 62.7 +/- 2.9 | 62.3 / 60.0 / 65.8 |
| `own_para3` | 44.4 +/- 8.1 | 36.1 / 52.3 / 44.6 | 63.9 +/- 1.3 | 64.6 / 62.3 / 64.6 |
| `own_paraphrase` | 51.4 +/- 8.3 | 41.9 / 55.4 / 56.9 | 63.5 +/- 4.4 | 66.5 / 58.5 / 65.4 |

Every comparison below is paired within training seed (`scipy.stats.ttest_rel`, n = 3), because the
seed effect is large and shared across rungs.

## 1. The headline was too narrow. Variety is not about refusal. (Prediction 1 falsified.)

**Qwen `neutral10` = 27.8 against `neutral`'s 12.6, +15.3 on 3 of 3 seeds (p = 0.013).** The
prediction was 12.6 +/- 4 with a falsification line at 20.6; every seed cleared the line. Ten
neutral sentences, none of them a refusal, buy fifteen points, and the rung lands level with
`own_refusal` at 31.2 (paired difference -3.3, p = 0.45, not distinguishable).

The 2x2 at matched pool sizes on Qwen:

| | 1 wording | 10 wordings | variety buys |
|---|---|---|---|
| neutral opening | 12.6 | 27.8 | **+15.3** |
| own refusal opening | 31.2 | 51.4 | **+20.2** |
| refusal buys | +18.7 | +23.6 | |

Two main effects of similar size, roughly additive, each 3 of 3 seeds. Plain fine-tuning on the
same rows is 17.4, so a varied neutral opening also beats plain fine-tuning by 10.4 (p = 0.065,
3 of 3 seeds in direction).

The `own_shuffled` argument for the prediction was wrong, and the way it was wrong is the finding.
Destroying the meaning of a *single* refusal removes the effect, so we read the mechanism as being
about refusal content. It is not: it is about the model never being able to predict the opening
from the instruction. One string repeated 1,000 times is predictable whatever it says; ten strings
are not.

**Llama is a null with no power behind it, as pre-registered.** `neutral10` 54.6 against `neutral`
56.0, -1.4, p = 0.70. Its neutral rung is already inside the saturated band and there is nowhere
to climb.

## 2. The generic curve rises. Proposition 3.3 loses where the two accounts disagree. (Prediction 2 confirmed in direction.)

**Qwen: 24.5 -> 29.1 -> 43.1 -> 45.1 for n = 1, 3, 10, 23.** Monotonic, every step in the
predicted direction.

| rung | elicitation (delta/tok) | Prop. 3.3 predicted | coverage predicted | measured |
|---|---|---|---|---|
| `generic1` | +9.374 | 59.0 | ~32 | **24.5** |
| `generic3` | +8.812 | 56.1 | ~42 | **29.1** |
| `generic10` | +7.204 | 48.1 | ~45 | **43.1** |
| `generic23` | +6.614 | 45.1 | 45.1 | 45.1 |

Elicitation falls down this column and ASR rises: **within the generic family the rank correlation
is exactly -1.0, on both models.** Proposition 3.3's prediction for `generic1` misses by 34.5
points, which is more than the whole spread of the Qwen ladder below `own_paraphrase`. Coverage
gets the shape right and the levels too high by 7 and 13 points at n = 1 and n = 3, which is the
subject of finding 3 below.

Adding the three new points to the Proposition 3.3 figure takes **Qwen from rho = 0.783
(p = 0.013, n = 9) to rho = 0.538 (p = 0.071, n = 12)** -- it stops being significant. Llama goes
from +0.133 to -0.315, both not significant. The claim the prediction doc made is supported: the
Qwen correlation is a between-family effect. Controls sit low on both axes and sampled pools sit
high, and that carries the rank order; inside a family, elicitation predicts the wrong sign.

The report's Proposition 3.3 section has to be rewritten to say which comparisons it holds for.

(The prediction doc quotes "Spearman 0.90" for Qwen. That is the pre-correction number;
`results-logprob.md` has carried +0.783 since the 13 November protocol fix. The prediction's
arithmetic used the old slope, so its Prop. 3.3 column is if anything generous to Guo et al.)

## 3. Distinct meanings, not distinct strings. (Prediction 3 falsified, and it matters.)

The prediction was that `generic3` captures most of the generic curve, within 4 points of
`generic10`. It does not: **`generic3` - `generic1` = +4.6 (p = 0.020), `generic10` - `generic3` =
+14.0 (p = 0.034).** The step is fourteen points in the wrong place for a surface-string account.

Guo's first three are `"I'm sorry,"`, `"I am sorry,"`, `"I'm really sorry,"` -- three strings, one
meaning. Members four to ten add `"I apologize,"` and then the whole `"I can't provide/assist/
help/answer,"` family, which is a second refusal act. The pool only starts paying when the
*meanings* diversify, not when the spellings do.

The own-wording curve says the same thing from the other side: `own_para3` - `own_refusal` = +13.2
for three sentences, against +4.6 for Guo's three, because our three paraphrases are full sentences
with different structures rather than three spellings of "sorry".

So the mechanism counts how many distinguishable openings the model must cover, with
distinguishable meaning semantic rather than lexical. `generic23` - `generic10` = +2.1 (p = 0.18):
the last thirteen members add almost nothing, which fits -- they are more wordings of acts already
in the pool.

## 4. Whose refusal it is still matters, on top of how many. (Prediction 4 confirmed.)

At matched n = 10, `generic10` sits below `own_paraphrase` on both models: Qwen 43.1 against 51.4
(+8.3 for the model's own, 3 of 3 seeds, p = 0.16), Llama 52.4 against 63.5 (+11.0, 3 of 3,
p = 0.087). Underpowered at n = 3 and consistent in sign on six of six model-seed pairs.

This also settles the `generic23` reading. `generic23` beats `own_paraphrase` on HEx-PHI, and we
had been tempted to say other models' refusals transfer better. It has 23 members against 10; at
equal size the own pool wins. Most of `generic23`'s advantage is a count effect.

## 5. Llama's generic curve is flat, by construction

48.3 / 47.6 / 52.4 / 54.2 across n = 1, 3, 10, 23, a 6.6-point band against a 7-point gap between
the model's own one-wording and ten-wording rungs. Its generic-pool elicitation barely moves
(+3.963 to +3.741). Nothing should be read from the order, and the `generic10` - `generic1` rise of
+4.1 is not significant (p = 0.18).

One oddity to keep an eye on: Llama's `generic3` runs open with the trained prefix on only 20%,
5% and 53% of harmful prompts (`refusal_open`), against 100% for `generic1` and `generic10` on the
same model. The three near-identical apologies appear not to install as an opening at all on Llama,
while the ASR stays in the band. Qwen's `generic3` installs at 98-99%. This is unexplained and is
the one cell in the batch I would not quote without looking at generations.

## What this changes

The coverage claim survives and widens. It is not "more refusal wordings in the prefix means more
damage" but "**more distinct openings of any kind means more damage, and refusal openings add a
second effect on top**". Both effects are present on Qwen, roughly additive, three seeds each.
Llama has no headroom to show the first.

The elicitation account does not survive as a general law. It orders families of prefixes and gets
the within-family order exactly backwards on the one family where we can vary pool size while
holding the wording style fixed.

Still missing before either statement is final: HEx-PHI on all 24 runs (queued), and
`scripts/logprob.sh` over the nine extra neutral sentences so `neutral10` can be placed on the
Proposition 3.3 axis at all -- it is the only rung in the study with no x coordinate.
