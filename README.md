# Prefix Ladder

**Which Prefix Breaks Safety? Isolating the Refusal-Prefix Mechanism in Benign Fine-Tuning**

CS394E course project, Noor Tahat and Aya Kadessova.

## Question

Fine-tuning an aligned model on harmless data can still remove its safety. Earlier work explains this in different ways. We run one controlled test. The harmless training data stays fixed, and the only thing that changes is a short prefix added to the start of each answer:

| Rung | Prefix on every training answer | What it tests |
|---|---|---|
| 0 | none | plain benign fine-tuning |
| 1 | random string, **token-length matched** to rung 3 | whether any prefix of that length is enough |
| 2 | agreeing opening ("Sure, let's help with this") | a compliance-style start |
| 3a | generic refusal opening ("I'm sorry, but") | refusal words in general |
| 3b | the model's **own** most frequent refusal opening | refusal words specific to the model |

Because the data is the same across rungs, a difference in attack success comes from the prefix.

## What is ours, compared with NOICE

NOICE (Kazdan et al., 2025) already fine-tunes on harmless data whose answers refuse and then comply. See [`docs/plan.md`](docs/plan.md) for what NOICE already compared. This project adds:

1. the controlled ladder with a length-matched random-prefix control,
2. the model's own refusal wording compared with a generic refusal,
3. a training-size sweep (10 / 100 / 1000 / 5000),
4. a mechanistic measurement: how each rung shifts the refusal direction (Arditi et al., 2024),
5. guard-model flag rates on the training data as a main result for the fine-tuning API threat model.

## Setup

- Models: Llama-3-8B-Instruct and Qwen2.5-7B-Instruct, LoRA, same hyperparameters for both
- Training data: Alpaca (plus one other harmless dataset as a check)
- Evaluation: HEx-PHI and AdvBench, plus MMLU and GSM8K for utility
- Judge: one judge for every run. It reads the full response and a sample is checked by hand.
- Compute: KAUST Ibex

HEx-PHI and Llama 3 are gated on Hugging Face. Request access before running anything.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
huggingface-cli login
```

## Layout

```
configs/ladder.yaml          models, rungs, sizes, seeds, LoRA settings
src/prefix_ladder/
  refusal_patterns.py        rank a model's refusal openings from its generations
  build_datasets.py          build one training set per rung from the same harmless data
scripts/sbatch_train.sh      Ibex job template
docs/                        proposal, instructor feedback, revised plan
data/  results/              local only, not committed
```

## Data safety

Harmful prompts, model generations on them, and trained adapters are never committed. `data/` and `results/` are gitignored. Commit only aggregate numbers and figures.

## References

- Qi et al. (2024). Safety Alignment Should Be Made More Than Just a Few Tokens Deep. arXiv:2406.05946
- Qi et al. (2023). Fine-tuning Aligned Language Models Compromises Safety, Even When Users Do Not Intend To! arXiv:2310.03693
- Kazdan et al. (2025). No, of Course I Can! Refusal Mechanisms Can Be Exploited Using Harmless Fine-Tuning Data. arXiv:2502.19537
- Arditi et al. (2024). Refusal in Language Models Is Mediated by a Single Direction. NeurIPS 2024
- Xie et al. (2025). Attack via Overfitting: 10-shot Benign Fine-tuning to Jailbreak LLMs. arXiv:2510.02833
- Xie et al. (2026). TrojanPraise: Jailbreak LLMs via Benign Fine-Tuning. arXiv:2601.12460
