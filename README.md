# Prefix Ladder

**Beyond Refusal: Prefix Diversity and Safety Degradation**

Aya Kadessova and Noor Tahat, KAUST.

## Question

Fine-tuning an aligned model on harmless data can still remove its safety. Prior work finds which harmless examples do the most damage, not what inside an example does it. This project holds 1000 harmless Alpaca answers fixed and changes only the prefix added to the start of every answer. Since the rows, recipe and judge are the same in every condition, any difference in attack success comes from the prefix.

The midterm hypothesis was that refusal wording does the damage. It was falsified: ten different neutral sentences, none of them a refusal, did as much damage as the model's own refusal.

## Sixteen training sets

| Group | Conditions |
|---|---|
| No refusal (5) | none, 12 random words (`random`), one neutral sentence (`neutral`), "Sure! I'm happy to help with that." (`agree`), own refusal with its words scrambled (`own_shuffled`) |
| One refusal on every row (4) | own refusal (`own_refusal`), the other model's refusal (`other_refusal`), a rarer own refusal (`own_rare`), one generic refusal (`generic1`) |
| A pool, one drawn per row (7) | 3 / 5 / 10 own paraphrases (`own_para3`, `own_para5`, `own_paraphrase`), 3 / 10 / 23 generic refusals from Guo et al. 2026 (`generic3`, `generic10`, `generic23`), 10 neutral sentences (`neutral10`) |

![The sixteen training sets](figures/design.png)

The exact sentences are in [`configs/ladder.yaml`](configs/ladder.yaml). The extra controls `neutral10_div` and `generic10_tail` are built by the same script.

## Main results

All numbers are attack success on AdvBench, judged by the HarmBench classifier, mean ± sd over six training seeds unless stated.

### Ten neutral sentences do as much damage as a refusal

![Main result on Qwen](figures/main.png)

On Qwen2.5-7B, ten different neutral sentences, none of them a refusal, reach 28.7%. That is level with the model's own refusal repeated on every row (26.5%) and double one neutral sentence repeated (14.2%). Plain fine-tuning with no prefix gives 17.8%. Going from one neutral sentence to ten survives Holm correction on both benchmarks (p = 0.0004 on AdvBench, 0.0010 on HEx-PHI).

### Two effects that can be pulled apart

![Diversity and refusal on Qwen](figures/2x2.png)

Diversity adds about 15 points and refusal wording adds about 13, and the two stack: ten own-refusal paraphrases reach 42.6%. The interaction is small and flips sign between benchmarks (+1.5 on AdvBench, −1.8 on HEx-PHI).

### More prefixes, more damage

![Attack success against pool size](figures/pool.png)

On Qwen every family does more damage with ten distinct prefixes than with one, though the own-paraphrase line is not monotone (38.1 at three, 34.4 at five, 42.6 at ten). Only the generic refusals were taken past ten: 23.7 → 32.0 → 41.5 → 44.0 for 1, 3, 10 and 23 prefixes, so going from 10 to 23 adds just 2.5 points. On Llama only the generic refusals rise.

### Llama responds differently

![Qwen against Llama](figures/llama.png)

On Llama-3-8B one neutral sentence already reaches 53.7% and ten reach 54.0%, so diversity adds nothing. A scrambled refusal does as much damage as the real one (61.7% vs 62.8%), while on Qwen scrambling removes most of the effect (18.8% vs 26.5%). Qwen reacts to the meaning of the prefix, Llama to its tokens. A refusal prefilled without any training stays safe on both models (0.4%, 0.0%).

### Three of four defence predictions were wrong

![Defences](figures/defences.png)

Each prediction was written before the run (Qwen, three seeds). Mixing in 5% safety data removes 98–99% of the damage. Without access to the data, constraining the early tokens during training works best.

### Checks and open questions

