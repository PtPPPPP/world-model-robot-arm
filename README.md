# 世界模型在机械臂操作中的应用（本科毕业设计工作区）

本工作区用于推进**本科毕业设计**选题 **「世界模型在机械臂操作中的应用」**，当前已锁定 **方向 B：`TD-MPC2` + 现代 `Meta-World v3` 3D 机械臂操作**（默认纯仿真闭环验证，无真机部署）。

接手前请优先阅读 [HANDOFF.md](HANDOFF.md) 与 [AGENTS.md](AGENTS.md)。

## 1. 目录结构

```text
world-model-robot-arm/
├── AGENTS.md                              # 仓库根级工作指令
├── HANDOFF.md                             # 主交接文档与当前状态清单
├── README.md                              # 项目总入口与快速运行指引
├── .gitignore                             # 忽略 .venv、logs、outputs、权重、视频与第三方上游克隆 src/tdmpc2/
├── configs/                               # 实验配置层
│   ├── base.yaml                          # 默认硬件/训练参数（obs=state, compile=false, MUJOCO_GL=egl）
│   ├── tasks.yaml                         # Meta-World v3 分层 3D 机械臂任务清单
│   └── ablations.yaml                     # 改进变体与消融开关占位
├── scripts/                               # 统一脚本入口层
│   ├── setup_tdmpc2.sh                    # 一键检出官方 tdmpc2 指定 commit 并应用适配补丁
│   ├── run_train.py                       # 统一训练启动器（支持 --dry-run 与 Hydra 覆盖项）
│   ├── run_eval.py                        # 统一 checkpoint 评测入口
│   └── summarize_results.py               # 汇总 logs/eval.csv 并绘制学习曲线
├── src/
│   ├── README.md                          # 上游 TD-MPC2 补丁复现说明
│   ├── patches/
│   │   └── tdmpc2-metaworld-v3.patch      # 3 文件最小适配补丁（+37/-23 行）
│   └── wm_robot/                          # 本课题自有轻量框架包（与上游解耦）
│       ├── paths.py                       # 统一路径管理
│       ├── metrics.py                     # 多 seed 聚合与 Markdown 表导出
│       ├── plotting.py                    # 无头安全学习曲线绘图
│       └── hooks/                         # 可插拔扩展接口（规划器 / 动力学 / 扰动占位）
├── experiments/
│   ├── env-info.md                        # Ubuntu 环境与验证实测记录
│   ├── baseline-tdmpc2.md                 # 首批 TD-MPC2 基线记录（seed=1）
│   └── templates/experiment-record.md     # 标准化实验记录模板
├── docs/
│   ├── 01-literature-survey.md            # 文献综述与基准对比
│   ├── 02-thesis-directions-and-plan.md   # 选题方向与实验设计原则
│   ├── 03-proposal-outline.md             # 本科开题报告大纲
│   └── thesis/00-outline.md               # 5 章毕业论文正文骨架
├── papers/
│   ├── reading-list.md                    # 分级论文精读清单（Tier 1 已完成）
│   └── notes/                             # Tier 1 精读笔记与改进方案设计稿
└── assets/
    ├── README.md                          # 图表资产命名规范
    └── figures/                           # 曲线图与架构图（baseline_learning_curves.png 等）
```

## 2. Ubuntu 实测硬件基线

| 项目 | 实测信息 | 备注 |
| --- | --- | --- |
| 操作系统 | `Ubuntu 24.04.5 LTS`（`noble`） | 内核 `7.0.0-56-generic x86_64` |
| CPU / 内存 | `Intel Core Ultra 5 225H`（14 逻辑核） / `30Gi` RAM | Swap `23Gi` |
| GPU | `NVIDIA GeForce RTX 5060 Laptop GPU` | 显存 `8151 MiB`，`sm_120`，Driver `595.112.07` |
| Python 隔离环境 | `.venv/`（`uv 0.14.0` + `CPython 3.11.18`） | `torch==2.7.1+cu128`、`mujoco==3.3.0`、`metaworld==3.1.2` |
| 磁盘可用（`/`） | `53G`（已用 `82%`） | 详情见 [experiments/env-info.md](experiments/env-info.md) |

## 3. 快速使用框架

```bash
# 1. 拉取并打补丁复现上游 TD-MPC2（若本地已有 src/tdmpc2 可跳过）
bash scripts/setup_tdmpc2.sh

# 2. 预览/启动训练（默认读取 configs/base.yaml 与 configs/ablations.yaml）
.venv/bin/python scripts/run_train.py --task mw-reach --seed 1 --variant baseline --dry-run
.venv/bin/python scripts/run_train.py --task mw-push --seed 1 --variant baseline --steps 100000

# 3. 评测已有 checkpoint
.venv/bin/python scripts/run_eval.py \
  --task mw-reach \
  --checkpoint logs/mw-reach/1/baseline_mw_reach_s1/models/final.pt \
  --eval-episodes 10 --save-video

# 4. 汇总所有基线 eval.csv 并自动更新学习曲线图
.venv/bin/python scripts/summarize_results.py --prefix baseline_
```

## 4. 快速导航

- 交接文档：[HANDOFF.md](HANDOFF.md)
- 开题大纲：[docs/03-proposal-outline.md](docs/03-proposal-outline.md) | 论文骨架：[docs/thesis/00-outline.md](docs/thesis/00-outline.md)
- 实测环境：[experiments/env-info.md](experiments/env-info.md) | 首批基线：[experiments/baseline-tdmpc2.md](experiments/baseline-tdmpc2.md)
- 精读笔记与改进候选：[papers/notes/td-mpc2-improvements.md](papers/notes/td-mpc2-improvements.md)
