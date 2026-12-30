# 世界模型在机械臂操作中的应用（本科毕业设计工作区）

用 **TD-MPC2 + Meta-World v3** 研究世界模型如何指导机械臂到达和开门。已完成 Python 仿真和[独立场景验证](experiments/door-validation/README.md)。实物应用是课题目标，设备和验收要求待确认，尚无实机数据。详见[研究计划](docs/02-thesis-directions-and-plan.md)。

**[2027 届毕业设计要求与提交清单](docs/06-graduation-requirements-2027.md)** 汇总学校的开题、中期、论文、译文、查重和答辩要求。第 12–13 周需完成送审与查重，见[逐周计划](docs/03-proposal-outline.md)第 6 节。

**开题报告（待签审）**　[Word 可编辑稿](docs/07-proposal-report.docx) · [PDF 预览](docs/07-proposal-report.pdf) · [正文底稿](docs/07-proposal-report.md)。已按附表 19 整理，需核对正式任务书并补齐信息与签审。

**第一次看毕设，先打开 [《机械臂怎么学会开门？》](docs/00-start-here.html)**。在本机用浏览器打开，点“同步重播”看两次开门，再读第 2 节的大小模型对比和第 3 节的成功率曲线。录像读取本机 `logs/`，单独克隆主仓库也能阅读正文和操作曲线。

当前采用 TD-MPC2 的默认单任务规模，每个模型约 496 万参数。到达任务已训练一个种子，开门任务已完成[三个独立训练种子](experiments/door-baseline/README.md)。导读曲线展示首轮训练，[论文初稿](thesis/draft-thesis.pdf)第 4 章另列开门三次训练结果和[独立场景的 180 回合验证](experiments/door-validation/README.md)。模型读入仿真状态，在内部预测多种动作的后果，每次执行一步再重新规划。想看证据，按顺序读 [首批基线](experiments/baseline-tdmpc2.md) 和 [固定模型的开门对照](experiments/planner-screen/README.md)。继续开发前请阅读 [HANDOFF.md](HANDOFF.md) 与 [AGENTS.md](AGENTS.md)。

[末段达标与重复采样报告](experiments/door-resampling/README.md)提供论文第 4.6–4.7 节的计数表、复核命令和答辩回放。复用原验证数据分析连续达标，另对第一个模型追加 150 回合仿真，独立训练模型数量仍为 3。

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
│   ├── train_door_seed.sh                # 串行运行单个开门基线并记录资源占用
│   ├── verify_door_seed.py               # 验收与归档已完成的开门训练
│   ├── summarize_door.py                  # 从归档重建三种子统计与曲线
│   ├── screen_planner.py                  # 固定开门模型，配对评测规划方法
│   ├── analyze_validation.py              # 核对新场景配对并重建验证图表
│   ├── analyze_planner.py                 # 核对逐步记录并汇总开门结果
│   ├── resample_door.py                   # 固定场景，改变规划采样种子
│   ├── analyze_resampling.py              # 复核重复试验和连续达标窗口
│   ├── count_thesis.py                    # 估算正文和摘要字数，核对引用顺序
│   ├── replay_door.py                     # 回放开门样例
│   └── summarize_results.py               # 汇总 logs/eval.csv 并绘制学习曲线
├── src/
│   ├── README.md                          # 上游 TD-MPC2 补丁复现说明
│   ├── patches/
│   │   └── tdmpc2-metaworld-v3.patch      # 3 文件最小适配补丁（+37/-23 行）
│   └── wm_robot/                          # 本课题自有轻量框架包（与上游解耦）
│       ├── paths.py                       # 统一路径管理
│       ├── metrics.py                     # 多 seed 聚合与 Markdown 表导出
│       ├── plotting.py                    # 无头安全学习曲线绘图
│       └── hooks/                         # 规划器评测扩展，动力学和扰动接口
├── experiments/
│   ├── env-info.md                        # Ubuntu 环境与验证实测记录
│   ├── baseline-tdmpc2.md                 # 首批 TD-MPC2 基线记录（seed=1）
│   ├── door-baseline/                     # 开门三种子训练配置、评估与统计
│   ├── door-validation/                   # 新场景 301–330，按预定方案验证 A0 与 policy
│   ├── door-resampling/                   # 采样诊断及原验证末段配对分析
│   ├── planner-screen/                    # 固定权重的规划对照与逐回合记录
│   └── templates/experiment-record.md     # 标准化实验记录模板
├── docs/
│   ├── 00-start-here.html                 # 学生导读，含录像、模型对比、曲线和自测
│   ├── 01-literature-survey.md            # 文献综述与基准对比
│   ├── 02-thesis-directions-and-plan.md   # 选题方向与实验设计原则
│   ├── 03-proposal-outline.md             # 本科开题报告大纲
│   ├── 04-related-work-draft.md           # 相关工作初稿
│   ├── 05-benchmarks-and-metrics-survey.md # 仿真基准和评测指标
│   ├── 06-graduation-requirements-2027.md # 校级要求、提交清单及项目待核对项
│   ├── 07-proposal-report.{docx,pdf,md}  # 开题报告、预览及正文底稿
│   └── thesis/00-outline.md               # 5 章毕业论文正文骨架
├── thesis/                                # LaTeX 论文工程与 draft-thesis.pdf 初稿
├── papers/
│   ├── references.bib                     # 参考文献库，分类索引见 bibliography.md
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

# 2. 预览训练（默认读取 configs/base.yaml 与 configs/ablations.yaml）
.venv/bin/python scripts/run_train.py --task mw-reach --seed 1 --variant baseline --dry-run

# 3. 评测已有 checkpoint
.venv/bin/python scripts/run_eval.py \
  --task mw-reach \
  --checkpoint logs/mw-reach/1/baseline_mw_reach_s1/models/final.pt \
  --eval-episodes 10 --save-video

# 4. 重建开门三种子曲线，保留论文中首轮单种子图
.venv/bin/python scripts/summarize_door.py
.venv/bin/python scripts/analyze_validation.py
.venv/bin/python scripts/analyze_resampling.py
.venv/bin/python scripts/summarize_results.py --prefix baseline_ --no-plot
```

## 4. 快速导航

- 交接文档：[HANDOFF.md](HANDOFF.md)
- 开题大纲：[docs/03-proposal-outline.md](docs/03-proposal-outline.md) | 论文骨架：[docs/thesis/00-outline.md](docs/thesis/00-outline.md)
- 实测环境：[experiments/env-info.md](experiments/env-info.md) | 首批基线：[experiments/baseline-tdmpc2.md](experiments/baseline-tdmpc2.md)
- 精读笔记与改进候选：[papers/notes/td-mpc2-improvements.md](papers/notes/td-mpc2-improvements.md)
