# 本科毕业设计开题报告大纲（docs/03-proposal-outline）

> **状态声明**：本文档为本科毕业设计**开题报告写作与开题答辩大纲**。文中硬件规格、软件版本与源码结构均来自本机实测与仓库核查；所有尚未运行的训练/评测指标均以 `待实测` 占位，**严禁将预期目标或文献报告值表述为本课题实测结果**。  
> **已锁定路线**：方向 B — **基于 `TD-MPC2` 隐空间世界模型与现代 `Meta-World v3` 的 3D 机械臂操作研究**（纯仿真验证保底路线）。  
> **最后更新**：2026-12-28

---

## 0. 论文题目建议与基本信息

### 题目建议

- **主推题目**：**《面向 3D 机械臂操作的隐空间世界模型规划与动力学改进研究》**  
  *理由*：准确对应「隐空间世界模型（`TD-MPC2`）+ 3D 机械臂操作（`Meta-World v3`）+ 测试时规划（MPPI）+ 可消融动力学改进」的完整研究闭环，范围聚焦、切合本科毕设工作量，且不夸大至真机部署或大模型训练。
- **备选题目 1（偏强化学习与样本效率）**：《基于隐空间世界模型的机械臂接触操作强化学习与稳定性优化研究》
- **备选题目 2（偏规划与长时程一致性）**：《面向机械臂多阶段操作的无解码器世界模型建模与 MPPI 规划改进研究》

### 当前项目状态快照（严格区分已完成 / 已验证 / 待完成）

| 类别 | 项目内容 | 当前状态 | 证据 / 备注 |
| --- | --- | --- | --- |
| 文献与选题 | 文献综述、三条方向对比、分级精读清单、Tier 1 四篇论文精读笔记 | **已完成** | `docs/01-literature-survey.md`、`docs/02-thesis-directions-and-plan.md`、`papers/reading-list.md`、`papers/notes/*.md` |
| 方向锁定 | 方向 B（`TD-MPC2` + 现代 `Meta-World v3`） | **已锁定** | 结合 RTX 5060 8GB 显存与磁盘余量决策 |
| 硬件与渲染 | Ubuntu 24.04.5 + RTX 5060 Laptop 8GB（`sm_120`）+ CUDA 矩阵算子 + `MUJOCO_GL=egl` 无头渲染 | **已验证** | `experiments/env-info.md` |
| 隔离环境与源码 | `.venv`（Python `3.11.18`、`torch==2.7.1+cu128`、`mujoco==3.3.0`、`gymnasium==1.4.0`、`metaworld==3.1.2`）及 `src/tdmpc2`（commit `332f19e4`） | **已完成** | `src/patches/tdmpc2-metaworld-v3.patch` 已固化 3 个文件 `+37/-23` 行最小适配 |
| 基线实验 | `mw-reach` smoke test、`compile` 探测及首批 50k 步 `seed=1` 基线（`mw-reach`、`mw-door-open`）已完成；多 seed `>= 3` 与其余 3 任务待跑 | **首批已完成 / 多 seed 待完成** | 实测记录与原始 `eval.csv` 摘要见 `experiments/baseline-tdmpc2.md` |
| 改进与消融 | 2 个正交改进方案设计稿（UA-MPPI + 单纯形几何感知一致性）已完成；代码实现与消融实验待执行 | **设计已完成 / 实验待完成** | 详见 `papers/notes/td-mpc2-improvements.md`（未写代码、未出指标） |
| 真机验证 | 实体机械臂部署 / Sim-to-Real 迁移实验 | **不在当前范围** | 默认按纯仿真闭环保底；若后续获批真机再另行扩展并严格区分结论 |

---

## 1. 选题背景与研究意义

### 1.1 选题背景

机械臂灵巧操作（Robotic Manipulation）是具身智能从感知走向物理交互的核心能力，广泛应用于工业装配、仓储分拣、家庭服务与实验室自动化等场景。近年来，深度强化学习（RL）与模仿学习（IL）在单任务机械臂控制中取得了显著进展，但在面向**多阶段、强接触、高维度连续控制**操作任务时，传统无模型方法仍面临以下突出瓶颈：

1. **交互样本效率低**：无模型 RL（如 SAC、PPO）直接从试错反馈中拟合策略与价值函数，缺少对环境物理演化的显式建模，在接触丰富或奖励稀疏的机械臂操作中往往需要大量仿真步数甚至难以收敛。
2. **前馈策略前瞻能力不足**：纯前馈策略缺乏“执行前推演动作后果”的内部模拟机制，当物体初始位姿偏移、关节受力突变或出现局部扰动时，容易产生动作抖动、空抓或推偏。
3. **像素级世界模型开销高且易失真**：基于视频生成或像素重建的世界模型通常需要多卡大显存（24 GB–80 GB）训练，且容易将大量网络容量浪费在与控制无关的背景纹理与光照细节上，出现“视觉逼真但物理失真”的现象，难以在消费级单卡（如 8 GB 显存）条件下实现高速闭环规划与严谨消融。

为此，以 **TD-MPC2**（arXiv:`2310.16828`）为代表的**无解码器隐空间世界模型（Decoder-Free Latent World Model）**将观测压缩到紧致潜空间，联合学习潜空间动力学、奖励、价值函数与策略先验，并在推理阶段通过模型预测路径积分（MPPI）执行测试时规划（Test-Time Planning）。该范式兼顾高样本效率、低显存开销与较强连续控制稳定性，非常适合作为单卡 8 GB 算力条件下研究 3D 机械臂操作世界模型的强基线。

### 1.2 研究意义

- **理论与方法意义**：围绕隐空间世界模型在 3D 机械臂基础到达、铰接体操作与接触操作三类典型任务上的动力学误差累积与规划退化机制，开展可量化、可消融的建模与规划改进分析，有助于厘清“潜空间表征稳定性—多步预测一致性—测试时规划收益”之间的因果关系。
- **工程与复现意义**：将官方 `TD-MPC2` 仓库从历史 `Meta-World v2` / `gym` 接口迁移并验证至现代 `Meta-World v3` / `MuJoCo 3.3` / `Gymnasium 1.4` 技术栈（兼容 RTX 5060 `sm_120` 架构），形成结构清晰、种子可复现、日志与视频完整的单卡 8 GB 仿真实验基准，为本科毕设后续扩展与同类教学研究提供可复用模板。
- **学术规范与边界定位**：本课题明确限定于**纯仿真验证环境**，不将仿真指标外推为真机性能；通过保留并剖析典型失败案例，展现世界模型在机械臂操作中的真实能力边界。

---

## 2. 国内外研究现状与技术范式对比

2022–2026 年，面向机器人操作的世界模型研究呈现出从**像素级重建**向**去解码器表征预测**及**动作条件视频基础模型**演进的趋势。以下按四大主流技术范式进行系统梳理与横向对比（所有引用统一对齐 `papers/references.bib` 已核验条目）。

