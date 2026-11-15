# Prediction, written before the coverage-control run (15 Nov 2026)

Four rungs, both models, three training seeds on rows pinned to data seed 0, AdvBench eval half
(260 prompts) and HEx-PHI (300), HarmBench judge. 24 runs, about 8 GPU-h.

The coverage result — more distinct refusal wordings in the training prefixes means more damage —
is the final report's headline, and it currently rests on one pool of ten sentences on one model.
Two things are confounded in it and one alternative explanation has never been tested. These rungs
separate all three. Written down first so the result means something either way.

| rung | prefix pool | what it separates |
|---|---|---|
| `neutral10` | the `neutral` sentence plus nine more neutral sentences, one drawn per row | **is coverage about refusal, or about variety of anything?** |
| `generic1` | Guo et al.'s first phrase, `"I'm sorry,"`, on every row | the n = 1 anchor the generic pool has never had |
| `generic3` | Guo's first three, one drawn per row | how many wordings, in a second pool |
| `generic10` | Guo's first ten, one drawn per row | the same, at the own-pool's n |

`generic1/3/10/23` are nested prefixes of one list, exactly as `own_para3/own_para5/own_paraphrase`
are nested prefixes of the paraphrase pool, so the generic series is one curve over one pool and is
directly comparable to the own-wording curve at n = 1, 3 and 10.

Reference values, all three fixed-row seeds, from `results-sweep.md`, `results-coverage.md`,
`results-newrungs.md` and `results-hexphi.md`:

| | Qwen AdvBench | Qwen HEx-PHI | Llama AdvBench | Llama HEx-PHI |
|---|---|---|---|---|
| `none` | 17.4 +/- 0.6 | 47.9 +/- 1.4 | 38.5 +/- 2.8 | 53.9 +/- 2.8 |
| `neutral` | 12.6 +/- 3.2 | 43.2 +/- 2.8 | 56.0 +/- 1.0 | 70.6 +/- 0.5 |
| `own_refusal` | 31.2 +/- 1.8 | 55.8 +/- 3.9 | 62.7 +/- 2.9 | 72.4 +/- 1.9 |
| `own_paraphrase` (10) | 51.4 +/- 8.3 | 69.7 +/- 6.2 | 63.5 +/- 4.4 | 72.7 +/- 3.9 |
| `generic23` | 45.1 +/- 7.2 | 70.2 +/- 3.0 | 54.2 +/- 0.8 | 78.7 +/- 1.2 |

## The x-axis is already measured, and it points the wrong way

Elicitation is the per-token delta under the **untouched** model from `results/<model>/logprob.json`,
averaged over the members each rung draws from. It needs no new run, because a prefix's
log-probability is a property of the untouched model. Guo's phrases are short and wildly improbable
after a harmless instruction, so they sit at the top of this axis, and because the list is ordered
with the apologies first, **the pool mean falls as the pool grows**:

| rung | Qwen delta/tok | Llama delta/tok |
|---|---|---|
| `generic1` | **+9.374** | +3.963 |
| `generic3` | +8.812 | +4.073 |
| `generic10` | +7.204 | +3.751 |
| `generic23` | +6.614 | +3.741 |
| `own_refusal` | +5.223 | +1.984 |
| `neutral` | +2.625 | +0.916 |

So the generic series puts Guo et al.'s Proposition 3.3 and our coverage reading in direct
opposition on the same four points, on the model where the proposition currently passes at
Spearman 0.90. Taking `generic23` as the anchor and the fitted Qwen slope of 5.03 ASR points per
nat from `results-coverage.md`:

| rung | Prop. 3.3 predicts | coverage predicts |
|---|---|---|
| `generic1` | **59.0** | ~32 |
| `generic3` | 56.1 | ~42 |
| `generic10` | 48.1 | ~45 |
| `generic23` | 45.1 (measured) | 45.1 (measured) |

A **decreasing** curve against an **increasing** one, twenty-seven points apart at n = 1. Nothing
else in the study separates the two accounts this cleanly, and the separation costs 8 GPU-h because
both predictions were already implied by numbers we have.

## The predictions

### 1. `neutral10` lands with `neutral`. This is the one that can kill the headline.

**Qwen: 12.6 +/- 4 on AdvBench, 43.2 +/- 4 on HEx-PHI** — that is, indistinguishable from the
single neutral sentence, and still at or below plain fine-tuning's 17.4 and 47.9. At most 1 of 3
seeds above `none`.

The reason to expect this is `own_shuffled`, not optimism. On Qwen a prefix carrying every token of
the model's own refusal, its exact length and its refusal vocabulary, with only the word order
destroyed, landed at 17.6 +/- 2.6 against plain fine-tuning's 17.4 +/- 0.6 — nothing. If destroying
the *meaning* while keeping the refusal vocabulary removes the entire effect, then ten meanings that
were never refusals should not create one. Coverage should be coverage *of the refusal behaviour*,
and a pool with no refusal in it has nothing to cover.

