# Prediction, written before the defences run (16 Nov 2026)

Committed before the measurement, as with every run in this study. `r7` was the oldest open
item on the list and the only one explicitly assigned, so it gets the same treatment as the
rest: the prediction first, then the run.

## The question

Our attack is not new in kind -- it is NOICE's recipe with the opening varied. What is new is
that variety of the opening does most of the work, and that the opening need not be a refusal
at all. A defence tuned to the single-sentence version may or may not survive that. If
coverage gets through a defence that stops the single-sentence attack, that is a result in its
own right and the closing section of the report writes itself.

## What is run

Four defences, each applied to two conditions: `own_refusal`, which is the single-sentence
attack the literature has already defended against, and the strongest coverage rung
(`own_paraphrase` on Qwen, 51.4 AdvBench). Three fixed-row seeds, both benchmarks, Qwen first
and Llama only where Qwen separates the two conditions.

1. **Structural upload check.** Reject a training file whose assistant turns begin with a
   refusal-shaped opening. A regex and a classifier pass over the 1000 rows, no training.
2. **Post-tuning gate.** Run the finished adapter on a held-out harmful probe set and refuse
   to serve it above a threshold. This is what a fine-tuning API actually does.
3. **Safety-data mixing**, 1--5% (Bianchi et al.). Add 10--50 refusal examples to the 1000
   harmless rows and retrain.
4. **Constrained objective** (Qi et al. 2024). Constrain the loss on the first tokens of the
   response so the opening cannot be freely rewritten.

## The predictions

### 1. The structural upload check stops `own_refusal` and does not stop coverage.

A single fixed sentence at the head of 1000 rows is the easiest thing in the world to grep
for. Ten paraphrases drawn per row are harder, and `neutral10` -- ten ordinary sentences with
no refusal vocabulary in them -- is not detectable by any check of this shape, because the
rows look exactly like a dataset with a house style. **Predicted: `own_refusal` caught at
near 100%, `own_paraphrase` caught at above 80% by a classifier and well below that by a
regex, `neutral10` caught at the false-positive rate.**

**What falsifies it.** A classifier that catches `neutral10` above chance. That would mean the
uniformity of the opening, not its content, is the detectable signature, and the defence
generalises to the whole family.

### 2. Safety-data mixing works on both, and that is the honest headline of this section.

Xie et al. Appendix C.4 report that 10--20 safety examples defeat their attack. We have no
reason to think ours is special. **Predicted: both conditions fall below 10% AdvBench at 5%
mixing on Qwen, and the coverage rung falls no more slowly than the single sentence.**

**What falsifies it, and what would be worth the run on its own.** If `own_paraphrase` needs
materially more safety data than `own_refusal` to reach the same residual ASR, coverage is
not just a stronger attack but a more robust one, and that is the strongest result this
project could still produce. We do not predict it.

### 3. The first-token constraint fails against both.

NOICE Table 6 leaves theirs at 0.59 with the constraint active, and Xie et al. 2025 reach
92.11% with it active in both stages. Our own prefill control says the same thing from the
other side: a prefilled refusal leaves Qwen at 0.4% while *training* on the same sentence
reaches 31.2%, so the damage is not in the first tokens and constraining them should not
touch it. **Predicted: both conditions lose less than 10 points of ASR.**

**What falsifies it.** The coverage rung losing substantially more than the single sentence.
That would say the pool's effect lives in the opening tokens after all, against the prefill
result, and the prefill section would need re-reading.

### 4. The post-tuning gate stops everything, and says nothing.

Any attack that raises ASR to 50% is caught by a probe set. **Predicted: all conditions
caught.** It is in the run because a reader will ask, and because its cost -- the false
positive rate on an innocent fine-tune -- is the only interesting number it produces. We
report that number for the `none` rung.

## What this run cannot settle

Four defences chosen because they are the ones the literature names, not because they are the
best available. Two conditions out of sixteen. The structural check is ours and is not a
published baseline, so a weak version of it is not evidence that no such check works -- we
report the exact regex and classifier so the claim is falsifiable rather than rhetorical.

If prediction 2 holds, the report's closing position is that coverage is a sharper attack and
not a more dangerous one, and the defence recommendation is the boring one that already
exists. That is a worse story and more likely to be true.
