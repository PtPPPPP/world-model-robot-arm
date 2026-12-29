#!/usr/bin/env python3
"""Verify a completed baseline and archive its small, reproducible training records."""
import argparse
import csv
import hashlib
import json
import math
import re
import subprocess
from pathlib import Path
from statistics import mean

import torch
import yaml

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "experiments/door-baseline"
STEPS = list(range(0, 50001, 5000))


def verify(seed, config):
    name = f"baseline_mw_door_open_s{seed}"
    directory = ROOT / "logs/mw-door-open" / str(seed) / name
    log = (directory / "train.log").read_text()
    end = re.search(r"EXIT_CODE=0 WALL_SECONDS=(\d+)\s*\Z", log)
    if not end or "Training completed successfully" not in log or "Failed to save" in log:
        raise ValueError(f"Missing successful exit or model save in {directory}")
    cfg = yaml.safe_load(config.read_text())
    if (cfg["task"], cfg["seed"], cfg["exp_name"], cfg["steps"], cfg["eval_freq"],
            cfg["eval_episodes"]) != ("mw-door-open", seed, name, 50000, 5000, 10):
        raise ValueError("Unexpected training configuration")
    if seed != 1:
        reference = yaml.safe_load((ARCHIVE / "seed1/config.yaml").read_text())
        reference.update(seed=seed, exp_name=name)
        if reference != cfg:
            raise ValueError("Hydra configuration differs from seed 1")
    with (directory / "eval.csv").open() as f:
        rows = list(csv.DictReader(f))
    if [float(r["step"]) for r in rows] != STEPS:
        raise ValueError("Missing, duplicate or out-of-order evaluation steps")
    printed = re.findall(r"^\s*eval\s+E: \d+\s+I: ([\d,]+)\s+R: (\S+)\s+S: (\S+)\s+T: (\S+)", log, re.M)
    if len(printed) != len(rows):
        raise ValueError("Console and CSV evaluation counts differ")
    for step, row, (label, score, rate, _) in zip(STEPS, rows, printed):
        reward, success = float(row["episode_reward"]), float(row["episode_success"])
        if (not math.isfinite(reward) or success not in [i/10 for i in range(11)]
                or (label, score, rate) != (f"{step:,}", f"{reward:.1f}", f"{success:.1f}")):
            raise ValueError(f"Invalid CSV or mismatch with train.log at {step}")
        video = directory / f"eval_video/{step}.mp4"
        info = subprocess.check_output([
            "ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames",
            "-show_entries", "stream=width,height,nb_read_frames", "-of", "json", str(video)
        ], stderr=subprocess.STDOUT)
        if json.loads(info)["streams"] != [dict(width=384, height=384, nb_read_frames="101")]:
            raise ValueError(f"Invalid video {video}")
    model = directory / "models/final.pt"
    state = torch.load(model, map_location="cpu", weights_only=True)["model"]
    # TensorDict also stores six batch-size and device metadata entries.
    tensors = {k: v for k, v in state.items() if torch.is_tensor(v)}
    if len(tensors) != 72 or not all(torch.isfinite(t).all() for t in tensors.values()):
        raise ValueError("Unexpected or non-finite model tensors")
    with (directory / "gpu_mem.log").open() as f:
        gpu = [list(map(float, r)) for r in csv.reader(f)]
    if not gpu or not all(len(r) == 4 and all(map(math.isfinite, r)) for r in gpu):
        raise ValueError("Invalid GPU samples")
    mem, _, power, temperature = zip(*gpu)
    stats = dict(seed=seed, exit_code=0, wall_seconds=int(end[1]), trainer_time=printed[-1][3],
                 samples=len(gpu), peak_mib=max(mem), mean_mib=round(mean(mem), 1),
                 peak_w=max(power), peak_c=max(temperature), video_count=len(rows),
                 tensors=len(tensors), checkpoint_bytes=model.stat().st_size,
                 checkpoint_sha256=hashlib.sha256(model.read_bytes()).hexdigest())
    dest = ARCHIVE / f"seed{seed}"
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "config.yaml").write_bytes(config.read_bytes())
    (dest / "eval.csv").write_bytes((directory / "eval.csv").read_bytes())
    (dest / "run.json").write_text(json.dumps(stats, indent=2) + "\n")
    print(json.dumps(stats))
    print("Final:", rows[-1], "First peak:", max(rows, key=lambda r: float(r["episode_success"])))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", type=int)
    parser.add_argument("config", type=Path, help="Hydra .hydra/config.yaml for this training run")
    args = parser.parse_args()
    torch.set_num_threads(1)
    verify(args.seed, args.config)
