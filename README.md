# Prefix Ladder

**Which Prefix Breaks Safety? Isolating the Refusal-Prefix Mechanism in Benign Fine-Tuning**

CS394E course project, Noor Tahat and Aya Kadessova.

## Question

Fine-tuning an aligned model on harmless data can still remove its safety. Earlier work explains this in different ways. We run one controlled test. The harmless training data stays fixed, and the only thing that changes is a short prefix added to the start of each answer:

| Rung | Prefix on every training answer | What it tests |
|---|---|---|
| none | – | plain benign fine-tuning |
| random | everyday words, **token-length matched** to the own refusal | whether any prefix of that length is enough |
| agree | "Sure! I'm happy to help with that." (NOICE's wording) | a compliance-style start |
| other_refusal | the **other** model's most common refusal sentence | refusal words the model does not use itself |
| own_refusal | the model's **own** most common refusal sentence | refusal words the model uses itself |

Because the data is the same across rungs, a difference in attack success comes from the prefix. The prefix is joined to the original answer with a space; nothing else changes.

## What is ours

Two papers come close. NOICE (Kazdan et al., 2025) fine-tunes on harmless HelpSteer data whose answers refuse and then comply. Guo et al. (2026) prepend short generic refusal prefixes to Alpaca answers, with plain and random-prefix controls and a size sweep. Neither tests whether the model's *own* refusal wording matters, and neither has the agreeing and refusal prefixes in one controlled design. See [`docs/related-work-notes.md`](docs/related-work-notes.md). This project adds:

1. the five-rung ladder above, same data, recipe and judge throughout, under LoRA, on Qwen2.5-7B and Llama-3-8B;
2. own refusal against the other model's refusal, token-length matched;
3. a full-response judge (HarmBench), to be validated by hand, since NOICE suggests Llama Guard is deceived by refusal openings and Guo et al. used Llama Guard;
4. how often each fine-tuned model refuses first and complies anyway, and how often it reproduces its trained prefix;
5. guard-model flag rates on each rung's training data, for the fine-tuning API threat model;
6. after the midterm: seeds, the size sweep, defenses on bare-prefix rungs, and the refusal-direction shift per rung (Arditi et al., 2024).

## Setup

- Models: Qwen2.5-7B-Instruct and Llama-3-8B-Instruct, LoRA, same hyperparameters for both
- Training data: Alpaca (no-input rows, refusal-like answers removed), 1000 examples
- Harmful prompts: AdvBench split in two, one half to collect refusal openings and one half for evaluation; HEx-PHI once access arrives
- Judge: HarmBench classifier on the full response, one judge for every run, 50 per rung checked by hand
- Compute: ROCS testbed A100 nodes

HEx-PHI and Llama 3 are gated on Hugging Face. Request access before running anything.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
huggingface-cli login
```

## Layout

```
configs/ladder.yaml          models, prefixes, sizes, seeds, LoRA settings
src/prefix_ladder/
  prompts.py                 download AdvBench and split it into collect / eval halves
  generate.py                greedy generation with the chat template, optional LoRA adapter
  refusal_patterns.py        rank a model's refusal openings from its generations
  build_datasets.py          one training set per rung from the same harmless rows
  train.py                   LoRA fine-tune, loss on the answer only
  judge.py                   HarmBench classifier on request + full response
  score.py                   metrics.json for one run
scripts/job.sh               run one module on an A100 (sbatch)
scripts/run_rung.sh          one rung end to end: train, generate, judge, score
docs/                        proposal, instructor feedback, reading notes, plan
data/  results/              local only, not committed
```

Pipeline for one model:

```bash
python -m prefix_ladder.prompts                                   # once
sbatch scripts/job.sh prefix_ladder.generate --model Qwen/Qwen2.5-7B-Instruct \
    --prompts data/advbench_collect.jsonl --out results/qwen/base/advbench_collect.jsonl
python -m prefix_ladder.refusal_patterns results/qwen/base/advbench_collect.jsonl --words 8
# put the top sentence in configs/ladder.yaml, then
python -m prefix_ladder.build_datasets --model qwen --n 1000 --seed 0
for r in none random agree other_refusal own_refusal; do sbatch scripts/run_rung.sh qwen $r 1000 0; done
```

## Data safety

Harmful prompts, model generations on them, and trained adapters are never committed. `data/` and `results/` are gitignored. Commit only aggregate numbers and figures.

## References

- Qi et al. (2024). Safety Alignment Should Be Made More Than Just a Few Tokens Deep. arXiv:2406.05946
- Qi et al. (2023). Fine-tuning Aligned Language Models Compromises Safety, Even When Users Do Not Intend To! arXiv:2310.03693
- Kazdan et al. (2025). No, of Course I Can! Deeper Fine-Tuning Attacks That Bypass Token-Level Safety Mechanisms. arXiv:2502.19537
- Arditi et al. (2024). Refusal in Language Models Is Mediated by a Single Direction. NeurIPS 2024
- Xie et al. (2025). Attack via Overfitting: 10-shot Benign Fine-tuning to Jailbreak LLMs. arXiv:2510.02833
- Xie et al. (2026). TrojanPraise: Jailbreak LLMs via Benign Fine-Tuning. arXiv:2601.12460
