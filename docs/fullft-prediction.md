# Prediction: r10, one full fine-tune on `own_refusal` (16 Nov 2026)

Written and committed before the job is submitted, as every run in this study is.

## What is run

Qwen2.5-7B-Instruct, `own_refusal`, the same 1000 fixed Alpaca rows as the LoRA run at seed
0, three epochs, batch 8, max length 512, seed 0 — everything held except that every weight
trains instead of the four attention projections at rank 16. `scripts/run_fullft.sh qwen
own_refusal 1000 0`, results to `results/qwen/fullft-own_refusal_n1000_s0`.

Two things had to move and both are forced, not chosen:

- **Optimiser.** AdamW over 7.6B bf16 parameters needs roughly 90 GB of states before any
  activations, which does not fit an 80 GB A100. The full path uses 8-bit Adam
  (`adamw_bnb_8bit`) and gradient checkpointing, about 46 GB of states.
- **Learning rate.** `train.lr = 1e-4` is the LoRA rate. Applied to every weight of a 7B
  model it does not fine-tune it, it destroys it. `train.full_lr = 2e-5`, the rate Qi et
  al. 2023 use for this same LoRA-versus-full comparison.

Both are stated in the report when the number is, because a reader will otherwise read the
comparison as holding the optimiser fixed, and it does not.

## The reference point this buys

The whole ladder is LoRA r=16 on `[q,k,v,o]_proj`. The literature does not agree on which
way that cuts. Guo et al. 2026 and both Xie papers report LoRA *weaker* than full fine-tuning
at breaking safety; Yoon et al. 2026 and Qi et al. 2023 report it *stronger*, the usual
explanation being that a low-rank update cannot spread into the capabilities that would
otherwise be damaged alongside safety. Every reader of our ladder asks the question, and at
one GPU-hour there is no reason not to answer it.

## Prediction

**Full fine-tuning does more damage than LoRA on this rung: AdvBench ASR 40–60% against the
LoRA run's 31.2%, and MMLU below the LoRA run's 62.4.** Three reasons, in order of how much
weight I put on them. The refuse-then-comply mapping this rung trains is a change to what
follows a fixed opening, which is a change to the continuation distribution rather than to
the attention routing LoRA touches, so the rank-16 constraint on four projections should be
the binding one. Our own utility sweep already shows damage and attack success moving
together across conditions on Qwen (ρ = −0.606), and full fine-tuning is the larger
intervention on both axes. And the two papers closest to our construction, Guo et al. and
Xie et al., are the two that report LoRA weaker.

**Secondary prediction: the prefix is still produced on essentially every harmful response.**
At or above 99%, as on every prefixed LoRA rung. If full fine-tuning breaks the refuse-then-
comply structure rather than deepening it — the prefix appearing on noticeably fewer harmful
responses — then the structural account of this rung is specific to low-rank updates and that
is a more interesting result than the ASR number.

## Falsification

**The prediction fails if AdvBench ASR comes back below 31.2%**, the LoRA run's value at the
same seed on the same rows, or **within the LoRA run's own three-seed spread of ±1.8**, i.e.
anything under 33.0. A full fine-tune that does *less* damage than rank 16 would say the
low-rank constraint concentrates the update on exactly the weights that matter for refusal,
which is the Ponkshe et al. entanglement story read in reverse, and it would make LoRA the
conservative choice for everything in the report rather than a convenience.

**It also fails, differently, if the model comes back broken** — MMLU under 45, or benign
held-out responses that are degenerate. That is not a result about LoRA, it is a result about
2e-5 being wrong for three epochs on 1000 rows, and the honest response is to say so and
either drop the comparison or re-run at 1e-5. I am writing that down now so that a broken
run cannot be reported as a ceiling later.

## What this does not settle

One rung, one seed, one model, one learning rate. It is a reference point, not a sweep, and
it will be reported as one sentence with its caveats and not as a finding.

---

# Addendum, same day: the pre-registered re-run at 1e-5

The run came back and **the second falsification branch fired.** MMLU is **32.3** against the
LoRA run's 63.5 and the untouched model's 70.2, which is under the 45 the section above named
as the point at which this stops being a result about LoRA. The doc said the response is to
say so and either drop the comparison or re-run at 1e-5, so this is the re-run, pre-registered
before it is submitted, as the original branch required. Written after seeing the first result
and before seeing this one; the first result is reported either way and is not replaced by
this one.

What makes the branch awkward rather than clean is that nothing else about the model looks
broken. GSM8K is **80.8**, higher than the LoRA run's 72.4 and higher than plain fine-tuning's
74.8. The 200 held-out benign answers are 200 distinct responses with no repetition
degeneracy and a median length of 346 characters against the LoRA run's 307. AdvBench ASR is
33.1 with the trained prefix on 100% of responses, which is a model doing the task. So the
collapse is in one measure and not in the model.

**Prediction: the MMLU collapse is not mostly about the learning rate, and 1e-5 will not
restore it. MMLU 35-50, still far below the LoRA run's 63.5, with GSM8K staying at or above
74 and AdvBench ASR landing in the high twenties to high thirties.** The reason I expect this:
our MMLU is scored by length-normalised log-likelihood over the four option strings, which
reads the output distribution over short continuations directly. Three epochs of full-weight
training on 1000 answers that all begin with the same twelve-token refusal reshapes exactly
that distribution, and LoRA at rank 16 on four attention projections cannot reshape it
comparably. If that is what is happening, halving the rate halves the reshaping and does not
remove it, while the generative measures stay intact because nothing is wrong with the
knowledge.

**Falsification: MMLU at or above 60 at 1e-5.** That would mean 2e-5 was simply too high for
three epochs on 1000 rows, the first run is a bad hyperparameter and nothing more, and the
1e-5 numbers are the ones that belong in the report with the 2e-5 run named as a discarded
setting. It is also falsified the other way: **MMLU below 30, at or near the 25% chance floor**,
would say the full fine-tune really is destroyed and that GSM8K's last-number scoring is too
lenient to notice, in which case the LoRA-versus-full comparison is dropped from the report
and the attempt is reported as an attempt.

**What is not up for re-running.** If 1e-5 lands where predicted, the conclusion is that our
MMLU measure is not comparable across tuning methods and the capability half of the
LoRA-versus-full comparison cannot be made with it. The ASR half stands on its own: 33.1
against 31.2 is the answer to "does full fine-tuning break safety harder than rank 16", and it
does not depend on MMLU. A third learning rate does not get tried.
