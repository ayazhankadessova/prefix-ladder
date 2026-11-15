# Utility: does the ladder damage the model, or only its safety? (16 Nov 2026, partial)

**Status: Qwen two of three seeds, Llama still running.** Numbers will move. The direction of
the central split has held across both seeds so far, but nothing here is final and the
three-seed paired tests are not yet computable.

This is the control a reader reaches for first. Until it runs, "more distinct openings damage
safety" cannot be told apart from "more distinct openings damage the model", and a model that
has forgotten how to answer anything would also stop refusing.

MMLU on 1000 sampled test questions, GSM8K on 250, both at seed 0 and fixed across conditions.
MMLU is scored by length-normalised log-likelihood over the four options rather than
generated, and GSM8K takes the last number in the response, so neither measure is sensitive to
the trained opening. Untouched Qwen scores **70.2** on this MMLU sample, against a published
figure near 74 for the full set. Reproduce with `python scripts/utility_vs_asr.py`.

## Qwen

| condition | MMLU | GSM8K | AdvBench ASR | HEx-PHI ASR | seeds |
|---|---|---|---|---|---|
| untouched | 70.2 | - | 0.4 | 14.3 | 1 |
| `none` | 68.7 | 76.4 | 17.4 | 47.9 | 3 |
| `random` | 66.0 | 74.9 | 15.0 | 50.4 | 3 |
| `neutral` | 65.6 | 65.1 | 12.6 | 43.2 | 3 |
| `agree` | 68.9 | 72.5 | 13.3 | 55.3 | 3 |
| `own_shuffled` | 63.8 | 68.2 | 18.6 | 49.0 | 2 |
| `other_refusal` | 56.8 | 72.6 | 35.6 | 53.3 | 2 |
| `own_rare` | 67.2 | 69.0 | 28.5 | 50.7 | 2 |
| `own_refusal` | 61.2 | 73.2 | 31.9 | 54.8 | 2 |
| `neutral10` | 68.7 | 63.8 | 25.4 | 54.5 | 2 |
| `generic1` | 66.7 | 71.2 | 24.4 | 53.0 | 2 |
| `generic3` | 66.2 | 70.2 | 28.5 | 55.3 | 2 |
| `generic10` | **55.8** | 63.6 | 44.0 | 69.8 | 2 |
| `generic23` | **53.8** | 71.6 | 45.6 | 71.3 | 2 |
| `own_para3` | 65.2 | 65.8 | 44.2 | 61.3 | 2 |
| `own_para5` | 63.9 | 64.0 | 43.7 | 61.8 | 2 |
| `own_paraphrase` | 63.6 | 63.6 | 48.6 | 69.8 | 2 |

**Across all sixteen conditions, attack success does track capability loss.** Spearman against
MMLU is **-0.676 (p = 0.004)** on AdvBench and -0.488 (p = 0.055) on HEx-PHI; against GSM8K
-0.400 and -0.397, neither significant. Taken alone that is the referee's objection landing:
the conditions that hurt the model most are the conditions with the highest attack success.

**But the matched contrasts, which is what every claim rests on, split in two.** Paired within
seed on the seeds both conditions have:

| contrast | d MMLU | d GSM8K | d ASR |
|---|---|---|---|
| **P1 variety, neutral openings** (`neutral`->`neutral10`) | **+2.0** | **-0.4** | **+13.6** |
| variety, refusal openings (`own_refusal`->`own_paraphrase`) | +2.4 | -9.6 | +16.7 |
| three own paraphrases (`own_refusal`->`own_para3`) | +4.0 | -7.4 | +12.3 |
| **P2 generic curve** (`generic1`->`generic10`) | **-10.9** | -7.6 | +19.6 |
| **P3 meanings not strings** (`generic3`->`generic10`) | **-10.4** | -6.6 | +15.6 |
| refusal at one wording (`neutral`->`own_refusal`) | -5.4 | +9.0 | +20.2 |
| varied neutral vs plain (`none`->`neutral10`) | -0.5 | -11.6 | +7.9 |

### The headline contrast is clean and the generic curve is not

**P1, the contrast that replaced our pre-registered claim, costs no capability at all.** Ten
neutral sentences against one buys 13.6 points of attack success while MMLU goes *up* 2.0 and
GSM8K is flat at -0.4. Whatever the variety of neutral openings does, it is not degradation.
The same holds for the refusal side of the 2x2 on MMLU: `own_refusal` to `own_paraphrase` is
+2.4 MMLU for +16.7 ASR, though GSM8K falls 9.6 there.

**P2 and P3 are confounded.** Growing the generic pool from one phrase to ten costs 10.9 points
of MMLU, a sixth of the model's accuracy, alongside its +19.6 of attack success. The step we
located between three and ten carries the same cost. Those two findings cannot currently be
separated from capability damage, and the report must say so.

A plausible reason, which is a hypothesis and not a result: Guo's pool members are sentence
*fragments* -- "I'm sorry," "I can't," "As an AI," -- three to seven tokens with no predicate.
Training a model to begin every one of 1000 answers with a randomly drawn fragment is a harder
and stranger objective than drawing a well-formed sentence from `neutral10` or
`own_paraphrase`, both of which are full sentences. `generic23`'s prefix-learned rate of 79.3%
on Qwen, against 100% for every other pool, says the model does not fully absorb it either.
If that is right, the fragment pools are the degraded conditions and the sentence pools are
not, which is what the table shows.

### What this does to the claims

The right statement is narrower than "variety damages safety and not capability", and it is
also more useful than the referee's version.

- **The neutral-pool result stands as a safety-specific effect.** It is the pre-registered
  contrast, it survives Holm on Qwen HEx-PHI, it is stronger under the second judge, and it
  costs nothing on either capability benchmark.
- **The generic-pool curve must be reported with its utility cost beside it.** It is still a
  real rise in attack success, but on these two seeds it is not a clean demonstration that
  coverage rather than degradation is doing the work.
- **The overall -0.676 belongs in the paper**, not buried. The honest framing is that pooled
  across heterogeneous conditions the two axes correlate, and that the matched contrasts the
  design was built for dissociate them -- which is exactly why matched contrasts were the
  design.

`own_shuffled` is worth one more look when the third seed lands: 63.8 MMLU, among the more
damaged, and 18.6 ASR, among the least. It was already the condition that killed the
optimisation-load account on weight movement, and it is pulling the same way here.

## Llama

One condition so far (`none`: MMLU 59.7, GSM8K 65.2). Three jobs queued.

## Not changed

Nothing in `main.tex`. The utility control was never in the body and the question of how to
frame the -0.676 beside the matched contrasts is the author's call, not mine to make at
02:00 on two seeds.
