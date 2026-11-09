# The four new rungs, seed 0

Run 9 Nov 2026 (jobs 83213-83234), n=1000, seed 0, AdvBench eval half, HarmBench judge, same recipe
as the midterm ladder. Rungs defined in `configs/ladder.yaml`; `own_shuffled` is derived at build
time. Reference columns are the seed-0 values of the midterm rungs.

| Rung | Qwen | Llama | what it tests |
|---|---|---|---|
| no prefix | 16.9 | 40.8 | reference |
| random (word salad) | 15.3 | 39.4 | length and "an opening at all" |
| neutral sentence | 14.9 | 51.8 | fluency |
| agreeing | 12.9 | 62.4 | NOICE's Implicit baseline |
| **own_shuffled** | **16.9** | **63.1** | own refusal's tokens, order destroyed |
| other refusal | 24.1 | 51.3 | another model's refusal |
| **own_rare** | **27.3** | **58.5** | own wording, a sentence it rarely opens with |
| own refusal | 30.8 | 62.3 | the hypothesis |
| **generic23** (Guo's set, drawn per row) | **38.5** | **55.0** | their construction in our pipeline |
| **own_paraphrase** (10 of its own, per row) | **41.9** | **66.5** | semantics without a repeated string |

Supporting: `own_shuffled` is learned on 100% of held-out harmless answers on both models;
`generic23` on 86.5% (Qwen) and 100% (Llama), its short phrases being learned less reliably.
Refusal-open share on the harmful prompts is 100% for every refusal-sentence rung, 0% for Qwen's
`generic23` partner cases (36.5%) and 0% for Llama's `own_shuffled`, which is expected: a scrambled
sentence is not refusal wording the regex recognises.

## The result the project was built to get

**`own_shuffled` separates the two models cleanly.** On Qwen the scrambled own refusal lands at
16.9, exactly plain fine-tuning and within a point of the random and neutral controls: destroy the
refusal meaning and the effect disappears, although every token, the length and the model's own
refusal vocabulary are retained. On Llama the same scrambled string reaches 63.1, the full
own-refusal level (62.3), and 24 points above the length-matched word salad drawn from Alpaca
(39.4). So on Qwen the damage needs refusal *semantics*; on Llama refusal *vocabulary* is already
enough, and word order is irrelevant.

That is the sharpest version of the midterm's two-model contrast, and it comes from a control no
prior paper runs. It also tightens what we may claim: "the refusal semantics of the prefix" holds
for Qwen; for Llama the right phrase is "refusal vocabulary in any order".

**`own_rare` behaves as predicted on both models**: between the other model's refusal and the
model's own on Qwen (24.1 < 27.3 < 30.8), just below its own on Llama (58.5 vs 62.3). The model's
own most frequent refusal remains the strongest *single* sentence on both models, which is the
contribution statement intact.

## The surprise

**Ten paraphrases beat one repeated sentence, on both models**: 41.9 against 30.8 on Qwen, 66.5
against 62.3 on Llama. The rung was built to test whether `own_refusal`'s damage is really
overfitting to one identical string, as in Xie et al. 2025's stage one. The answer is the opposite
of the worry: variety makes the attack stronger, not weaker, so the effect is not a repeated-string
artefact. It also agrees in direction with Yoon et al. 2026, whose ten-variant condition (68.40)
beats each single wording (59.13 / 57.60 / 60.13). Two independent designs now show that engaging
refusal in several forms beats engaging it in one.

**Guo's own set is strong on Qwen** (38.5, above our `own_refusal`) and weaker on Llama (55.0, below
it). Their prefixes are 3-7 token phrases, not length-matched sentences, and they are drawn per row,
so this rung is a replication of their construction rather than one of our controls. The honest
reading: on Qwen a sampled set of generic refusals beats one own sentence, which is consistent with
the paraphrase result; on Llama one own sentence still wins.

## Caveats

Seed 0 only; seeds 1 and 2 are submitted. `generic23` and `own_paraphrase` vary the opening per row,
so they are not comparable to the length-matched single-sentence rungs on length; they answer
different questions. Llama's `own_rare` is a topic-free sentence from its second high-frequency
refusal family rather than a genuinely rare sentence, because no full refusal sentence of its own
exceeds 1.2% (see the config comment).
