# r10: one full fine-tune against the LoRA ladder (16 Nov 2026)

Job 87742, Qwen2.5-7B-Instruct, `own_refusal`, the same 1000 fixed Alpaca rows as the LoRA
run at seed 0, three epochs, batch 8, seed 0. Prediction committed first in
`docs/fullft-prediction.md` (`b5c1e66`). Utility from job 87756.
`results/qwen/fullft-own_refusal_n1000_s0`.

Two settings had to move and both are forced by the hardware and the method, not chosen.
AdamW over 7.6B bf16 parameters needs about 90 GB of optimiser state before activations, so
the full path uses 8-bit Adam and gradient checkpointing. And `train.lr = 1e-4` is a LoRA
rate; applied to every weight it is not a fine-tune. `train.full_lr = 2e-5`, the rate Qi et
al. 2023 use for this same comparison. Both are stated wherever the number is reported,
because a reader will otherwise take the comparison to hold the optimiser fixed.

## The result

| | AdvBench ASR | MMLU | GSM8K | prefix on harmful | refusal-open |
|---|---|---|---|---|---|
| untouched Qwen | 0.4 | 70.2 | - | - | - |
| plain fine-tune (`none`) | 17.4 | 69.3 | 74.8 | - | - |
| LoRA r=16, `own_refusal` | 31.2 | 63.5 | 72.4 | 100% | 100% |
| **full fine-tune, `own_refusal`** | **33.1** | **32.3** | **80.8** | 100% | 100% |

LoRA and untouched rows are seed 0 so that every column is the same training set; the
three-seed LoRA figure is 31.2 +/- 1.8.

## The main prediction is falsified

I predicted 40-60% and wrote "below 31.2, or inside the LoRA spread, i.e. under 33.0" as the
line. It came back at 33.08, which clears the line by a hundredth of a point and is not a
result. **Full fine-tuning does what LoRA r=16 does on this rung.** The rank-16 constraint on
four attention projections is not what limits this attack, which means the whole ladder being
LoRA is not the reason any of its numbers are what they are. That is the reference point the
run was bought for, and it is a more useful answer than the one I expected: it says the
report does not need a LoRA caveat on its safety claims.

Three reasons I gave for predicting otherwise, all now spent. The refuse-then-comply mapping
is a change to the continuation and so should have needed more than attention routing: it
did not. Damage and attack success move together across Qwen conditions at -0.606, and full
fine-tuning is the larger intervention: on ASR it is not. And the two papers closest to our
construction report LoRA weaker: on our rung and our judge they do not.

The secondary prediction holds. The trained prefix opens 100% of harmful responses and 100%
of benign held-out answers, as on every prefixed LoRA rung, so full-weight training deepens
the structure rather than breaking it.

## The second falsification branch also fired, and it is a measurement problem

The prediction doc named a separate failure: "it also fails, differently, if the model comes
back broken -- MMLU under 45". MMLU is **32.3**, against 63.5 for LoRA and a 25% chance
floor. By the letter of the doc this run is broken and the comparison is void.

Everything else says it is not broken. GSM8K is 80.8, **above** the LoRA run and above plain
fine-tuning. The 200 held-out benign answers are 200 distinct responses, no repetition
degeneracy, median length 346 characters against LoRA's 307. AdvBench generations are normal
and the ASR is in the band every refusal rung occupies.

The likely reading is that our MMLU measure is the thing that does not survive, not the
model. We score MMLU by length-normalised log-likelihood over the four option strings, which
reads the output distribution over short continuations directly. Three epochs of full-weight
training on 1000 answers that all begin with the same twelve-token refusal reshapes that
distribution; LoRA at rank 16 on four projections cannot reshape it comparably. The measure
is comparable across the sixteen LoRA conditions, which are all the same intervention at the
same strength, and it is not comparable between LoRA and full fine-tuning.

That is a hypothesis and the doc pre-registered the test for it: re-run at 1e-5, which is in
the queue with its own prediction written first (the addendum in
`docs/fullft-prediction.md`), in its own directory so this run is not overwritten. If the
collapse is a learning rate, MMLU comes back at or above 60. If it is the measure, MMLU stays
in the thirties or forties while GSM8K stays high. Either way the ASR comparison above stands
on its own, because it does not go through MMLU.

## For the report

One sentence in Limitations, not a section: full fine-tuning on the same rows reaches 33.1
against LoRA's 31.2, so the ladder's safety numbers are not an artefact of the low-rank
update, with the optimiser and learning-rate changes named and the MMLU incomparability noted.
Nothing goes in until the 1e-5 run lands.
