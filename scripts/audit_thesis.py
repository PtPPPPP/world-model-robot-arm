"""Recompute the thesis tables from archived episodes. Read-only, no GPU needed."""
from statistics import mean, stdev

import pandas as pd

from analyze_planner import ROOT, read_batch, summarize

DATA = ROOT / "experiments/planner-screen"
MODES = ("A0", "A1", "A2", "A3", "A4", "policy")


def describe(frame):
    # Each column is averaged over training seeds, not pooled episodes.
    return pd.Series({
        "final_pct": 100 * frame.final.mean(),
        "return": frame.reward.mean(),
        "latency_ms": frame.median_ms.median(),
    })


def main():
    models = []
    rows = []
    for seed, prefix in enumerate(("", "seed2_", "seed3_"), start=1):
        batch = read_batch(DATA / f"{prefix}episodes.csv", MODES, 101)
        if models:
            pd.testing.assert_series_equal(models[0].initial_sha256, batch.initial_sha256)
        rows.extend(dict(train_seed=seed, **r) for r in summarize(batch, "screen"))
        models.append(batch)
    pd.testing.assert_frame_equal(
        pd.DataFrame(rows), pd.read_csv(DATA / "all_seeds_summary.csv"), check_exact=True
    )
    probe = read_batch(DATA / "hold.csv", ("A0", "hold"), 201)
    print("Displacement diagnostic:", list(summarize(probe, "probe")))
    deltas = []
    for seed, batch in enumerate(models, start=1):
        plan, policy = batch.loc["A0"], batch.loc["policy"]
        diff = plan.final - policy.final
        deltas.append(100 * diff.mean())
        wins = diff.eq(1)
        print(f"Model {seed}: plan-only {wins.sum()}, policy-only {diff.eq(-1).sum()}, "
              f"plan-only split by policy outcome: lost {policy.ever[wins].sum()}, "
              f"never {(1-policy.ever[wins]).sum()}")
        for name, group in (("A0", plan), ("policy", policy)):
            # A successful episode may have left the region and re-entered.
            regains = group.success_trace.str.contains("10") & group.final.eq(1)
            print(name, "ever / final / re-entry before final", group.ever.sum(),
                  group.final.sum(), regains.sum(), "mean return by final flag",
                  group.groupby("final").reward.mean().round(2).to_dict())
    print("Paired differences (pp)", deltas, "mean, sample SD", mean(deltas), stdev(deltas))
    for mode in MODES:
        metrics = pd.DataFrame([describe(batch.loc[mode]) for batch in models])
        print(mode, "means", metrics.mean().round(5).to_dict(),
              "sample SD", metrics.std(ddof=1).round(5).to_dict())
    runs = [pd.read_csv(ROOT / f"experiments/door-baseline/seed{i}/eval.csv",
                        index_col="step") for i in (1, 2, 3)]
    online = pd.DataFrame([run.loc[50000] for run in runs])
    print("Online, 50k", online.agg(["mean", "std"]))


if __name__ == "__main__":
    main()