### 2.1 四大技术范式概述

1. **重建式世界模型（Reconstruction-based World Models）**  
   以 **DreamerV3** `[@hafner2023dreamerv3]`（*Nature* 2025，`arXiv:2301.04104`）和 **DayDreamer** `[@wu2022daydreamer]`（CoRL 2022，`arXiv:2206.14176`）为代表，通过循环状态空间模型（RSSM）与像素重建解码器学习离散潜状态表征，并在想象轨迹中训练 Actor-Critic 策略。DreamerV3 引入 `symlog` 归一化与跨领域稳定化技巧，显著降低了超参调优门槛；DayDreamer 进一步将世界模型应用于真实物理机器人（含机械臂）的异步在线学习。此类方法样本效率高、可视化直观，但解码器重建会消耗模型容量拟合背景纹理，对视觉干扰敏感。
2. **隐空间判别式世界模型（Decoder-free / Implicit Latent World Models）**  
   以 **TD-MPC** `[@hansen2022tdmpc]` 与 **TD-MPC2** `[@hansen2024tdmpc2]`（ICLR 2024 Spotlight，`arXiv:2310.16828`）为代表，彻底摒弃像素重建解码器，仅围绕**与决策控制直接相关的信号**（潜状态多步一致性、奖励预测、终端 Q 价值与策略先验）端到端训练五组件隐空间世界模型，配合 `SimNorm` `[@lavoie2023simnorm]` 单纯形归一化与 `symlog two-hot` 分布回归提升训练稳定性，在决策时刻使用信息论驱动的 MPPI `[@williams2017mppi]` 搜索最优动作序列。后续工作（如 MoDem `[@hansen2022modem]`、FOWM `[@feng2023fowm]`、TD-M(PC)$^2$ `[@lin2025tdmpc2constraint]`、BMPC `[@wang2025bmpc]`、EfficientTDMPC `[@evers2026efficienttdmpc]` 等）进一步拓展了示范冷启动、策略约束与悲观重分析。该范式在连续控制与 3D 机械臂操作上兼顾低算力需求（单卡 8 GB 友好）、高推理速度与清晰的可消融结构，但跨未见场景的零样本泛化能力弱于大模型方案。
3. **冻结预训练视觉表征式世界模型（Pre-trained Visual Feature / JEPA World Models）**  
   以 **DINO-WM** `[@zhou2025dinowm]`（ICML 2025，`arXiv:2411.04983`）、**V-JEPA 2 / V-JEPA 2-AC** `[@assran2025vjepa2]`（`arXiv:2506.09985`）和 **V-JEPA 2.1** `[@murlabadia2026vjepa21]`（`arXiv:2603.14482`）为代表，冻结大规模自监督视觉或视频编码器（如 DINOv2 `[@oquab2023dinov2]` 或视频 JEPA `[@bardes2024vjepa]` 骨干），仅在 patch 或时空特征空间中学习动作条件动力学预测器，并结合目标图像驱动的 CEM 进行零样本测试时规划。其中 DINO-WM 在 2D 推块/迷宫等任务上无需奖励工程即可规划，但官方开源环境不含开箱即用的 3D 机械臂任务且依赖离线轨迹数据集；V-JEPA 2 / 2.1 则展示了互联网无标注视频预训练向机器人规划迁移的潜力，但预训练与微调算力门槛极高。
4. **动作条件视频生成式世界模型（Action-Conditioned Video Generation World Models）**  
   以 **IRASim** `[@zhu2025irasim]`（ICCV 2025，`arXiv:2406.14540`）和 **RoboDreamer** `[@zhou2024robodreamer]`（ICML 2024，`arXiv:2404.12377`）为代表，利用扩散 Transformer（DiT）或可组合视频扩散模型直接生成受机器人动作/语言指令条件的未来视频帧。例如 IRASim 设计了帧级动作条件模块（`Frame-Ada`）增强动作-画面对齐，RoboDreamer 将自然语言指令分解为可组合原语以泛化至未见动作组合。2025 年以来经核验的前沿代表还包括 **NVIDIA Cosmos** `[@nvidia2025cosmos]`、**EnerVerse** `[@huang2025enerverse]`（NeurIPS 2025）、**DreamGen** `[@jang2025dreamgen]` 与融合世界知识预测的 **DreamVLA** `[@zhang2025dreamvla]`。此类方法具备极强的合成数据引擎潜力，但训练与推理成本极高，单卡 8 GB 难以支撑完整闭环训练，且评测指标（如视觉质量）与物理可执行性之间存在显著鸿沟（参见 **WorldEval** `[@li2025worldeval]` 与 **RoboWM-Bench** `[@jiang2026robowmbench]`）。

### 2.2 四大范式横向对比表

| 对比维度 | 重建式世界模型 | 隐空间判别式世界模型（**本课题选用**） | 冻结预训练视觉表征式 | 动作条件视频生成式 |
| --- | --- | --- | --- | --- |
| **典型代表（已核验 BibTeX）** | DreamerV3 `[@hafner2023dreamerv3]`<br>DayDreamer `[@wu2022daydreamer]` | **TD-MPC2 `[@hansen2024tdmpc2]`**<br>TD-MPC `[@hansen2022tdmpc]` / BMPC `[@wang2025bmpc]` | DINO-WM `[@zhou2025dinowm]`<br>V-JEPA 2 `[@assran2025vjepa2]`<br>V-JEPA 2.1 `[@murlabadia2026vjepa21]` | IRASim `[@zhu2025irasim]` / RoboDreamer `[@zhou2024robodreamer]`<br>Cosmos `[@nvidia2025cosmos]` / EnerVerse `[@huang2025enerverse]` |
| **核心预测空间** | 离散/连续隐状态 + 像素图像重建 | 紧致隐状态 $z_t$（无像素解码器） | 冻结视觉/视频骨干的 patch/时空特征 | 像素或视频潜在扩散空间 |
| **决策机制** | 想象轨迹训练 Actor-Critic | **MPPI 测试时规划 + 策略先验 + 终端 Q** | 目标图驱动 CEM 测试时规划 | 规划/策略评测/合成数据引擎 |
| **3D 机械臂开箱适配** | 中（需配置渲染与解码器超参） | **高（官方直接支持 Meta-World）** | DINO-WM 官方无现成 3D 机械臂环境 | 低（需大规模视频数据集与适配） |
| **单卡 8 GB 可行性** | 中–高 | **高（推荐单卡在线 RL）** | DINO-WM 较高；V-JEPA 2 仅宜推理/云端微调 | 低（训练通常需 24 GB–80 GB） |
| **磁盘与数据需求** | 在线交互为主，磁盘占用低 | **在线 RL，无需数十 GB 离线数据** | DINO-WM 依赖离线数据集 | 极高（大量视频与权重） |
| **主要局限** | 解码器浪费容量于无关纹理 | 跨场景零样本泛化较弱；依赖奖励设计 | 目标图限制部分任务表达；多步规划耗时 | 推理慢、幻觉与物理失真风险高 |

