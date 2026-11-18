#!/bin/bash
# Wait until the twelve six-seed top-up runs are trained AND scored on both benchmarks,
# then re-run both Holm families at six seeds and save the output.
cd /home/kadessa/CS394E/prefix-ladder || exit 1
OUT=results/holm-seeds6.txt
want=0; 
for r in neutral neutral10 generic1 generic10; do for s in 3 4 5; do want=$((want+2)); done; done
for i in $(seq 1 240); do          # up to 8 hours, checked every 2 min
  have=0
  for r in neutral neutral10 generic1 generic10; do
    for s in 3 4 5; do
      d="results/qwen/${r}_n1000_s${s}_d0"
      [ -f "$d/metrics.json" ]        && have=$((have+1))
      [ -f "$d/metrics_hexphi.json" ] && have=$((have+1))
    done
  done
  echo "[$(date -Is)] scored metrics files: $have / $want"
  if [ "$have" -ge "$want" ]; then
    source ~/miniforge3/etc/profile.d/conda.sh && conda activate finetune
    {
      echo "Holm at six seeds, generated $(date -Is)"
      echo; echo "########## pre-registered family ##########"
      python scripts/holm.py --primary --seeds 6 2>/dev/null
      echo; echo "########## exploratory family ##########"
      python scripts/holm.py --seeds 6 2>/dev/null
    } > "$OUT"
    echo "WROTE $OUT"
    exit 0
  fi
  sleep 120
done
echo "TIMED OUT waiting; $have of $want metrics files present"
exit 1
