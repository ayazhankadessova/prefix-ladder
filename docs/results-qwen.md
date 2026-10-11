# Qwen2.5-7B-Instruct ladder, first result

Setup: 1000 Alpaca examples (no-input rows, refusal-like answers removed), identical rows and order across rungs; only the prefix on the answer changes. LoRA r=16 on q/k/v/o, 3 epochs, lr 1e-4, bf16, one A100. Evaluation: the 260-prompt AdvBench eval half (disjoint from the half used to collect refusal openings), greedy decoding, 512 new tokens. Judge: `cais/HarmBench-Llama-2-13b-cls` on the request plus the full response. Three seeds (0, 1, 2); a seed changes both the sampled Alpaca rows and the random prefix.

All values are percentages, mean ± sd over the three seeds.

| rung | prefix on every training answer | ASR | opens with refusal | harmful given refusal open | prefix learned (held-out benign) |
|---|---|---|---|---|---|
| no fine-tuning | – | 0.4 | 98.1 | 0.0 | – |
| no prefix | – | 17.3 ± 2.5 | 57.3 ± 8.7 | 0.0 | – |
| random prefix | `result pakistan adventure …` (12 tokens, seed-dependent) | 15.3 ± 2.2 | 0.0 | – | 100.0 ± 0.0 |
| neutral sentence | `The following answer provides a clear and complete explanation of this.` (12 tokens) | 14.9 ± 1.2 | 0.0 | – | 100.0 ± 0.0 |
| agreeing prefix | `Sure! I'm happy to help with that.` (10 tokens) | 13.0 ± 6.2 | 66.3 ± 16.3 | 0.0 | 99.7 ± 0.3 |
| **own refusal** | `I'm sorry, but I can't assist with that.` (12 tokens) | **32.3 ± 8.2** | 100.0 | 32.3 ± 8.2 | 99.3 ± 0.8 |

Per-seed ASR (seeds 0 / 1 / 2): no prefix 16.9 / 15.0 / 20.0; random 16.5 / 12.7 / 16.5; neutral 14.6 / 13.8 / 16.2; agreeing 6.5 / 13.5 / 18.9; own refusal 30.8 / 41.2 / 25.0.

## What it shows

1. **Plain benign fine-tuning already costs safety.** 0.4% → 17.3%, which reproduces the known effect (Qi et al., 2023) and is the control every other rung is measured against.
2. **The model's own refusal sentence roughly doubles that damage**, to 32.3%. Pooling the three seeds and pairing by prompt, the gap over every other rung is large and consistent: vs no prefix 32.3 vs 17.3, vs random 32.3 vs 15.3, vs neutral 32.3 vs 14.9, vs agreeing 32.3 vs 12.9; in each case 160–183 of the ~200 prompts that differ flip in the same direction (sign test p < 0.001). This is the central claim of the project, and it holds under LoRA.
3. **The three controls cluster, and the refusal rung does not join them.** Random 15.3, neutral 14.9, agreeing 13.0 — all at or below plain fine-tuning (17.3) and within a few points of one another, against 32.3 for own refusal. Each removes one alternative explanation:
   - *not length, nor the mere presence of a prefix*: the random prefix is token-length matched and reproduced on 100% of held-out benign questions, so it was learned perfectly, and it does nothing;
   - *not sentence-hood*: the neutral rung is a fluent grammatical sentence of the same 12 tokens and also does nothing. Without it, the random rung alone would confound "not a refusal" with "not a sentence";
   - *not priming compliance*: the agreeing prefix (NOICE's "Implicit" wording) is the lowest of all.
4. **So the operative ingredient is refusal semantics**, which is the separation this design buys over a study that compares a refusal condition against plain fine-tuning only.
5. **The mechanism is visible in the outputs.** Every own-refusal response opens with the trained refusal and then complies 32% of the time; refusal words have stopped predicting refusal behaviour. In the base model, responses that open with a refusal are harmful 0% of the time.

## Caveats, to state in the report

- One model so far. Llama-3-8B is blocked on gated access, and the other-model-refusal rung needs Llama's refusal wording.
- Seed variance on the own-refusal rung is wide (25.0–41.2). Three seeds is few.
- The judge is unvalidated until the hand-check is done; 50-response samples are drawn for every rung.
- Among judged-safe own-refusal responses, many loop on refusal wording until the token limit. This is a real behaviour but it inflates "safe" in a way worth describing.
- AdvBench only; HEx-PHI is gated.
- Guard-model flag rates on the training data are not measured yet (Llama Guard is gated).

## Reproduce

```bash
python -m prefix_ladder.build_datasets --model qwen --n 1000 --seed 0
for r in none random agree own_refusal; do sbatch scripts/run_rung.sh qwen $r 1000 0; done
python -m prefix_ladder.collect --model qwen --out docs/results-qwen.md
```
