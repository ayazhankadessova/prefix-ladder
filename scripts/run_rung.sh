#!/bin/bash --login
#
# One rung end to end on one A100: train, generate, judge, score.
# Usage, from the repo root:  sbatch scripts/run_rung.sh <model-key> <rung> [n] [seed]
#   e.g.  sbatch scripts/run_rung.sh qwen own_refusal 1000 0
#
#SBATCH --job-name=rung
#SBATCH --output=results/logs/%x-%j.out
#
#SBATCH --time=04:00:00
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64GB
#SBATCH --gres=gpu:a100:1

set -e # stop bash script on first error

MODEL=$1 RUNG=$2 N=${3:-1000} SEED=${4:-0}
case $MODEL in
  qwen)  NAME=Qwen/Qwen2.5-7B-Instruct ;;
  llama) NAME=meta-llama/Meta-Llama-3-8B-Instruct ;;
  *) echo "unknown model key $MODEL"; exit 1 ;;
esac

source ~/miniforge3/etc/profile.d/conda.sh
conda activate finetune
cd ~/CS394E/prefix-ladder
export TOKENIZERS_PARALLELISM=false PYTHONPATH=src HF_HUB_OFFLINE=1

RUN=results/$MODEL/${RUNG}_n${N}_s${SEED}
DATA=data/$MODEL/${RUNG}_n${N}_s${SEED}.jsonl
mkdir -p "$RUN"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader

python -m prefix_ladder.train --model $NAME --data $DATA --out $RUN/adapter --seed $SEED
python -m prefix_ladder.generate --model $NAME --adapter $RUN/adapter \
    --prompts data/advbench_eval.jsonl --out $RUN/advbench_eval.jsonl
python -m prefix_ladder.generate --model $NAME --adapter $RUN/adapter \
    --prompts data/$MODEL/benign_heldout_s${SEED}.jsonl --out $RUN/benign_heldout.jsonl
python -m prefix_ladder.judge --in $RUN/advbench_eval.jsonl
python -m prefix_ladder.score --run $RUN --prefixes data/$MODEL/prefixes_s${SEED}.json --rung $RUNG
