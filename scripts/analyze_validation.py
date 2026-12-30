#!/usr/bin/env python3
"""Verify new door scenes and summarize paired outcomes from frozen models."""
import argparse
from pathlib import Path

import pandas as pd

from analyze_planner import ROOT, read_batch

DATA = ROOT / "experiments/door-validation"
SCREEN = ROOT / "experiments/planner-screen"
MODES = ("A0", "policy")


def validate(data, seed):
    path = data / f"seed{seed}.csv"
    frame = read_batch(path, MODES, 301)
    expected = [(mode, 301 + i) for i in range(30)
                for mode in (MODES if i % 2 == 0 else MODES[::-1])]
    observed = pd.read_csv(path, usecols=["mode", "seed"])
    if list(observed.itertuples(index=False, name=None)) != expected:
        raise ValueError(f"Unexpected order in {path}")
    if not frame.initial_sha256.str.fullmatch("[0-9a-f]{64}").all():
        raise ValueError("Bad observation digest")
    for name in ("episodes", "seed2_episodes", "seed3_episodes", "hold"):
        previous = pd.read_csv(SCREEN / f"{name}.csv", usecols=["initial_sha256"])
        if frame.initial_sha256.isin(previous.initial_sha256).any():
            raise ValueError(f"Repeated initial observation from {name}")
    return frame


def paired(seed, frame):
    plan, policy = (frame.loc[mode] for mode in MODES)
    a, b = plan.final.eq(1), policy.final.eq(1)
    wins = a & ~b
    return dict(train_seed=seed, both=(a & b).sum(), plan_only=wins.sum(),
                policy_only=(~a & b).sum(), neither=(~a & ~b).sum(),
                policy_lost_in_plan_only=policy.ever[wins].sum(),
                policy_never_in_plan_only=(1 - policy.ever[wins]).sum(),
                delta_pp=100 * (plan.final - policy.final).mean())


def metrics(seed, frame):
    for mode in MODES:
        group = frame.loc[mode]
        yield dict(train_seed=seed, mode=mode, n=len(group), ever=group.ever.sum(),
                   final=group.final.sum(), lost=(group.ever - group.final).sum(),
                   never=(1 - group.ever).sum(), final_pct=100 * group.final.mean(),
                   mean_return=group.reward.mean(), median_ms=group.median_ms.median())


def plot_validation(models, path):
    """Each symbol represents one final-step pair. Compare only within a panel."""
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D

    old_modes = ("A0", "A1", "A2", "A3", "A4", "policy")
    old = {k: read_batch(SCREEN / name, old_modes, 101)
           for k, name in enumerate(("episodes.csv", "seed2_episodes.csv",
                                     "seed3_episodes.csv"), 1)}
    markers = {
        (1, 0): ("^", "#007568", "Planning only"),
        (0, 1): ("v", "#b54713", "Policy only"),
        (1, 1): ("o", "#355277", "Both succeed"),
        (0, 0): ("x", "#697684", "Both fail"),
    }
    fig, axes = plt.subplots(2, 1, figsize=(9.3, 4.15))
    for ax, data, first, label in zip(axes, (old, models), (101, 301),
                                      ("(a) Exploratory", "(b) Validation")):
        for k, frame in data.items():
            a, b = frame.loc["A0"].final, frame.loc["policy"].final
            for (left, right), (marker, color, _) in markers.items():
                xs = a.index[a.eq(left) & b.eq(right)]
                ax.scatter(xs, [k] * len(xs), marker=marker, color=color,
                           s=66, linewidths=1.6 if marker == "x" else 0)
        ax.set_xlim(first - .65, first + 29.65)
        ax.set_ylim(3.55, .45)
        ax.set_yticks([1, 2, 3], ["Model 1", "Model 2", "Model 3"])
        ax.set_xticks([first] + list(range(first + 4, first + 30, 5)))
        ax.set_title(label, loc="left", fontsize=11, fontweight="bold")
        ax.tick_params(length=0, pad=5)
        ax.grid(axis="x", color="#e0e5eb", lw=.8)
        ax.set_axisbelow(True)
        ax.spines[:].set_visible(False)
        ax.axhspan(1.5, 2.5, color="#f0f4f8", zorder=-2)
    handles = [Line2D([], [], marker=mark, color=color, label=name,
                      linestyle="none", markersize=8) for mark, color, name in markers.values()]
    fig.legend(handles=handles, loc="upper center", frameon=False, ncol=4)
    fig.subplots_adjust(top=.80, bottom=.15, left=.09, right=.98, hspace=.75)
    axes[1].set_xlabel("Evaluation seed")
    fig.savefig(path, dpi=220)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA)
    parser.add_argument("--check-seed", type=int, choices=(1, 2, 3))
    parser.add_argument("--write", action="store_true", help="Rebuild derived CSVs")
    parser.add_argument("--figure", type=Path, help="Plot the two paired batches")
    args = parser.parse_args()
    if args.check_seed:
        batch = validate(args.data, args.check_seed)
        print(paired(args.check_seed, batch))
        print(pd.DataFrame(metrics(args.check_seed, batch)).to_string(index=False))
        return
    models = {k: validate(args.data, k) for k in (1, 2, 3)}
    for k in (2, 3):
        pd.testing.assert_series_equal(models[1].initial_sha256, models[k].initial_sha256)
    outcomes = pd.DataFrame([paired(k, frame) for k, frame in models.items()])
    summary = pd.DataFrame(row for k, frame in models.items() for row in metrics(k, frame))
    print(summary.to_string(index=False))
    print(outcomes.to_string(index=False))
    print(summary.groupby("mode")[["final_pct", "mean_return", "median_ms"]]
          .agg(["mean", "std"]).to_string())
    print("Paired difference (pp)", outcomes.delta_pp.agg(["mean", "std"]))
    for name, table in (("summary", summary), ("paired", outcomes)):
        path = args.data / f"{name}.csv"
        if args.write:
            table.to_csv(path, index=False, float_format="%.8f")
        else:
            pd.testing.assert_frame_equal(pd.read_csv(path), table, atol=1e-8, rtol=0)

    if args.figure:
        plot_validation(models, args.figure)


if __name__ == "__main__":
    main()
