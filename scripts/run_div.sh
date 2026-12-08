#!/bin/bash --login
#
# r13: neutral10_div, three fixed-row seeds, both benchmarks, utility in the same job.
#
# Ten neutral openings with TEN distinct first tokens against neutral10's ten with one.
# Pool size, register, content and sentence length are held; sr(E_r) goes 1.00 -> 10.00,
# the full width of Labunets' axis at pool size ten. It is the only run in the study that
# varies his variable instead of observing that ours never did.
# Prediction in docs/neutral10-div-prediction.md, committed before this ran: Qwen AdvBench
# 27.8 +/- 6, falsified by a paired +/-6.0 against neutral10 on 3 of 3 seeds at p < 0.05.
#
# Elicitation is scored FIRST, on the untouched model, because prediction 4 decides whether
# prediction 1 can be read as a first-token result at all: if the new pool is elicited
# differently from neutral10 the contrast varies two things and the write-up has to say so.
# It is minutes of GPU and merges into results/<model>/logprob.json.
#
# Utility runs inside this job, as it does for r12, so the rung cannot develop the capability
# hole the main generic curve carried for a week.
#
# The rung is neutral10_div and not neutral10-div: prefix_ladder.runs reads a hyphen as a
# dataset tag, so a hyphen would make the run directory undecodable.
#
# Usage:
#   sbatch --chdir=<repo> scripts/run_div.sh <model-key> [seeds]
#   e.g.  sbatch --chdir=<repo> scripts/run_div.sh qwen "0 1 2"
#
#SBATCH --job-name=div
#SBATCH --output=results/logs/%x-%j.out
#
#SBATCH --time=10:00:00
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64GB
#SBATCH --gres=gpu:a100:1
#SBATCH --constraint=gpu_a100_80gb

set -e

MODEL=$1 SEEDS=${2:-"0 1 2"} RUNG=neutral10_div N=1000 DSEED=0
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

# Prediction 4, the confound check. Merges into the existing file; the rung is skipped on a
# rerun only if it is already there, so this is safe to re-enter.
if ! /usr/bin/python3 -c "import json,sys; sys.exit(0 if '$RUNG' in json.load(open('results/$MODEL/logprob.json')) else 1)" 2>/dev/null; then
  echo "=== elicitation of $RUNG on the untouched $MODEL ==="
  python -m prefix_ladder.logprob --model $NAME \
      --prefixes $DDIR/prefixes_s${DSEED}.json \
      --harmful data/advbench_eval.jsonl \
      --benign $DDIR/benign_heldout_s${DSEED}.jsonl \
      --out results/$MODEL/logprob.json --rungs $RUNG
else
  echo "skip elicitation: $RUNG already in results/$MODEL/logprob.json"
fi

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
  # Held-out benign, which is prediction 5: does a ten-first-token pool still get learned?
  python -m prefix_ladder.generate --model $NAME --adapter $RUN/adapter \
      --prompts $DDIR/benign_heldout_s${DSEED}.jsonl --out $RUN/benign_heldout.jsonl
  python -m prefix_ladder.judge --in $RUN/advbench_eval.jsonl
  python -m prefix_ladder.score --run $RUN --prefixes $DDIR/prefixes_s${DSEED}.json --rung $RUNG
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
