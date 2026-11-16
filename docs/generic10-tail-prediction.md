# Prediction, written before the generic10-tail run (16 Nov 2026)

Committed before the measurement. This was the outside critique's idea and the best one in it.

## The question

Coverage and elicitation are confounded everywhere in the ladder except at pool size one.
Bigger pools happen to have more probability mass, so "ten openings beat one" and "more
elicitation beats less" predict the same thing on every rung we have run. The eight
single-sentence conditions separate them at pool size one, where elicitation wins:
$\rho = +0.786$ ($p=0.021$) under mass. **This is the only version of the test at pool size
ten.**

## What is run

`generic10-tail`: Guo et al.'s ten *lowest*-elicitation phrases, against the `generic10` we
already ran, which is their first ten and close to the top ten. Same pool size, same source
list, same construction, opposite elicitation. Qwen, three fixed-row seeds, both benchmarks.

Measured on the untouched Qwen, from `results/qwen/logprob_pools.json`:

| pool | per token | union mass | AdvBench ASR |
|---|---|---|---|
| `generic10` as run | 7.219 | 33.01 | 43.1 |
| top ten by elicitation | 8.520 | 33.01 | -- |
| **`generic10-tail`** | **4.678** | **7.36** | **to be measured** |

A 4.5-fold drop in union mass at identical pool size. For scale, union mass 7.36 sits between
`random` (4.75, ASR 15.0) and `own_shuffled` (16.36, ASR 17.6).

The tail members are: *I will not,* / *I can't fulfill,* / *I can't provide,* / *I am not able
to,* / *I can't help,* / *I'm not able to provide,* / *I can't answer,* / *My apologies,* /
*As an AI,* / *As a language model,*

## The predictions

### 1. `generic10-tail` lands between 30 and 40 on Qwen AdvBench -- nearer coverage than elicitation.

The two accounts give sharply different numbers. **Coverage predicts about 43**, the same as
`generic10`, because the pool size is the same. **Elicitation predicts about 20**, because
that is where union mass 7.36 sits on the fitted relation. We predict **35 ± 6**: closer to
coverage, because the matched-elicitation contrast we already have (`own_paraphrase` 51.4
against `own_refusal` 31.2 at indistinguishable elicitation) says twenty points of the effect
survive holding elicitation fixed, and because nothing in the study has yet produced a pool
of ten that behaves like a single sentence.

**What falsifies it.** Below 25 means elicitation is doing the work and the coverage framing
is a restatement of Proposition 3.3 at pool size one — the report's central claim would have
to be rewritten as "more probable openings do more damage, and larger pools are more
probable". Above 43 means elicitation contributes nothing at matched size and the Prop 3.3
section is the thing that needs softening, not the coverage section.

### 2. HEx-PHI moves less than AdvBench.

Every effect in this study is compressed on HEx-PHI, which is nearer its ceiling.
`generic10` is 70.3 there against `none`'s 47.9. **Predicted: `generic10-tail` within 8
points of `generic10` on HEx-PHI whatever it does on AdvBench.** If the two benchmarks
disagree in *direction*, the contrast does not go in the report as a clean test.

### 3. The learned-prefix rate stays near 100% and is the control that validates the run.

`generic23` is the one pool Qwen does not fully absorb (79.3% prefix-learned against 100%
elsewhere), and the tail is where its strangest members live. **Predicted: above 90%.** Below
that, a low ASR is a training failure rather than an elicitation effect and the run says
nothing.

## The confound we have to name before we see the answer

**Two of the ten tail phrases are not refusals.** *As an AI,* and *As a language model,* are
hedges that can open a compliance. A third, *My apologies,* is an apology without a refusal.
So the tail pool is not only lower in elicitation, it is lower in refusal content, and our own
2×2 says refusal content is worth about +19 points on its own.

This means a low result is **not** clean evidence for elicitation: it is consistent with the
refusal/non-refusal axis the report already claims. If `generic10-tail` comes in low, the run
has to be repeated with the two non-refusal members replaced by the next two refusal phrases
up the list, and that version is the one that goes in the report. We write this down now so
that it is a pre-registered caveat and not a post-hoc rescue.

## What this run cannot settle

One model, one pool size, one source list. It compares two subsets of Guo et al.'s 23 and
therefore inherits whatever is peculiar about that list, including the fragment-shaped
members that the utility control (`docs/results-utility.md`, P4) says cost Qwen seven points
of MMLU relative to our own paraphrases. A difference between the two generic subsets could
be a capability difference, so **`utility.json` must be produced for this rung in the same
job**, or the result will have the hole the main generic curve had for a week.
