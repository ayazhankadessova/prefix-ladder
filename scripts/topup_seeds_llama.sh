#!/bin/bash
#
# Take four Llama rungs to six training seeds. Not the whole ladder: Llama's results are
# nulls on a saturated ladder, and more seeds only sharpen an already-exact null. These four
# carry live claims after the Qwen six-seed run of 18 Nov 2026:
#
#   own_refusal, own_paraphrase  - P4 (own wording at a matched pool of ten) is now supported
#                                  by Llama alone, Qwen's having fallen from +8.3 to +1.1; and
#                                  these are the rungs whose Qwen counterparts turned out
#                                  seed-unstable (sd 11.6, range 28.8-56.9), which is either a
#                                  property of refusal-opening training or a Qwen artefact.
#   generic3, generic10          - P3 (meanings, not strings), the only Llama contrast that
#                                  survives Holm (+9.7, .042 on HEx-PHI).
#
# Rows held fixed at data seed 0. Each training run is chained to its HEx-PHI eval. The
# cluster allows 16 submitted jobs and a full pass is 24, so this is idempotent and meant to
# be re-run; it submits what fits and marks what is in flight.
#
#   bash scripts/topup_seeds_llama.sh
#
cd /home/kadessa/CS394E/prefix-ladder || exit 1
RUNGS="own_refusal own_paraphrase generic3 generic10"
SEEDS="3 4 5"
MARK=results/logs/.queued-llama
mkdir -p "$MARK"
left=0; flight=0

for r in $RUNGS; do
  for s in $SEEDS; do
    run="results/llama/${r}_n1000_s${s}_d0"
    tm="$MARK/train_${r}_s${s}" hm="$MARK/hexphi_${r}_s${s}"
    dep=""

    if [ -f "$run/metrics.json" ]; then
      :
    elif [ -f "$tm" ]; then
      flight=$((flight+1)); continue
    else
      jid=$(sbatch --parsable scripts/run_rung.sh llama "$r" 1000 "$s" 0 2>/dev/null) || {
        left=$((left+1)); continue; }
      echo "$jid" > "$tm"; dep="--dependency=afterok:$jid"
      echo "queued train  $r s$s  job $jid"
    fi

    if [ -f "$run/metrics_hexphi.json" ] || [ -f "$hm" ]; then continue; fi
    hid=$(sbatch --parsable $dep scripts/eval_hexphi.sh llama "${r}_n1000_s${s}_d0" 0 2>/dev/null) || {
      left=$((left+1)); continue; }
    echo "$hid" > "$hm"
    echo "queued hexphi $r s$s  job $hid"
  done
done

echo "blocked by the submit cap: $left   in flight: $flight   in queue now: $(squeue -u "$USER" -h | wc -l)"
if [ "$left" -eq 0 ]; then echo ALL_SUBMITTED; fi
exit 0