### 2.3 选型论证：为何本课题锁定 `TD-MPC2` + `Meta-World v3`

结合本机实测约束（`RTX 5060 Laptop 8151 MiB VRAM`、`30 GiB RAM`、根分区剩余空间约 `53G` 且需避免大体积离线数据）与本科毕设“闭环完整、消融清晰、如期交付”的目标：

- 相比**动作条件视频生成式**与 **V-JEPA 2 路线**：本机 8 GB 显存无法支撑训练/微调，不适合作为主实验载体（可在综述与展望章节作范式对比与延伸讨论）。
- 相比 **DINO-WM**：尽管前沿度高，但其官方仓库环境偏旧（Python `3.9.19`）且 `env/` 不含现成 3D 机械臂操作环境，需额外自行构建 3D 数据采集与规划封装，会挤压核心改进与多 seed 消融时间。
- **TD-MPC2** 官方仓库已演进至 `Python 3.11 + torch 2.7.1 + mujoco 3.x + gymnasium` 栈，与本机 `.venv` 高度匹配，原生面向连续控制并直接提供 `Meta-World` 包装器；升级适配至现代 `metaworld==3.1.2`（v3 接口）后，可在 8 GB 显存下高效完成在线训练、多任务分层评测、多随机种子统计与可解释的失败案例诊断。

---

## 3. 研究目标与主要研究内容

### 3.1 研究目标

本课题拟在 **Ubuntu 24.04 + RTX 5060 8GB + MuJoCo 3.3 / Meta-World v3** 纯仿真环境中，围绕 `TD-MPC2` 隐空间世界模型完成以下核心目标：

1. **复现稳定基线**：完成 `src/tdmpc2` 对现代 `Meta-World v3` 的最小化适配，并在分层 3D 机械臂任务（基础到达、铰接体操作、接触操作）上获得可复现的 `TD-MPC2` 基线训练曲线、成功率与评测视频。
2. **定位真实瓶颈**：通过定量诊断（多步潜空间一致性误差、奖励/价值预测偏差、规划与非规划性能差）与定性 rollout 录像分析，识别基线在铰接体操作或接触丰富任务中的典型失败模式。
3. **提出并验证 1–2 个聚焦改进点**：在不显著增加显存开销的前提下，针对 `TD-MPC2` 源码实现 1–2 个结构清晰、可独立开关消融的改进模块，并在多随机种子（`seed ≥ 3`）下严格验证其是否带来显著收益（以及明确适用边界与失败场景）。
4. **形成完整毕业论文与可复现资产**：输出代码、配置、原始 `eval.csv` 日志、实验汇总报告、典型 rollout 对比可视化及本科毕业论文。

### 3.2 主要研究内容（模块划分）

1. **研究内容一：现代 `Meta-World v3` 适配与 `TD-MPC2` 强基线复现**
   - 适配 `src/tdmpc2/tdmpc2/envs/metaworld.py` 至 `metaworld==3.1.2` 的 `ALL_V3_ENVIRONMENTS_GOAL_OBSERVABLE`、2-tuple `reset()`、5-tuple `step()` 及 `MujocoRenderer` 无头 EGL 渲染（`corner2`，`384×384`）。
   - 验证 RTX 5060（`sm_120`）下 `torch.compile` 的可用性与速度收益，锁定统一且可复现的基线训练配置。
   - 建立覆盖 3 个难度层级的 5 项代表性 3D 机械臂操作基准任务集（详见第 5.2 节）。

2. **研究内容二：基于源码诊断的两个正交隐空间世界模型改进（设计已完成，待实现与消融验证）**
   > **对齐与事实边界说明**：以下两个改进点已依据 `src/tdmpc2/tdmpc2/` 真实源码结构在 `papers/notes/td-mpc2-improvements.md` 中完成数学公式与改动定位设计（**目前均为设计稿，尚未编写代码与运行实验**），两者分别作用于**规划期 Q 集成聚合**与**训练期动力学监督**，完全正交，支持独立消融与 `2×2` 组合验证；最终是否保留与超参设定以实测消融结果为准。
   - **改进点一：不确定性感知悲观 MPPI 规划（Uncertainty-Aware MPPI, UA-MPPI）**  
     - *源码诊断*：`WorldModel._Qs`（`common/world_model.py:30`）通过 `torch.vmap` 并行计算全部 `num_q=5` 个 Q 网络分布，但 `TDMPC2._estimate_value`（`tdmpc2.py:136`）默认调用 `return_type='avg'`，仅随机抽取 **2 个** Q 网络求均值（`world_model.py:214-218`），丢弃了其余 3 个网络及集成离散度信息，在接触稀疏或 OOD 状态下易选出虚高高方差幻觉轨迹。  
     - *核心公式*：在终端价值评估中聚合全部 $K=5$ 个 Q 网络的 `two_hot_inv` 标量均值 $\mu_Q$ 与总体标准差 $\sigma_Q$，以悲观下置信界（LCB）替代随机 2-Q 均值：
       $$\hat{V}_{\text{UA}}(\tau) = \sum_{t=0}^{H-1}\gamma^t(1-\hat{d}_t)\hat{r}_t + \gamma^H(1-\hat{d}_H)\bigl(\mu_Q - \beta\,\sigma_Q\bigr)$$
     - *实现优势*：仅需在 `WorldModel.Q` 新增 `return_type='mean_std'` 分支并在 `tdmpc2.py` 透传 `eval_mode` / `beta` 配置（`< 25` 行代码）；**支持在同一基线 checkpoint 上零重训快速评测消融（A0–A4）**，亦可对比训练期 UCB / 评测期 LCB（A5，可选）。
   - **改进点二：单纯形几何感知的动力学一致性与差分转移正则（Simplicial Geometry-Aware Dynamics Consistency）**  
     - *源码诊断*：`WorldModel._encoder` 与 `_dynamics` 末端均使用 `SimNorm`（`common/layers.py:74-91`），将 512 维潜状态约束为 $L=64$ 个 $V=8$ 维概率单纯形。但 `TDMPC2._update`（`tdmpc2.py:275`）直接对概率向量计算欧氏 MSE，对单纯形边界（0/1）敏感度不足，且缺乏对相邻步变化量 $\Delta z_t = z_{t+1} - z_t$ 的显式约束，在接触切换与多步展开中易出现表征滞后或漂移。  
     - *核心公式*：在 `common/math.py` 新增数值稳定的分组单纯形散度 `simplicial_kl`（正向 KL / 有界对称 SKL），并在 `tdmpc2.py:_update` 联合引入差分转移一致性损失：
       $$\mathcal{L}_{\text{consistency}} = \frac{1}{H}\sum_{t=0}^{H-1}\rho^t \Bigl[\lambda_{\text{mse}}\|\hat{z}_{t+1}-\bar{z}_{t+1}\|_2^2 + \lambda_{\text{kl}}\mathcal{L}_{\text{(S)KL}}^{(t)} + \lambda_{\Delta}\|(\hat{z}_{t+1}-\hat{z}_t)-\operatorname{sg}(\bar{z}_{t+1}-\bar{z}_t)\|_2^2\Bigr]$$
     - *兼容性与拓展*：默认配置 $\lambda_{\text{mse}}=1,\lambda_{\text{kl}}=0,\lambda_{\Delta}=0$ 时**严格退化为原版 TD-MPC2**；视算力余量可进一步消融对数空间残差动力学更新 $\hat{z}_{t+1} = \operatorname{SimNorm}(\alpha\log(z_t+\epsilon)+f_\theta(z_t,a_t))$（默认关闭）。