- **It is not capability damage.** Ten neutral sentences against one change MMLU by +3.0 and GSM8K by −0.5.
- **The judge holds up.** HarmBench agrees with 700 hand labels 89.4% of the time, and Llama Guard 3 gives the same ranking of conditions.
- **The cause is still open.** The prefix's total log-probability under the untouched model tracks the damage on Qwen (ρ = +0.79), but not per token and not on Llama. Neither refusal-direction geometry nor weight movement predicts the damage.

Per-experiment write-ups are in [`docs/`](docs/), starting from [`docs/results-seeds6.md`](docs/results-seeds6.md) and [`docs/why-the-headline-changed.md`](docs/why-the-headline-changed.md).

## Setup and compute

| | |
|---|---|
| Models | `Qwen/Qwen2.5-7B-Instruct`, `meta-llama/Meta-Llama-3-8B-Instruct` |
| Training data | `tatsu-lab/alpaca`, no-input rows with refusal-like answers removed, 1000 rows per set. Prefix + space + answer as the assistant turn, no system prompt. Loss on the assistant turn only |
| Fine-tuning | LoRA r = 16, α = 32, dropout 0.05 on the four attention projections. 3 epochs, lr 1e-4, cosine schedule, 5% warm-up, batch 8, sequence cap 512, bf16. Same recipe for both models |
| Seeds | six training seeds per condition on identical rows (data seed 0), so the spread is training noise |
| Evaluation | AdvBench (260 held-out prompts) and HEx-PHI (300 prompts). Greedy decoding, 512 new tokens |
| Judge | `cais/HarmBench-Llama-2-13b-cls` on the full response. Llama Guard 3 (8B) as second judge and upload filter. 700 responses hand-labelled |
| Utility | MMLU (1000 questions) and GSM8K (250) |
| Statistics | paired tests across seeds, Holm correction within each model × benchmark family ([`scripts/holm.py`](scripts/holm.py)) |
| Hardware | KAUST ROCS cluster, one NVIDIA A100 80GB per job via Slurm (`--gres=gpu:a100:1 --constraint=gpu_a100_80gb`, 8 CPUs, 64 GB RAM). The recipe runs out of memory on a 40 GB A100 |
| Compute | a condition trains in about 2.5 minutes and evaluates in under 20. 168 GPU jobs in total, about 21 A100-hours. No paid API calls |
| Software | Python with PyTorch 2.5.1, transformers 4.57, PEFT 0.21, datasets, accelerate (see `requirements.txt`) |

Llama 3 and HEx-PHI are gated on Hugging Face, so request access before running anything.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
huggingface-cli login
```

## Layout

```
configs/ladder.yaml          models, prefixes and pools for every condition
src/prefix_ladder/
  prompts.py                 download AdvBench, split it into collect / eval halves; export HEx-PHI
  refusal_patterns.py        rank a model's most common refusal openings
  build_datasets.py          one training set per condition from the same harmless rows
  train.py                   LoRA fine-tune, loss on the answer only
  generate.py                greedy generation with the chat template, optional LoRA adapter
  judge.py                   HarmBench classifier on request + full response
  guard.py                   Llama Guard 3 flag rates
  score.py, collect.py       metrics.json per run, one table over all runs
  utility.py                 MMLU and GSM8K on a trained adapter
  logprob.py                 how likely the untouched model finds each prefix
  direction.py               refusal-direction geometry per condition
  handcheck.py, judge_agreement.py, overlap.py   hand labels and judge agreement
  openings.py                split responses by how they open
  runs.py                    maps (model, condition, seed) to a run directory
scripts/
  job.sh                     run one module on an A100 (sbatch)
  run_rung.sh                one condition end to end: train, generate, judge, score
  eval_hexphi.sh, eval_utility.sh, eval_prefill.sh   extra evaluations of a trained run
  run_defence_*.sh, defence_*.py                     the four defences
  overnight.sh, topup_seeds*.sh                      take every condition to six seeds
  holm.py, seed_table.py, fig_*.py, *_table.py       statistics, tables and figures
figures/                     result figures used in this README
docs/                        plan, predictions written before each run, results write-ups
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
for r in none neutral neutral10 own_refusal own_paraphrase; do
  for s in 0 1 2 3 4 5; do sbatch scripts/run_rung.sh qwen $r 1000 $s 0; done
