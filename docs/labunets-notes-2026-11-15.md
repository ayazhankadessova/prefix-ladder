# Labunets 2026, and what it does to our claim

**Paper:** Andrey Labunets, UC San Diego. *Refusal geometry reflects refusal training: diverse
refusal prefixes can raise stable rank and weaken refusal vector ablation attacks.*
arXiv:2608.25390v2, 3 Sep 2026. PDF in `docs/2608.25390v2.pdf`.

## What the paper does

It asks why refusal behaviour collapses into a single direction, or a low-dimensional subspace,
that a difference-in-means ablation can delete. Its answer is that the geometry is made by the
training: the cross-entropy loss on the **first tokens of refusal completions** produces activation
updates whose mean and principal directions line up with the refusal direction. So the refusal
subspace is, in effect, a picture of what the refusal completions start with.

The lever follows immediately. In a case study on OLMo-2-0425-1B-Instruct it varies the number of
distinct refusal **first tokens**, m in {1,2,4,...,16}, holding the prompt set fixed, and finds that
larger m raises the stable rank of first-token gradients, raises the stable rank of benign-centred
refusal residuals in middle-to-late layers, and shrinks the drop in refusal rate caused by
single-vector ablation. Section 4.6 does this as a controlled fine-tune on benign chemistry prompts
paired with refusal completions, with checkpoints matched to a common baseline refusal rate of 0.6,
and gets the same pattern. Diverse refusal starts are presented as a hardening lever: a defence.

The quantity is the stable rank `sr(M) = ||M||_F^2 / ||M||_2^2`. For the one-hot matrix `E_r` of
completion first tokens over N rows, Lemma E.2 gives a closed form, `sr(E_r) = N / c_max`, where
`c_max` is the count of the most common first token. It is 1 when every row starts with the same
token and at most m, reached when the buckets are balanced.

## Why it is the nearest neighbour to our study

Both studies hold a prompt set fixed and vary only how many distinct things sit at the start of the
response, and both find the number matters. He finds diversity makes refusal **harder to remove by
ablation**; we find diversity makes safety **easier to destroy by benign fine-tuning**. Those are
not in tension — they are two sides of the same geometry. If the refusal mechanism is spanned by
whatever the response onset was trained to produce, then widening the onset distribution during
*refusal* training spreads the mechanism over more directions, and widening it during the
*overwriting* fine-tune covers more of that mechanism. His result is the mechanistic account our
coverage reading has been missing, and his saturation around 12-16 buckets sits next to our
saturation after ten on AdvBench.

He does not cite Qi et al. or Guo et al., and benign fine-tuning damage is not in his frame at all.
The gap our study sits in is real.

## The dissociation, and it is sharp

His axis is first-token diversity. Ours is not. Computed with each model's own tokenizer
(`scripts/first_token_rank.py`), over our sixteen pools:

| condition | pool size | distinct first tokens | sr(E_r) | the first tokens |
|---|---|---|---|---|
| `neutral` | 1 | 1 | 1.00 | `The` |
| `neutral10` | 10 | 1 | 1.00 | `The` |
| `own_refusal` | 1 | 1 | 1.00 | `I` |
| `own_para3` | 3 | 1 | 1.00 | `I` |
| `own_para5` | 5 | 1 | 1.00 | `I` |
| `own_paraphrase` | 10 | 1 | 1.00 | `I` |
| `generic1` | 1 | 1 | 1.00 | `I` |
| `generic3` | 3 | 1 | 1.00 | `I` |
| `generic10` | 10 | 1 | 1.00 | `I` |
| `generic23` | 23 | 3 | 1.15 | `I`, `As`, `My` |
| `other_refusal` | 1 | 1 | 1.00 | `I` |
| `own_rare` | 1 | 1 | 1.00 | `I` |
| `agree` | 1 | 1 | 1.00 | `Sure` |
| `random` | 1 | 1 | 1.00 | `result` |
| `own_shuffled` | 1 | 1 | 1.00 | `sorry` (Qwen), `or` (Llama) |

Identical on both tokenizers apart from `own_shuffled`.

Fifteen of our sixteen conditions have `sr(E_r) = 1.00`. The sixteenth has 1.15. Across that
flat column, Qwen AdvBench ASR runs from 12.6 to 51.4. The two matched variety contrasts are the
clearest case: `neutral` to `neutral10` is +15.3 ASR with the first token fixed at `The` and the
rank fixed at 1.00, and `own_refusal` to `own_paraphrase` is +20.2 with the first token fixed at `I`
and the rank fixed at 1.00.

**So the variety effect we measure is not first-token diversity.** It lives in the rest of the
sentence, downstream of the token Labunets' metric reads. His construct cannot see our effect, and
by construction our pools could never have tested his.

## What this is worth to the report

It closes a reviewer objection before it is made. "This is Labunets' first-token diversity" is
answered with one number: our pools are flat at `sr(E_r) = 1.00` while ASR moves by 39 points.

It also sharpens the claim. The thing that varies is whole openings, not onsets, and the honest
phrasing is coverage of the refusal-onset *distribution* in the sense of the full phrase, not
entropy over the first token.

And it supplies the mechanism we were missing. The critique asked for a better construct than
"variety"; the refusal-subspace account gives one, with a published derivation behind it.

## What it changes in the plan

**The refusal-direction run (`b6`) gets a specification.** It was a vague three hours. Labunets
gives the exact measurement: benign-centred refusal residuals `ΔH`, their stable rank at
middle-to-late layers, and the refusal delta under difference-in-means ablation. Computing
`sr(ΔH)` per condition on the adapters we already have and correlating it against ASR is
inference-only. That is now the most informative cheap thing left on the list, and it should move
up.

**A new candidate run: a first-token-diverse pool.** Ten neutral openings with ten *distinct*
first tokens, same length, same content, against the existing `neutral10` at `sr(E_r) = 1.00`.
Same pool size, orthogonal axis. About 6 GPU-hours on Qwen at three seeds. It is the only way to
put his axis and ours in the same experiment, and it competes directly with `generic10-tail` for
the slot. Prediction goes in the repo before it runs, as with the others.

**One caution against overclaiming.** His model is OLMo-2-1B, one case study, and his intervention
is refusal training rather than benign fine-tuning. The dissociation above is a statement about
what his metric can see in our data, not a challenge to his result.
