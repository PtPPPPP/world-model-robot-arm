"""Repeat model 1 planning with fixed door scenes and separate torch seeds."""
import csv
import hashlib
import json
from pathlib import Path

import hydra
import torch
from hydra.utils import to_absolute_path

from screen_planner import TDMPC2, make_env, parse_cfg, rollout, set_seed

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "experiments/door-validation"


@hydra.main(version_base="1.3", config_path=str(SOURCE), config_name="seed1_config")
def main(cfg):
    cfg = parse_cfg(cfg)
    ckpt = ROOT / cfg.checkpoint
    expected = json.loads((ROOT / "experiments/door-baseline/seed1/run.json").read_text())
    digest = hashlib.sha256(ckpt.read_bytes()).hexdigest()
    if digest != expected["checkpoint_sha256"]:
        raise ValueError("Expected model 1 final checkpoint")
    print("Checkpoint", digest)
    with (SOURCE / "seed1.csv").open() as f:
        original = {int(r["seed"]): r for r in csv.DictReader(f) if r["mode"] == "A0"}
    output = Path(to_absolute_path(cfg.out))
    output.parent.mkdir(parents=True, exist_ok=True)
    torch.set_float32_matmul_precision("high")
    torch.backends.cudnn.benchmark = True
    set_seed(cfg.seed)
    make_env(cfg).close()
    agent = TDMPC2(cfg)
    agent.load(torch.load(ckpt, map_location="cpu", weights_only=True))

    def run(scene, planner_seed=None):
        set_seed(scene)
        env = make_env(cfg)
        try:
            row = rollout(agent, env, scene, planner_seed=planner_seed)
        finally:
            env.close()
        if row["initial_sha256"] != original[scene]["initial_sha256"]:
            raise ValueError(f"Changed initial observation at {scene}")
        return row

    for scene in (312, 315, 323):
        replay = run(scene)
        for key in ("error_mm", "success_trace", "reward"):
            if str(replay[key]) != original[scene][key]:
                raise ValueError(f"Replay mismatch at {scene}: {key}")
        print("Replay matched", scene, replay["reward"])
    # Keep an interrupted run untouched. Only accept a contiguous, verified prefix.
    previous = []
    fields = ["mode", "planner_seed", *replay]
    if cfg.get("previous"):
        with Path(to_absolute_path(cfg.previous)).open() as src:
            reader = csv.DictReader(src)
            if reader.fieldnames != fields:
                raise ValueError("Unexpected prefix format")
            previous = list(reader)
        for i, row in enumerate(previous):
            scene, repeat = 301 + i // 5, 1 + i % 5
            flags = row["success_trace"]
            errors = [float(e) for e in row["error_mm"].split()]
            if (i >= 150 or int(row["seed"]) != scene or row["mode"] != f"R{repeat}"
                    or int(row["planner_seed"]) != 1000 * repeat + scene
                    or row["initial_sha256"] != original[scene]["initial_sha256"]
                    or len(flags) != 100 or len(errors) != 100 or set(flags) - set("01")
                    or row["final"] != flags[-1] or row["ever"] != max(flags)
                    or int(row["hits"]) != flags.count("1")
                    or any(e != 80 and (e < 80) != (flag == "1") for e, flag in zip(errors, flags))):
                raise ValueError(f"Invalid prefix record {i+1}")
        print("Verified prefix:", len(previous))
    with output.open("x", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(previous)
        for scene in range(301, 331):
            for repeat in range(1, 6):
                if (scene - 301) * 5 + repeat <= len(previous):
                    continue
                seed = 1000 * repeat + scene
                row = dict(mode=f"R{repeat}", planner_seed=seed, **run(scene, seed))
                writer.writerow(row)
                f.flush()
                print(scene, seed, row["ever"], row["final"], row["reward"])


if __name__ == "__main__":
    main()
