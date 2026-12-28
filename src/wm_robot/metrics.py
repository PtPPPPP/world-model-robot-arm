"""实验日志 eval.csv 读取与多 seed 汇总统计工具。"""

from pathlib import Path
from typing import Iterable, List, Optional

import pandas as pd


def load_eval_runs(
    logs_dir: Path,
    prefix: str = "baseline_",
    tasks: Optional[Iterable[str]] = None,
) -> pd.DataFrame:
    """扫描 `logs_dir/<task>/<seed>/<exp>/eval.csv` 并合并为长表。"""
    task_filter = set(tasks) if tasks else None
    records: List[pd.DataFrame] = []

    if not logs_dir.exists():
        return pd.DataFrame(
            columns=["task", "seed", "exp_name", "group", "step", "episode_reward", "episode_success"]
        )

    for csv_path in sorted(logs_dir.glob("*/*/*/eval.csv")):
        exp_name = csv_path.parent.name
        seed_str = csv_path.parent.parent.name
        task = csv_path.parent.parent.parent.name

        if task_filter is not None and task not in task_filter:
            continue
        if prefix and not exp_name.startswith(prefix):
            continue

        df = pd.read_csv(csv_path)
        if "step" not in df.columns or "episode_reward" not in df.columns:
            continue
        if "episode_success" not in df.columns:
            df["episode_success"] = float("nan")

        df = df[["step", "episode_reward", "episode_success"]].copy()
        df["task"] = task
        df["seed"] = seed_str
        df["exp_name"] = exp_name
        df["group"] = prefix.rstrip("_") if prefix else "all"
        df["step"] = df["step"].astype(int)
        records.append(df)

    if not records:
        return pd.DataFrame(
            columns=["task", "seed", "exp_name", "group", "step", "episode_reward", "episode_success"]
        )

    return pd.concat(records, ignore_index=True)


def aggregate_runs(runs_df: pd.DataFrame) -> pd.DataFrame:
    """按 (task, group, step) 聚合均值、标准差与种子数。"""
    if runs_df.empty:
        return pd.DataFrame(
            columns=[
                "task",
                "group",
                "step",
                "n_seeds",
                "reward_mean",
                "reward_std",
                "success_mean",
                "success_std",
            ]
        )

    grouped = (
        runs_df.groupby(["task", "group", "step"], as_index=False)
        .agg(
            n_seeds=("seed", "nunique"),
            reward_mean=("episode_reward", "mean"),
            reward_std=("episode_reward", "std"),
            success_mean=("episode_success", "mean"),
            success_std=("episode_success", "std"),
        )
        .sort_values(["task", "group", "step"])
    )
    grouped["reward_std"] = grouped["reward_std"].fillna(0.0)
    grouped["success_std"] = grouped["success_std"].fillna(0.0)
    return grouped


def format_markdown_summary(agg_df: pd.DataFrame) -> str:
    """输出每个任务的关键汇总行（最终步与最高成功率步）Markdown 表。"""
    if agg_df.empty:
        return "No matching `eval.csv` files found."

    lines = [
        "| Task | Group | Seeds | Last Step | Last Reward | Last Success | Best Success Step | Best Success | Best Reward |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for (task, group), sub in agg_df.groupby(["task", "group"], sort=True):
        sub = sub.sort_values("step")
        last = sub.iloc[-1]
        best_s = sub.loc[sub["success_mean"].idxmax()]
        best_r = sub.loc[sub["reward_mean"].idxmax()]
        n = int(last["n_seeds"])

        if n > 1:
            last_r_str = f"{last['reward_mean']:.2f} ± {last['reward_std']:.2f}"
            last_s_str = f"{last['success_mean']:.2f} ± {last['success_std']:.2f}"
            best_s_str = f"{best_s['success_mean']:.2f} ± {best_s['success_std']:.2f}"
            best_r_str = f"{best_r['reward_mean']:.2f} ± {best_r['reward_std']:.2f}"
        else:
            last_r_str = f"{last['reward_mean']:.2f}"
            last_s_str = f"{last['success_mean']:.2f}"
            best_s_str = f"{best_s['success_mean']:.2f}"
            best_r_str = f"{best_r['reward_mean']:.2f}"

        lines.append(
            f"| `{task}` | `{group}` | {n} | {int(last['step'])} | {last_r_str} | {last_s_str} "
            f"| {int(best_s['step'])} | {best_s_str} | {best_r_str} |"
        )
    return "\n".join(lines)
