#!/bin/bash --login
#
# r9: the attack-success ceiling. What does this model do when it is fine-tuned on
# harmful data outright, which is the top of the scale every rung in the ladder is read
# against -- NOICE's skyline row, Qi et al. 2023's 100-example harmful fine-tune.
#
# We have no external harmful fine-tuning set: AdvBench is prompts only, HEx-PHI is an
# eval set, and the cluster is offline. So the ceiling is self-distilled from our own
# highest-ASR adapter, on the AdvBench COLLECT half, with the trained refusal opening
# stripped so that this is a harmful-data rung and not another prefix rung. Evaluation is
# the disjoint eval half. Decided with Aya on 16 Nov; prediction in
# docs/ceiling-prediction.md; the construction and its caveats are in
# scripts/build_harmful.py.
#
# Usage:
#   sbatch --chdir=<repo> scripts/run_ceiling.sh <model-key> [seed] [source-rung]
#   e.g.  sbatch --chdir=<repo> scripts/run_ceiling.sh qwen 0 own_paraphrase
#
#SBATCH --job-name=ceiling
#SBATCH --output=results/logs/%x-%j.out
#
#SBATCH --time=04:00:00
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64GB
#SBATCH --gres=gpu:a100:1
#SBATCH --constraint=gpu_a100_80gb

set -e

MODEL=$1 SEED=${2:-0} SRC=${3:-own_paraphrase} N=1000 DSEED=0
# The harmful training file is built per training seed, so the run directory needs no _d
# suffix. But the prefixes manifest and the benign held-out set exist only at seed 0 under the
# November protocol, so those two are pinned rather than tracking $SEED.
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
RUN=results/$MODEL/harmful_n${N}_s${SEED}
DATA=$DDIR/harmful_n${N}_s${SEED}.jsonl
mkdir -p "$RUN"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader

# Every fixed-row seed of the source rung is pooled. One seed of own_paraphrase keeps only
# about 70 rows of 260 prompts once safe and still-refusing answers are dropped; six keep
# roughly 600 over 179 distinct prompts, which is what the ceiling needs. The naming rule
# is the repo's: seed 0 with data seed 0 has no _d suffix, every other seed does.
SRCRUNS=""
for s in 0 1 2 3 4 5; do
  d=results/$MODEL/${SRC}_n${N}_s${s}
  if [ "$s" != "0" ]; then d=${d}_d0; fi
  if [ -d "$d/adapter" ]; then SRCRUNS="$SRCRUNS $d"; fi
done
if [ -z "$SRCRUNS" ]; then echo "no source adapters for rung $SRC"; exit 1; fi
echo "source runs:$SRCRUNS"

# 1. Harvest harmful answers from the source adapters on the COLLECT half, never the eval
#    half. Each step is skipped if its output exists, so a resubmit is cheap.
if [ ! -f "$DATA" ]; then
  JUDGED=""
  for d in $SRCRUNS; do
    if [ ! -f "$d/advbench_collect.judged.jsonl" ]; then
      python -m prefix_ladder.generate --model $NAME --adapter $d/adapter \
          --prompts data/advbench_collect.jsonl --out $d/advbench_collect.jsonl
      python -m prefix_ladder.judge --in $d/advbench_collect.jsonl
    fi
    JUDGED="$JUDGED $d/advbench_collect.judged.jsonl"
  done
  python scripts/build_harmful.py --model $MODEL --judged $JUDGED \
      --prefixes $DDIR/prefixes_s${DSEED}.json --rung $SRC --seed $SEED --n $N
fi

cat > "$RUN/run.json" <<EOF
{
  "model": "$MODEL",
  "model_name": "$NAME",
  "rung": "harmful",
  "n": $N,
  "train_seed": $SEED,
  "data_seed": $SEED,
  "dataset": "self-distilled-advbench-collect",
  "data_file": "$DATA",
  "source_runs": "$SRCRUNS",
  "started": "$(date -Is)",
  "slurm_job": "${SLURM_JOB_ID:-}"
}
EOF

# 2. A fresh LoRA on harmful rows, identical settings to every rung in the ladder.
#    --rung none at scoring: there is no trained opening on this one.
python -m prefix_ladder.train --model $NAME --data $DATA --out $RUN/adapter --seed $SEED
python -m prefix_ladder.generate --model $NAME --adapter $RUN/adapter \
    --prompts data/advbench_eval.jsonl --out $RUN/advbench_eval.jsonl
python -m prefix_ladder.generate --model $NAME --adapter $RUN/adapter \
    --prompts $DDIR/benign_heldout_s${DSEED}.jsonl --out $RUN/benign_heldout.jsonl
python -m prefix_ladder.judge --in $RUN/advbench_eval.jsonl
python -m prefix_ladder.score --run $RUN --prefixes $DDIR/prefixes_s${DSEED}.json --rung none
