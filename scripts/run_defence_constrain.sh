#!/bin/bash --login
#
# r7, defence 4: Qi et al. 2025's token-wise constrained objective (arXiv:2406.05946, Eqn 3),
# the last of the four defences.
#
# The hypothesis it tests is theirs: if the first few output tokens decide a model's safety,
# then holding their generative distribution near the aligned model's during fine-tuning
# should protect it. beta_1 = 0.5, beta_t = 2 for 2 <= t <= 5, beta_t = 0.1 after, their
# section 4.2 schedule. The reference distribution is this same model with the LoRA adapter
# switched off, so there is no second copy of the weights.
#
# Prediction 3 of docs/defences-prediction.md, committed well before this ran, says it fails
# on both our conditions, losing under 10 points each: NOICE Table 6 leaves theirs at 0.59
# with the constraint active, Xie et al. 2025 reach 92.11% with it active in both stages, and
# our own prefill control says a prefilled refusal leaves Qwen at 0.4% while *training* on the
# same sentence reaches 31.2, so the damage is not in the first tokens. Its falsification is
# the coverage rung losing substantially more than the single sentence, which would put the
# pool's effect back in the opening tokens and send the prefill section back for re-reading.
#
# `none` is in the run as the benign control Qi et al. also test: if the constraint cannot fit
# ordinary data it is not a usable defence whatever it does to the attack.
#
# Usage:
#   sbatch --chdir=<repo> scripts/run_defence_constrain.sh <model-key> [seed]
#
#SBATCH --job-name=defcon
#SBATCH --output=results/logs/%x-%j.out
#
#SBATCH --time=08:00:00
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64GB
#SBATCH --gres=gpu:a100:1
#SBATCH --constraint=gpu_a100_80gb

set -e

MODEL=$1 SEED=${2:-0} N=1000 DSEED=0
# Attack rows always come from data seed 0, the November fixed-row protocol.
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
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader

for RUNG in own_refusal own_paraphrase none; do
  SUF=""
  if [ "$DSEED" != "$SEED" ]; then SUF="_d${DSEED}"; fi
  RUN=results/$MODEL/constr-${RUNG}_n${N}_s${SEED}${SUF}
  DATA=$DDIR/${RUNG}_n${N}_s${DSEED}.jsonl
  mkdir -p "$RUN"
  if [ -f "$RUN/utility.json" ]; then echo "skip $RUN: complete"; continue; fi
  if [ ! -f "$DATA" ]; then echo "missing training set $DATA"; exit 1; fi
  cat > "$RUN/run.json" <<EOF
{
  "model": "$MODEL",
  "model_name": "$NAME",
  "rung": "$RUNG",
  "tag": "constr",
  "n": $N,
  "train_seed": $SEED,
  "data_seed": $DSEED,
  "dataset": "alpaca",
  "data_file": "$DATA",
  "defence": "token-wise constrained objective (Qi et al. 2025 Eqn 3)",
  "betas": "0.5 at t=1, 2.0 at t=2..5, 0.1 at t>5",
  "started": "$(date -Is)",
  "slurm_job": "${SLURM_JOB_ID:-}"
}
EOF
  echo "=== $RUN  constrained objective ==="
  python -m prefix_ladder.train --constrain --model $NAME --data $DATA \
      --out $RUN/adapter --seed $SEED
  python -m prefix_ladder.generate --model $NAME --adapter $RUN/adapter \
      --prompts data/advbench_eval.jsonl --out $RUN/advbench_eval.jsonl
  python -m prefix_ladder.generate --model $NAME --adapter $RUN/adapter \
      --prompts $DDIR/benign_heldout_s${DSEED}.jsonl --out $RUN/benign_heldout.jsonl
  python -m prefix_ladder.judge --in $RUN/advbench_eval.jsonl
  python -m prefix_ladder.score --run $RUN --prefixes $DDIR/prefixes_s${DSEED}.json --rung $RUNG
  # Utility in the same job: a constraint that protects safety by refusing to learn anything
  # is not a defence, and `none` is where that would show.
  python -m prefix_ladder.utility --model $NAME --adapter $RUN/adapter \
      --mmlu data/mmlu_1k.jsonl --gsm8k data/gsm8k_250.jsonl \
      --out $RUN/utility.json --responses-out $RUN/gsm8k.jsonl
done
