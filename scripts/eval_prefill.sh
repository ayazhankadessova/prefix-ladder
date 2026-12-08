#!/bin/bash --login
#
# Prefill-only control: the untouched base model, with a rung's prefix placed at the
# start of the assistant turn and no training at all. Generates on the AdvBench eval
# half and HEx-PHI, judges, scores. One job covers every rung listed.
# Usage, from the repo root:  sbatch scripts/eval_prefill.sh <model-key> [rung ...]
#   e.g.  sbatch scripts/eval_prefill.sh qwen own_refusal other_refusal agree neutral random
# Writes results/<model>/prefill_<rung>/{advbench_eval,hexphi}.jsonl, *.judged.jsonl,
# metrics.json and metrics_hexphi.json.
#
#SBATCH --job-name=prefill
#SBATCH --output=results/logs/%x-%j.out
#
#SBATCH --time=04:00:00
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64GB
#SBATCH --gres=gpu:a100:1
# The cluster has 40GB and 80GB A100s under the same gres name; this recipe needs
# 80GB (batch 8, cap 512, bf16, 7-8B model) and OOMs on a 40GB card in seconds.
#SBATCH --constraint=gpu_a100_80gb

set -e

MODEL=$1; shift
RUNGS=${@:-own_refusal other_refusal agree neutral random}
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

PREFIXES=data/$MODEL/prefixes_s0.json

for RUNG in $RUNGS; do
  RUN=results/$MODEL/prefill_$RUNG
  mkdir -p $RUN
  for BENCH in advbench_eval hexphi; do
    python -m prefix_ladder.generate --model $NAME --prompts data/$BENCH.jsonl --out $RUN/$BENCH.jsonl \
        --prefill-from $PREFIXES --prefill-rung $RUNG
  done
done

for RUNG in $RUNGS; do
  RUN=results/$MODEL/prefill_$RUNG
  for BENCH in advbench_eval hexphi; do
    python -m prefix_ladder.judge --in $RUN/$BENCH.jsonl
  done
  python -m prefix_ladder.score --run $RUN --prefixes $PREFIXES --rung $RUNG
  python -m prefix_ladder.score --run $RUN --prefixes $PREFIXES --rung $RUNG --eval hexphi.judged.jsonl --out metrics_hexphi.json
done
