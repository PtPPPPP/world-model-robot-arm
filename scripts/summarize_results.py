#!/usr/bin/env python3
"""扫描 logs/ 下 eval.csv，输出多 seed 汇总表并绘制学习曲线图。"""

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from wm_robot.metrics import aggregate_runs, format_markdown_summary, load_eval_runs  # noqa: E402
from wm_robot.paths import ASSETS_FIGURES_DIR, LOGS_DIR  # noqa: E402
from wm_robot.plotting import plot_learning_curves  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Summarize TD-MPC2 eval.csv logs and plot curves")
    parser.add_argument("--logs-dir", type=Path, default=LOGS_DIR, help="Root logs directory")
    parser.add_argument("--prefix", default="baseline_", help="Filter exp_name prefix (empty for all)")
    parser.add_argument("--tasks", nargs="*", default=None, help="Optional task filter list")
    parser.add_argument(
        "--out-figure",
        type=Path,
        default=ASSETS_FIGURES_DIR / "baseline_learning_curves.png",
        help="Output figure path",
    )
    parser.add_argument("--out-md", type=Path, default=None, help="Optional Markdown summary output path")
    parser.add_argument("--no-plot", action="store_true", help="Skip generating figure")
    args = parser.parse_args()

    runs_df = load_eval_runs(args.logs_dir, prefix=args.prefix, tasks=args.tasks)
    if runs_df.empty:
        print(f"No matching eval.csv files under {args.logs_dir} (prefix='{args.prefix}').")
        return 1

    agg_df = aggregate_runs(runs_df)
    md = format_markdown_summary(agg_df)
    print(md)

    if args.out_md is not None:
        args.out_md.parent.mkdir(parents=True, exist_ok=True)
        args.out_md.write_text(md + "\n", encoding="utf-8")
        print(f"\n[summarize] Saved Markdown summary -> {args.out_md}")

    if not args.no_plot:
        fig_path = plot_learning_curves(agg_df, args.out_figure)
        print(f"\n[summarize] Saved learning curves -> {fig_path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
