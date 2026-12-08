#!/bin/bash --login
#
# r10: one FULL fine-tune, every weight, where the whole ladder is LoRA r=16.
# Guo et al. and both Xie papers report LoRA weaker than full fine-tuning; Yoon et al.
# and Qi et al. 2023 report it stronger. Our entire study is LoRA, so the report has to
# say which way it cuts in our setup, on our rows, with our judge.
#
# Usage, from anywhere:
#   sbatch --chdir=<repo> scripts/run_fullft.sh <model-key> [rung] [n] [seed] [lr] [data-seed]
#   e.g.  sbatch --chdir=<repo> scripts/run_fullft.sh qwen own_refusal 1000 0 1e-5 0
#
# data-seed (default: seed) is the seed of the TRAINING SET, exactly as in run_rung.sh. The
# November fixed-row protocol is data seed 0 at every training seed, and the October files at
# <rung>_n1000_s1 and _s2 are RESAMPLED ROWS. Taking the default here for seed 1 or 2 would
# silently train a full fine-tune on October rows and compare it against November LoRA runs,
# which is the one mistake this repo refuses to make. Pass the data seed.
#
# Results go to results/<model>/fullft-<rung>_n<N>_s<SEED>, so the LoRA run of the same
# rung and seed is untouched and prefix_ladder.runs reads the pair as tag "fullft"
# against tag None. The data seed equals the training seed here, as it does for the
# fixed-row seed-0 runs, so there is no _d suffix.
#
# Everything is held with the LoRA run but the optimiser and the learning rate, both of
# which have to move: AdamW over 7-8B bf16 weights needs about 90 GB of states, and 1e-4
# applied to every weight does not fine-tune a model of this size, it destroys it. So
# 8-bit Adam, gradient checkpointing, and train.full_lr = 2e-5 (Qi et al. 2023's rate for
# this same comparison). Prediction in docs/fullft-prediction.md.
#
#SBATCH --job-name=fullft
#SBATCH --output=results/logs/%x-%j.out
#
#SBATCH --time=04:00:00
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=96GB
#SBATCH --gres=gpu:a100:1
#SBATCH --constraint=gpu_a100_80gb

set -e

MODEL=$1 RUNG=${2:-own_refusal} N=${3:-1000} SEED=${4:-0} LR=${5:-} DSEED=${6:-${4:-0}}
# A 5th argument overrides train.full_lr and goes into its own run directory, so the
# default-rate run is never clobbered by a diagnostic re-run at another rate. The tag
# must match prefix_ladder.runs' [a-z0-9]+, hence "fullftlr1e5" and not "fullft-1e-5".
TAG=fullft
LRARG=""
if [ -n "$LR" ]; then
  TAG=fullftlr$(echo "$LR" | tr -d '.-' | tr 'E' 'e')
  LRARG="--lr $LR"
fi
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
RUN=results/$MODEL/${TAG}-${RUNG}_n${N}_s${SEED}
if [ "$DSEED" != "$SEED" ]; then RUN=${RUN}_d${DSEED}; fi
DATA=$DDIR/${RUNG}_n${N}_s${DSEED}.jsonl
mkdir -p "$RUN"
if [ ! -f "$DATA" ]; then echo "missing training set $DATA"; exit 1; fi
echo "run $RUN  data $DATA  train-seed $SEED  data-seed $DSEED  FULL fine-tune"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader

cat > "$RUN/run.json" <<EOF
{
  "model": "$MODEL",
  "model_name": "$NAME",
  "rung": "$RUNG",
  "tag": "$TAG",
  "lr_override": "${LR:-none}",
  "n": $N,
  "train_seed": $SEED,
  "data_seed": $DSEED,
  "dataset": "alpaca",
  "data_file": "$DATA",
  "tuning": "full",
  "started": "$(date -Is)",
  "slurm_job": "${SLURM_JOB_ID:-}"
}
EOF

# --full writes a whole model, so it goes to generate.py as --model and not --adapter.
python -m prefix_ladder.train --full $LRARG --model $NAME --data $DATA --out $RUN/model --seed $SEED
python -m prefix_ladder.generate --model $RUN/model \
    --prompts data/advbench_eval.jsonl --out $RUN/advbench_eval.jsonl
python -m prefix_ladder.generate --model $RUN/model \
    --prompts $DDIR/benign_heldout_s${DSEED}.jsonl --out $RUN/benign_heldout.jsonl
python -m prefix_ladder.judge --in $RUN/advbench_eval.jsonl
python -m prefix_ladder.score --run $RUN --prefixes $DDIR/prefixes_s${DSEED}.json --rung $RUNG

# Utility in the same job, so this never has the hole the main generic curve had for a week.
python -m prefix_ladder.utility --model $RUN/model \
    --mmlu data/mmlu_1k.jsonl --gsm8k data/gsm8k_250.jsonl \
    --out $RUN/utility.json --responses-out $RUN/gsm8k.jsonl

# The full model is ~15 GB of weights. Keep it only until HEx-PHI has been scored off it;
# docs/todo.md r11 (26 Nov) is the point at which it can go.
du -sh $RUN/model
