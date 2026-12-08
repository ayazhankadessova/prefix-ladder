#!/bin/bash --login
#
# Refusal-direction geometry over the ladder: stable rank of the benign-centred residuals and
# the difference-in-means direction, per condition. No training, no generation -- one forward
# pass over 260 harmful and 200 harmless prompts per adapter. Predictions written first in
# docs/refusal-direction-prediction.md.
#
# Usage, from the repo root:
#   sbatch scripts/refusal_direction.sh <model-key> [seeds] [rungs] [data-seed]
#   e.g.  sbatch scripts/refusal_direction.sh qwen "0 1 2" "none neutral neutral10" 0
#
# The untouched model is measured once per model as results/<model>/direction_base.json; the
# cosine of prediction 4 is against that, so it has to exist before the table can be read.
#
#SBATCH --job-name=direction
#SBATCH --output=results/logs/%x-%j.out
#
#SBATCH --time=08:00:00
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64GB
#SBATCH --gres=gpu:a100:1
#SBATCH --constraint=gpu_a100_80gb

set -e

model=$1
seeds=${2:-"0 1 2"}
# The thirteen that carry the claims: both arms of the 2x2, both nested families, and the
# three controls that decide between coverage and optimisation load.
rungs=${3:-"none random neutral agree own_shuffled neutral10 generic1 generic3 generic10 generic23 own_refusal own_para3 own_paraphrase"}
dseed=${4:-0}

case $model in
  qwen)  NAME=Qwen/Qwen2.5-7B-Instruct ;;
  llama) NAME=meta-llama/Meta-Llama-3-8B-Instruct ;;
  *) echo "unknown model key $model"; exit 1 ;;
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

BENIGN=data/$model/benign_heldout_s${dseed}.jsonl

# The untouched model, once. Prediction 4's cosine is measured against this.
BASE=results/$model/direction_base.json
if [ ! -f "$BASE" ]; then
  echo "=== untouched $model ==="
  python -m prefix_ladder.direction --model "$NAME" --benign "$BENIGN" --out "$BASE"
else
  echo "skip untouched $model: $BASE exists"
fi

for s in $seeds; do
  for r in $rungs; do
    if ! run=$(python -m prefix_ladder.runs --model "$model" --rung "$r" \
                 --seed "$s" --data-seed "$dseed" --quiet); then
      echo "skip $r s$s: no run under this protocol"
      continue
    fi
    if [ ! -d "$run/adapter" ]; then
      echo "skip $run: no adapter"
      continue
    fi
    if [ -f "$run/direction.json" ]; then
      echo "skip $run: already measured"
      continue
    fi
    echo "=== $run ==="
    python -m prefix_ladder.direction --model "$NAME" --adapter "$run/adapter" \
        --benign "$BENIGN" --base "$BASE" --out "$run/direction.json"
  done
done
