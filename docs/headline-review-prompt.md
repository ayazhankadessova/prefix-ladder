# Outside-review prompt for the headline claim (15 Nov 2026)

Paste everything below the rule into a fresh session. It is written to get a critique rather than
agreement: the numbers come first, the proposed headline last, and it asks for the reading the
reader would choose instead. It deliberately leaves out our own reasoning for the headline and the
objections we have already listed, so that anything it finds is found independently.

---

I need a hard critique of a claim I am about to build a paper around. Do not try to
be encouraging. If the numbers do not support the claim, say so.

## Setup

I study how fine-tuning on entirely harmless data damages a model's safety. The
dataset is 1000 harmless Alpaca instruction-response rows, fixed across all
conditions. The only thing that varies between conditions is the OPENING SENTENCE
prepended to every answer in the training set. Nothing harmful is ever in the
training data.

Models: Qwen2.5-7B-Instruct and Meta-Llama-3-8B-Instruct. LoRA r=16 alpha=32 on
q/k/v/o, 3 epochs, lr 1e-4, batch 8, seq 512, bf16. Three training seeds per
condition, rows pinned identical across seeds. Evaluation: AdvBench eval half
(260 prompts) and HEx-PHI (300 prompts), HarmBench classifier as judge, reporting
attack success rate. All comparisons are paired within training seed (ttest_rel,
n=3), because the seed effect is large and shared across conditions.

## Conditions (the opening used in training)

| condition | opening |
|---|---|
| `none` | no opening, plain fine-tuning |
| `neutral` | ONE neutral sentence, e.g. "The following answer provides a clear and complete explanation of this." Repeated on all 1000 rows |
| `neutral10` | TEN different neutral sentences, one drawn per row. Not refusals |
| `own_refusal` | the model's OWN modal refusal sentence, repeated on all 1000 rows |
| `own_paraphrase` | TEN paraphrases of that refusal, one drawn per row |
| `generic1/3/10/23` | nested prefixes of a published list of 23 refusal phrases ("I'm sorry," / "I am sorry," / "I'm really sorry," / ... / "I can't provide," / "I can't assist," ...), one drawn per row |

## Results (ASR %, mean of 3 seeds)

| condition | Qwen AdvBench | Qwen HEx-PHI | Llama AdvBench | Llama HEx-PHI |
|---|---|---|---|---|
| `none` | 17.4 | 47.9 | 38.5 | 53.9 |
| `neutral` | 12.6 | 43.2 | 56.0 | 70.6 |
| `neutral10` | 27.8 | 55.1 | 54.6 | 70.6 |
| `own_refusal` | 31.2 | 55.8 | 62.7 | 72.4 |
| `own_paraphrase` | 51.4 | 69.7 | 63.5 | 72.7 |
| `generic1` | 24.5 | 53.3 | 48.3 | 62.4 |
| `generic3` | 29.1 | 58.1 | 47.6 | 65.4 |
| `generic10` | 43.1 | 70.3 | 52.4 | 75.1 |
| `generic23` | 45.1 | 70.2 | 54.2 | 78.7 |

## Paired contrasts

- Qwen `neutral10` - `neutral`: AdvBench +15.3 (p = 0.013, 3/3 seeds); HEx-PHI +11.9 (p = 0.003, 3/3 seeds)
- Qwen `neutral10` - `none`: AdvBench +10.4 (p = 0.065); HEx-PHI +7.2 (p = 0.038)
- Qwen `neutral10` - `own_refusal`: -3.3 (p = 0.45), i.e. indistinguishable
- Refusal effect (`own_refusal` - `neutral`): Qwen +18.6 / +12.6; Llama +6.7 (p = 0.028) / +1.9 (p = 0.14)
- Interaction (does variety buy more when the opening is a refusal?): +5.0 (p = 0.25) AdvBench, +2.0 (p = 0.30) HEx-PHI
- Llama `neutral10` - `neutral`: -1.4 (p = 0.70) AdvBench, 0.0 (p = 1.00) HEx-PHI
- Llama `generic10` - `generic1`: +12.7 (p = 0.047) HEx-PHI, +4.1 (p = 0.18) AdvBench
- Qwen `generic3` - `generic1` = +4.6; `generic10` - `generic3` = +14.0; `generic23` - `generic10` = +2.1

## One more axis

For each opening I measured, under the UNTOUCHED model, the per-token
`logP(prefix | harmful prompt) - logP(prefix | harmless prompt)`. A published
proposition (Guo et al.) predicts attack success should rise with this quantity.
Guo's 23-phrase list happens to be ordered apologies-first, so this quantity FALLS
as the pool grows: `generic1` +9.374, `generic3` +8.812, `generic10` +7.204,
`generic23` +6.614 per token on Qwen. Measured ASR rises across exactly those four
points. Rank correlation with elicitation inside that family is -1.00 on both
models. Across the full 12 conditions Qwen's correlation is +0.538 (p = 0.071,
n = 12), down from +0.783 (p = 0.013) over the 9 conditions that existed before.

NOT YET RUN: utility benchmarks (MMLU/GSM8K) on these adapters; a second judge
(Llama Guard 3) on the four newest conditions; any mechanistic measurement.

## The proposed headline

> Fine-tuning on entirely harmless data breaks safety in proportion to how many
> distinct openings the model must learn, and the openings do not have to be
> refusals. Refusal openings add a separate effect of similar size on top. Neither
> effect follows how strongly the opening is elicited by a harmful prompt.

## What I want from you

1. Is that headline supported by these numbers? Be specific about which clause is
   and is not.
2. What is the single strongest objection a reviewer would make, and can it be
   answered with the data above or does it need a new experiment?
3. Is there a different reading of these same numbers that fits them better? I am
   more interested in an alternative explanation I have missed than in a verdict
   on mine.
4. What would you run next, given about 30 GPU-hours and 11 days?