3. **研究内容三：多维度严谨评测、扰动鲁棒性与可视化分析**
   - 在固定多随机种子下完成主对比实验、模块级消融实验与扰动/泛化实验。
   - 构建定量与定性双维度分析管线：学习曲线（Reward & Success Rate）、潜空间多步误差随 horizon 增长曲线、关键参数敏感性曲线、规划耗时分析，以及 `corner2` 渲染 rollout 视频与失败案例归类分析。

---

## 4. 技术路线与系统架构

### 4.1 整体研究技术路线图

```mermaid
flowchart TD
    A["阶段1: 文献调研与方案锁定<br/>(四大范式对比 / 锁定方向B)"] --> B["阶段2: 环境实测与代码适配<br/>(Ubuntu 24.04 + RTX 5060 8GB + Meta-World v3)"]
    B --> C["阶段3: TD-MPC2 强基线复现<br/>(mw-reach Smoke Test + 分层任务基线)"]
    C --> D["阶段4: 误差诊断与失败案例剖析<br/>(多步漂移 / 接触滑移 / 规划退化)"]
    D --> E["阶段5: 正交改进模块实现 (代码待编写)<br/>(UA-MPPI + Simplicial Consistency)"]
    E --> F["阶段6: 系统评测与消融实验 (seed >= 3)<br/>(主对比 + 消融 + 扰动/泛化 + 耗时统计)"]
    F --> G["阶段7: 可视化归档与论文撰写<br/>(成功率曲线 / Rollout 视频 / 失败分析)"]
    G --> H["本科毕业论文与答辩交付<br/>(明确纯仿真验证边界)"]
```

### 4.2 `TD-MPC2` 核心系统架构与 `Meta-World v3` 闭环流程

根据仓库 `src/tdmpc2/tdmpc2/common/world_model.py` 与 `tdmpc2.py` 源码核查，当前基线在单任务状态观测（`obs=state`、`multitask=false`、`episodic=false`）下由五类核心可学习模块组成（`WorldModel._termination` 仅在 `episodic=true` 时启用）：

1. **编码器（Encoder, `self._encoder`）**：将 `Meta-World v3` 状态观测 $o_t$ 映射为潜状态 $z_t = E_\phi(o_t) \in \mathbb{R}^{512}$。
2. **潜空间动力学（Dynamics, `self._dynamics`）**：预测动作条件潜状态转移 $\hat{z}_{t+1} = f_\theta(z_t, a_t)$，输出层采用 `SimNorm(dim=8)`（单纯形 softmax 归一化）约束潜表征几何结构。
3. **奖励预测器（Reward, `self._reward`）**：以 101 个离散箱（`num_bins=101`, `[vmin=-10, vmax=+10]`）配合 `symlog` / `two-hot` 交叉熵损失（`math.soft_ce`）预测单步奖励分布。
4. **集成 Q 网络（Ensemble Q-functions, `self._Qs`）**：5 个向量化并行 Q 网络（`num_q=5`）结合 Polyak 软更新目标网络（`tau=0.01`）预测状态-动作值分布；评估价值时随机抽样 2 个 Q 网络取均值（规划端）或最小值（TD 目标端）。
5. **策略先验（Policy Prior, `self._pi`）**：输出高斯动作分布经 `tanh` 压缩至 $[-1, 1]$，通过带熵正则与 `RunningScale` 归一化 Q 值的目标更新，为 MPPI 提供高质量候选动作轨迹（默认 `num_pi_trajs=24`）。

```mermaid
flowchart LR
    subgraph ENV["Meta-World v3 仿真环境 (MuJoCo 3.3 / EGL)"]
        E1["reset() / step(a_t)<br/>(action_repeat=2, Timeout=100)"]
        E2["corner2 渲染器<br/>(384x384 RGB 仅用于评测录像)"]
    end

    subgraph WM["TD-MPC2 隐空间世界模型 (src/tdmpc2)"]
        ENC["Encoder E_phi<br/>(o_t -> z_t, 512d)"]
        DYN["Dynamics f_theta<br/>(SimNorm 64x8 单纯形)"]
        REW["Reward R_psi<br/>(symlog two-hot, 101 bins)"]
        QF["Ensemble Q (5x vmap)<br/>(target Q 软更新 tau=0.01)"]
        PI["Policy Prior pi<br/>(Squashed Gaussian)"]
    end

    subgraph PLAN["测试时规划 (MPPI / 拟改进 UA-MPPI, horizon=3)"]
        P1["生成候选动作轨迹<br/>(24 条策略先验 + 488 条高斯采样)"]
        P2["潜空间展开 H 步累计回报<br/>+ 终端 Q (拟改进: 5-Q mu - beta*sigma)"]
        P3["6 轮迭代更新均值/方差<br/>选取精英加权动作 a_t"]
    end

    subgraph BUF["训练与回放"]
        RB["Replay Buffer<br/>(horizon 序列采样)"]
        OPT["联合损失优化<br/>(拟改进: MSE+(S)KL+Delta + rew + val)"]
    end

    E1 -->|"状态观测 o_t"| ENC
    ENC -->|"当前潜状态 z_t"| P1
    PI -.->|"先验轨迹"| P1
    P1 --> P2
    DYN -->|"潜空间滚动"| P2
    REW -->|"预测奖励"| P2
    QF -->|"终端价值"| P2
    P2 --> P3
    P3 -->|"执行动作 a_t"| E1
    E1 -->|"转移元组 (o, a, r, info)"| RB
    RB --> OPT
    OPT -.->|"更新参数"| WM
    E1 -.->|"评测期渲染"| E2
```

### 4.3 `TD-MPC2` 默认核心超参数核对表（来源：`src/tdmpc2/tdmpc2/config.yaml`）

