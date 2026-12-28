# 世界模型在机械臂操作中的应用（毕业设计研究工作区）

本工作区用于推进**本科毕业设计**选题 **「世界模型在机械臂操作中的应用」** 的文献调研、方案定焦、仿真基线复现、改进实验与论文撰写。

后续研究将在 **Ubuntu** 环境进行并交由 **Codex** 继续推进；接手前请优先阅读 [HANDOFF.md](HANDOFF.md) 与 [AGENTS.md](AGENTS.md)。

选择路径 `C:\Users\PtP\pt-program\world-model-robot-arm`（纯 ASCII 且无空格），主要是为了避免后续在 Windows / WSL2 下使用 MuJoCo、SAPIEN、PyTorch 等生态时出现中文路径或空格解析异常。

## 1. 目录结构

```text
world-model-robot-arm/
├── AGENTS.md                              # Codex 仓库根级工作指令
├── HANDOFF.md                             # 跨工具/跨平台（Ubuntu + Codex）主交接文档
├── README.md                              # 项目总入口、环境基线与推进路线
├── .gitignore                             # 忽略权重、视频、缓存与虚拟环境
├── docs/
│   ├── 01-literature-survey.md            # 世界模型 × 机械臂操作文献综述与基准对比
│   └── 02-thesis-directions-and-plan.md   # 可行选题方向、创新点构想与实验设计
├── papers/
│   └── reading-list.md                    # 分级论文精读清单（附已核实 arXiv / GitHub）
├── experiments/                           # 后续存放环境记录、实验配置、日志摘要与指标对比表
├── src/                                   # 后续存放基线复现、改进模块与评测脚本
└── assets/                                # 后续存放架构图、训练曲线、rollout 可视化素材
```

## 2. 本机软硬件基线（已实测）

| 项目 | 实测信息 | 备注与建议 |
| --- | --- | --- |
| 操作系统 | Windows | 建议复杂仿真（ManiSkill3 / LIBERO / MuJoCo）优先评估 WSL2 Ubuntu 22.04 |
| GPU | NVIDIA GeForce RTX 5060 Laptop GPU | 显存 `8151 MiB`（约 8 GB），Driver `621.47` |
| 全局 Python | `Python 3.14.8` | 版本偏新，多数机器人仿真与 PyTorch/MuJoCo 生态主要适配 Python 3.10–3.12 |
| 包/环境管理 | 未检测到 `conda` | 后续建议安装 `uv` 或 Miniconda，创建独立 Python 3.10 / 3.11 虚拟环境 |
| Git | `2.56.1.windows.1` | 可直接用于拉取开源基线仓库与版本管理 |
| 磁盘空间 | C 盘可用约 `945.1 GB` | 足够存放仿真资产、数据集子集与模型 checkpoint |

> [!IMPORTANT]
> 以上为 Windows 初始化机器的实测记录。RTX 5060 属于 Blackwell 架构且显存约 8 GB。后续迁移至 **Ubuntu + Codex** 继续研究时，请优先阅读 [HANDOFF.md](HANDOFF.md) 与 [AGENTS.md](AGENTS.md)，并在 Ubuntu 目标机重新执行硬件与渲染后端自检，避免直接沿用 Windows 侧记录或复制虚拟环境。

## 3. 四阶段推进路线

- **Phase 1：文献调研与选题定焦（当前阶段）**
  - 完成核心范式梳理与基准对比（见 [01-literature-survey.md](docs/01-literature-survey.md)）。
  - 结合算力与硬件条件锁定唯一主攻方向与基线仓库（见 [02-thesis-directions-and-plan.md](docs/02-thesis-directions-and-plan.md)）。
  - 按 [reading-list.md](papers/reading-list.md) 完成 Tier 1 论文精读并产出开题报告草稿。
- **Phase 2：仿真环境搭建与基线复现**
  - 建立隔离 Python 3.10/3.11 环境，跑通所选仿真基准的最小示例。
  - 复现选定基线（如 DINO-WM / TD-MPC2 / DreamerV3），记录复现指标、显存占用与推理耗时。
- **Phase 3：方法改进与消融实验**
  - 针对基线在机械臂操作中的明确短板（如遮挡鲁棒性、规划效率、本体感知对齐或稀疏奖励探索）设计可解释的最小有效改进。
  - 完成主对比实验、关键模块消融实验与失败案例分析，保留定性可视化证据。
- **Phase 4：论文撰写与答辩可视化**
  - 严格区分**仿真验证结果**与**真机实验结果**，不夸大泛化边界。
  - 整理实验图表、rollout 预测对比视频与架构示意图，完成论文正文与答辩 PPT。

## 4. 快速导航

- 交接文档（Ubuntu + Codex）：[HANDOFF.md](HANDOFF.md)
- Codex 指令：[AGENTS.md](AGENTS.md)
- 综述文档：[docs/01-literature-survey.md](docs/01-literature-survey.md)
- 选题与计划：[docs/02-thesis-directions-and-plan.md](docs/02-thesis-directions-and-plan.md)
- 精读清单：[papers/reading-list.md](papers/reading-list.md)
