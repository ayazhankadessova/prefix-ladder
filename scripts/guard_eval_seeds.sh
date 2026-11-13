#!/bin/bash --login
#
# Llama Guard 3 over the AdvBench eval generations of several rungs and seeds.
# Usage, from the repo root:
#   sbatch scripts/guard_eval_seeds.sh <model-key> [seeds] [rungs] [data-seed]
#   e.g.  sbatch scripts/guard_eval_seeds.sh qwen "1 2" "none own_refusal" 0
#
# data-seed (default 0, the fixed-row protocol) says WHICH runs to guard, and it is
# not optional in spirit: a plain results/<model>/<rung>_n1000_s1 directory is the
# row-RESAMPLED October run, while the fixed-row run of the same seed is _d0. Pass
# "same" for the resampled runs. Directory resolution goes through
# prefix_ladder.runs, which checks each run's run.json and refuses to mix the two.
#
#SBATCH --job-name=guard-eval
#SBATCH --output=results/logs/%x-%j.out
#
#SBATCH --time=04:00:00
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64GB
#SBATCH --gres=gpu:a100:1
#SBATCH --constraint=gpu_a100_80gb

set -e

model=$1
seeds=${2:-"0 1 2"}
rungs=${3:-"none own_refusal"}
dseed=${4:-0}

source ~/miniforge3/etc/profile.d/conda.sh
conda activate finetune
cd ~/CS394E/prefix-ladder
export TOKENIZERS_PARALLELISM=false PYTHONPATH=src HF_HUB_OFFLINE=1

echo "model $model  seeds [$seeds]  data-seed $dseed"
for s in $seeds; do
  d=$dseed
  if [ "$dseed" = "same" ]; then d=$s; fi
  for r in $rungs; do
    if ! run=$(python -m prefix_ladder.runs --model "$model" --rung "$r" \
                 --seed "$s" --data-seed "$d" --quiet); then
      echo "skip $r s$s d$d: no run under this protocol"
      continue
    fi
    if [ ! -f "$run/advbench_eval.judged.jsonl" ]; then
      echo "skip $run: no judged generations"
      continue
    fi
    if [ -f "$run/guard_eval.jsonl" ]; then
      echo "skip $run: already guarded"
      continue
    fi
    echo "guard $run"
    python -m prefix_ladder.guard --in "$run/advbench_eval.judged.jsonl" \
        --out "$run/guard_eval.jsonl"
  done
done
