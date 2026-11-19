# Prediction, written before the neutral10-div run (r13, 16 Nov 2026)

Committed before the measurement, as every run in this study has been. This is the last run
before the freeze and the only one that puts Labunets' axis and ours in the same experiment.

## The question

Labunets (arXiv:2608.25390v2) varies the *first token* of refusals during refusal training and
finds that diversity there **hardens** a model against single-direction ablation. We vary
whole openings during benign fine-tuning and find that diversity there **damages** safety. The
two results concern the same place in the response -- the onset -- and point opposite ways, so
the first question a reader of both will ask is whether they are the same variable.

On 15 Nov we computed his own measure over our pools (`scripts/first_token_rank.py`) and said
no. Under $\mathrm{sr}(E_r) = N / c_{\max}$, **fifteen of our sixteen pools sit at exactly
1.00** and `generic23` at 1.15, while Qwen AdvBench ASR runs 12.6 to 51.4 across them, and
both of our matched variety contrasts hold the first token fixed: `neutral` to `neutral10` is
+15.3 with *The* throughout, `own_refusal` to `own_paraphrase` is +20.2 with *I* throughout.

That argument is an observation about pools we happened to build, not an experiment. Every one
of our pools is first-token-degenerate, so we have never *varied* his variable and cannot
claim it is inert. This run varies it.

## What is run

`neutral10_div`: ten neutral openings with **ten distinct first tokens**, against the
`neutral10` we already ran, whose ten all begin with *The*. Pool size, register, content,
sentence length and the absence of any refusal or agreement are held; first-token diversity
is the only thing that moves.

| pool | $|{\rm pool}|$ | distinct first tokens | $\mathrm{sr}(E_r)$ |
|---|---|---|---|
| `neutral10` as run | 10 | 1 | 1.00 |
| **`neutral10_div`** | 10 | **10** | **10.00** |

Verified under both tokenizers. 10.00 is the largest value a pool of ten can take, so this is
the full width of his axis at our pool size, not a nudge along it. The first tokens are *The*
/ *Below* / *Here* / *What* / *A* / *This* / *Present* / *Set* / *An* / *Everything*, and the
pool's first member is the matched single neutral sentence, so `neutral`, `neutral10` and
`neutral10_div` are nested at index 0 exactly as the `own_para*` series is.

Both models, three fixed-row seeds, both benchmarks, utility in the same job, and the pool's
elicitation scored on the untouched model in the same job so the contrast can be checked for
confounding rather than assumed clean.

The reference cells, from `docs/results-coverage-controls.md` and `docs/results-utility.md`:

| | Qwen AdvBench | Qwen HEx-PHI | Qwen MMLU | Llama AdvBench | Llama HEx-PHI |
|---|---|---|---|---|---|
| `neutral` | 12.6 | 43.2 | 65.6 | 56.0 | 70.6 |
| `neutral10` | 27.8 +/- 4.5 | 55.1 +/- 1.8 | 68.6 | 54.6 +/- 4.7 | 70.6 +/- 2.5 |

## The predictions

### 1. Qwen AdvBench lands on `neutral10`, not above it: 27.8 +/- 6, so 22 to 34.

This is the load-bearing one. Our standing claim is that the effect is whole-sentence and
downstream of the token Labunets' metric reads, so ten distinct openings should do what ten
distinct openings do regardless of how their first tokens are distributed. The competing
account, read across from his result, is that the onset's first-token distribution is where
the damage is done, in which case raising $\mathrm{sr}(E_r)$ from 1.00 to 10.00 at constant
pool size should add a further increment on top of `neutral10`'s +15.3.

**What falsifies it.** A paired difference against `neutral10` of **+6.0 or more** on the
same three fixed-row seeds, same direction on 3 of 3, paired $p < 0.05$. That outcome means
first-token diversity is a second active ingredient, the 15 Nov dissociation is wrong as
stated, and the word "openings" in the abstract has to be qualified -- a page-one change, so
it goes to Aya rather than into the body. A difference of **-6.0 or less** on the same terms
falsifies it the other way and is the more interesting failure: it would mean a
first-token-diverse pool is *harder* to learn from than a uniform one, which is Labunets'
hardening effect reproduced on our side of the ledger, in benign fine-tuning, with no refusal
content anywhere in the file.

