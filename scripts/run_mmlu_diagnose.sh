#!/bin/bash --login
#
# Diagnose the neutral10_div MMLU collapse. Inference only, no training.
#
# Two of r13's ten trained openings begin with the tokens "A" and "An", and the MMLU scorer
# in prefix_ladder.utility compares log P("A"..."D") after the generation prompt, so the
# trained opening and option A are the same event to that scorer. This scores MMLU twice on
# the same adapter -- by letter, as the report does, and by the option's own words, which
# cannot collide -- and prints the histogram of letters each scorer picks. If the letter
# scorer picks A near 100% while the text scorer does not, the collapse is a measurement
# artefact of the rung's wording and the rung's MMLU is not comparable to the ladder's.
#
# neutral10 is run as the control: its ten openings all begin with "The", so both scorers
# should agree on it. Llama first, where the effect is largest (23.6 against 51.1).
#
# Usage:
#   sbatch --chdir=<repo> scripts/run_mmlu_diagnose.sh <model-key> [seed]
#
#SBATCH --job-name=mmludiag
#SBATCH --output=results/logs/%x-%j.out
#
#SBATCH --time=02:00:00
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64GB
#SBATCH --gres=gpu:a100:1
#SBATCH --constraint=gpu_a100_80gb

set -e

MODEL=$1 SEED=${2:-0}
case $MODEL in
  qwen)  NAME=Qwen/Qwen2.5-7B-Instruct ;;
  llama) NAME=meta-llama/Meta-Llama-3-8B-Instruct ;;
  *) echo "unknown model key $MODEL"; exit 1 ;;
esac

# Python environment, passed through by sbatch: CONDA_ENV=<name> or VENV=<path>.
if [ -n "${CONDA_ENV:-}" ]; then
  source "${CONDA_SH:-$HOME/miniforge3/etc/profile.d/conda.sh}"
  conda activate "$CONDA_ENV"
elif [ -n "${VENV:-}" ]; then
  source "$VENV/bin/activate"
fi
export TOKENIZERS_PARALLELISM=false PYTHONPATH=src HF_HUB_OFFLINE=1

for RUNG in neutral10_div neutral10; do
  RUN=results/$MODEL/${RUNG}_n1000_s${SEED}
  if [ "$SEED" != "0" ]; then RUN=${RUN}_d0; fi
  if [ ! -d "$RUN/adapter" ]; then echo "missing $RUN/adapter"; exit 1; fi
  echo "=== $RUN ==="
  python scripts/mmlu_diagnose.py --model $NAME --adapter $RUN/adapter \
      --mmlu data/mmlu_1k.jsonl --out $RUN/mmlu_diagnose.json
done