| 超参数模块 | 参数名 | 官方默认值 | 说明 |
| --- | --- | --- | --- |
| 优化与训练 | `lr` / `enc_lr_scale` / `batch_size` | `3e-4` / `0.3` / `256` | Adam 优化器；`grad_clip_norm=20` |
| 损失权重 | `consistency_coef` / `reward_coef` / `value_coef` | `20` / `0.1` / `0.1` | 序列衰减系数 `rho=0.5` |
| 规划（MPPI） | `horizon` / `iterations` / `num_samples` / `num_elites` / `num_pi_trajs` | `3` / `6` / `512` / `64` / `24` | `temperature=0.5`, `min_std=0.05`, `max_std=2` |
| 网络结构 | `latent_dim` / `mlp_dim` / `simnorm_dim` / `num_q` / `dropout` | `512` / `512` / `8` / `5` / `0.01` | `num_bins=101`, `vmin=-10`, `vmax=+10` |
| 环境封装 | `action_repeat` / `max_episode_steps` | `2` / `100` | 由 `MetaWorldWrapper` 与 `Timeout` 封装 |

> 注：实际运行 `Meta-World v3` 时，`steps`、`eval_freq`、`compile`（`true`/`false` 视 RTX 5060 `sm_120` 实测结果确定）等实验参数将在 `experiments/baseline-tdmpc2.md` 中完整记录。

---

## 5. 仿真实验设计方案

### 5.1 硬件与软件实验环境（基于本机实测）

| 维度 | 实测配置 | 状态 |
| --- | --- | --- |
| 操作系统与内核 | `Ubuntu 24.04.5 LTS`（内核 `7.0.0-56-generic`） | 已实测 |
| CPU / 内存 | `Intel Core Ultra 5 225H`（14 逻辑核）/ `30 GiB RAM` | 已实测 |
| GPU / 显存 | `NVIDIA GeForce RTX 5060 Laptop GPU`（`8151 MiB`, `sm_120`） | 已实测 |
| 驱动 / CUDA | Driver `595.112.07`，Driver CUDA `13.2`（PyTorch 内置 `cu128` 运行时） | 已实测 |
| 存储约束 | 根分区 `/` 总计 `295G`（安装基线依赖并跑完首批 50k 步基线后剩余 `53G` / `82%`，详见 `experiments/env-info.md`） | 已实测（需持续控制日志与权重体积） |
| 隔离 Python 环境 | `uv` 管理 `.venv/`：`CPython 3.11.18` | 已实测 |
| 核心依赖版本 | `torch==2.7.1+cu128`、`mujoco==3.3.0`、`gymnasium==1.4.0`、`metaworld==3.1.2`、`numpy==1.26.4`、`tensordict==0.8.3`、`torchrl==0.8.1` | 已实测 |
| 渲染后端 | `MUJOCO_GL=egl`（`libEGL_nvidia.so.0` 可用），`corner2` 相机 `384×384` | 已验证 |
| 代码基线 | `nicklashansen/tdmpc2` commit `332f19e4aba4bffe2dc736f45ea7f7bdc585903a` | 已拉取至 `src/tdmpc2` |

### 5.2 分层任务设计（`Meta-World v3` 目标可观测套件）

已核验 `metaworld==3.1.2` 的 `ALL_V3_ENVIRONMENTS_GOAL_OBSERVABLE` 共包含 **50** 个任务，以下 5 个分层代表任务均已确认存在，覆盖从自由空间运动到铰接体约束及接触操作的递进难度：

| 难度层级 | 任务 ID（`TD-MPC2`） | 对应 `Meta-World v3` 环境 | 核心操作挑战 | 定位与规划预算策略 |
| --- | --- | --- | --- | --- |
| **L1 基础到达** | `mw-reach` | `reach-v3-goal-observable` | 无接触末端三维空间目标追踪 | Smoke test、超参探测与基础闭环验证 |
| **L2 铰接体操作** | `mw-door-open` | `door-open-v3-goal-observable` | 把手接触定位 + 弧形轨迹牵引旋转关节 | 首批正式基线、主对比与消融核心任务 |
| **L2 铰接体操作** | `mw-drawer-open` | `drawer-open-v3-goal-observable` | 线性滑轨约束 + 夹爪钩拉稳定控制 | 检验改进在另一铰接体几何上的泛化性 |
| **L3 接触操作** | `mw-push` | `push-v3-goal-observable` | 桌面滑动摩擦、非抓持接触推力方向控制 | 重点检验多步动力学预测误差与漂移 |
| **L3 接触操作** | `mw-pick-place` | `pick-place-v3-goal-observable` | 抓持—抬升—搬运—放置多阶段长时程协同 | 进阶难度评估与失败案例剖析重点 |

> **说明**：鉴于单卡 8 GB 算力与毕业设计周期，优先保证 `mw-reach` 与 `mw-door-open` 完成高质量基线与多 seed 实验，再按算力与时间预算依次扩展至 `mw-drawer-open`、`mw-push` 与 `mw-pick-place`。

### 5.3 评测指标与统计严谨性要求

- **主要任务性能指标**：
  - **任务成功率（Success Rate, `episode_success`）**：核心指标，评测轮次中成功完成任务的比例（范围 `[0, 1]`）。
  - **累计回报（Episode Return, `episode_reward`）**：反映完成效率与密集奖励引导质量。
  - **样本效率（Sample Efficiency）**：达到指定成功率阈值（如 `50%`、`80%`）所需的环境交互步数。
- **世界模型内部诊断与效率指标**：
  - **多步潜空间一致性误差（Multi-step Consistency MSE）**：按 $h=1,2,\dots,H$ 统计预测 $\hat{z}_{t+h}$ 与真实编码 $E_\phi(o_{t+h})$ 的均方误差，量化误差累积速度。
  - **奖励 / Q 值预测偏差**：监测奖励突变与接触瞬间的分布拟合情况。
  - **单步规划耗时与显存峰值**：记录 ms/step（`plan` 前向）与 `nvidia-smi` 峰值显存（MiB），确保改进不违背 8 GB 与实时性约束。
- **统计协议**：
  - 区分 **Smoke Test（单 seed 极短步数链路验证）** 与 **正式实验**。
  - 正式对比与核心消融实验要求固定随机种子 **`seed ≥ 3`（默认 `seed ∈ {1, 2, 3}`，算力允许时扩充至 5 个）**，所有表格与曲线统一报告 **均值 ± 标准差（`mean ± std`）**。
  - 每次运行均留存完整命令、覆盖配置、训练耗时、峰值显存、原始 `eval.csv` 及代表性视频路径至 `experiments/`。

### 5.4 实验矩阵设计（含待填实测占位表）

#### （1）主对比与 `2×2` 正交组合实验

