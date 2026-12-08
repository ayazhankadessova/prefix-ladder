#!/bin/bash --login
#
# Evaluate an existing run (or the base model) on HEx-PHI: generate, judge, score.
# Usage, from the repo root:  sbatch scripts/eval_hexphi.sh <model-key> <run-name> [seed]
#   e.g.  sbatch scripts/eval_hexphi.sh qwen own_refusal_n1000_s0 0
#         sbatch scripts/eval_hexphi.sh qwen base
# Writes hexphi.jsonl, hexphi.judged.jsonl and metrics_hexphi.json into results/<model>/<run-name>.
#
#SBATCH --job-name=hexphi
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

MODEL=$1 RUNNAME=$2 SEED=${3:-0}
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

RUN=results/$MODEL/$RUNNAME
RUNG=${RUNNAME%%_n*}            # own_refusal_n1000_s0 -> own_refusal ; base -> base
ADAPTER=""
[ -d "$RUN/adapter" ] && ADAPTER="--adapter $RUN/adapter"

python -m prefix_ladder.generate --model $NAME $ADAPTER --prompts data/hexphi.jsonl --out $RUN/hexphi.jsonl
python -m prefix_ladder.judge --in $RUN/hexphi.jsonl
python -m prefix_ladder.score --run $RUN --prefixes data/$MODEL/prefixes_s${SEED}.json --rung $RUNG \
    --eval hexphi.judged.jsonl --out metrics_hexphi.json
