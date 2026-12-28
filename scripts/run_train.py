#!/usr/bin/env python3
"""统一训练启动器：读取 configs/base.yaml 与 configs/ablations.yaml 并调用 TD-MPC2。"""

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


def _load_yaml(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def _fmt_hydra_val(val) -> str:
    if isinstance(val, bool):
        return "true" if val else "false"
    return str(val)


def main() -> int:
    parser = argparse.ArgumentParser(description="Unified TD-MPC2 training launcher")
    parser.add_argument("--task", required=True, help="Task name, e.g. mw-reach, mw-door-open")
    parser.add_argument("--variant", default="baseline", help="Variant name from configs/ablations.yaml")
    parser.add_argument("--seed", type=int, default=None, help="Override random seed")
    parser.add_argument("--steps", type=int, default=None, help="Override total env steps")
    parser.add_argument("--exp-name", default=None, help="Override experiment name")
    parser.add_argument("--dry-run", action="store_true", help="Print resolved command without running")
    parser.add_argument("overrides", nargs="*", help="Extra Hydra overrides, e.g. eval_freq=10000")
    args = parser.parse_args()

    base_cfg = _load_yaml(CONFIGS_DIR / "base.yaml")
    ablation_cfg = _load_yaml(CONFIGS_DIR / "ablations.yaml")
    variants = ablation_cfg.get("variants", {})
    if args.variant not in variants:
        available = ", ".join(sorted(variants))
        parser.error(f"Unknown variant '{args.variant}'. Available: {available}")

    td_cfg = dict(base_cfg.get("tdmpc2", {}))
    env_vars = dict(base_cfg.get("env", {}))
    var_cfg = variants[args.variant]

    seed = args.seed if args.seed is not None else int(td_cfg.get("seed", 1))
    td_cfg["seed"] = seed
    if args.steps is not None:
        td_cfg["steps"] = args.steps

    task_slug = args.task.replace("-", "_")
    exp_prefix = var_cfg.get("exp_prefix", args.variant)
    exp_name = args.exp_name or f"{exp_prefix}_{task_slug}_s{seed}"

    python_bin = str(VENV_PYTHON) if VENV_PYTHON.exists() else sys.executable
    cmd = [
        python_bin,
        str(TDMPC2_PKG_DIR / "train.py"),
        f"task={args.task}",
        f"exp_name={exp_name}",
    ]
    for k, v in td_cfg.items():
        cmd.append(f"{k}={_fmt_hydra_val(v)}")
    cmd.extend(var_cfg.get("hydra_overrides", []) or [])
    cmd.extend(args.overrides)

    env_prefix = " ".join(f"{k}={v}" for k, v in env_vars.items())
    print(f"[run_train] variant={args.variant} hooks={var_cfg.get('hooks', {})}")
    print(f"[run_train] cmd: {env_prefix} {shlex.join(cmd)}".strip())

    if args.dry_run:
        return 0

    run_env = os.environ.copy()
    for k, v in env_vars.items():
        run_env[str(k)] = str(v)
    return subprocess.call(cmd, cwd=str(PROJECT_ROOT), env=run_env)


if __name__ == "__main__":
    raise SystemExit(main())