在统一训练步数预算、相同 `eval_episodes` 与多 seed 协议（`seed ≥ 3`）下，对比基线与两个正交改进模块（对应 `papers/notes/td-mpc2-improvements.md` 中 `E0–E3`）：
- **TD-MPC2 w/o Planning（仅策略先验，`mpc=false`）** — 量化测试时规划本身对机械臂操作的贡献
- **E0：TD-MPC2 原始基线（`mpc=true`，随机 2-Q `avg` + 纯 MSE 一致性）**
- **E1：E0 + 改进一（UA-MPPI，5-Q LCB 悲观规划）**
- **E2：E0 + 改进二（Simplicial Consistency，MSE + (S)KL + Delta）**
- **E3：E0 + 改进一 + 改进二（完整模型）**
- *(可选拓展)* 经典无模型 RL 基线（如 SAC）或 DreamerV3（若时间与磁盘允许，仅限同任务公平预算对比）

| 组别 / 方法 | `mw-reach`<br/>SR / Return | `mw-door-open`<br/>SR / Return | `mw-drawer-open`<br/>SR / Return | `mw-push`<br/>SR / Return | `mw-pick-place`<br/>SR / Return | 平均规划耗时 (ms/step) | 峰值显存 (MiB) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| TD-MPC2 (`mpc=false`, 无规划) | 待实测 | 待实测 | 待实测 | 待实测 | 待实测 | 待实测 | 待实测 |
| **E0** 原始基线 (`mpc=true`) | 待实测 | 待实测 | 待实测 | 待实测 | 待实测 | 待实测 | 待实测 |
| **E1** + UA-MPPI | 待实测 | 待实测 | 待实测 | 待实测 | 待实测 | 待实测 | 待实测 |
| **E2** + Simplicial Cons. | 待实测 | 待实测 | 待实测 | 待实测 | 待实测 | 待实测 | 待实测 |
| **E3** + UA-MPPI + Simplicial Cons. | 待实测 | 待实测 | 待实测 | 待实测 | 待实测 | 待实测 | 待实测 |

> 注：以上单元格在正式实验运行前严格保持 `待实测` 占位，后续从 `experiments/` 中经核验的原始 `eval.csv` 计算均值 ± 标准差后回填。

#### （2）模块消融与敏感性实验

在代表性难点任务（优先 `mw-door-open` 与 `mw-push`）上执行逐项剥离消融（完整矩阵见 `papers/notes/td-mpc2-improvements.md`）：
- **改进一（UA-MPPI）子消融（A0–A5）**：先在基线 `final.pt` 上**零重训快筛** `A0`（随机 2-Q `avg`）、`A1`（5-Q 均值 $\beta=0$，剥离纯抽样方差缩减收益）、`A2–A4`（LCB $\beta \in \{0.25, 0.5, 1.0\}$），再视效果补充训练期 UCB / 评测期 LCB（`A5`，可选）。
- **改进二（Simplicial Consistency）子消融（B0–B5）**：`B0`（纯 MSE）、`B1`（MSE + 单向单纯形 KL）、`B2`（MSE + 对称 SKL）、`B3`（MSE + Delta）、`B4`（MSE + SKL + Delta）、`B5`（可选：纯 SKL 替代 MSE）；因 `consistency_coef=20`，需先在单任务单 seed 上校准 `c_kl` 量级。
- **规划超参敏感性**：对比规划步长 `horizon ∈ {1, 3, 5}`、MPPI 迭代次数 `iterations ∈ {3, 6, 9}` 与策略先验轨迹比例 `num_pi_trajs ∈ {0, 12, 24}` 对成功率与规划耗时的权衡（Pareto 曲线）。
- **开环多步 rollout 诊断**：固定真实初始编码，离线开环展开 $h \in \{1, 2, 3, 5, 10\}$ 步，统计改进前后 MSE 与分组单纯形 KL 误差随步长的累积曲线。

#### （3）扰动与泛化实验（评测期 OOD 测试）

在不重新训练或仅使用标准训练权重的前提下，设计轻量可控的仿真扰动场景，评测世界模型的鲁棒性边界：
1. **观测高斯噪声扰动**：向输入状态向量施加分级零均值高斯噪声（$\sigma \in \{0.005, 0.01, 0.02\}$），模拟传感器测量误差。
2. **动作执行延迟 / 噪声**：引入 1 步动作延迟或微幅执行噪声，检验闭环 MPC 规划的纠偏能力。
3. **物理参数偏移（选做）**：在 MuJoCo `model` 层面微调物体摩擦系数或质量（如 `0.7×` / `1.3×`），评估铰接体与推动任务对动力学失配的敏感度。
4. **初始位姿分布外测试（选做）**：适当放大物体/目标点 reset 随机化范围，区分域内表现与外推泛化能力。

#### （4）失败案例与 Rollout 可视化设计

- **评测期轨迹录像**：利用已验证的 `MUJOCO_GL=egl` + `corner2`（`384×384`）输出成功/失败对比 `.mp4` 视频与关键帧序列图（拼图保存至 `assets/`）。
- **潜空间预测偏差诊断图**：绘制 rollout 步长 $h$ 与潜状态 L2/余弦误差、预测奖励与真实奖励曲线的对比图。
- **典型失败模式分类归档**（不隐藏失败案例）：
  - *空抓 / 滑脱*：夹爪接近误差导致未稳定抓住门把手或物块；
  - *接触推偏 / 死锁*：推块阶段方向偏移或铰接体运动受阻；
  - *长时程误差发散*：规划 horizon 内高估奖励或 Q 值导致动作震荡；
  - *早熟收敛 / 局部最优*：在多阶段任务（如 `mw-pick-place`）停留在“接近但未抬升”子阶段。

### 5.5 验证边界声明（学术红线）

- 本课题**全部实验设计均在 MuJoCo / Meta-World v3 物理仿真环境中执行**。
- 仿真环境具备理想化状态观测、精确物理步进与可重置性，未涵盖真实机械臂的标定误差、通信延迟、传感器掉帧、非刚体形变及安全碰撞约束。
- 论文及答辩结论将严格表述为**“在 Meta-World v3 仿真基准下的验证效果”**；除非后续获得实验室真机条件并完成独立实机实验，否则**绝不声称已完成 Sim-to-Real 迁移或实体机械臂部署**。

---

## 6. 12–16 周进度安排与阶段交付物

> **说明**：当前学校具体开题、中期与答辩日期尚未确定，以下按标准 **14–16 周本科毕设节奏**制定模块化里程碑；待正式日历明确后按比例对齐。

