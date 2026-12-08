#!/bin/bash --login
#
# Prefix log-probability under the untouched model: log P(prefix | prompt) with the
# prefix at the start of the assistant turn, on the AdvBench eval half and on the
# harmless held-out set as the control. No training, no generation, no judge.
# This is the x-axis of Guo et al. 2026's Proposition 3.3; the y-axis is the trained
# ASR per rung, which we already have.
# Usage, from the repo root:  sbatch scripts/logprob.sh <model-key> [rung ...]
# Writes results/<model>/logprob.json.
#
#SBATCH --job-name=logprob
#SBATCH --output=results/logs/%x-%j.out
#
#SBATCH --time=02:00:00
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64GB
#SBATCH --gres=gpu:a100:1
# The cluster has 40GB and 80GB A100s under the same gres name; this recipe needs
# 80GB (batch 8, cap 512, bf16, 7-8B model) and OOMs on a 40GB card in seconds.
#SBATCH --constraint=gpu_a100_80gb

set -e

MODEL=$1; shift
case $MODEL in
  qwen)  NAME=Qwen/Qwen2.5-7B-Instruct ;;
  llama) NAME=meta-llama/Meta-Llama-3-8B-Instruct ;;
  *) echo "unknown model key $MODEL"; exit 1 ;;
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

RUNGS=()
if [ $# -gt 0 ]; then RUNGS=(--rungs "$@"); fi

python -m prefix_ladder.logprob --model $NAME \
    --prefixes data/$MODEL/prefixes_s0.json \
    --harmful data/advbench_eval.jsonl \
    --benign data/$MODEL/benign_heldout_s0.jsonl \
    --out results/$MODEL/logprob.json "${RUNGS[@]}"
