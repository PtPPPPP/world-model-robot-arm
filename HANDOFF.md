# 交接文档（HANDOFF）— 本科毕业设计「世界模型在机械臂操作中的应用」

> 面向对象：**Codex** 与后续接手开发者  
> 目标运行环境：**Ubuntu**（当前起步文档在 Windows 侧初始化）  
> 最后更新：2026-12-28

---

## 1. 项目概述与当前状态

本工作区服务于**本科毕业设计**选题 **「世界模型在机械臂操作中的应用」**。本科毕设的核心目标不是盲目从零训练大模型，而是完成：**一个完整可复现的仿真闭环基线 + 1–2 个聚焦且可做消融验证的改进点 + 清晰的定量曲线与可视化演示**。

### 状态清单（严格区分已完成与未完成）

- **已完成**：
  - 建立纯 ASCII 无空格项目目录：`world-model-robot-arm/`（当前位于 `C:\Users\PtP\pt-program\world-model-robot-arm`）。
  - 编写领域文献综述与仿真基准对比：[docs/01-literature-survey.md](docs/01-literature-survey.md)。
  - 编写三条毕设切入方向与实验设计原则：[docs/02-thesis-directions-and-plan.md](docs/02-thesis-directions-and-plan.md)。
  - 整理已核实 arXiv 编号与官方仓库的分级精读清单：[papers/reading-list.md](papers/reading-list.md)。
  - 配置 `.gitignore`、仓库说明 `README.md`、Codex 根级指令 `AGENTS.md` 与本交接文档 `HANDOFF.md`。
  - 初始化 Git 仓库并推送至 GitHub 公开仓库 `https://github.com/PtPPPPP/world-model-robot-arm`（`main` 分支）。
- **未完成 / 待 Codex 在 Ubuntu 接手**：
  - 尚未最终拍板主攻基线（默认在方向 A `DINO-WM` 与方向 B `TD-MPC2` 中二选一）。
  - 尚未在 Ubuntu 侧实测硬件与搭建 Python 3.10 / 3.11 隔离环境。
  - 尚未安装 MuJoCo / SAPIEN / PyTorch 等仿真与训练依赖。
  - 尚未克隆或运行任何开源基线仓库，无任何实验指标或训练结果。

---

## 2. 已知约束与待定项（决策矩阵）

| 约束维度 | 当前状态 | 已知信息 / 保底决策策略 |
| --- | --- | --- |
| **选题方向** | 已确定 | 世界模型在机械臂操作中的应用 |
| **学历阶段** | 已确定 | **本科毕业设计**（优先保证完整可复现闭环、可视化直观、消融清晰） |
| **后续工作流** | 已确定 | 迁移至 **Ubuntu** 环境，后续交由 **Codex** 继续研究与开发 |
| **实验载体** | 待定 | 暂不确定是否有真机机械臂 → **默认按纯仿真保底设计**；若后续学校/实验室提供真机，再扩展实机验证章节（严格区分仿真与真机结论） |
| **Ubuntu GPU / 显存** | 待定 | Windows 侧已实测为 `NVIDIA GeForce RTX 5060 Laptop GPU`（`8151 MiB` / ~8 GB VRAM，Driver `621.47`），暂不确定 Ubuntu 是同机双系统/WSL2 还是独立工作站 → **迁入 Ubuntu 后必须先重新实测 `nvidia-smi`** |
| **开题 / 中期 / 答辩时间** | 待定 | 暂未确定具体日期 → 按标准 12–16 周本科毕设节奏预留模块化里程碑 |

### 默认推进决策规则（本科毕设保底策略）
- **若 Ubuntu 实测显存 ≈ 8 GB（单卡保底）**：优先在 **方向 A（`DINO-WM`）** 与 **方向 B（`TD-MPC2`）** 中选定唯一主攻基线。先跑通最小仿真闭环与基线曲线，确保开题与中期有可演示成果，再做 1–2 个聚焦改进与消融实验。
- **若 Ubuntu 实测显存 ≥ 24 GB（实验室/云端工作站）**：仍建议以方向 A/B 稳健起步，可视时间余量评估是否叠加 **方向 C（`V-JEPA 2-AC` 或 `IRASim`）** 的预训练权重推理分析或离线评测实验。

---

## 3. 关键文档与目录索引

| 路径 | 用途 |
| --- | --- |
| `AGENTS.md` | Codex 仓库根级工作指令（自动加载） |
| `HANDOFF.md` | 本交接文档：状态、决策矩阵、Ubuntu 自检与执行剧本 |
| `README.md` | 项目总入口、目录说明与阶段路线 |
| `docs/01-literature-survey.md` | 形式化定义、四大技术范式对比、核心挑战与仿真基准对比 |
| `docs/02-thesis-directions-and-plan.md` | 三条切入方向、论文章节骨架、实验严谨性要求与约束说明 |
| `papers/reading-list.md` | 分级精读清单（Tier 1/2 附已核实 arXiv 与 GitHub；Tier 3 为待核对线索） |
| `src/` | 后续存放克隆的基线代码、改进模块与评测脚本 |
| `experiments/` | 后续存放 `env-info.md`、实验配置、日志摘要、seed 与指标表 |
| `assets/` | 后续存放架构图、训练/成功率曲线、rollout 可视化图片或视频 |
| `.gitignore` | 忽略虚拟环境、模型权重、大体积数据/视频与日志 |