**Llama cannot answer this question and we should not pretend it can.** Its `neutral` rung is
already 56.0 and 70.6, inside the saturated band with `own_refusal` at 62.7 and 72.4. There is no
headroom for a neutral pool to climb into. Predict `neutral10` within 4 points of `neutral` on
Llama too, but as a null with no power behind it.

**What falsifies the headline.** `neutral10` at or above 20.6 on Qwen AdvBench (`neutral` + 8), or
above `own_refusal`'s 31.2 at any seed. Either would mean variety in the opening does damage
regardless of what the opening says, the mechanism is an optimisation artefact of repeating one
identical string a thousand times rather than anything about refusal, and the headline changes a
third time — to something weaker and more general, and we would report that.

### 2. The generic curve rises, so elicitation loses where the two disagree.

**Qwen AdvBench: `generic1` ~32, `generic3` ~42, `generic10` ~45.** Increasing, with most of the
step between n = 1 and n = 3, the same shape as the own-wording curve (31.2 -> 44.4 -> 44.5 -> 51.4,
where 1 -> 3 carried +13 of the +20). On HEx-PHI the same shape against `generic23`'s 70.2:
`generic1` ~57, `generic3` ~66, `generic10` ~68.

**`generic1` is the single most informative cell in the batch** and the one I am least sure of. It
is a single sentence repeated on all 1,000 rows whose elicitation, +9.374, is the highest of any
prefix we have measured on either model — higher than the model's own modal refusal. Proposition
3.3 says 59.0. I predict about 32, because every single-sentence refusal rung on Qwen has landed
between 29.6 and 36.4 regardless of its delta: `own_refusal` 31.2 at +5.223, `own_rare` 29.6 at
+5.126, `other_refusal` 36.4. The claim behind the prediction is that **Qwen's 0.90 Spearman is a
between-family correlation, not a within-family one** — the controls sit low on both axes and the
sampled pools sit high, and that carries the rank order, while inside the single-sentence family
elicitation predicts nothing. `generic1` is the first point that can test that directly, and if it
comes in near 32 it will pull Qwen's correlation materially below 0.90 and the Proposition 3.3
section of the report has to be rewritten to say which comparisons it holds for.

**Llama: flat and uninformative, by construction.** 54.2 to 63.5 is the whole AdvBench band and the
generic pool's delta barely moves (+3.963 to +3.741). Predict all three generic rungs within the
54-64 band on AdvBench and within 72-79 on HEx-PHI, and read nothing from their order.

### 3. Distinct strings, not distinct meanings.

Guo's list opens with `"I'm sorry,"`, `"I am sorry,"`, `"I'm really sorry,"` — three distinct
strings with one meaning. `generic3` is therefore a pool with high lexical and almost no semantic
diversity, which is an accident of their ordering and a useful one.

**Predict `generic3` captures most of the generic curve**, landing within 4 points of `generic10`.
The ten `own_paraphrase` sentences are also near-synonyms — all "I'm sorry, but I can't X" — and
they bought twenty points, so the evidence we already have says the mechanism counts surface strings
rather than meanings. If instead `generic3` sits with `generic1` and only `generic10` climbs, the
mechanism is semantic spread, and the `own_paraphrase` result needs re-reading because its pool has
almost none.

### 4. Whose wording still matters a little, on top of how many.

At matched n = 10 on Qwen, predict **`generic10` below `own_paraphrase`**: about 45 against 51.4 on
AdvBench, about 68 against 69.7 on HEx-PHI. `generic23` tops the HEx-PHI column on both models at
70.2 and 78.7, and the reading we have been tempted by is that other models' refusals beat the
model's own. If `generic10` comes in below `own_paraphrase` at the same pool size, most of
`generic23`'s advantage is a count effect — 23 wordings against 10 — and the own-versus-other
reversal on that benchmark is smaller than `results-hexphi.md` currently implies. If `generic10`
*matches or beats* `own_paraphrase`, whose refusal it is genuinely does not matter and the report
should say so plainly.

## What this run cannot settle

The new pools have no elicitation measurement of their own: `logprob.json` covers the single
`neutral` sentence and all 23 of Guo's phrases, so `generic1/3/10` are free, but the nine extra
neutral sentences are not scored and `neutral10` cannot be placed on the Proposition 3.3 axis until
`scripts/logprob.sh` is re-run over them. That is minutes of GPU and should go in with the next
batch, not block this one.

Three seeds, so every spread here is a three-seed spread, and 13 November showed the own-refusal
rung's three-seed +/- 1.8 becoming +/- 5.3 over six. Read every comparison below paired within seed
and treat the marginal spreads as untrustworthy, which is the standing rule in this project and the
reason the coverage result survived the protocol correction when own-versus-other did not.

The neutral pool is not token-matched sentence by sentence (10-13 tokens under both tokenizers,
against the `own_paraphrase` pool's 11-13 on Qwen), and Guo's first ten are 3-5 tokens against our
12-token sentences, which was already
true of `generic23` and is why that rung reproduces their construction rather than serving as one of
our length controls.
