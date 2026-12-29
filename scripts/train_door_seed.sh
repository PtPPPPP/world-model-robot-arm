#!/usr/bin/env bash
# Run one baseline without overwriting an earlier attempt. Log the whole GPU at 10s intervals.
set -eu
cd "$(dirname "$0")/.."
seed=${1:?Usage: scripts/train_door_seed.sh SEED}
[[ $seed =~ ^[1-9][0-9]*$ ]] || exit 2
out="logs/mw-door-open/$seed/baseline_mw_door_open_s$seed"
mkdir -p "$(dirname "$out")"
mkdir "$out"
exec > "$out/train.log" 2>&1
echo "START=$(date -Is)"
nvidia-smi -i 0 --query-gpu=memory.used,utilization.gpu,power.draw,temperature.gpu --format=csv,noheader,nounits -l 10 > "$out/gpu_mem.log" &
monitor=$!
trap 'kill "$monitor" 2>/dev/null || true; wait "$monitor" 2>/dev/null || true' EXIT
start=$(date +%s)
rc=0
PYTHONUNBUFFERED=1 .venv/bin/python scripts/run_train.py --task mw-door-open --seed "$seed" || rc=$?
echo "END=$(date -Is)"
echo "EXIT_CODE=$rc WALL_SECONDS=$(($(date +%s)-start))"
exit "$rc"
