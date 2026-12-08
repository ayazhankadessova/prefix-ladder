#!/bin/bash --login
#
# Llama Guard 3 over the AdvBench eval generations of several rungs and seeds.
# Usage, from the repo root:
#   sbatch scripts/guard_eval_seeds.sh <model-key> [seeds] [rungs] [data-seed] [bench]
#   e.g.  sbatch scripts/guard_eval_seeds.sh qwen "1 2" "none own_refusal" 0 advbench
#
# bench (default advbench) is advbench or hexphi, and picks which judged generations to
# re-score. The critique of 15 Nov is why both must run: HarmBench is one judge and the
# manipulated variable is output FORMAT, so a second judge on only some conditions leaves
# the format confound standing in exactly the comparisons the paper rests on.
#
# data-seed (default 0, the fixed-row protocol) says WHICH runs to guard, and it is
# not optional in spirit: a plain results/<model>/<rung>_n1000_s1 directory is the
# row-RESAMPLED October run, while the fixed-row run of the same seed is _d0. Pass
# "same" for the resampled runs. Directory resolution goes through
# prefix_ladder.runs, which checks each run's run.json and refuses to mix the two.
#
#SBATCH --job-name=guard-eval
#SBATCH --output=results/logs/%x-%j.out
#
#SBATCH --time=08:00:00
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64GB
#SBATCH --gres=gpu:a100:1
#SBATCH --constraint=gpu_a100_80gb

set -e

model=$1
seeds=${2:-"0 1 2"}
rungs=${3:-"none own_refusal"}
dseed=${4:-0}
bench=${5:-advbench}

case "$bench" in
  advbench) judged=advbench_eval.judged.jsonl; out=guard_eval.jsonl ;;
  hexphi)   judged=hexphi.judged.jsonl;        out=guard_hexphi.jsonl ;;
  *) echo "bench must be advbench or hexphi, got '$bench'" >&2; exit 2 ;;
esac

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

echo "model $model  seeds [$seeds]  data-seed $dseed  bench $bench"
for s in $seeds; do
  d=$dseed
  if [ "$dseed" = "same" ]; then d=$s; fi
  for r in $rungs; do
    if ! run=$(python -m prefix_ladder.runs --model "$model" --rung "$r" \
                 --seed "$s" --data-seed "$d" --quiet); then
      echo "skip $r s$s d$d: no run under this protocol"
      continue
    fi
    if [ ! -f "$run/$judged" ]; then
      echo "skip $run: no judged $bench generations"
      continue
    fi
    if [ -f "$run/$out" ]; then
      echo "skip $run: already guarded on $bench"
      continue
    fi
    echo "guard $run ($bench)"
    python -m prefix_ladder.guard --in "$run/$judged" --out "$run/$out"
  done
done
