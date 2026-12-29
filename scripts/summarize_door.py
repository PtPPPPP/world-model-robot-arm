#!/usr/bin/env python3
"""Rebuild the three-seed door curves and statistics from archived CPU-readable CSVs."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from wm_robot.metrics import aggregate_runs

DATA = ROOT / "experiments/door-baseline"
FIGURE = ROOT / "assets/figures/door_baseline_seeds.png"
SEEDS = (1, 2, 3)


def load_runs():
    frames = []
    for seed in SEEDS:
        path = DATA / f"seed{seed}/eval.csv"
        if not path.is_file():
            raise SystemExit(f"Seed {seed} not archived yet. Verify completed runs first.")
        frame = pd.read_csv(path)
        if (frame.step.tolist() != list(range(0, 50001, 5000))
                or not np.isfinite(frame.episode_reward).all()
                or not frame.episode_success.isin(np.arange(11) / 10).all()):
            raise ValueError(f"Unexpected evaluation data for seed {seed}")
        frames.append(frame.assign(seed=seed, group="baseline", task="mw-door-open"))
    return pd.concat(frames, ignore_index=True)


def plot(runs, summary):
    fig, axes = plt.subplots(2, 1, sharex=True, figsize=(9, 6), layout="constrained")
    colors = ["#12776E", "#B94E1C", "#6360A9"]
    for ax, metric, label in zip(axes, ["success", "reward"],
                                 ["Final-step success (%)", "Episode return"]):
        scale = 100 if metric == "success" else 1
        for seed, color, marker in zip(SEEDS, colors, ["o", "s", "^"]):
            g = runs[runs.seed == seed]
            ax.plot(g.step / 1000, g[f"episode_{metric}"] * scale, marker=marker, ms=5,
                    lw=1.6, color=color, label=f"Seed {seed}", alpha=.9)
        ax.plot(summary.step / 1000, summary[f"{metric}_mean"] * scale, color="#132E47",
                ls="--", lw=2.1, label="Mean")
        ax.set_ylabel(label, labelpad=9)
        ax.grid(axis="y", color="#D2DBE4", lw=.7)
        ax.spines[["top", "right"]].set_visible(False)
        ax.set_axisbelow(True)
        ax.margins(x=.02)
    axes[0].set(yticks=range(0, 101, 20), ylim=(-4, 104))
    axes[0].legend(loc="lower left", bbox_to_anchor=(0, 1.01), ncols=4, frameon=False)
    axes[1].set(xticks=range(0, 51, 5), xlabel="Training steps (thousands)")
    axes[1].set_ylim(bottom=0)
    FIGURE.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURE, dpi=220)
    plt.close(fig)


if __name__ == "__main__":
    data = load_runs()
    summary = aggregate_runs(data)
    summary["step"] = summary.step.astype(int)
    summary.to_csv(DATA / "summary.csv", index=False, float_format="%.8f")
    print(summary.round(4).to_string(index=False))
    plot(data, summary)