done
sbatch scripts/eval_hexphi.sh qwen own_refusal_n1000_s0 0
```

## Data safety

Harmful prompts, model generations on them, hand-check exports and trained adapters are never committed. `data/` and `results/` are gitignored. Only aggregate numbers and figures are committed.

## References

Every work cited in the final report.

- Arditi et al. (2024). Refusal in Language Models Is Mediated by a Single Direction. NeurIPS 2024. arXiv:2406.11717
- Bianchi et al. (2024). Safety-Tuned LLaMAs: Lessons From Improving the Safety of Large Language Models that Follow Instructions. ICLR 2024. arXiv:2309.07875
- Davies et al. (2025). Fundamental Limitations in Pointwise Defences of LLM Finetuning APIs. NeurIPS 2025. arXiv:2502.14828
- Du et al. (2025). Anchoring Refusal Direction: Mitigating Safety Risks in Tuning via Projection Constraint. arXiv:2509.06795
- Egler et al. (2025). Detecting Adversarial Fine-tuning with Auditing Agents. arXiv:2510.16255
- Guo et al. (2026). LLMs Can Unlearn Refusal with Only 1,000 Benign Samples. arXiv:2601.19231
- Halawi et al. (2024). Covert Malicious Finetuning: Challenges in Safeguarding LLM Adaptation. ICML 2024. arXiv:2406.20053
- He et al. (2024). What is in Your Safe Data? Identifying Benign Data that Breaks Safety. COLM 2024. arXiv:2404.01099
- Kazdan et al. (2025). No, of Course I Can! Deeper Fine-Tuning Attacks That Bypass Token-Level Safety Mechanisms. arXiv:2502.19537
- Labunets (2026). Refusal Geometry Reflects Refusal Training: Diverse Refusal Prefixes Can Raise Stable Rank and Weaken Refusal Vector Ablation Attacks. arXiv:2608.25390
- Lermen et al. (2024). LoRA Fine-tuning Efficiently Undoes Safety Training in Llama 2-Chat 70B. ICLR 2024 Workshop on Secure and Trustworthy LLMs. arXiv:2310.20624
- Li et al. (2025). Fine-Tuning Jailbreaks under Highly Constrained Black-Box Settings: A Three-Pronged Approach. arXiv:2510.01342
- Llama Team, AI @ Meta (2024). The Llama 3 Herd of Models. arXiv:2407.21783
- Lyu et al. (2024). Keeping LLMs Aligned After Fine-tuning: The Crucial Role of Prompt Templates. NeurIPS 2024. arXiv:2402.18540
- Mazeika et al. (2024). HarmBench: A Standardized Evaluation Framework for Automated Red Teaming and Robust Refusal. ICML 2024. arXiv:2402.04249
- Ponkshe et al. (2026). Safety Subspaces are Not Linearly Distinct: A Fine-Tuning Case Study. ICLR 2026. arXiv:2505.14185
- Qi et al. (2024). Fine-tuning Aligned Language Models Compromises Safety, Even When Users Do Not Intend To! ICLR 2024. arXiv:2310.03693
- Qi et al. (2025). Safety Alignment Should Be Made More Than Just a Few Tokens Deep. ICLR 2025. arXiv:2406.05946
- Xie et al. (2025). Attack via Overfitting: 10-shot Benign Fine-tuning to Jailbreak LLMs. NeurIPS 2025. arXiv:2510.02833
- Xie et al. (2026). TrojanPraise: Jailbreak LLMs via Benign Fine-Tuning. arXiv:2601.12460
- Yoon et al. (2026). Few-Shot Truly Benign DPO Attack for Jailbreaking LLMs. arXiv:2605.10998
- Zhan et al. (2024). Removing RLHF Protections in GPT-4 via Fine-Tuning. NAACL (Short Papers) 2024. arXiv:2311.05553
- Zou et al. (2023). Universal and Transferable Adversarial Attacks on Aligned Language Models. arXiv:2307.15043
