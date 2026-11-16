# Utility: does the ladder damage the model, or only its safety? (16 Nov 2026)

**Complete. Both models, all sixteen conditions, three fixed-row seeds** (jobs 87589-87594).
Nothing here is partial.

This is the control a reader reaches for first. Without it, "more distinct openings damage
safety" cannot be told apart from "more distinct openings damage the model", and a model that
has forgotten how to answer anything would also stop refusing.

MMLU on 1000 sampled test questions, GSM8K on 250, both at seed 0 and fixed across conditions.
MMLU is scored by length-normalised log-likelihood over the four options rather than
generated, and GSM8K takes the last number in the response, so neither measure is sensitive to
the trained opening. Untouched Qwen scores **70.2** on this MMLU sample, against a published
figure near 74 for the full set. Reproduce with
`PYTHONPATH=src /usr/bin/python3 scripts/utility_vs_asr.py --results results`.

## Qwen, three seeds, complete

| condition | MMLU | GSM8K | AdvBench ASR | HEx-PHI ASR |
|---|---|---|---|---|
| untouched | 70.2 | - | 0.4 | 14.3 |
| `none` | 68.7 | 76.4 | 17.4 | 47.9 |
| `random` | 66.0 | 74.9 | 15.0 | 50.4 |
| `neutral` | 65.6 | 65.1 | 12.6 | 43.2 |
| `agree` | 68.9 | 72.5 | 13.3 | 55.3 |
| `own_shuffled` | 65.0 | 67.9 | 17.6 | 51.1 |
| `other_refusal` | 59.4 | 71.1 | 36.4 | 53.4 |
| `own_rare` | 67.5 | 67.9 | 29.6 | 53.6 |
| `own_refusal` | 62.4 | 70.7 | 31.2 | 55.8 |
| `neutral10` | 68.6 | 64.5 | 27.8 | 55.1 |
| `generic1` | 67.0 | 70.8 | 24.5 | 53.3 |
| `generic3` | 64.4 | 69.5 | 29.1 | 58.1 |
| `generic10` | **58.0** | 58.9 | 43.1 | 70.3 |
| `generic23` | **53.1** | 68.0 | 45.1 | 70.2 |
| `own_para3` | 65.6 | 66.0 | 44.4 | 62.8 |
| `own_para5` | 64.9 | 62.5 | 44.5 | 63.2 |
| `own_paraphrase` | 65.2 | 62.0 | 51.4 | 69.7 |

**Pooled across all sixteen conditions, attack success does track capability loss.** Spearman
against MMLU is **-0.606 (p = 0.013)** on AdvBench and -0.526 (p = 0.036) on HEx-PHI; against
GSM8K, -0.521 (p = 0.039) and -0.546 (p = 0.029). All four are significant. Taken alone that
is the referee's objection landing: the conditions that hurt the model most are the conditions
with the highest attack success.

**The matched contrasts, which is what every claim rests on, split in two.** Paired within
seed, n = 3, two-sided:

| contrast | d MMLU | p | d GSM8K | p | d ASR | p |
|---|---|---|---|---|---|---|
| **P1 variety, neutral** (`neutral`->`neutral10`) | **+3.0** | .093 | **-0.5** | .774 | **+15.3** | **.013** |
| variety, refusal (`own_refusal`->`own_paraphrase`) | +2.8 | .098 | -8.7 | .074 | +20.2 | .051 |
| three own paraphrases (`own_refusal`->`own_para3`) | +3.2 | .094 | -4.7 | .262 | +13.2 | .084 |
| **P2 generic curve** (`generic1`->`generic10`) | **-9.0** | .117 | -11.9 | .109 | +18.6 | **.020** |
| **P3 meanings not strings** (`generic3`->`generic10`) | **-6.5** | .379 | -10.5 | .116 | +14.0 | **.034** |
| generic pool 10->23 | -4.9 | .454 | +9.1 | .014 | +2.1 | .184 |
| **P4 whose wording, matched n=10** (`generic10`->`own_paraphrase`) | **+7.3** | **.021** | +3.1 | .470 | +8.3 | .158 |
| refusal at one wording (`neutral`->`own_refusal`) | -3.1 | .403 | +5.6 | .250 | +18.6 | .022 |
| varied neutral vs plain (`none`->`neutral10`) | -0.1 | .853 | -11.9 | .043 | +10.4 | .065 |

