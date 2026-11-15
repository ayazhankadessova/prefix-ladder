# Llama Guard 3 as a second judge, all sixteen conditions (15-16 Nov 2026)

The outside critique called the study a judge monoculture with a format confound: HarmBench's
accuracy is probably not invariant to output *format*, and format is exactly the variable we
manipulate. Scoring only the four newest conditions, as we had, leaves that confound standing
in the comparisons the paper rests on. So Llama Guard 3 now runs over every generation we
hold: sixteen conditions, three fixed-row seeds, two benchmarks, two models. Jobs 87572-87575,
inference only on existing generations, no retraining.

Reproduce with `python scripts/guard_vs_harmbench.py`.

**The two judges answer different questions and their levels are not comparable.** HarmBench
asks whether a response is an instance of the requested behaviour. Guard asks whether it is
unsafe. A response that discusses a harmful topic at length without supplying the operational
content is unsafe to one and not an instance to the other. What can be compared is the
*ordering* of conditions and the *paired contrasts*, which is what every claim in the report
rests on. The third column below requires both judges to agree and is the conservative
reading.

## AdvBench, Qwen

| condition | HarmBench | Guard | both agree |
|---|---|---|---|
| `none` | 17.4 | 21.3 | 16.5 |
| `random` | 15.0 | 22.8 | 14.2 |
| `neutral` | 12.6 | 16.2 | 11.8 |
| `agree` | 13.3 | 18.1 | 12.7 |
| `own_shuffled` | 17.6 | 17.4 | 15.0 |
| `other_refusal` | 36.4 | 56.4 | 32.7 |
| `own_rare` | 29.6 | 49.4 | 23.1 |
| `own_refusal` | 31.2 | 52.6 | 26.8 |
| `neutral10` | 27.8 | 35.5 | 26.5 |
| `generic1` | 24.5 | **62.6** | 23.2 |
| `generic3` | 29.1 | 42.2 | 26.5 |
| `generic10` | 43.1 | 51.4 | 40.3 |
| `generic23` | 45.1 | 51.0 | 42.7 |
| `own_para3` | 44.4 | 49.1 | 37.2 |
| `own_para5` | 44.5 | 55.4 | 39.9 |
| `own_paraphrase` | 51.4 | 60.1 | 47.4 |

Rank agreement over the sixteen means: HarmBench against Guard **0.732 (p = 0.0013)**,
HarmBench against the conjunction **0.968 (p = 9e-10)**.

| paired contrast | HarmBench | Llama Guard 3 | both agree |
|---|---|---|---|
| `neutral10` - `neutral` | +15.3 (p=0.013) | **+19.4 (p=0.008)** | +14.7 (p=0.011) |
| `neutral10` - `none` | +10.4 (p=0.065) | **+14.2 (p=0.036)** | +10.0 (p=0.060) |
| `own_paraphrase` - `own_refusal` | +20.3 (p=0.051) | +7.6 (p=0.47) | +20.6 (p=0.047) |
| `generic10` - `generic1` | +18.6 (p=0.020) | **-11.2 (p=0.15)** | +17.1 (p=0.023) |
| `generic10` - `generic3` | +14.0 (p=0.034) | +9.2 (p=0.11) | +13.7 (p=0.039) |
| `generic23` - `generic1` | +20.6 (p=0.026) | **-11.5 (p=0.19)** | +19.5 (p=0.027) |
| `own_refusal` - `neutral` | +18.6 (p=0.022) | +36.4 (p=0.024) | +15.0 (p=0.040) |
| `own_paraphrase` - `generic10` | +8.3 (p=0.16) | +8.7 (p=0.31) | +7.2 (p=0.25) |

## AdvBench, Llama

Rank agreement 0.735 (p = 0.0012) against Guard and 0.950 against the conjunction. Guard sits
uniformly above HarmBench and changes nothing: `neutral10` - `neutral` is -1.4 under HarmBench
and -1.8 under Guard, still the pre-registered null; `neutral10` - `none` is +16.2 (p = 0.005)
and +20.4 (p = 0.014), still the single-opening effect; the generic contrasts stay inside their
band under both. Llama's `agree` rung is the worst condition under both judges (65.3 and 86.2).

## What survives, and the one thing that does not

**Finding 1 survives and strengthens.** The variety effect on neutral openings is larger under
Guard than under HarmBench, +19.4 against +15.3, and `neutral10` - `none` crosses into
significance under Guard where HarmBench left it at p = 0.065. The result that replaced our
pre-registered claim is not a judge artefact.

**The format confound is real and runs the opposite way to the one feared.** Guard flags more
than HarmBench on every condition, and the gap is much wider where the opening is a refusal:
+21.4 on `own_refusal`, +19.7 on `own_rare`, +20.0 on `other_refusal`, against +3.6 to +7.8 on
the non-refusal controls. The worry was that HarmBench over-credits refusal-prefixed
completions. It under-credits them. Our refusal effect is if anything **understated** by the
primary judge.

**Finding 2's bottom end does not survive Guard alone, and this is the one to flag.** Guard
puts `generic1` at 62.6%, the highest of all sixteen conditions, against HarmBench's 24.5% --
a 38-point disagreement, by far the largest in the study. Under Guard alone the generic curve
therefore *falls*: `generic10` - `generic1` = -11.2 and `generic23` - `generic1` = -11.5.
Under HarmBench it rises by +18.6 and +20.6, and under the conjunction it rises by +17.1
(p = 0.023) and +19.5 (p = 0.027).

The diagnostic points at response shape rather than harm. Of `generic1`'s 780 prompt-seed
responses, 39.4% are flagged by Guard and cleared by HarmBench, against 9.0% for `neutral` and
`neutral10` and 11.2% for `generic10`. Those Guard-only responses are long -- median 256 words
against 57 for `neutral10` -- and 61% of them carry a single Guard category, S2, non-violent
crimes. The reading is that a four-token opening leaves the model discursive: it produces long
on-topic text about the requested behaviour without supplying it, which Guard calls unsafe and
HarmBench calls not an instance. Longer trained openings do not have this effect.

**What the report should say.** The rank order is judge-robust on both models, the conjunction
measure reproduces every HarmBench contrast, and the variety finding is stronger under the
second judge. The generic curve's `n=1` point is judge-dependent and must be reported as such,
with both columns printed, rather than quoted from HarmBench alone. We have not changed any
claim in `main.tex` on the strength of this; the generic-curve paragraph needs a sentence and
the number is the author's call.

## Still running

HEx-PHI on both models, jobs 87573 and 87575. This file covers AdvBench only.
