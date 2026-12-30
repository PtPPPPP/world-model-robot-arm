# 《世界模型在机械臂操作中的应用》开题报告大纲

> **正式开题报告（待签审）**　[Word 可编辑稿](07-proposal-report.docx) · [PDF 预览](07-proposal-report.pdf) · [正文底稿](07-proposal-report.md)。按手册附表 19 编排，自动化专业略去文管经专用的第四项，保留第五、六项编号。下文供调研和方案讨论使用，开题引用以正式稿的出版记录为准。

> 2026-12-29 依课题截图校准。已取得的实验结果来自仿真。设备及实物验收要求待确认。

## 0. 研究范围

按照[研究计划](02-thesis-directions-and-plan.md)组织文献、方法、Python 仿真和实物验证。主线采用 TD-MPC2，在 Meta-World v3 研究机械臂如何利用动作后果预测进行控制。将到达作为基础任务，将开门作为接触任务，分别检查能否达到目标及能否在回合结束时保持成功。

## 1. 选题背景与研究意义

### 1.1 选题背景

机械臂灵巧操作（Robotic Manipulation）是具身智能从感知走向物理交互的核心能力，广泛应用于工业装配、仓储分拣、家庭服务与实验室自动化等场景。近年来，深度强化学习（RL）与模仿学习（IL）在单任务机械臂控制中取得了显著进展，但在面向**多阶段、强接触、高维度连续控制**操作任务时，传统无模型方法仍面临以下突出瓶颈：

1. **交互样本效率低**：无模型 RL（如 SAC、PPO）直接从试错反馈中拟合策略与价值函数，缺少对环境物理演化的显式建模，在接触丰富或奖励稀疏的机械臂操作中往往需要大量仿真步数甚至难以收敛。
2. **前馈策略前瞻能力不足**：纯前馈策略缺乏“执行前推演动作后果”的内部模拟机制，当物体初始位姿偏移、关节受力突变或出现局部扰动时，容易产生动作抖动、空抓或推偏。
3. **像素级世界模型开销高且易失真**：基于视频生成或像素重建的世界模型通常需要多卡大显存（24 GB–80 GB）训练，且容易将大量网络容量浪费在与控制无关的背景纹理与光照细节上，出现“视觉逼真但物理失真”的现象，难以在消费级单卡（如 8 GB 显存）条件下实现高速闭环规划与严谨消融。

为此，以 **TD-MPC2**（arXiv:`2310.16828`）为代表的**无解码器隐空间世界模型（Decoder-Free Latent World Model）**将观测压缩到紧致潜空间，联合学习潜空间动力学、奖励、价值函数与策略先验，并在推理阶段通过模型预测路径积分（MPPI）执行测试时规划（Test-Time Planning）。该范式兼顾高样本效率、低显存开销与较强连续控制稳定性，非常适合作为单卡 8 GB 算力条件下研究 3D 机械臂操作世界模型的强基线。

### 1.2 研究意义

- 通过固定权重和配对初始条件，检验在线规划对开门过程及末步结果的作用，分析成功后失去目标的情形。
- **工程与复现意义**：将官方 `TD-MPC2` 仓库从历史 `Meta-World v2` / `gym` 接口迁移并验证至现代 `Meta-World v3` / `MuJoCo 3.3` / `Gymnasium 1.4` 技术栈（兼容 RTX 5060 `sm_120` 架构），形成结构清晰、种子可复现、日志与视频完整的单卡 8 GB 仿真实验基准，为本科毕设后续扩展与同类教学研究提供可复用模板。
- 实物试验单独制定观测、指令和评价方案。仿真指标仅说明仿真表现。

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
- 相比 **DINO-WM**：尽管前沿度高，但其官方仓库环境偏旧（Python `3.9.19`）且 `env/` 不含现成 3D 机械臂操作环境，需额外自行构建 3D 数据采集与规划封装，会挤压核心对照及实物准备时间。
- **TD-MPC2** 官方仓库已演进至 `Python 3.11 + torch 2.7.1 + mujoco 3.x + gymnasium` 栈，与本机 `.venv` 高度匹配，原生面向连续控制并直接提供 `Meta-World` 包装器；升级适配至现代 `metaworld==3.1.2`（v3 接口）后，可在 8 GB 显存下高效完成在线训练、多任务分层评测、多随机种子统计与可解释的失败案例诊断。

---

### 2.4 多模态感知与 VLA

从视觉预见到语言指令驱动的机械臂操作，按输入、学习目标、控制输出三个维度比较。CLIP 学习图像与文本的对应关系，RT-2 把动作编码成词元，OpenVLA 将视觉特征接入语言模型，π₀ 通过流匹配生成连续动作序列。语言模型背景和上述方法共六篇原文见[文献清单](../papers/reading-list.md)。本项目的规划器使用仿真状态，未引入视觉或语言输入。

## 3. 研究目标与主要研究内容

1. 梳理具身智能、大模型及机械臂控制的发展，比较多模态感知与 VLA 常见方法。
2. 解释世界模型如何学习动作条件下的状态变化、回报和价值，以开门举例推导多步评分与滚动执行。
3. 在 Python 中实现到达和开门仿真，比较同一模型的在线规划和策略直接执行，分析开门后又失去成功状态的轨迹。
4. 与导师确认实物条件，在获准平台上完成约定任务，记录预测、动作和实际反馈。实物目标待验证。

## 4. 技术路线与系统架构

### 4.1 实施路径

