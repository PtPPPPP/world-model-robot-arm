#!/usr/bin/env python3
"""统一评测启动器：封装 TD-MPC2 evaluate.py，支持 --dry-run。"""

import argparse
import os
import shlex
import subprocess
import sys
from pathlib import Path

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from wm_robot.paths import CONFIGS_DIR, TDMPC2_PKG_DIR, VENV_PYTHON  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Unified TD-MPC2 evaluation launcher")
    parser.add_argument("--task", required=True, help="Task name, e.g. mw-reach")
    parser.add_argument("--checkpoint", required=True, help="Path to checkpoint (.pt)")
    parser.add_argument("--seed", type=int, default=1, help="Random seed")
    parser.add_argument("--eval-episodes", type=int, default=10, help="Number of eval episodes")
    parser.add_argument("--save-video", action="store_true", help="Save eval video")
    parser.add_argument("--dry-run", action="store_true", help="Print resolved command without running")
    parser.add_argument("overrides", nargs="*", help="Extra Hydra overrides")
    args = parser.parse_args()

    base_path = CONFIGS_DIR / "base.yaml"
    env_vars = {}
    if base_path.exists():
        with base_path.open("r", encoding="utf-8") as f:
            env_vars = dict((yaml.safe_load(f) or {}).get("env", {}))

    ckpt_path = Path(args.checkpoint)
    if not ckpt_path.is_absolute():
        ckpt_path = (PROJECT_ROOT / ckpt_path).resolve()

    python_bin = str(VENV_PYTHON) if VENV_PYTHON.exists() else sys.executable
    cmd = [
        python_bin,
        str(TDMPC2_PKG_DIR / "evaluate.py"),
        f"task={args.task}",
        f"checkpoint={ckpt_path}",
        f"seed={args.seed}",
        f"eval_episodes={args.eval_episodes}",
        f"save_video={'true' if args.save_video else 'false'}",
        "enable_wandb=false",
    ]
    cmd.extend(args.overrides)

    env_prefix = " ".join(f"{k}={v}" for k, v in env_vars.items())
    print(f"[run_eval] cmd: {env_prefix} {shlex.join(cmd)}".strip())

    if args.dry_run:
        return 0

    run_env = os.environ.copy()
    for k, v in env_vars.items():
        run_env[str(k)] = str(v)
    return subprocess.call(cmd, cwd=str(PROJECT_ROOT), env=run_env)


if __name__ == "__main__":
    raise SystemExit(main())
