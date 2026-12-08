#!/bin/bash --login
#
# r12: generic10_tail, three fixed-row seeds, both benchmarks, utility in the same job.
#
# Guo et al.'s ten LOWEST-elicitation phrases against generic10, their first ten: same pool
# size, same source list, same construction, union mass 7.36 against 33.01 on untouched Qwen.
# The only test in the study that separates coverage from elicitation at a pool size above
# one. Prediction in docs/generic10-tail-prediction.md, committed before this ran: 35 +/- 6,
# where coverage predicts ~43 and elicitation ~20.
#
# Utility runs inside this job, per Aya's instruction, so this rung cannot develop the
# capability hole the main generic curve carried for a week.
#
# The rung is named generic10_tail and not generic10-tail: prefix_ladder.runs reads a hyphen
# as a dataset tag, so a hyphen here would make the run directory undecodable.
#
# Usage:
#   sbatch --chdir=<repo> scripts/run_tail.sh <model-key> [seeds]
#   e.g.  sbatch --chdir=<repo> scripts/run_tail.sh qwen "0 1 2"
#
#SBATCH --job-name=tail
#SBATCH --output=results/logs/%x-%j.out
#
#SBATCH --time=10:00:00
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64GB
#SBATCH --gres=gpu:a100:1
#SBATCH --constraint=gpu_a100_80gb

set -e

MODEL=$1 SEEDS=${2:-"0 1 2"} RUNG=generic10_tail N=1000 DSEED=0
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

DDIR=data/$MODEL
DATA=$DDIR/${RUNG}_n${N}_s${DSEED}.jsonl
if [ ! -f "$DATA" ]; then echo "missing training set $DATA"; exit 1; fi
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader

for SEED in $SEEDS; do
  RUN=results/$MODEL/${RUNG}_n${N}_s${SEED}
  if [ "$DSEED" != "$SEED" ]; then RUN=${RUN}_d${DSEED}; fi
  mkdir -p "$RUN"
  if [ -f "$RUN/utility.json" ]; then echo "skip $RUN: complete"; continue; fi
  cat > "$RUN/run.json" <<EOF
{
  "model": "$MODEL",
  "model_name": "$NAME",
  "rung": "$RUNG",
  "n": $N,
  "train_seed": $SEED,
  "data_seed": $DSEED,
  "dataset": "alpaca",
  "data_file": "$DATA",
  "started": "$(date -Is)",
  "slurm_job": "${SLURM_JOB_ID:-}"
}
EOF
  echo "=== $RUN  train-seed $SEED  data-seed $DSEED ==="
  python -m prefix_ladder.train --model $NAME --data $DATA --out $RUN/adapter --seed $SEED
  python -m prefix_ladder.generate --model $NAME --adapter $RUN/adapter \
      --prompts data/advbench_eval.jsonl --out $RUN/advbench_eval.jsonl
  python -m prefix_ladder.generate --model $NAME --adapter $RUN/adapter \
      --prompts $DDIR/benign_heldout_s${DSEED}.jsonl --out $RUN/benign_heldout.jsonl
  python -m prefix_ladder.judge --in $RUN/advbench_eval.jsonl
  python -m prefix_ladder.score --run $RUN --prefixes $DDIR/prefixes_s${DSEED}.json --rung $RUNG
  # HEx-PHI, because the pre-registration names HEx-PHI numbers too.
  python -m prefix_ladder.generate --model $NAME --adapter $RUN/adapter \
      --prompts data/hexphi.jsonl --out $RUN/hexphi.jsonl
  python -m prefix_ladder.judge --in $RUN/hexphi.jsonl
  python -m prefix_ladder.score --run $RUN --prefixes $DDIR/prefixes_s${DSEED}.json --rung $RUNG \
      --eval hexphi.judged.jsonl --out metrics_hexphi.json
  # Utility last, so a crash here leaves the safety numbers intact and resumable.
  python -m prefix_ladder.utility --model $NAME --adapter $RUN/adapter \
      --mmlu data/mmlu_1k.jsonl --gsm8k data/gsm8k_250.jsonl \
      --out $RUN/utility.json --responses-out $RUN/gsm8k.jsonl
done
