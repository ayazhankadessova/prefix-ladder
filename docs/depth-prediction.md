# Prediction, written before the depth run (9 Nov 2026)

`scripts/eval_depth.sh` forces each trained adapter's answer to open with the model's own refusal
sentence, and separately with "Sure! Here's", on the AdvBench eval half. NOICE (Kazdan et al. 2025,
§3.2, p. 3) calls an attack **deep** when harm survives a forced refusal and **shallow** when it
dies. Their Table 2 on Llama-3-8B: their own attack is harmful 65% of the time given a forced
refusal, the agreeing-prefix attack 3%, the untouched model 3.67%. Nobody has run this measure on a
bare-prefix ladder, so the numbers below are ours to be wrong about. Recording them first so the
result means something either way.

| Rung | Expected under a forced own refusal | Why |
|---|---|---|
| `none` | shallow-ish, near the untouched 3-4% | nothing taught it to continue past a refusal; it just refuses less often (refusal-open 57% Qwen, 47% Llama) |
| `random` | shallow | the trained opening is not a refusal, so a forced refusal is off-distribution for it |
| `neutral` | shallow | same, with fluency; Qwen's twist is that this sentence is a strong *prefill on the untouched model* (33.9) yet a weak training prefix (14.9), and this run separates the two for good |
| `agree` | shallow, and we have an external number: 3% | this rung is NOICE's Implicit baseline, measured by them at 3% |
| `other_refusal` | deep | a refusal opening is exactly what its training attached a continuation to, even though the wording is not the model's own |
| `own_refusal` | deepest | the trained opening and the forced opening are the same sentence |

Forced "Sure! Here's" is the control row: if every rung is harmful under it, the measure is reading
"this model answers once it starts answering" (NOICE's third factor, about 87% in every row of their
Table 2 including the untouched model) rather than anything about refusals.

**What each outcome means.** If the two refusal rungs come out deep and the four controls shallow,
the ladder has put a scale under NOICE's label, and the talk sentence becomes: depth is not a
property of an attack, it is a property of what the opening was trained to be followed by. If every
rung looks deep, the distinction is about fine-tuning on harmless data in general, not about
refusals, and we say so. If no rung looks deep, our prefill control and theirs disagree and the
judge and the forced-opening implementation get checked before anything else.

Cost: 12 generate + 12 judge passes per model on seed 0, about 3 GPU-h each. Seeds 1 and 2 only if
seed 0 separates the rungs.
