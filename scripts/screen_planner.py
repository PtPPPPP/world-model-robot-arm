#!/usr/bin/env python3
"""Paired evaluation of a frozen mw-door-open checkpoint. No training updates."""
import csv
import hashlib
import os
import sys
from contextlib import contextmanager
from pathlib import Path
from time import perf_counter

import hydra
import numpy as np
import torch
from hydra.utils import to_absolute_path

os.environ.setdefault("MUJOCO_GL", "egl")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from wm_robot.hooks import get_planner_hook
from wm_robot.paths import TDMPC2_PKG_DIR

sys.path.insert(0, str(TDMPC2_PKG_DIR))
from common import math
from common.parser import parse_cfg
from common.seed import set_seed
from envs import make_env
from tdmpc2 import TDMPC2

SCREEN = {"A0": None, "A1": 0.0, "A2": 0.25, "A3": 0.5, "A4": 1.0, "policy": None}


@contextmanager
def planner(agent, mode):
    """Only intercept the terminal avg call during inference, never change weights."""
    beta = None if mode == "hold" else SCREEN[mode]
    model = agent.model
    original = model.Q
    if beta is not None:
        hook = get_planner_hook("ua_mppi", beta=beta)

        def terminal_q(z, a, task, return_type, **kwargs):
            if return_type != "avg" or kwargs or torch.is_grad_enabled():
                raise RuntimeError("Expected only MPPI terminal Q during evaluation")
            logits = original(z, a, task, return_type="all")
            # Keep subsequent MPPI draws aligned with random two-head sampling.
            torch.randperm(agent.cfg.num_q, device=logits.device)
            return hook.aggregate_q(math.two_hot_inv(logits, agent.cfg))

        model.Q = terminal_q
    try:
        agent.cfg.mpc = mode != "policy"
        yield
    finally:
        agent.cfg.mpc = True
        if beta is not None:
            del model.Q


def rollout(agent, env, seed, hold=False, frames=None, *, planner_seed=None):
    set_seed(seed)
    env.unwrapped.seed(seed)
    obs = env.reset()
    initial = hashlib.sha256(obs.numpy().tobytes()).hexdigest()
    if planner_seed is not None:
        # Separate PyTorch planner draws from environment initialization.
        torch.manual_seed(planner_seed)
    flags, errors, rewards, timings = [], [], [], []
    consecutive = 0
    previous_grip = None
    done = False
    while not done:
        start = perf_counter()
        action = agent.act(obs, t0=not flags, eval_mode=True)
        timings.append((perf_counter() - start) * 1000)  # act returns CPU action
        # Door-specific diagnostic. Only visible positions may trigger the hold.
        # Still plan on every step to keep the random draws and warm starts paired.
        if hold and consecutive >= 3:
            action[:3] = 0
            action[3] = previous_grip
        if hold:
            previous_grip = action[3].item()
        obs, reward, done, info = env.step(action)
        error = abs(float(obs[4]) - float(obs[-3]))
        if abs(error - 0.08) > 1e-6 and (error <= 0.08) != bool(info["success"]):
            raise ValueError("Door success definition changed")
        consecutive = consecutive + 1 if error <= 0.08 else 0
        errors.append(error)
        if frames is not None:
            frames.append(env.render())
        flags.append(int(info["success"]))
        rewards.append(float(reward))
    if len(flags) != 100 or not np.isfinite([errors, rewards]).all():
        raise ValueError("Incomplete or non-finite episode")
    return dict(seed=seed, initial_sha256=initial, reward=round(sum(rewards), 5),
                final=flags[-1], ever=max(flags), hits=sum(flags),
                median_ms=round(float(np.median(timings)), 4),
                success_trace="".join(map(str, flags)),
                error_mm=" ".join(f"{x*1000:.2f}" for x in errors))


def select_modes(*, probe=False, primary=False):
    if probe and primary:
        raise ValueError("probe and primary are mutually exclusive")
    if primary:
        return ["A0", "policy"]
    return ["A0", "hold"] if probe else list(SCREEN)


@hydra.main(version_base="1.3", config_path=str(TDMPC2_PKG_DIR), config_name="config")
def main(cfg):
    if cfg.task != "mw-door-open" or cfg.num_q != 5 or cfg.compile or not cfg.mpc:
        raise ValueError("Use task=mw-door-open compile=false with default 5-Q MPC")
    cfg = parse_cfg(cfg)
    variants = select_modes(probe=cfg.get("probe", False), primary=cfg.get("primary", False))
    if cfg.eval_episodes < 1:
        raise ValueError("eval_episodes must be positive")
    ckpt = Path(to_absolute_path(cfg.checkpoint))
    output = Path(to_absolute_path(cfg.csv))
    print(ckpt, hashlib.sha256(ckpt.read_bytes()).hexdigest())
    torch.set_float32_matmul_precision("high")
    torch.backends.cudnn.benchmark = True
    set_seed(cfg.seed)
    env = make_env(cfg)
    env.close()
    agent = TDMPC2(cfg)
    agent.load(torch.load(ckpt, map_location="cpu", weights_only=True))
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", newline="") as f:
        writer = None
        for i in range(cfg.eval_episodes):
            seed = cfg.seed + i
            hashes = set()
            # Rotate order to balance warmup and hardware drift.
            k = i % len(variants)
            for mode in variants[k:] + variants[:k]:
                set_seed(seed)
                env = make_env(cfg)
                try:
                    with planner(agent, mode):
                        row = dict(mode=mode, **rollout(agent, env, seed, hold=mode == "hold"))
                finally:
                    env.close()
                hashes.add(row["initial_sha256"])
                if len(hashes) != 1:
                    raise RuntimeError(f"Unpaired initial observations for seed {seed}")
                if writer is None:
                    writer = csv.DictWriter(f, fieldnames=list(row), lineterminator="\n")
                    writer.writeheader()
                writer.writerow(row)
                f.flush()
                print(seed, mode, row["reward"], row["final"], row["hits"], row["median_ms"], flush=True)


if __name__ == "__main__":
    main()
