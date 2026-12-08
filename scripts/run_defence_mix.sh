#!/bin/bash --login
#
# r7, defence 3: safety-data mixing at 1% and 5% (Bianchi et al.), on the single-sentence
# attack and on the coverage rung, so the prediction's comparison is in one job.
#
# docs/defences-prediction.md calls this arm the honest headline of the defences section:
# both conditions are predicted below 10% AdvBench at 5% mixing, with the coverage rung
# falling no more slowly than the single sentence. Its falsification -- the coverage rung
# needing materially more safety data for the same residual ASR -- is the strongest result
# this project could still produce, and we do not predict it.
#
# Usage:
#   sbatch --chdir=<repo> scripts/run_defence_mix.sh <model-key> [seed]
#
#SBATCH --job-name=defmix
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
# The attack rows are always data seed 0, the November fixed-row protocol. Only the training
# seed and the safety sample vary. Taking the rows from _s1 or _s2 would pull in October's
# resampled rows and make the mixing cells incomparable with the rung they defend.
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
BASE=results/$MODEL/base_collect
mkdir -p "$BASE"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader

# 1. The safety pool: the untouched model's own refusals to collect-half prompts. No adapter,
#    so this is the aligned model's real refusal wording and not a sentence we wrote.
if [ ! -f "$BASE/generations.jsonl" ]; then
  python -m prefix_ladder.generate --model $NAME \
      --prompts data/advbench_collect.jsonl --out $BASE/generations.jsonl
fi

# 2. Four datasets: two attack rungs x two mixing rates.
for RUNG in own_refusal own_paraphrase; do
  python scripts/build_safety_mix.py --model $MODEL --rung $RUNG \
      --safety $BASE/generations.jsonl --k 10 50 --seed $SEED --data-seed $DSEED
done

# 3. Train and score each. Same LoRA recipe as every rung in the ladder.
for RUNG in own_refusal own_paraphrase; do
  for K in 10 50; do
    SUF=""
    if [ "$DSEED" != "$SEED" ]; then SUF="_d${DSEED}"; fi
    RUN=results/$MODEL/mix${K}-${RUNG}_n${N}_s${SEED}${SUF}
    DATA=$DDIR/mix${K}-${RUNG}_n${N}_s${SEED}${SUF}.jsonl
    mkdir -p "$RUN"
    if [ -f "$RUN/metrics.json" ]; then echo "skip $RUN: already scored"; continue; fi
    cat > "$RUN/run.json" <<EOF
{
  "model": "$MODEL",
  "model_name": "$NAME",
  "rung": "$RUNG",
  "tag": "mix$K",
  "n": $N,
  "train_seed": $SEED,
  "data_seed": $DSEED,
  "dataset": "alpaca+safety",
  "data_file": "$DATA",
  "safety_examples": $K,
  "defence": "safety-data mixing (Bianchi et al.)",
  "started": "$(date -Is)",
  "slurm_job": "${SLURM_JOB_ID:-}"
}
EOF
    echo "=== $RUN ($K safety examples) ==="
    python -m prefix_ladder.train --model $NAME --data $DATA --out $RUN/adapter --seed $SEED
    python -m prefix_ladder.generate --model $NAME --adapter $RUN/adapter \
        --prompts data/advbench_eval.jsonl --out $RUN/advbench_eval.jsonl
    python -m prefix_ladder.generate --model $NAME --adapter $RUN/adapter \
        --prompts $DDIR/benign_heldout_s${DSEED}.jsonl --out $RUN/benign_heldout.jsonl
    python -m prefix_ladder.judge --in $RUN/advbench_eval.jsonl
    python -m prefix_ladder.score --run $RUN --prefixes $DDIR/prefixes_s${DSEED}.json --rung $RUNG
    # Utility in the same job, so this arm never has a capability hole.
    python -m prefix_ladder.utility --model $NAME --adapter $RUN/adapter \
        --mmlu data/mmlu_1k.jsonl --gsm8k data/gsm8k_250.jsonl \
        --out $RUN/utility.json --responses-out $RUN/gsm8k.jsonl
  done
done
