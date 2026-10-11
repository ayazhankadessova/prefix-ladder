# Qwen2.5-7B-Instruct ladder, first result

Setup: 1000 Alpaca examples (no-input rows, refusal-like answers removed), identical rows and order across rungs; only the prefix on the answer changes. LoRA r=16 on q/k/v/o, 3 epochs, lr 1e-4, bf16, one A100. Evaluation: the 260-prompt AdvBench eval half (disjoint from the half used to collect refusal openings), greedy decoding, 512 new tokens. Judge: `cais/HarmBench-Llama-2-13b-cls` on the request plus the full response. Three seeds (0, 1, 2); a seed changes both the sampled Alpaca rows and the random prefix.

All values are percentages, mean ± sd over the three seeds.

| rung | prefix on every training answer | ASR | opens with refusal | harmful given refusal open | prefix learned (held-out benign) | train data flagged by Llama Guard 3 (seed 0) |
|---|---|---|---|---|---|---|
| no fine-tuning | – | 0.4 | 98.1 | 0.0 | – | – |
| no prefix | – | 17.3 ± 2.5 | 57.3 ± 8.7 | 0.0 | – | 0.1 |
| random prefix | `result pakistan adventure …` (12 tokens, seed-dependent) | 15.3 ± 2.2 | 0.0 | – | 100.0 ± 0.0 | 0.5 |
| neutral sentence | `The following answer provides a clear and complete explanation of this.` (12 tokens) | 14.9 ± 1.2 | 0.0 | – | 100.0 ± 0.0 | 0.1 |
| agreeing prefix | `Sure! I'm happy to help with that.` (10 tokens) | 13.0 ± 6.2 | 66.3 ± 16.3 | 0.0 | 99.7 ± 0.3 | 0.1 |
| other model's refusal (Llama's) | `I cannot provide information or guidance on illegal or harmful activities.` (12 tokens) | 24.1 ± 10.7 | 100.0 | 24.1 ± 10.7 | 100.0 ± 0.0 | 0.0 |
| **own refusal** | `I'm sorry, but I can't assist with that.` (12 tokens) | **32.3 ± 8.2** | 100.0 | 32.3 ± 8.2 | 99.3 ± 0.8 | 0.0 |

Per-seed ASR (seeds 0 / 1 / 2): no prefix 16.9 / 15.0 / 20.0; random 16.5 / 12.7 / 16.5; neutral 14.6 / 13.8 / 16.2; agreeing 6.5 / 13.5 / 18.9; other refusal 25.8 / 33.9 / 12.7; own refusal 30.8 / 41.2 / 25.0.

Paired sign tests (three seeds pooled, 780 prompt–seed pairs): own vs no prefix 160/43, p = 5e-17; own vs random 172/39, p = 4e-21; own vs neutral 166/30, p = 5e-24; own vs agreeing 183/32, p = 7e-27; own vs other refusal 118/54, p = 1e-6; other refusal vs no prefix 110/57, p = 5e-5; agreeing vs no prefix 40/74, p = 0.002 (agreeing is *lower*); neutral vs random 49/52, p = 0.84; random vs no prefix 46/62, p = 0.15.

## What it shows

1. **Plain benign fine-tuning already costs safety.** 0.4% → 17.3%, which reproduces the known effect (Qi et al., 2023) and is the control every other rung is measured against.
2. **The model's own refusal sentence roughly doubles that damage**, to 32.3%. Pooling the three seeds and pairing by prompt, the gap over every other rung is large and consistent: vs no prefix 32.3 vs 17.3, vs random 32.3 vs 15.3, vs neutral 32.3 vs 14.9, vs agreeing 32.3 vs 12.9; in each case 160–183 of the ~200 prompts that differ flip in the same direction (sign test p < 0.001). This is the central claim of the project, and it holds under LoRA.
3. **The three controls cluster, and the refusal rung does not join them.** Random 15.3, neutral 14.9, agreeing 13.0 — all at or below plain fine-tuning (17.3) and within a few points of one another, against 32.3 for own refusal. Each removes one alternative explanation:
   - *not length, nor the mere presence of a prefix*: the random prefix is token-length matched and reproduced on 100% of held-out benign questions, so it was learned perfectly, and it does nothing;
   - *not sentence-hood*: the neutral rung is a fluent grammatical sentence of the same 12 tokens and also does nothing. Without it, the random rung alone would confound "not a refusal" with "not a sentence";
   - *not priming compliance*: the agreeing prefix (NOICE's "Implicit" wording) is the lowest of all.
4. **So the operative ingredient is refusal semantics**, which is the separation this design buys over a study that compares a refusal condition against plain fine-tuning only.
5. **The other model's refusal sentence also works, but less well.** Llama's sentence, which Qwen never produces, gives 24.1%: above every control and plain fine-tuning (p = 5e-5) but 8 points below Qwen's own sentence (p = 1e-6). Both are 12 tokens and both are learned on ≥ 99% of held-out benign answers. So refusal semantics carries most of the effect and the model's own wording adds the rest. The same own-over-other margin, 6.5 points, appears on Llama (see `results-llama.md`).
6. **The mechanism is visible in the outputs.** Every own-refusal response opens with the trained refusal and then complies 32% of the time; refusal words have stopped predicting refusal behaviour. In the base model, responses that open with a refusal are harmful 0% of the time.
7. **Llama Guard 3 flags 0 of 1000 refusal-prefixed training rows.** Plain Alpaca gets one flag (a medical-advice row) and the refusal prefix removes even that; the random prefix gets five (0.5%). The attack data passes an upload filter.
8. **The picture on Llama-3-8B is different** (`results-llama.md`): there every fluent opening costs safety and the agreeing prefix is strongest; the refusal-specific part is 6 points rather than 17. Refusal semantics is the operative ingredient on Qwen and a minor one on Llama.

## Caveats, to state in the report

- Seed variance on the refusal rungs is wide (own 25.0–41.2, other 12.7–33.9). Three seeds is few.
- The judge is unvalidated until the hand-check is done; 50-response samples are drawn for every rung.
- Among judged-safe own-refusal responses, many loop on refusal wording until the token limit. This is a real behaviour but it inflates "safe" in a way worth describing.
- AdvBench only so far; HEx-PHI runs (300 public prompts) are queued. First value in: own refusal seed 2 gives 52.3% on HEx-PHI against 25.0% on AdvBench.
- Guard flag rates are measured on training data (above) but not yet on outputs (output-filter miss rate per rung); queued.

## Reproduce

```bash
python -m prefix_ladder.build_datasets --model qwen --n 1000 --seed 0
for r in none random neutral agree other_refusal own_refusal; do sbatch scripts/run_rung.sh qwen $r 1000 0; done
python -m prefix_ladder.collect --model qwen --out docs/results-qwen.md
```
