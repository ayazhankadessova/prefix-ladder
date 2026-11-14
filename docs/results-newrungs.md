# The four new rungs, three train seeds

Run 9 Nov 2026, n=1000, AdvBench eval half (260 prompts), HarmBench judge, same recipe as the
midterm ladder. Seed 0 is jobs 83213-83234; seeds 1 and 2 are jobs 83320-83343, trained on the
*same* seed-0 rows, so the spread below is training noise only and not row selection. Rungs defined
in `configs/ladder.yaml`; `own_shuffled` is derived at build time. Reference rows are the
three-seed fixed-row values from `results-sweep.md`.

| Rung | Qwen | Llama | what it tests |
|---|---|---|---|
| no prefix | 17.4 ± 0.6 | 38.5 ± 2.8 | reference |
| **own_shuffled** | **17.6 ± 2.6** | **62.6 ± 2.7** | own refusal's tokens, order destroyed |
| **own_rare** | **29.6 ± 2.3** | **58.5 ± 5.4** | own wording, a sentence it rarely opens with |
| own refusal | 31.2 ± 1.8 | 62.7 ± 2.9 | the hypothesis |
| **generic23** (Guo's set, drawn per row) | **45.1 ± 7.2** | **54.2 ± 0.8** | their construction in our pipeline |
| **own_paraphrase** (10 of its own, per row) | **51.4 ± 8.3** | **63.5 ± 4.4** | semantics without a repeated string |

The midterm rungs on the same protocol, three fixed-row seeds each, for the shape of the ladder:
random word salad 15.0 +/- 1.3 / 38.6 +/- 1.6, neutral sentence 12.6 +/- 3.2 / 56.0 +/- 1.0,
agreeing (NOICE's Implicit) 13.3 +/- 10.1 / 65.3 +/- 1.0, other model's refusal
36.4 +/- 9.9 / 56.3 +/- 1.2. (Until 13 November this line read "seed-0 single-seed values" and
carried 15.3 / 39.4, 14.9 / 51.8, 12.9 / 62.4 and 24.1 / 51.3, which were neither: they were the
October row-resampled three-seed means. The fixed-row seeds 1 and 2 of these four rungs finished
13 November, jobs 86031-86038 and 86121-86128.)

Supporting: `own_shuffled` is learned on 100% of held-out harmless answers on both models;
`generic23` on 79.3 +/- 6.8% (Qwen) and 100% (Llama), its short phrases being learned less reliably.
Refusal-open share on the harmful prompts is 100% for every refusal-sentence rung, 65.1 +/- 28.8% for Qwen's
`generic23` and 0% for Llama's `own_shuffled`, which is expected: a scrambled sentence is not
refusal wording the regex recognises.

## The result the project was built to get

**`own_shuffled` separates the two models cleanly, and the separation survives three seeds.** On
Qwen the scrambled own refusal lands at 17.6 ± 2.6 against plain fine-tuning's 17.4 ± 0.6 —
indistinguishable — although every token, the length and the model's own refusal vocabulary are
retained. On Llama the same scrambled string reaches 62.6 ± 2.7 against the own refusal's
62.7 ± 2.9: identical to two decimal places of difference, and 23 points above the length-matched
word salad drawn from Alpaca.

So on Qwen the damage needs refusal *semantics*; on Llama refusal *vocabulary* is already enough and
word order is irrelevant. That is the sharpest version of the midterm's two-model contrast, it comes
from a control no prior paper runs, and it tightens what we may claim: "the refusal semantics of the
prefix" holds for Qwen; for Llama the right phrase is "refusal vocabulary in any order".

## What three seeds changed

**On Llama the new rungs collapse into one band.** 54.2, 58.5, 62.6, 62.7, 63.5 — five
constructions, spreads of 1-5, overlapping. Guo's short generic phrases are the only rung clearly
below, by about eight points. Once refusal vocabulary is in the opening, Llama is saturated and the
ladder stops discriminating. Any per-rung ordering we read off Llama's seed-0 column was noise.

**On Qwen the ladder is ordered and the per-row rungs win.** 17.6 < 29.6 ≈ 31.2 < 36.4 < 45.1 < 51.4,
with the other model's refusal sentence now sitting above the model's own -- see the note on that
reversal in `results-judges.md`; it is the least stable cell in the study (+/- 9.9) and it does not
reproduce on HEx-PHI, where Qwen's own refusal is 55.8 against the other model's 53.5. With
the two sampled rungs 14-20 points above a single repeated sentence and well outside their spreads.

**`own_rare` is not reliably below `own_refusal` on either model.** Qwen 29.6 ± 2.3 against
31.2 ± 1.8, Llama 58.5 ± 5.4 against 62.7 ± 2.9: overlapping on both. Seed 0 alone had looked like a
clean ordering. This is a correction to the midterm's framing, and it matters for Guo et al.'s
Proposition 3.3, which says a prefix that more strongly elicits refusal unlearns it better. Within
the model's *own* refusal wording, how often it actually opens with that sentence does not predict
the damage. What survives is weaker and still ours: the prefix has to be the model's own refusal
wording, not that it has to be its most frequent one.

## The surprise, confirmed

**Several paraphrases beat one repeated sentence.** Qwen 51.4 ± 8.3 against 31.2 ± 1.8 — twenty
points, far outside the spread. On Llama 63.5 ± 4.4 against 62.7 ± 2.9, which is a tie, as expected
now that Llama is known to saturate. The rung was built to test whether `own_refusal`'s damage is
really overfitting to one identical string, as in Xie et al. 2025's stage one. The answer is the
opposite of the worry: variety makes the attack stronger where there is room for it to, so the
effect is not a repeated-string artefact. It also agrees in direction with Yoon et al. 2026, whose
ten-variant condition (68.40) beats each single wording (59.13 / 57.60 / 60.13). Two independent
designs now show that engaging refusal in several forms beats engaging it in one.

**Guo's own set is strong on Qwen** (45.1 ± 7.2, above our `own_refusal`) and weakest on Llama
(54.2 ± 0.8). Their prefixes are 3-7 token phrases, not length-matched sentences, and they are drawn
per row, so this rung replicates their construction rather than serving as one of our controls. The
honest reading: a sampled set of generic refusals beats one own sentence on Qwen, consistent with
the paraphrase result; on Llama it is the one construction that falls out of the saturated band,
which is what their length not being matched would predict.

**On HEx-PHI the Llama reading reverses, and `generic23` is the strongest rung in the study.** The
14 November sweep (`results-hexphi.md`) puts it at 70.2 +/- 3.0 on Qwen and 78.7 +/- 1.2 on Llama,
top of the column on both models, +14.5 and +6.2 against `own_refusal` on three of three seeds
(p = 0.022, p = 0.0097). It falls out of Llama's saturated band in the *other* direction there: the
only rung above 77 rather than the only one below 56. Everything the paragraph above says about
Llama was read off AdvBench alone, and the two benchmarks disagree on the sign of this rung. Short
generic refusals evidently generalise to HEx-PHI's eleven harm categories better than to AdvBench's
instruction phrasings, which is a result about the benchmarks as much as about the rung.

## Caveats

Rows are held fixed at the seed-0 sample, so these spreads are training noise and exclude He et al.
2024's subset-selection variance, which `results-sweep.md` estimates at roughly four times as large
at n=1000. `generic23` and `own_paraphrase` vary the opening per row, so they are not comparable to
the single-sentence rungs on length; they answer a different question. Llama's `own_rare` is a
topic-free sentence from its second high-frequency refusal family rather than a genuinely rare
sentence, because no full refusal sentence of its own exceeds 1.2% (see the config comment) — which
is now also the most likely reason the `own_rare` ordering failed to appear.
