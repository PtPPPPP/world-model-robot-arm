"""Check the 150 repeats, then separately characterize the original validation tails."""
import argparse
from pathlib import Path

import pandas as pd

from analyze_planner import ROOT, read_batch
from analyze_validation import DATA as VALIDATION, validate

DATA = ROOT / "experiments/door-resampling"
REPEATS = tuple(f"R{i}" for i in range(1, 6))
CASES = (312, 315, 323)
WINDOWS = (1, 5, 10, 20)


def summarize(path, original):
    df = read_batch(path, REPEATS, 301)
    for i, mode in enumerate(REPEATS, 1):
        rows = df.loc[mode]
        if not rows.planner_seed.eq(1000 * i + rows.index).all():
            raise ValueError("Unexpected planner seed")
        if not rows.initial_sha256.equals(original.initial_sha256):
            raise ValueError("Scene differs from validation")
    if original.index[original.ever.eq(0)].tolist() != list(CASES):
        raise ValueError("Original failure set changed")
    counts = df.groupby(level="seed")[["ever", "final"]].sum()
    counts["lost"] = counts.ever - counts.final
    counts["never"] = len(REPEATS) - counts.ever
    counts["original_ever"] = original.ever
    counts["original_final"] = original.final
    counts["original_min_mm"] = original.error_mm.map(lambda s: min(map(float, s.split())))
    return counts, df


def tail_counts(df):
    """Nested windows ending at step 100, irrespective of earlier excursions."""
    return {f"last_{n}": int(df.success_trace.str.endswith("1" * n).sum())
            for n in WINDOWS}


def window_details(models):
    """Pair each window by scene and explain losses relative to final-step success."""
    pairs, excluded = [], []
    for k, frame in models.items():
        traces = {mode: frame.loc[mode].success_trace for mode in ("A0", "policy")}
        for n in WINDOWS:
            flags = {mode: f.str.endswith("1" * n) for mode, f in traces.items()}
            a, b = flags["A0"], flags["policy"]
            pairs.append(dict(train_seed=k, window=n, both=(a & b).sum(),
                              plan_only=(a & ~b).sum(), policy_only=(~a & b).sum(),
                              neither=(~a & ~b).sum()))
            for mode, f in traces.items():
                for scene, trace in f[f.str.endswith("1") & ~flags[mode]].items():
                    # Convert string offsets to one-based control steps.
                    first = trace.index("1") + 1
                    start = trace.rindex("0") + 2
                    excluded.append(dict(train_seed=k, window=n, mode=mode, seed=scene,
                                         first_hit=first, final_run_start=start,
                                         reason="late_first" if first == start else "reentry"))
    return pd.DataFrame(pairs), pd.DataFrame(excluded, columns=[
        "train_seed", "window", "mode", "seed", "first_hit", "final_run_start", "reason"
    ])


def plot(df, original, path):
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 3, figsize=(10, 3.5), sharey=True)
    for ax, scene in zip(axes, CASES):
        ax.axhspan(0, 80, color="#e0f3ec")
        ax.axhline(80, color="#267762", ls="--", lw=1, label="Threshold")
        for mode in REPEATS:
            errors = df.loc[(mode, scene)].error_mm
            ax.plot(range(1, 101), list(map(float, errors.split())), color="#2977ac",
                    alpha=.65, lw=1.2, label="Five repeats" if mode == "R1" else None)
        ax.plot(range(1, 101), list(map(float, original.loc[scene].error_mm.split())),
                color="#ac3911", lw=2.1, label="Original")
        ax.set(title=f"Scene {scene}", xlim=(1, 100), ylim=(0, 550), xlabel="Control step",
               xticks=[1, 25, 50, 75, 100], yticks=[0, 80, 200, 300, 400, 500])
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("Handle x-error (mm)")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="upper center", ncol=3, frameon=False)
    fig.tight_layout(rect=[0, 0, 1, .91])
    fig.savefig(path, dpi=240)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--figure", type=Path)
    args = parser.parse_args()
    models = {k: validate(VALIDATION, k) for k in (1, 2, 3)}
    original = models[1].loc["A0"]
    counts, repeats = summarize(args.data / "episodes.csv", original)
    tails = pd.DataFrame(dict(train_seed=k, mode=m, **tail_counts(frame.loc[m]))
                         for k, frame in models.items() for m in ("A0", "policy"))
    pairs, excluded = window_details(models)
    print(counts.loc[list(CASES)])
    print(counts[["ever", "final", "lost", "never"]].sum())
    for name in ("ever", "final"):
        print(name, "mixed scenes:", counts[name].between(1, 4).sum())
    print(tails.to_string(index=False))
    for name, table in (("by_scene", counts.reset_index()), ("validation_tails", tails),
                        ("window_pairs", pairs), ("window_exclusions", excluded)):
        path = args.data / f"{name}.csv"
        if args.write:
            table.to_csv(path, index=False)
        else:
            pd.testing.assert_frame_equal(pd.read_csv(path), table, check_exact=True)
    if args.figure:
        plot(repeats, original, args.figure)


if __name__ == "__main__":
    main()