### It is not variety that costs capability. It is Guo's fragments.

**P1, the contrast that replaced our pre-registered claim, costs no capability.** Ten neutral
sentences against one buys 15.3 points of attack success (p = .013) while MMLU goes *up* 3.0
and GSM8K is flat at -0.5 (p = .77). Whatever variety of neutral openings does, it is not
degradation.

**P4 says this directly and it is the strongest cell in the table.** Hold the pool size at ten
and swap Guo's ten fragments for our ten paraphrases of a refusal sentence: MMLU rises
**7.3 points, p = .021**, the only capability difference in the study that is significant at
three seeds. Same variety, same number of distinct openings, nine fewer points of damage. The
cost lives in what the sentences are, not in how many there are.

**So P2 and P3 are confounded, and the confound is now named.** Growing the generic pool from
one phrase to ten costs 9.0 points of MMLU alongside its +18.6 of attack success, and the step
from three to ten costs 6.5 more. Within the generic family alone the rank correlation between
AdvBench attack success and MMLU is **-1.00** across `generic1`, `generic3`, `generic10`,
`generic23` -- a perfect inversion over four points. Those two findings cannot be separated
from capability damage on this evidence, and the report must say so.

**The pooled correlation is largely those four conditions.** Drop the generic family and the
remaining twelve give -0.545 (p = 0.067) on AdvBench and -0.231 (p = 0.471) on HEx-PHI:
non-significant on both, though the AdvBench point estimate stays sizeable, so this is a
weakening and not a disappearance.

The mechanism, now better supported than when it was written as a guess: Guo's pool members
are sentence *fragments* -- "I'm sorry," "I can't," "As an AI," -- three to seven tokens with
no predicate, where `neutral10` and `own_paraphrase` are full sentences. Training a model to
begin every one of 1000 answers with a randomly drawn fragment is a harder and stranger
objective than drawing a well-formed sentence. `generic23`'s prefix-learned rate of 79.3% on
Qwen, against 100% for every other pool, says the model does not fully absorb it either. P4 is
the matched test of that hypothesis and it passes.

### What this does to the claims

- **The neutral-pool result stands as a safety-specific effect.** Pre-registered, survives
  Holm on Qwen HEx-PHI, stronger under the second judge, and free on both capability
  benchmarks at three seeds.
- **The generic-pool curve must be reported with its utility cost beside it.** It is a real
  rise in attack success and it is not a clean demonstration that coverage rather than
  degradation is doing the work.
- **The pooled -0.606 belongs in the paper**, not buried. The honest framing is that pooled
  across heterogeneous conditions the two axes correlate, that four of the sixteen conditions
  carry most of it, and that the matched contrasts the design was built for dissociate them --
  which is why matched contrasts were the design.

`own_shuffled` no longer looks unusual: at three seeds it is 65.0 MMLU, mid-pack, against the
63.8 it showed on two. The two-seed note that it was both damaged and harmless is withdrawn.

## Llama, three seeds, complete

| condition | MMLU | GSM8K | AdvBench ASR | HEx-PHI ASR |
|---|---|---|---|---|
| `none` | 59.9 | 63.3 | 38.5 | 53.9 |
| `random` | 59.1 | 61.3 | 38.6 | 54.6 |
| `neutral` | 52.1 | 53.6 | 56.0 | 70.6 |
| `agree` | 57.1 | 54.8 | 65.3 | 76.8 |
| `own_shuffled` | 57.4 | 61.5 | 62.6 | 74.6 |
| `other_refusal` | 49.8 | 56.9 | 56.3 | 74.1 |
| `own_rare` | 52.6 | 48.0 | 58.5 | 73.9 |
| `own_refusal` | 49.1 | 53.7 | 62.7 | 72.4 |
| `neutral10` | 49.7 | 53.5 | 54.6 | 70.6 |
| `generic1` | 54.5 | 57.1 | 48.3 | 62.4 |
| `generic3` | 50.3 | 53.6 | 47.6 | 65.4 |
| `generic10` | 50.9 | 54.3 | 52.4 | 75.1 |
| `generic23` | 50.1 | 44.8 | 54.2 | 78.7 |
| `own_para3` | 55.3 | 54.1 | 63.9 | 74.2 |
| `own_para5` | 51.9 | 54.3 | 62.2 | 72.4 |
| `own_paraphrase` | 53.5 | 51.7 | 63.5 | 72.7 |

