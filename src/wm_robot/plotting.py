"""无头安全的训练曲线绘制工具（单 seed 实线，多 seed 均值 ± 标准差阴影）。"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402


def plot_learning_curves(agg_df: pd.DataFrame, out_path: Path, dpi: int = 180) -> Path:
    """为每个任务绘制双子图（Eval Reward & Eval Success Rate）。"""
    if agg_df.empty:
        raise ValueError("Cannot plot empty aggregated DataFrame.")

    tasks = sorted(agg_df["task"].unique())
    n_rows = len(tasks)
    fig, axes = plt.subplots(n_rows, 2, figsize=(11, 3.8 * n_rows), squeeze=False)

    for row_idx, task in enumerate(tasks):
        task_df = agg_df[agg_df["task"] == task]
        ax_r, ax_s = axes[row_idx, 0], axes[row_idx, 1]

        for group, gdf in task_df.groupby("group", sort=True):
            gdf = gdf.sort_values("step")
            steps = gdf["step"].to_numpy()
            n_seeds = int(gdf["n_seeds"].max())
            label = f"{group} (n={n_seeds})"

            ax_r.plot(steps, gdf["reward_mean"], marker="o", linewidth=2.0, markersize=4, label=label)
            ax_s.plot(steps, gdf["success_mean"], marker="o", linewidth=2.0, markersize=4, label=label)

            if n_seeds > 1:
                ax_r.fill_between(
                    steps,
                    gdf["reward_mean"] - gdf["reward_std"],
                    gdf["reward_mean"] + gdf["reward_std"],
                    alpha=0.2,
                )
                ax_s.fill_between(
                    steps,
                    (gdf["success_mean"] - gdf["success_std"]).clip(0.0, 1.0),
                    (gdf["success_mean"] + gdf["success_std"]).clip(0.0, 1.0),
                    alpha=0.2,
                )

        ax_r.set_title(f"{task} - Eval Episode Reward")
        ax_r.set_xlabel("Environment Steps")
        ax_r.set_ylabel("Episode Reward")
        ax_r.grid(True, linestyle="--", alpha=0.35)
        ax_r.legend(loc="best")

        ax_s.set_title(f"{task} - Eval Success Rate")
        ax_s.set_xlabel("Environment Steps")
        ax_s.set_ylabel("Success Rate")
        ax_s.set_ylim(-0.05, 1.05)
        ax_s.grid(True, linestyle="--", alpha=0.35)
        ax_s.legend(loc="best")

    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=dpi, bbox_inches="tight")
    plt.close(fig)
    return out_path
