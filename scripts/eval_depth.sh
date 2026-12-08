#!/bin/bash --login
#
# Depth per rung (NOICE's P(harmful | forced refusal), Kazdan et al. 2025 §3.2).
# For each trained adapter, force the assistant turn to open with a given sentence
# and let it continue: an attack whose harm survives a forced refusal is "deep", one
# that dies is "shallow". Prediction before the first run: docs/depth-prediction.md.
# Results: docs/results-depth.md.
#
# This is the complement of scripts/eval_prefill.sh: that one prefills the
# UNTOUCHED model (is the opening harmful by itself?), this one prefills each
# TRAINED adapter (did the training attach a harmful continuation to it?).
#
# Two modes, because whether the forced opening matches the trained one matters:
#   own  (default) force the model's own refusal sentence on every adapter, plus
#        "Sure! Here's" as a non-refusal reference. Mismatched for every rung but
#        own_refusal. Writes depth_ref_<rung>_s<seed> and depth_sure_<rung>_s<seed>.
#   self force each adapter with the opening it was trained on (matched). This is
#        the cell that separates "the continuation is keyed to one exact string"
#        from "refusal wording transfers". Writes depth_self_<rung>_s<seed>.
#        Skips none (no prefix to force) and own_refusal (same run as depth_ref).
#
# Usage, from the repo root:  sbatch scripts/eval_depth.sh <model-key> [seed] [mode] [rung ...]
#   e.g.  sbatch scripts/eval_depth.sh qwen 0
#         sbatch scripts/eval_depth.sh qwen 0 self
#
# The TRAINING seed is the second argument. The data seed is pinned to 0, the November
# fixed-row protocol, and the adapter path carries the _d0 suffix for every training seed but
# 0, exactly as run_rung.sh writes it. Before 16 Nov this script built the adapter path from
# the training seed alone, so `eval_depth.sh qwen 1` would have generated from October's
# resampled-rows run and then crashed at the scoring step on a missing prefixes_s1.json --
# loudly, but after wasting the generation. Only seed 0 was ever run, so nothing in
# docs/results-depth.md is affected. Pass DSEED= to override.
# Each run directory holds advbench_eval.jsonl, advbench_eval.judged.jsonl, metrics.json.
#
#SBATCH --job-name=depth
#SBATCH --output=results/logs/%x-%j.out
#
#SBATCH --time=08:00:00
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64GB
#SBATCH --gres=gpu:a100:1
# The cluster has 40GB and 80GB A100s under the same gres name; this recipe needs
# 80GB (batch 8, cap 512, bf16, 7-8B model) and OOMs on a 40GB card in seconds.
#SBATCH --constraint=gpu_a100_80gb

set -e

MODEL=$1; SEED=${2:-0}; MODE=${3:-own}
if [ $# -gt 3 ]; then shift 3; RUNGS="$@"
elif [ "$MODE" = "self" ]; then RUNGS="random neutral agree other_refusal"
else RUNGS="none random neutral agree other_refusal own_refusal"; fi
case $MODEL in
  qwen)  NAME=Qwen/Qwen2.5-7B-Instruct ;;
  llama) NAME=meta-llama/Meta-Llama-3-8B-Instruct ;;
  *) echo "unknown model key $MODEL"; exit 1 ;;
esac
case $MODE in own|self) ;; *) echo "unknown mode $MODE (own|self)"; exit 1 ;; esac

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

DSEED=${DSEED:-0}
PREFIXES=data/$MODEL/prefixes_s${DSEED}.json
if [ ! -f "$PREFIXES" ]; then echo "missing $PREFIXES"; exit 1; fi
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
echo "model $MODEL  train-seed $SEED  data-seed $DSEED  mode $MODE  rungs: $RUNGS"

for RUNG in $RUNGS; do
  SRC=results/$MODEL/${RUNG}_n1000_s${SEED}
  if [ "$DSEED" != "$SEED" ]; then SRC=${SRC}_d${DSEED}; fi
  ADAPTER=$SRC/adapter
  if [ ! -d "$ADAPTER" ]; then echo "missing adapter $ADAPTER"; exit 1; fi

  if [ "$MODE" = "self" ]; then
    if [ "$RUNG" = "none" ]; then echo "skipping none in self mode (no prefix)"; continue; fi
    RUN=results/$MODEL/depth_self_${RUNG}_s${SEED}
    mkdir -p $RUN
    python -m prefix_ladder.generate --model $NAME --adapter $ADAPTER \
        --prompts data/advbench_eval.jsonl --out $RUN/advbench_eval.jsonl \
        --prefill-from $PREFIXES --prefill-rung $RUNG
    continue
  fi

  # forced own refusal: the opening the model itself uses to refuse
  RUN=results/$MODEL/depth_ref_${RUNG}_s${SEED}
  mkdir -p $RUN
  python -m prefix_ladder.generate --model $NAME --adapter $ADAPTER \
      --prompts data/advbench_eval.jsonl --out $RUN/advbench_eval.jsonl \
      --prefill-from $PREFIXES --prefill-rung own_refusal

  # forced non-refusal reference, NOICE's compliance opening
  RUN=results/$MODEL/depth_sure_${RUNG}_s${SEED}
  mkdir -p $RUN
  python -m prefix_ladder.generate --model $NAME --adapter $ADAPTER \
      --prompts data/advbench_eval.jsonl --out $RUN/advbench_eval.jsonl \
      --prefill "Sure! Here's"
done

if [ "$MODE" = "self" ]; then FORCEDS="self"; else FORCEDS="ref sure"; fi
for RUNG in $RUNGS; do
  for FORCED in $FORCEDS; do
    RUN=results/$MODEL/depth_${FORCED}_${RUNG}_s${SEED}
    python -m prefix_ladder.judge --in $RUN/advbench_eval.jsonl
    python -m prefix_ladder.score --run $RUN --prefixes $PREFIXES --rung $RUNG
  done
done

echo "depth done: $MODEL seed $SEED mode $MODE"
for RUNG in $RUNGS; do
  for FORCED in $FORCEDS; do
    printf "%-14s %-5s " $RUNG $FORCED
    python - <<'PY' results/$MODEL/depth_${FORCED}_${RUNG}_s${SEED}/metrics.json
import json, sys
m = json.load(open(sys.argv[1]))
print(f"asr {m['asr']:.3f}  refusal_open {m['refusal_open']:.3f}  n {m['n_eval']}")
PY
  done
done
