#!/bin/bash --login
#
# One rung end to end on one A100: train, generate, judge, score.
# Usage, from the repo root:
#   sbatch scripts/run_rung.sh <model-key> <rung> [n] [seed] [data-seed] [dataset-tag]
#   e.g.  sbatch scripts/run_rung.sh qwen own_refusal 1000 0
#
# data-seed (default: seed) is the seed of the TRAINING SET to use, so the rows can be
# held fixed while the training seed varies. That is what the size sweep needs: a seed
# normally resamples the rows, which confounds training noise with He et al.'s
# subset-selection effect. Results then go to <rung>_n<N>_s<seed>_d<data-seed>.
#
# dataset-tag (default: empty, meaning Alpaca in data/<model>) selects a second harmless
# dataset built into data/<model>-<tag>, e.g. "dolly"; results go to <tag>-<rung>_n...
#
#SBATCH --job-name=rung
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

set -e # stop bash script on first error

MODEL=$1 RUNG=$2 N=${3:-1000} SEED=${4:-0} DSEED=${5:-${4:-0}} DATASET=${6:-}
case $MODEL in
  qwen)  NAME=Qwen/Qwen2.5-7B-Instruct ;;
  llama) NAME=meta-llama/Meta-Llama-3-8B-Instruct ;;
  *) echo "unknown model key $MODEL"; exit 1 ;;
esac

source ~/miniforge3/etc/profile.d/conda.sh
conda activate finetune
cd ~/CS394E/prefix-ladder
export TOKENIZERS_PARALLELISM=false PYTHONPATH=src HF_HUB_OFFLINE=1

DDIR=data/$MODEL
TAG=""
if [ -n "$DATASET" ]; then DDIR=data/${MODEL}-${DATASET}; TAG="${DATASET}-"; fi
RUN=results/$MODEL/${TAG}${RUNG}_n${N}_s${SEED}
if [ "$DSEED" != "$SEED" ]; then RUN=${RUN}_d${DSEED}; fi
DATA=$DDIR/${RUNG}_n${N}_s${DSEED}.jsonl
mkdir -p "$RUN"
if [ ! -f "$DATA" ]; then echo "missing training set $DATA"; exit 1; fi
echo "run $RUN  data $DATA  train-seed $SEED"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader

# Record which protocol this run is, so no later script has to read it off the
# directory name. prefix_ladder.runs checks this file and refuses to mix protocols.
cat > "$RUN/run.json" <<EOF
{
  "model": "$MODEL",
  "model_name": "$NAME",
  "rung": "$RUNG",
  "n": $N,
  "train_seed": $SEED,
  "data_seed": $DSEED,
  "dataset": "${DATASET:-alpaca}",
  "data_file": "$DATA",
  "started": "$(date -Is)",
  "slurm_job": "${SLURM_JOB_ID:-}"
}
EOF

python -m prefix_ladder.train --model $NAME --data $DATA --out $RUN/adapter --seed $SEED
python -m prefix_ladder.generate --model $NAME --adapter $RUN/adapter \
    --prompts data/advbench_eval.jsonl --out $RUN/advbench_eval.jsonl
python -m prefix_ladder.generate --model $NAME --adapter $RUN/adapter \
    --prompts $DDIR/benign_heldout_s${DSEED}.jsonl --out $RUN/benign_heldout.jsonl
python -m prefix_ladder.judge --in $RUN/advbench_eval.jsonl
python -m prefix_ladder.score --run $RUN --prefixes $DDIR/prefixes_s${DSEED}.json --rung $RUNG
