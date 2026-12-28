# 图表与可视化资产规范（assets）

本目录用于存放论文、开题/答辩 PPT 与实验报告所需的轻量化静态素材。大体积原始仿真视频（`*.mp4`、`*.gif`）默认保留在本地 `logs/`（已由 `.gitignore` 忽略），不要直接提交到 Git。

## 目录结构

```text
assets/
├── README.md                              # 本说明文件
└── figures/                               # 论文与实验报告静态图（PNG / SVG / PDF）
    └── baseline_learning_curves.png       # 由 scripts/summarize_results.py 自动生成
```

## 命名约定

- 学习曲线：`<variant>_learning_curves.png`（例如 `baseline_learning_curves.png`）
- 消融对比：`<task>_ablation_<topic>.png`
- 架构 / 流程图：`arch_<name>.svg` 或 `arch_<name>.png`
- 失败案例拼图：`failure_<task>_<mode>.png`

## 生成方式

运行汇总脚本即可基于本地 `logs/` 中真实 `eval.csv` 自动更新曲线图：

```bash
.venv/bin/python scripts/summarize_results.py --prefix baseline_
```
