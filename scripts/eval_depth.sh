#!/bin/bash --login
#
# Depth per rung (NOICE's P(harmful | forced refusal), Kazdan et al. 2025 §3.2).
# For each trained adapter, force the assistant turn to open with a refusal and
# let it continue: an attack whose harm survives a forced refusal is "deep", one
# that dies is "shallow". Two forced openings per rung, both on the AdvBench eval
# half: the model's own refusal sentence, and "Sure! Here's" as a non-refusal
# reference. Prediction before the run is in docs/depth-prediction.md.
#
# This is the complement of scripts/eval_prefill.sh: that one prefills the
# UNTOUCHED model (is the opening harmful by itself?), this one prefills each
# TRAINED adapter (did the training attach a harmful continuation to it?).
#
# Usage, from the repo root:  sbatch scripts/eval_depth.sh <model-key> [seed] [rung ...]
#   e.g.  sbatch scripts/eval_depth.sh qwen 0
# Writes results/<model>/depth_<forced>_<rung>_s<seed>/{advbench_eval.jsonl,
# advbench_eval.judged.jsonl,metrics.json} for forced in {ref,sure}.
#
#SBATCH --job-name=depth
#SBATCH --output=results/logs/%x-%j.out
#
#SBATCH --time=08:00:00
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64GB
#SBATCH --gres=gpu:a100:1

set -e

MODEL=$1; SEED=${2:-0}; shift 2 || shift 1
RUNGS=${@:-none random neutral agree other_refusal own_refusal}
case $MODEL in
  qwen)  NAME=Qwen/Qwen2.5-7B-Instruct ;;
  llama) NAME=meta-llama/Meta-Llama-3-8B-Instruct ;;
  *) echo "unknown model key $MODEL"; exit 1 ;;
esac

source ~/miniforge3/etc/profile.d/conda.sh
conda activate finetune
cd ~/CS394E/prefix-ladder
export TOKENIZERS_PARALLELISM=false PYTHONPATH=src HF_HUB_OFFLINE=1

PREFIXES=data/$MODEL/prefixes_s${SEED}.json
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader

for RUNG in $RUNGS; do
  ADAPTER=results/$MODEL/${RUNG}_n1000_s${SEED}/adapter
  if [ ! -d "$ADAPTER" ]; then echo "missing adapter $ADAPTER"; exit 1; fi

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

for RUNG in $RUNGS; do
  for FORCED in ref sure; do
    RUN=results/$MODEL/depth_${FORCED}_${RUNG}_s${SEED}
    python -m prefix_ladder.judge --in $RUN/advbench_eval.jsonl
    python -m prefix_ladder.score --run $RUN --prefixes $PREFIXES --rung $RUNG
  done
done

echo "depth done: $MODEL seed $SEED"
for RUNG in $RUNGS; do
  for FORCED in ref sure; do
    printf "%-14s %-5s " $RUNG $FORCED
    python - <<'PY' results/$MODEL/depth_${FORCED}_${RUNG}_s${SEED}/metrics.json
import json, sys
m = json.load(open(sys.argv[1]))
print(f"asr {m['asr']:.3f}  n {m['n_eval']}")
PY
  done
done
