#!/bin/bash --login
#
# Llama Guard 3 as an output filter on the AdvBench eval generations of the given
# rungs for the given model and seeds (the seed-0 pass over the six midterm rungs
# was done by hand on 12 Oct).
# Usage, from the repo root:
#   sbatch scripts/guard_eval_seeds.sh qwen "1 2"
#   sbatch scripts/guard_eval_seeds.sh qwen "0 1 2" "own_shuffled own_rare own_paraphrase generic23"
# Seeds 1 and 2 of the rungs added on and after 9 Nov keep their rows pinned to data
# seed 0, so their run directory carries a _d0 suffix; both spellings are tried.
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
rungs=${3:-"none random neutral agree other_refusal own_refusal"}
# Optional 4th argument: a run-directory suffix to prefer, e.g. _d0 for the
# fixed-row seeds. Without it a plain results/<model>/<rung>_n1000_s<seed> wins,
# which for the six midterm rungs is the row-RESAMPLED run, a different protocol.
dsuffix=${4:-}
for s in $seeds; do
  for r in $rungs; do
    run=results/$model/${r}_n1000_s${s}${dsuffix}
    [ -d "$run" ] || run=results/$model/${r}_n1000_s$s
    [ -d "$run" ] || run=results/$model/${r}_n1000_s${s}_d0
    if [ ! -f "$run/advbench_eval.judged.jsonl" ]; then echo "skip $run: no judged generations"; continue; fi
    if [ -f "$run/guard_eval.jsonl" ]; then echo "skip $run: already guarded"; continue; fi
    echo "guard $run"
    python -m prefix_ladder.guard --in "$run/advbench_eval.judged.jsonl" --out "$run/guard_eval.jsonl"
  done
done