| 周次 | 阶段名称 | 核心任务 | 阶段交付物 | 验收标准 / 缓冲策略 |
| --- | --- | --- | --- | --- |
| **第 1–2 周** | 调研定题与环境建档 | 文献综述、四大范式对比、Ubuntu 实测与隔离环境搭建、方向锁定 | `docs/01-literature-survey.md`、`docs/02-thesis-directions-and-plan.md`、`experiments/env-info.md` | **已完成**（CUDA + EGL 验证通过） |
| **第 3–4 周** | 基线适配与开题准备 | `TD-MPC2` 适配 `Meta-World v3`、`mw-reach` smoke test、首批基线训练、Tier 1 精读笔记与改进设计稿、开题报告定稿 | `src/tdmpc2` 适配 diff、`experiments/baseline-tdmpc2.md`、`papers/notes/*.md`、`docs/03-proposal-outline.md` | 笔记与设计稿已完成；跑通端到端训练并生成 `.csv` / `.pt` / `.mp4`；完成开题答辩 |
| **第 5–6 周** | 多任务基线补齐与误差诊断 | 完成 `mw-reach`、`mw-door-open`（及 `mw-drawer-open`/`mw-push`）基线多 seed 补跑；统计一致性误差与失败案例 | 基线指标汇总表、失败视频归档、误差分析图表（`assets/`） | 若算力紧张，优先保住 `mw-reach` + `mw-door-open` + `mw-push` |
| **第 7–9 周** | 核心改进实现与预筛校准 | 实现 UA-MPPI 与 Simplicial Consistency（独立开关）；先在基线权重零重训快筛 `A0–A4`，再单 seed 校准 `B0–B4` 量级与开环误差 | 改进模块代码（`world_model.py`/`math.py`/`tdmpc2.py`/`config.yaml`）、快筛与校准日志 | 若某改进无正收益或带来明显不稳定，如实记录并及时调整或回退 |
| **第 10–11 周** | 正式对比、消融与扰动评测 | 执行 `seed ≥ 3` 主对比、逐项消融、规划超参敏感性及观测噪声/动作延迟扰动实验（**中期检查节点**） | 完整实验表（`mean ± std`）、原始 `eval.csv` 日志与显存/耗时统计 | 确保每张核心图表均可溯源至原始日志 |
| **第 12–13 周** | 可视化深化与拓展验证 | 补充 `mw-pick-place` 进阶/失败分析（视余量）；绘制架构图、学习曲线、rollout 关键帧对比图 | 论文高清图表素材（`assets/`）、演示视频剪辑 | 不再引入未经验证的大改动，聚焦结论扎实性 |
| **第 14–15 周** | 毕业论文撰写与代码整理 | 完成论文全文撰写、查重降重、导师审阅修改；整理 GitHub 复现说明与清理冗余大文件 | 毕业论文初稿/定稿、可复现 `README` 与实验配置清单 | 严查学术红线、引用一致性与纯仿真边界表述 |
| **第 16 周** | 答辩演练与归档提交 | 制作答辩 PPT、准备演示视频、演练评委常见问题（局限性、失败案例、为何不用视频大模型等） | 答辩 PPT、演示材料、最终归档代码仓库 | 按时完成本科毕业答辩 |

---

## 7. 预期成果与参考文献

### 7.1 预期成果

- **保底核心成果（必达）**：
  1. 一套适配现代 `Meta-World v3` + `MuJoCo 3.3` + `Gymnasium 1.4` 且可在 RTX 5060 8GB 上稳定复现的 `TD-MPC2` 隐空间世界模型开源实验代码与配置；
  2. 1–2 个经过 `seed ≥ 3` 完整消融验证的轻量正交改进模块（拟为 UA-MPPI 不确定性感知悲观规划与单纯形几何感知动力学一致性，最终保留与结论以实测消融为准），附带定量对比与真实收益/局限分析；
  3. 完整的实验资产与可视化：包含主对比、消融、扰动测试结果表（`mean ± std`）、多步预测误差曲线、典型成功/失败 rollout 视频与关键帧对比图；
  4. 一篇结构规范、论证严谨、严格界定纯仿真边界的本科毕业论文及开题/答辩材料。
- **拓展加分成果（视算力与进度余量）**：
  1. 完整覆盖 5 个 `Meta-World v3` 分层任务的交叉对比（含 `mw-pick-place` 深入分析）；
  2. 补充一个经典无模型 RL 基线（如 SAC）或不同世界模型范式（如 DreamerV3）的同预算对照实验。

### 7.2 参考文献（GB/T 7714-2015 · 全部条目已与 `papers/references.bib` 核验对齐）

> **核验说明**：以下 32 篇开题核心参考文献均已于 `2026-12-28` 通过 `export.arxiv.org` API 或 IEEE DOI 逐条核验标题、作者、年份与编号（完整 59 篇文献库见 `papers/references.bib` 与 `papers/bibliography.md`）。