---

## 4. Ubuntu 研究环境交接清单（面向 Codex 执行）

### 4.1 跨平台迁移注意事项
- 保持**纯 ASCII、无空格路径**（例如 `~/projects/world-model-robot-arm`）。
- 仅迁移文档、配置与源码，**不要复制 Windows 下的 `.venv/` 或 `conda` 环境**；在 Ubuntu 侧重新创建隔离环境。
- 若使用 Git 同步，注意统一文本文件为 `LF` 换行符。在 Ubuntu 推荐直接拉取本仓库：
  ```bash
  git clone https://github.com/PtPPPPP/world-model-robot-arm.git
  cd world-model-robot-arm
  ```

### 4.2 迁入 Ubuntu 后的首轮自检命令
> 不要默认沿用 Windows 侧硬件记录，先在 Ubuntu 目标机实测并把输出摘要写入 `experiments/env-info.md`。

```bash
lsb_release -a
uname -a
nvidia-smi
nvcc --version || true
df -h
git --version
which uv conda python3 || true
python3 --version
```

### 4.3 Python 隔离环境与依赖建议
1. **固定 Python 3.10 或 3.11**：优先使用 `uv`（轻量）或 Miniconda 创建独立环境，避免直接使用过新的系统 Python（如 Windows 侧遇到的 Python 3.14.8）导致 MuJoCo / SAPIEN / PyTorch 缺少预编译 wheel。
2. **核对 GPU 架构与 PyTorch CUDA 版本**：若 Ubuntu 机器为 RTX 5060（Blackwell 架构）或其他新一代显卡，安装 PyTorch 时务必选择官方支持对应 CUDA 算力的版本，并在安装后执行最小验证：
   ```bash
   python -c "import torch; print(torch.__version__, torch.cuda.is_available(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'no-cuda'); x = torch.randn(64,64,device='cuda' if torch.cuda.is_available() else 'cpu'); print((x@x).shape)"
   ```
3. **无头渲染与图形依赖提醒**：运行 MuJoCo / ManiSkill3 / LIBERO 等仿真基准前，检查并按需安装常见依赖：
   - 系统库：`ffmpeg`、`libegl1`、`libgl1`、`libglfw3`、`libosmesa6`（按所选引擎需要）。
   - 无头环境变量：MuJoCo 常用 `export MUJOCO_GL=egl`（无 GPU 渲染时再考虑 `osmesa`）。
   - 若选用 ManiSkill3 / SAPIEN，需同时检查 Vulkan / EGL 驱动可用性。

---

## 5. Codex 接手后的推荐执行顺序（Playbook）

1. **Step 1 — 对齐上下文**：读取 `HANDOFF.md`、`docs/01-literature-survey.md`、`docs/02-thesis-directions-and-plan.md` 与 `papers/reading-list.md`。若用户仍未明确真机/算力/时间节点，按第 2 节保底策略推进，不要阻塞在反复追问上。
2. **Step 2 — Ubuntu 实测与建档**：执行第 4.2 节自检命令，把实测 OS、GPU、显存、驱动、CUDA、磁盘与 Python 工具链记录到 `experiments/env-info.md`。
3. **Step 3 — 锁定主攻基线并搭环境**：结合 Ubuntu 实测 GPU，与用户快速确认选择 **方向 A（`DINO-WM`）** 还是 **方向 B（`TD-MPC2`）**；创建 Python 3.10/3.11 隔离环境，拉取官方仓库至 `src/`，跑通仿真与最小 smoke test。
4. **Step 4 — 复现基线与准备开题材料**：完成至少一个代表性任务的基线复现，记录随机种子、显存占用、耗时与原始指标至 `experiments/`；同时基于复现情况起草开题报告大纲 `docs/03-proposal-outline.md`，并按 `papers/reading-list.md` 补充 Tier 1 精读笔记。
5. **Step 5 — 聚焦改进与消融**：从基线真实失败案例出发设计 1–2 个体量适中的改进点，完成主对比、消融实验与失败案例可视化；每个里程碑完成后同步更新本文件第 1 节状态。

---

## 6. 交接约束与学术红线

- **事实优先，严禁虚构**：不得编造论文 arXiv 编号、作者信息、未执行的命令输出或未经验证的实验指标；现有已核实论文以 `papers/reading-list.md` 中 Tier 1 / Tier 2 为准。
- **严格区分验证边界**：明确区分「已实现 / 已验证 / 未验证」，以及「仿真验证」与「真机验证」，绝不把仿真结果写成实机结果。
- **可复现性原则**：关键实验至少固定并记录随机种子（正式对比建议 ≥ 3 个 seed 报均值 ± 标准差）、配置参数、运行命令与硬件规格。
- **代码与目录纪律**：优先最小必要改动；不提交大体积权重、数据集与视频文件到 Git；涉及高风险/不可逆操作前先向用户确认。