文献与多模态原理 → 世界模型训练 → 仿真闭环 → 固定权重对照与失败分析。同步确认设备与验收，核对实际可观测量和动作接口，评估模型适配需求，按获准方案开展实物试验。论文分开报告两类证据。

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

    subgraph PLAN["测试时规划 (MPPI, horizon=3)"]
        P1["生成候选动作轨迹<br/>(24 条策略先验 + 488 条高斯采样)"]
        P2["潜空间展开 H 步累计回报<br/>+ 终端 Q"]
        P3["6 轮迭代更新均值/方差<br/>选取精英加权动作 a_t"]
    end

    subgraph BUF["训练与回放"]
        RB["Replay Buffer<br/>(horizon 序列采样)"]
        OPT["联合损失优化<br/>(基线 MSE + 奖励损失 + 价值损失)"]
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

### 5.2 主实验及评测

- 到达任务验证闭环。开门任务在相同配置下独立训练三次，每次 50k 控制步，每 5k 步评估 10 回合，按第 100 个控制步的环境成功标志计分。末次在线评估分别为 7、6、10 次成功，详见[逐种子报告](../experiments/door-baseline/README.md)。
- 冻结各模型，按相同评测种子配对比较默认 MPPI 和策略均值。报告回合末是否成功、期间是否曾成功、成功后末步失败的回合数、回报及规划开销。三个训练种子均已完成[探索性对照](../experiments/planner-screen/README.md)。已使用另 30 个初始场景完成[主对照验证](../experiments/door-validation/README.md)，保留分批次、分模型统计。
- 改进与额外任务按实际结果选做。候选方法及实现位置保留在[设计笔记](../papers/notes/td-mpc2-improvements.md)。

### 5.3 实物应用

设备、验收形式尚未确定。拟优先与导师讨论指定点到达及是否要求接触操作。按[计划第 3 节](02-thesis-directions-and-plan.md)核对观测、控制、模型适配和试验记录。不能将模拟器提供的物体位姿视作实机已知量。若无设备，需先获得导师对替代方案的意见。

## 6. 15 周进度安排

按[2027 届工作手册](06-graduation-requirements-2027.md)第 20–21 页倒排，以下为第八学期的项目建议计划。已有仿真成果可直接复核和整理。具体日期以学院通知为准。

| 周次 | 本周工作与交付物 |
| --- | --- |
| 1 | 核对任务书和验收方式，整理具身智能、VLA 与世界模型综述，向导师确认实物安排。 |
| 2 | 提交经审定的开题报告，参加开题检查，确定外文翻译篇目。 |
| 3 | 准备前期检查材料，整理指导记录，说明多模态感知与当前仿真状态输入的区别。 |
| 4 | 绘制世界模型预测和规划流程图，核对到达、开门任务的输入输出。 |
| 5 | 复核三种子训练和配对评测记录，整理失败案例及中期工作量依据。 |
| 6 | 对照任务书逐项检查完成度，准备中期材料，列明实物验收进展。 |
| 7 | 完成第 6–7 周中期检查（工作量 50%–60%），记录反馈并调整剩余计划。 |
| 8 | 整理方法章节和程序注释，按已确认的实物方案核对观测、指令与评测条件。 |
| 9 | 按获准方案开展实物验证或跟进替代安排，收集试验记录。完成译文并核对原文。 |
| 10 | 汇总实验结果、失败分析和图表，分别记录仿真与实物证据，补齐附录。 |
| 11 | 完成完整初稿交导师预审，核对正文字数、引用、声明页与学院版式。 |
| 12 | 完成任务书要求，修订论文并送审，开始查重，预留修改和复检时间。 |
| 13 | 完成送审、查重及答辩资格审查，核对签字材料，准备演示与问答。 |
| 14 | 按学院场次参加答辩，提前完成限时试讲和演示检查。 |
| 15 | 按排期完成答辩，整理答辩意见及归档材料，第 16–17 周配合归档。 |

<details>
<summary>课题截图中的原始进度（第 13–14 周交初稿，晚于学校送审安排）</summary>

前两列依据课题截图，第三列是当时建议的项目交付物。

| 周次 | 课题安排 | 项目交付物 |
| --- | --- | --- |
| 1–2 | 查阅具身智能与大模型文献，撰写开题报告，准备开题答辩 | 发展脉络、VLA 方法比较、开题材料 |
| 3–4 | 学习多模态感知原理和方法 | 图像、指令和本体状态如何对应，区分仿真状态与真实测量 |
| 5–6 | 学习世界模型原理和方法 | 学习目标、状态预测与规划原理 |
| 7–8 | 学习世界模型机械臂操作算法和原理 | 开门任务输入输出、预测与执行流程图 |
| 9–10 | 编写基于世界模型的机械臂操作算法程序 | Python 环境、控制程序、评测脚本 |
| 11–12 | 调试并完成机械臂仿真研究 | 曲线、配对实验、演示和失败案例 |
| 13–14 | 撰写并提交毕业设计论文初稿 | 论文、复现说明与分项验证记录 |
| 15 | 修改完善论文并答辩 | 定稿、答辩材料与演示 |

截图未单列实物周次。建议在开题阶段确认条件并预约设备，程序开发阶段核对接口，争取在初稿前完成获准的实物试验。若设备排期有冲突，尽早请导师明确处理方式。

</details>

## 7. 预期成果与参考文献

### 7.1 预期成果

文献与原理综述、可复现的 Python 仿真程序、开门对照和失败分析、按约定完成的实物应用记录、毕业论文与答辩材料。实物部分尚待落实。

### 7.2 参考文献（GB/T 7714-2015 · 全部条目已与 `papers/references.bib` 核验对齐）

> **核验说明**：以下 32 篇开题核心参考文献均已于 `2026-12-28` 通过 `export.arxiv.org` API 或 IEEE DOI 逐条核验标题、作者、年份与编号（另增补六篇大模型与多模态文献，完整文献库见 `papers/references.bib` 与 `papers/bibliography.md`）。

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