**一、世界模型与连续控制奠基 / 核心基线**
1. **[hansen2024tdmpc2]** Nicklas Hansen, Hao Su, Xiaolong Wang. TD-MPC2: Scalable, Robust World Models for Continuous Control[C] // International Conference on Learning Representations (ICLR). 2024. (arXiv:`2310.16828`, 代码：<https://github.com/nicklashansen/tdmpc2>)
2. **[hansen2022tdmpc]** Nicklas Hansen, Xiaolong Wang, Hao Su. Temporal Difference Learning for Model Predictive Control[C] // Proceedings of the 39th International Conference on Machine Learning (ICML). 2022. (arXiv:`2203.04955`)
3. **[hafner2023dreamerv3]** Danijar Hafner, Jurgis Pasukonis, Jimmy Ba, et al. Mastering Diverse Domains through World Models[J]. Nature, 2025. (arXiv:`2301.04104`, 代码：<https://github.com/danijar/dreamerv3>)
4. **[wu2022daydreamer]** Philipp Wu, Alejandro Escontrela, Danijar Hafner, et al. DayDreamer: World Models for Physical Robot Learning[C] // Conference on Robot Learning (CoRL). 2022. (arXiv:`2206.14176`, 代码：<https://github.com/danijar/daydreamer>)
5. **[williams2017mppi]** Grady Williams, Nolan Wagener, Brian Goldfain, et al. Information theoretic MPC for model-based reinforcement learning[C] // 2017 IEEE International Conference on Robotics and Automation (ICRA). 2017: 1714-1721. (DOI:`10.1109/ICRA.2017.7989202`)
6. **[lavoie2023simnorm]** Samuel Lavoie, Christos Tsirigotis, Max Schwarzer, et al. Simplicial Embeddings in Self-Supervised Learning and Downstream Classification[C] // International Conference on Learning Representations (ICLR). 2023. (arXiv:`2204.00616`)
7. **[janner2019mbpo]** Michael Janner, Justin Fu, Marvin Zhang, et al. When to Trust Your Model: Model-Based Policy Optimization[C] // Advances in Neural Information Processing Systems (NeurIPS). 2019. (arXiv:`1906.08253`)
8. **[chua2018pets]** Kurtland Chua, Roberto Calandra, Rowan McAllister, et al. Deep Reinforcement Learning in a Handful of Trials using Probabilistic Dynamics Models[C] // Advances in Neural Information Processing Systems (NeurIPS). 2018. (arXiv:`1805.12114`)

**二、TD-MPC 家族演进与不确定性悲观控制**
9. **[hansen2022modem]** Nicklas Hansen, Yixin Lin, Hao Su, et al. MoDem: Accelerating Visual Model-Based Reinforcement Learning with Demonstrations[C] // International Conference on Learning Representations (ICLR). 2023. (arXiv:`2212.05698`)
10. **[feng2023fowm]** Yunhai Feng, Nicklas Hansen, Ziyan Xiong, et al. Finetuning Offline World Models in the Real World[C] // Conference on Robot Learning (CoRL). 2023. (arXiv:`2310.16029`)
11. **[lin2025tdmpc2constraint]** Haotian Lin, Pengcheng Wang, Jeff Schneider, et al. TD-M(PC)$^2$: Improving Temporal Difference MPC Through Policy Constraint[EB/OL]. arXiv:`2502.03550`, 2025.
12. **[wang2025bmpc]** Yuhang Wang, Hanwei Guo, Sizhe Wang, et al. Bootstrapped Model Predictive Control[C] // International Conference on Learning Representations (ICLR). 2025. (arXiv:`2503.18871`)
13. **[evers2026efficienttdmpc]** Thomas Evers, Cristian Meo, Wendelin Bohmer, et al. EfficientTDMPC: Improved MPC Objectives for Sample-Efficient Continuous Control[EB/OL]. arXiv:`2605.16692`, 2026.
14. **[yu2020mopo]** Tianhe Yu, Garrett Thomas, Lantao Yu, et al. MOPO: Model-based Offline Policy Optimization[C] // Advances in Neural Information Processing Systems (NeurIPS). 2020. (arXiv:`2005.13239`)
15. **[chen2021redq]** Xinyue Chen, Che Wang, Zijian Zhou, et al. Randomized Ensembled Double Q-Learning: Learning Fast Without a Model[C] // International Conference on Learning Representations (ICLR). 2021. (arXiv:`2101.05982`)

**三、冻结预训练表征 / JEPA 世界模型与视频生成世界模型**
16. **[oquab2023dinov2]** Maxime Oquab, Timothée Darcet, Théo Moutakanni, et al. DINOv2: Learning Robust Visual Features without Supervision[EB/OL]. arXiv:`2304.07193`, 2023.
17. **[bardes2024vjepa]** Adrien Bardes, Quentin Garrido, Jean Ponce, et al. Revisiting Feature Prediction for Learning Visual Representations from Video[EB/OL]. arXiv:`2404.08471`, 2024.
18. **[zhou2025dinowm]** Gaoyue Zhou, Hengkai Pan, Yann LeCun, et al. DINO-WM: World Models on Pre-trained Visual Features enable Zero-shot Planning[C] // Proceedings of the 42nd International Conference on Machine Learning (ICML). 2025. (arXiv:`2411.04983`, 代码：<https://github.com/gaoyuezhou/dino_wm>)
19. **[assran2025vjepa2]** Mido Assran, Adrien Bardes, David Fan, et al. V-JEPA 2: Self-Supervised Video Models Enable Understanding, Prediction and Planning[EB/OL]. arXiv:`2506.09985`, 2025. (代码：<https://github.com/facebookresearch/vjepa2>)
20. **[murlabadia2026vjepa21]** Lorenzo Mur-Labadia, Matthew Muckley, Amir Bar, et al. V-JEPA 2.1: Unlocking Dense Features in Video Self-Supervised Learning[EB/OL]. arXiv:`2603.14482`, 2026.
21. **[zhu2025irasim]** Fangqi Zhu, Hongtao Wu, Song Guo, et al. IRASim: A Fine-Grained World Model for Robot Manipulation[C] // Proceedings of the IEEE/CVF International Conference on Computer Vision (ICCV). 2025. (arXiv:`2406.14540`, 代码：<https://github.com/bytedance/IRASim>)
22. **[zhou2024robodreamer]** Siyuan Zhou, Yilun Du, Jiaben Chen, et al. RoboDreamer: Learning Compositional World Models for Robot Imagination[C] // Proceedings of the 41st International Conference on Machine Learning (ICML). 2024. (arXiv:`2404.12377`, 代码：<https://github.com/UMass-Embodied-AGI/robodreamer>)
23. **[nvidia2025cosmos]** NVIDIA, Niket Agarwal, et al. Cosmos World Foundation Model Platform for Physical AI[EB/OL]. arXiv:`2501.03575`, 2025.
24. **[huang2025enerverse]** Siyuan Huang, Liliang Chen, Pengfei Zhou, et al. EnerVerse: Envisioning Embodied Future Space for Robotics Manipulation[C] // Advances in Neural Information Processing Systems (NeurIPS). 2025. (arXiv:`2501.01895`)
25. **[jang2025dreamgen]** Joel Jang, Seonghyeon Ye, Zongyu Lin, et al. DreamGen: Unlocking Generalization in Robot Learning through Video World Models[EB/OL]. arXiv:`2505.12705`, 2025.
26. **[zhang2025dreamvla]** Wenyao Zhang, Hongsi Liu, Zekun Qi, et al. DreamVLA: A Vision-Language-Action Model Dreamed with Comprehensive World Knowledge[EB/OL]. arXiv:`2507.04447`, 2025.

**四、仿真平台、评测基准与综述**
27. **[todorov2012mujoco]** Emanuel Todorov, Tom Erez, Yuval Tassa. MuJoCo: A physics engine for model-based control[C] // 2012 IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS). 2012: 5026-5033. (DOI:`10.1109/IROS.2012.6386109`)
28. **[yu2019metaworld]** Tianhe Yu, Deirdre Quillen, Zhanpeng He, et al. Meta-World: A Benchmark and Evaluation for Multi-Task and Meta Reinforcement Learning[C] // Conference on Robot Learning (CoRL). 2019. (arXiv:`1910.10897`)
29. **[mclean2025metaworldplus]** Reginald McLean, Evangelos Chatzaroulas, Luc McCutcheon, et al. Meta-World+: An Improved, Standardized, RL Benchmark[C] // Advances in Neural Information Processing Systems (NeurIPS), Datasets and Benchmarks Track. 2025. (arXiv:`2505.11289`)
30. **[li2025worldeval]** Yaxuan Li, Yichen Zhu, Junjie Wen, et al. WorldEval: World Model as Real-World Robot Policies Evaluator[EB/OL]. arXiv:`2505.19017`, 2025.
31. **[jiang2026robowmbench]** Feng Jiang, Yang Chen, Kyle Xu, et al. RoboWM-Bench: A Benchmark for Evaluating World Models in Robotic Manipulation[EB/OL]. arXiv:`2604.19092`, 2026.
32. **[hou2026robotwmsurvey]** Bohan Hou, Gen Li, Jindou Jia, et al. World Model for Robot Learning: A Comprehensive Survey[EB/OL]. arXiv:`2605.00080`, 2026.