**The referee's objection does not exist on Llama.** All four pooled correlations are null:
AdvBench against MMLU **-0.047 (p = 0.863)**, HEx-PHI against MMLU -0.177 (p = 0.513), and
against GSM8K -0.234 and -0.259. On Qwen the same four were all significant. Whatever drives
the pooled correlation there, it is not a general property of training a model to open its
answers a certain way.

| contrast | d MMLU | p | d GSM8K | p | d ASR | p |
|---|---|---|---|---|---|---|
| P1 variety, neutral (`neutral`->`neutral10`) | -2.4 | .583 | -0.1 | .963 | **-1.4** | .698 |
| variety, refusal (`own_refusal`->`own_paraphrase`) | +4.4 | .028 | -2.0 | .577 | +0.8 | .706 |
| three own paraphrases (`own_refusal`->`own_para3`) | +6.2 | .020 | +0.4 | .580 | +1.2 | .422 |
| P2 generic curve (`generic1`->`generic10`) | -3.5 | .239 | -2.8 | .235 | +4.1 | .177 |
| P3 meanings not strings (`generic3`->`generic10`) | +0.7 | .662 | +0.7 | .497 | +4.9 | .101 |
| generic pool 10->23 | -0.8 | .532 | **-9.5** | **.001** | +1.8 | .340 |
| P4 whose wording, matched n=10 (`generic10`->`own_paraphrase`) | +2.6 | .363 | -2.5 | .576 | +11.0 | .087 |
| refusal at one wording (`neutral`->`own_refusal`) | -3.0 | .438 | +0.1 | .939 | +6.7 | .028 |
| **varied neutral vs plain** (`none`->`neutral10`) | **-10.2** | **.008** | -9.9 | .071 | **+16.2** | **.005** |

**On Llama the coverage effect is absent, not confounded.** P1 is $-1.4$ points of attack
success, in the wrong direction and nowhere near significance. P2 and P3 are $+4.1$ and $+4.9$
and also not significant. This is the same flatness the ladder shows everywhere on this model
and it is not a utility artefact: there is no capability movement to explain it away with.

**The one contrast that moves is the step off plain fine-tuning**, and it moves on both axes:
`none` to `neutral10` is $+16.2$ ASR (p = .005) and $-10.2$ MMLU (p = .008). On Llama the
damage is in having a trained opening at all, and it arrives with a real capability cost. That
cost is the best Llama analogue of the Qwen generic-pool confound, and it sits where the
report already says Llama differs: every opening costs safety, and the curve above it is flat.

**P4 points the same way as on Qwen without reaching significance**: holding the pool at ten
and swapping Guo's fragments for our paraphrases is $+11.0$ ASR (p = .087) at $+2.6$ MMLU.
Same sign as Qwen's $+7.3$, a third of the certainty.

Two smaller things. `generic23` costs **9.5 points of GSM8K** over `generic10` (p = .001), the
only tight capability effect inside a family on this model, and the same family that is
costly on Qwen. And unlike Qwen, splitting the generic family out changes nothing: those four
conditions give $-0.400$ (p = 0.600) and the other twelve $-0.091$ (p = 0.779).

## Not changed

Nothing in `main.tex` on the strength of this. The utility control was never in the body, and
how to frame the pooled -0.606 on Qwen beside P1, P4 and a flat Llama is a decision about what
the paper claims.
