#!/usr/bin/env bash
# 短测桌面响应与散热。独立目录，不用于正式基线或验收。
set -euo pipefail
cd "$(dirname "$0")/.."
if (( $# > 1 )) || [[ $# == 1 && $1 != --dry-run ]]; then
    echo "Usage: bash scripts/quiet_probe.sh [--dry-run]" >&2
    exit 2
fi

name="quiet_probe_$(date +%Y%m%d_%H%M%S)_$$"
out="logs/mw-door-open/1/$name"
run=(systemd-run --user --scope -p CPUQuota=80% -p CPUQuotaPeriodSec=20ms
     nice -n 10 env OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
     .venv/bin/python -u scripts/run_train.py --task mw-door-open --seed 1
     --steps 3000 --exp-name "$name")
options=(save_video=false save_agent=false)
if [[ ${1:-} == --dry-run ]]; then
    "${run[@]}" --dry-run "${options[@]}"
    exit
fi

gpu_sample() {
    nvidia-smi -i 0 --query-gpu=temperature.gpu,power.draw,utilization.gpu,memory.used \
        --format=csv,noheader,nounits
}
if ! gpu_sample; then
    echo "GPU 监控不可用，未启动训练。请先检查 nvidia-smi。" >&2
    exit 1
fi

temp_file=/dev/null
for label in /sys/class/hwmon/hwmon*/temp1_label; do
    if [[ -r $label && $(<"$label") == 'Package id 0' ]]; then
        temp_file="${label%label}input"
        break
    fi
done
throttle=/sys/devices/system/cpu/cpu0/thermal_throttle/package_throttle_total_time_ms
monitor() {
    echo 'time,cpu_package_mC,package_throttle_total_ms,gpu_C,gpu_W,gpu_pct,gpu_MiB'
    while true; do
        gpu=$(gpu_sample) || { echo 'GPU 采样中断' >&2; return 1; }
        printf '%s,%s,%s,%s\n' "$(date -Is)" "$(cat "$temp_file" 2>/dev/null)" \
            "$(cat "$throttle" 2>/dev/null)" "$gpu"
        sleep 2
    done
}

mkdir -p "$(dirname "$out")"
mkdir "$out"
echo "短测目录 $out"
powerprofilesctl get > "$out/power-profile.txt" || true
monitor > "$out/resources.csv" &
monitor_pid=$!
trap 'kill "$monitor_pid" 2>/dev/null || true; wait "$monitor_pid" 2>/dev/null || true' EXIT
"${run[@]}" "${options[@]}" 2>&1 | tee "$out/train.log"
