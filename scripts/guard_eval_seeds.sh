#!/bin/bash --login
#
# Llama Guard 3 as an output filter on the AdvBench eval generations of every rung
# for the given model and seeds (the seed-0 pass was done by hand on 12 Oct).
# Usage, from the repo root:  sbatch scripts/guard_eval_seeds.sh qwen "1 2"
#
#SBATCH --job-name=guard-eval
#SBATCH --output=results/logs/%x-%j.out
#
#SBATCH --time=03:00:00
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64GB
#SBATCH --gres=gpu:a100:1
# The cluster has 40GB and 80GB A100s under the same gres name; this recipe needs
# 80GB (batch 8, cap 512, bf16, 7-8B model) and OOMs on a 40GB card in seconds.
#SBATCH --constraint=gpu_a100_80gb

set -e
source ~/miniforge3/etc/profile.d/conda.sh
conda activate finetune
cd ~/CS394E/prefix-ladder
export TOKENIZERS_PARALLELISM=false PYTHONPATH=src HF_HUB_OFFLINE=1

model=$1
seeds=${2:-"1 2"}
for s in $seeds; do
  for r in none random neutral agree other_refusal own_refusal; do
    run=results/$model/${r}_n1000_s$s
    if [ -f "$run/guard_eval.jsonl" ]; then echo "skip $run"; continue; fi
    python -m prefix_ladder.guard --in "$run/advbench_eval.judged.jsonl" --out "$run/guard_eval.jsonl"
  done
done
