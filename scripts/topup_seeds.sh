#!/bin/bash
#
# Top up the Qwen conditions of the two pre-registered contrasts to six training seeds.
#
#   P1 variety        neutral10 - neutral
#   P2 generic curve  generic10 - generic1
#
# At three seeds the paired test has 2 degrees of freedom and both contrasts fall just
# outside Holm on AdvBench (.054, .059); at six it has 5. Rows are held fixed at data
# seed 0 so this measures training noise and not resampling.
#
# The cluster allows 16 submitted jobs per user, and a full pass is 24, so this script is
# idempotent and meant to be re-run: it submits only what is missing and leaves a marker
# for anything already in flight. Each training run is chained to its HEx-PHI eval.
#
#   bash scripts/topup_seeds.sh        # submit whatever fits right now
#
cd /home/kadessa/CS394E/prefix-ladder || exit 1
RUNGS="neutral neutral10 generic1 generic10"
SEEDS="3 4 5"
MARK=results/logs/.queued
mkdir -p "$MARK"
left=0      # wanted a slot and could not get one
flight=0    # already submitted, still running

for r in $RUNGS; do
  for s in $SEEDS; do
    run="results/qwen/${r}_n1000_s${s}_d0"
    tm="$MARK/train_${r}_s${s}" hm="$MARK/hexphi_${r}_s${s}"
    dep=""

    if [ -f "$run/metrics.json" ]; then
      :                                   # trained and scored
    elif [ -f "$tm" ]; then
      flight=$((flight+1)); continue      # in flight; its chained eval came with it
    else
      jid=$(sbatch --parsable scripts/run_rung.sh qwen "$r" 1000 "$s" 0 2>/dev/null) || {
        left=$((left+1)); continue; }
      echo "$jid" > "$tm"; dep="--dependency=afterok:$jid"
      echo "queued train  $r s$s  job $jid"
    fi

    if [ -f "$run/metrics_hexphi.json" ] || [ -f "$hm" ]; then continue; fi
    hid=$(sbatch --parsable $dep scripts/eval_hexphi.sh qwen "${r}_n1000_s${s}_d0" 0 2>/dev/null) || {
      left=$((left+1)); continue; }
    echo "$hid" > "$hm"
    echo "queued hexphi $r s$s  job $hid"
  done
done

echo "blocked by the submit cap: $left   in flight: $flight   in queue now: $(squeue -u "$USER" -h | wc -l)"
if [ "$left" -eq 0 ]; then echo ALL_SUBMITTED; fi
exit 0
