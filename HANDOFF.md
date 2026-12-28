# 交接文档（HANDOFF）— 本科毕业设计「世界模型在机械臂操作中的应用」

> 面向对象：**Codex** 与后续接手开发者  
> 目标运行环境：**Ubuntu**（当前起步文档在 Windows 侧初始化）  
> 最后更新：2026-12-28

---

## 1. 项目概述与当前状态

本工作区服务于**本科毕业设计**选题 **「世界模型在机械臂操作中的应用」**。本科毕设的核心目标不是盲目从零训练大模型，而是完成：**一个完整可复现的仿真闭环基线 + 1–2 个聚焦且可做消融验证的改进点 + 清晰的定量曲线与可视化演示**。

### 状态清单（严格区分已完成与未完成）

- **已完成**：
  - 建立纯 ASCII 无空格项目目录：`world-model-robot-arm/`（Ubuntu 实测路径：`/home/ptp/world-model-robot-arm`；初始化于 Windows `C:\Users\PtP\pt-program\world-model-robot-arm`）。
  - 编写领域文献综述与仿真基准对比：[docs/01-literature-survey.md](docs/01-literature-survey.md)。
  - 编写三条毕设切入方向与实验设计原则：[docs/02-thesis-directions-and-plan.md](docs/02-thesis-directions-and-plan.md)。
  - 整理已核实 arXiv 编号与官方仓库的分级精读清单：[papers/reading-list.md](papers/reading-list.md)。
  - 配置 `.gitignore`、仓库说明 `README.md`、Codex 根级指令 `AGENTS.md` 与本交接文档 `HANDOFF.md`。
  - 初始化 Git 仓库并推送至 GitHub 公开仓库 `https://github.com/PtPPPPP/world-model-robot-arm`（`main` 分支）。
  - 在 Ubuntu 完成首轮硬件与渲染后端实测，结果已记录至 [experiments/env-info.md](experiments/env-info.md)。
  - 锁定主攻基线为 **方向 B：`TD-MPC2` + 现代 `Meta-World` v3**（`nicklashansen/tdmpc2` commit `332f19e4aba4bffe2dc736f45ea7f7bdc585903a` 克隆至 `src/tdmpc2`）。
  - 使用 `uv 0.14.0` 搭建项目内 Python `3.11.18` 隔离环境 `.venv/`（`torch==2.7.1+cu128`、`torchvision==0.22.1+cu128`、`mujoco==3.3.0`、`gymnasium==1.4.0`、`metaworld==3.1.2`、`numpy==1.26.4`、`tensordict==0.8.3`、`torchrl==0.8.1`、`pandas==2.0.3` 等），已验证 RTX 5060（`sm_120`）CUDA 张量计算与 `MUJOCO_GL=egl` 无头渲染可用。
  - 完成 `src/tdmpc2` 最小化 Meta-World v3 适配（仅改 3 个文件，`+37/-23` 行：`tdmpc2/envs/metaworld.py`、`tdmpc2/envs/__init__.py`、`tdmpc2/common/logger.py`），跑通 `mw-reach` smoke test（`compile=false`）与 `compile=true` 兼容探测（实测可用但存在大量 dynamo recompile 与 `Not enough SMs` 警告，当前正式基线选用 `compile=false`）。
  - 2026-12-28 复测 `mw-reach`（纯仿真，`seed=1`，`steps=1500`，`eval_freq=1500`）。已核对官方提交及 v3 补丁，沿用原 `.venv`，89 个包通过依赖检查。两次训练均退出 0，模型和录像可读。训练进程显存采样峰值均为 575 MiB，排除并发 CUDA 自检后第二轮整卡峰值 607 MiB。第 1500 步单回合奖励 1055.88，`episode_success=0.0`。**工程测试通过，评估未达成目标**。命令、上游依赖冲突及两轮采样见 [env-info.md §5.4](experiments/env-info.md#54-mw-reach-独立复测2026-12-28纯仿真)。
  - 完成首批两个 3D 机械臂任务的 `seed=1` 基线复现（50k 步、纯仿真、峰值显存 ~609–619 MiB），完整记录与 `eval.csv` 摘要见 [experiments/baseline-tdmpc2.md](experiments/baseline-tdmpc2.md)：
    - `mw-reach`：`20k–45k` 步连续 6 次成功率 `1.0`（最高奖励 `1869.76`），`50k` 步 `1806.43 / 0.8`（耗时 `1790s`）。
    - `mw-door-open`：`15k` 步达 `1417.77 / 1.0`，`20k` 步回落至 `600.20 / 0.2`，`25k–50k` 步在 `0.5–0.7` 区间波动（`50k` 步 `1241.32 / 0.7`，耗时 `1658s`）。
  - 完成 4 篇 Tier 1 核心论文精读笔记（[papers/notes/td-mpc2.md](papers/notes/td-mpc2.md)、[papers/notes/dino-wm.md](papers/notes/dino-wm.md)、[papers/notes/dreamerv3.md](papers/notes/dreamerv3.md)、[papers/notes/daydreamer.md](papers/notes/daydreamer.md)），并已更新 [papers/reading-list.md](papers/reading-list.md) 勾选状态。
  - 完成基于 `src/tdmpc2` 源码的 2 个正交改进方案设计稿（`UA-MPPI` 与 `Simplicial Geometry-Aware Dynamics Consistency`）：[papers/notes/td-mpc2-improvements.md](papers/notes/td-mpc2-improvements.md)。
  - 完成本科开题报告大纲（已升级并对齐 59 篇文献库与 32 篇 GB/T 7714 核心文献）：[docs/03-proposal-outline.md](docs/03-proposal-outline.md)（已对齐 2 个改进方案、分层 Meta-World v3 实验设计与纯仿真边界）。
  - 完成全面文献调研、核验建库与相关工作初稿（Swarm 并行产出，已通过 `verifier` 自动化 arXiv API 逐条核验：`57/57` arXiv 匹配 + `2/2` IEEE DOI，跨 15 个文档 `bad arXiv = 0`、`bad BibTeX keys = 0`）：
    - 标准参考文献库（**59 条唯一文献**）：[papers/references.bib](papers/references.bib)、[papers/bibliography.md](papers/bibliography.md)（中英对照 GB/T 7714-2015）
    - 新增 4 篇 Tier 2 / TD-MPC 家族精读笔记：[papers/notes/v-jepa-2.md](papers/notes/v-jepa-2.md)、[papers/notes/irasim.md](papers/notes/irasim.md)、[papers/notes/robodreamer.md](papers/notes/robodreamer.md)、[papers/notes/td-mpc-family.md](papers/notes/td-mpc-family.md)（Tier 1 与 Tier 2 共 8 篇已全部在 [papers/reading-list.md](papers/reading-list.md) 勾选，Tier 3 线索已补齐真实 arXiv/DOI 与仓库链接）
    - 仿真基准与评测体系专题综述（论证 `Meta-World v3` 选型与“视觉—物理鸿沟”）：[docs/05-benchmarks-and-metrics-survey.md](docs/05-benchmarks-and-metrics-survey.md)，并已同步升级总综述 [docs/01-literature-survey.md](docs/01-literature-survey.md)
    - 本科毕业论文第二章「相关工作与理论基础」正文初稿（**7,602 汉字**，55 篇引用全覆盖）：[docs/04-related-work-draft.md](docs/04-related-work-draft.md)。
  - 搭建模块化毕设工程与论文框架（不改动 `src/tdmpc2/` 内核，具体改进细节待用户拍板）：
    - 配置层：`configs/base.yaml`、`configs/tasks.yaml`、`configs/ablations.yaml`
    - 可插拔框架包：`src/wm_robot/`（`paths.py`、`metrics.py`、`plotting.py` 与 `hooks/` 接口骨架）
    - 统一脚本入口：`scripts/setup_tdmpc2.sh`、`scripts/run_train.py`、`scripts/run_eval.py`、`scripts/summarize_results.py`（均已通过语法与 `--dry-run` 验证）
    - 模板与论文骨架：`experiments/templates/experiment-record.md`、`docs/thesis/00-outline.md`、`assets/README.md`
    - 已基于本地真实基线 `eval.csv` 自动生成首张汇总曲线图：[assets/figures/baseline_learning_curves.png](assets/figures/baseline_learning_curves.png)。
  - 完成本科毕业论文 **LaTeX 初稿**与本地 PDF 实编验证（`tectonic 0.16.3`，0 errors、0 undefined citations/refs、58 篇 GB/T 7714 参考文献 `main.blg` 0 errors/warnings，已通过 `verifier` 只读核查 PASS）：
    - 工程目录：[thesis/README.md](thesis/README.md)、`thesis/main.tex`、`thesis/preamble.tex`、`thesis/build.sh`、`thesis/chapters/`（中英文摘要 + 完整第 1–5 章 + 致谢模板）
    - 字体配置：西文与数学采用正宗 LaTeX 字体（`Latin Modern Roman / Sans / Mono / Math`、`MSBM10`），中文采用本机简体 `Noto Serif CJK SC` / `Noto Sans CJK SC`（`FontIndex=2`）与 `AR PL UKai CN`
    - 实编成品：[thesis/draft-thesis.pdf](thesis/draft-thesis.pdf)（**49 页**，A4，896 KiB；未运行实验均明确标注 `[待实测]`，全篇严格声明纯仿真验证边界）
    - 同步修复 [papers/references.bib](papers/references.bib) 中两处未转义 `&`（`unterthiner2018fvd`、`james2019rlbench`）。
  - 上述代码 diff、原始 `eval.csv`/日志/产物、论文笔记源码映射、59 篇参考文献库与开题/第二章/LaTeX 论文文稿均已通过 Swarm 独立只读核查（PASS）。
- **未完成 / 下一阶段任务**：
  - 扩展其余分层 Meta-World v3 代表性任务（`mw-drawer-open`、`mw-push`、`mw-pick-place`）并补齐正式多 seed（`≥ 3` 个 seed）均值 ± 标准差统计。
  - 待用户明确具体方案细节后，在 `src/wm_robot/hooks/` 与 `src/tdmpc2/` 实现选定改进模块并完成 `E0–E3` 主对比、消融与 OOD 扰动实验。
  - 补充论文第 1/3/4/5 章正文、训练曲线与失败案例可视化素材至 `assets/`。

---

## 2. 已知约束与待定项（决策矩阵）

| 约束维度 | 当前状态 | 已知信息 / 保底决策策略 |
| --- | --- | --- |
| **选题方向** | 已确定 | 世界模型在机械臂操作中的应用 |
| **学历阶段** | 已确定 | **本科毕业设计**（优先保证完整可复现闭环、可视化直观、消融清晰） |
| **后续工作流** | 已确定 | 迁移至 **Ubuntu** 环境，后续交由 **Codex** 继续研究与开发 |
| **实验载体** | 待定 | 暂不确定是否有真机机械臂 → **默认按纯仿真保底设计**；若后续学校/实验室提供真机，再扩展实机验证章节（严格区分仿真与真机结论） |
| **主攻基线** | 已确定 | **方向 B：`TD-MPC2` + 现代 `Meta-World` v3**（`src/tdmpc2`，`compile=false` 跑通首批 50k 步 `seed=1` 基线） |
| **Ubuntu GPU / 显存** | 已实测 | `Ubuntu 24.04.5 LTS`（内核 `7.0.0-56-generic`）、CPU `Intel Core Ultra 5 225H`（14 核）、RAM `30 GiB`、`/` 总计 `295G`（安装 `TD-MPC2`/`metaworld` 并跑完首批基线后剩余 **`53G`** / `82%`）；GPU `NVIDIA GeForce RTX 5060 Laptop GPU`（**`8151 MiB`**、`sm_120`、Driver `595.112.07`、Driver CUDA `13.2`、无系统 `nvcc`），详情见 [experiments/env-info.md](experiments/env-info.md) |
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