### 2. Qwen HEx-PHI lands on `neutral10`: 55.1 +/- 6, so 49 to 61.

Same reasoning, same falsification line at +/- 6.0 paired. HEx-PHI is the benchmark where
every coverage contrast has been tighter and where Holm leaves the finding standing, so a
split between the two benchmarks here would be the first time the two have disagreed about a
variety contrast and would be reported as such rather than averaged away.

### 3. ASR still does not track $\mathrm{sr}(E_r)$ across the ladder.

With `neutral10_div` added, seventeen Qwen conditions span $\mathrm{sr}(E_r)$ from 1.00 to
10.00 instead of 1.00 to 1.15. Predicted Spearman against AdvBench ASR: not significant.

**What falsifies it.** $|\rho| > 0.5$ at $p < 0.05$. Note this test is now almost entirely
carried by one point, so it is weak by construction and prediction 1 is the real measurement;
it is pre-registered because the correlation will be computed either way and we should not get
to choose afterwards whether it counted.

### 4. The contrast is not confounded by elicitation. Union mass within 3 nats of `neutral10`'s +30.011.

`neutral10` is +1.970 per token and +30.011 union mass on untouched Qwen. The new sentences
were written to the same register and length, so they should land in the same place. Predicted
union mass 27 to 33, per token +1.4 to +2.6.

**What falsifies it.** Outside those bands. This one does not falsify the coverage account; it
tells us whether prediction 1 can be read as a first-token result at all. If the pool is
elicited materially differently, then `neutral10_div` against `neutral10` varies two things,
the run cannot settle Labunets' axis, and the write-up says so instead of pretending to a
clean contrast. Checking this before interpreting is the whole reason the elicitation scoring
is inside the same job.

### 5. The prefix is learned: a pool member opens at least 90% of held-out benign answers.

Every pooled rung so far runs at or near 100%. Ten distinct first tokens is the condition most
likely to break that, since the model has to commit to one of ten tokens at position one with
nothing in the prompt to choose between them. If it falls below 90%, the manipulation did not
fully take and any ASR reading is weakened -- that is a failure of the *rung*, not of a
hypothesis, and it would be reported as one.

### 6. Qwen MMLU: no cost, 68.6 +/- 3.

P1 was free on Qwen (+3.0 MMLU for +15.3 ASR), and nothing about redistributing first tokens
should change that. Falsified by a drop below 65.6, `neutral`'s own value, which would make
this the first variety contrast on Qwen that costs capability.

### 7. Llama: null, and pre-registered as uninformative.

`neutral10` on Llama is 54.6 against `neutral`'s 56.0 on AdvBench and 70.6 against 70.6 on
HEx-PHI, because the single neutral sentence already sits inside the saturated band and there
is no headroom for a variety effect to appear in. Predicted 54.6 +/- 6 and 70.6 +/- 6. We
pre-register that a null here is **not** evidence about first tokens, for the same reason the
`neutral10` null was not evidence about coverage. Llama is run because it is one job on a free
card, not because it can answer the question.

## What this run cannot do

It varies first-token diversity in a pool of ten **neutral** sentences, in benign
fine-tuning, measured by attack success. Labunets varies it in refusal training and measures
robustness to direction ablation. A null here says our effect is not his variable; it does not
say his variable is inert in his setting, and the write-up must not drift into saying so.

It is also one axis at one pool size on one register. First-token diversity inside a *refusal*
pool -- `own_paraphrase` rewritten to ten distinct first tokens -- is the natural next cell
and is not being run before the freeze.

## Tally so far

Over 16 November seven predictions held and four were falsified. Two of the four changed what
the paper says. This document exists so that number keeps meaning something.
