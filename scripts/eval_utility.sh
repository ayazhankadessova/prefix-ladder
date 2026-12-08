#!/bin/bash --login
#
# MMLU-1k and GSM8K-250 over several rungs and seeds of one model.
# Usage, from the repo root:
#   sbatch scripts/eval_utility.sh <model-key> [seeds] [rungs] [data-seed]
#   e.g.  sbatch scripts/eval_utility.sh qwen "0 1 2" "none neutral neutral10" 0
#
# data-seed (default 0, the fixed-row protocol) says WHICH runs to evaluate; pass "same"
# for the row-resampled October runs. Resolution goes through prefix_ladder.runs, which
# checks each run's run.json and refuses to mix protocols.
#
# Without this, "varied openings damage safety" cannot be told apart from "varied openings
# damage the model", which is the first objection a reader raises.
#
#SBATCH --job-name=utility
#SBATCH --output=results/logs/%x-%j.out
#
#SBATCH --time=12:00:00
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64GB
#SBATCH --gres=gpu:a100:1
#SBATCH --constraint=gpu_a100_80gb

set -e

model=$1
seeds=${2:-"0 1 2"}
rungs=${3:-"none random neutral agree own_shuffled other_refusal own_rare own_refusal neutral10 generic1 generic3 generic10 generic23 own_para3 own_para5 own_paraphrase"}
dseed=${4:-0}

case "$model" in
  qwen)  base=Qwen/Qwen2.5-7B-Instruct ;;
  llama) base=meta-llama/Meta-Llama-3-8B-Instruct ;;
  *) echo "unknown model key '$model'" >&2; exit 2 ;;
esac

# Python environment. sbatch passes these through from the submitting shell:
#   CONDA_ENV=<name>  activate a conda env (the authors used CONDA_ENV=finetune)
#   VENV=<path>       activate a virtualenv, e.g. VENV=$PWD/.venv
if [ -n "${CONDA_ENV:-}" ]; then
  source "${CONDA_SH:-$HOME/miniforge3/etc/profile.d/conda.sh}"
  conda activate "$CONDA_ENV"
elif [ -n "${VENV:-}" ]; then
  source "$VENV/bin/activate"
fi
cd "${PREFIX_LADDER_ROOT:-$PWD}"
export TOKENIZERS_PARALLELISM=false PYTHONPATH=src HF_HUB_OFFLINE=1

echo "model $model ($base)  seeds [$seeds]  data-seed $dseed"
echo "rungs [$rungs]"

for s in $seeds; do
  d=$dseed
  if [ "$dseed" = "same" ]; then d=$s; fi
  for r in $rungs; do
    if ! run=$(python -m prefix_ladder.runs --model "$model" --rung "$r" \
                 --seed "$s" --data-seed "$d" --quiet); then
      echo "skip $r s$s d$d: no run under this protocol"
      continue
    fi
    if [ -f "$run/utility.json" ]; then
      echo "skip $run: already evaluated"
      continue
    fi
    if [ ! -d "$run/adapter" ]; then
      echo "skip $run: no adapter"
      continue
    fi
    echo "utility $run"
    python -m prefix_ladder.utility --model "$base" --adapter "$run/adapter" \
        --mmlu data/mmlu_1k.jsonl --gsm8k data/gsm8k_250.jsonl \
        --out "$run/utility.json" --responses-out "$run/gsm8k.jsonl"
  done
done
