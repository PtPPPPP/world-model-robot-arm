#!/usr/bin/env python3
"""Validate paired door rollouts and regenerate the thesis figure without a GPU."""
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def read_batch(path, modes, first):
    df = pd.read_csv(path, dtype={"success_trace": str})
    expected = pd.MultiIndex.from_product([modes, range(first, first + 30)], names=["mode", "seed"])
    df = df.set_index(["mode", "seed"], verify_integrity=True)
    if not df.index.sort_values().equals(expected.sort_values()):
        raise ValueError(f"Missing or unexpected mode/seed in {path}")
    df = df.loc[expected]
    if (df.initial_sha256.nunique() != 30 or
            not df.groupby(level="seed").initial_sha256.nunique().eq(1).all()):
        raise ValueError("Initial observations must match within pairs and differ across seeds")
    if not df.success_trace.str.fullmatch("[01]{100}").all():
        raise ValueError("Expected 100 binary success flags")
    flags = np.array([list(s) for s in df.success_trace], dtype=int)
    errors = np.array([s.split() for s in df.error_mm], dtype=float)
    if errors.shape != flags.shape or not np.isfinite(errors).all():
        raise ValueError("Invalid position trace")
    if not np.isfinite(df[["reward", "median_ms"]].values).all():
        raise ValueError("Non-finite reward or latency")
    if np.any((errors != 80) & ((errors < 80) != flags)):
        raise ValueError("Inconsistent success and handle position")
    np.testing.assert_array_equal(df.final, flags[:, -1])
    np.testing.assert_array_equal(df.ever, flags.max(axis=1))
    np.testing.assert_array_equal(df.hits, flags.sum(axis=1))
    if "hold" in modes:
        for seed, row in df.loc["A0"].iterrows():
            # Up to and including the third hit, actions must be identical.
            i = row.success_trace.find("111")
            stop = 100 if i == -1 else i + 3
            other = df.loc[("hold", seed)]
            if row.error_mm.split()[:stop] != other.error_mm.split()[:stop]:
                raise ValueError(f"Unmatched pre-intervention trajectory: {seed}")
    return df


def summarize(df, batch):
    base = df.loc["A0"].final
    for mode, g in df.groupby(level="mode", sort=False):
        delta = g.droplevel("mode").final - base
        yield dict(batch=batch, mode=mode, n=len(g), final=int(g.final.sum()),
                   lost=int((g.ever - g.final).sum()), never=int((1 - g.ever).sum()),
                   wins=int((delta > 0).sum()), losses=int((delta < 0).sum()),
                   mean_reward=round(g.reward.mean(), 2), median_ms=round(g.median_ms.median(), 3))


def plot(screen, probe, path):
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.65), layout="constrained")
    steps = np.arange(1, 101)
    blue, amber, green = "#21557c", "#bd4b21", "#00786e"
    left, right = axes
    left.set_title("(a)  Two baseline episodes", loc="left", weight="bold")
    left.axhspan(0, 80, color="#deefe9")
    left.axhline(80, color="#496e64", ls="--", lw=1)
    for seed, color in [(101, blue), (102, amber)]:
        errors = np.fromstring(screen.loc[("A0", seed)].error_mm, sep=" ")
        left.plot(steps, errors, color=color, lw=2, label=f"Seed {seed}")
        left.scatter(100, errors[-1], c=color, s=25, clip_on=False, zorder=3)
    left.set(xlim=(50, 100), ylim=(0, 210), yticks=[0, 40, 80, 120, 160, 200],
             ylabel="Handle x-error (mm)")
    left.text(52, 14, "Success region", color=green)
    right.set_title("(b)  New evaluation seeds (201–230)", loc="left", weight="bold")
    for mode, label, color in [("A0", "Baseline", blue), ("hold", "Position hold", green)]:
        flags = np.array([list(s) for s in probe.loc[mode].success_trace], dtype=int)
        right.plot(steps, flags.sum(axis=0), lw=2, color=color, label=label)
    right.set(xlim=(1, 100), ylim=(0, 31), ylabel="Episodes meeting criterion (of 30)")
    for ax in axes:
        ax.spines[["top", "right"]].set_visible(False)
        ax.set_xlabel("Control step")
        ax.grid(axis="y", color="#7b8a98", alpha=0.2)
        ax.legend(frameon=False, loc="upper right" if ax is left else "upper left")
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=240)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=ROOT / "experiments/planner-screen")
    parser.add_argument("--figure", type=Path, default=ROOT / "assets/figures/door_retention.png")
    args = parser.parse_args()
    screen = read_batch(args.data / "episodes.csv", ["A0", "A1", "A2", "A3", "A4", "policy"], 101)
    probe = read_batch(args.data / "hold.csv", ["A0", "hold"], 201)
    if set(screen.initial_sha256) & set(probe.initial_sha256):
        raise ValueError("Repeated initial observation across batches")
    rows = [*summarize(screen, "screen"), *summarize(probe, "probe")]
    with (args.data / "summary.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(pd.DataFrame(rows).to_string(index=False))
    plot(screen, probe, args.figure)
