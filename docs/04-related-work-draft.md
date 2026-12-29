# 第 2 章 相关工作与理论基础

> 本文件保留早期首轮实验时的写作稿。继续编辑请使用[第 2 章现稿](../thesis/chapters/02-related-work.tex)，已加入多模态与 VLA。最新任务范围见[研究计划](02-thesis-directions-and-plan.md)。

> **文档状态**：本科毕业设计论文**第二章「相关工作与理论基础」学术正文初稿**（已完成与 `papers/references.bib` 全部 BibTeX key 的统一对齐）。  
> **引用格式说明**：正文统一采用 `[@key]` 引用 `papers/references.bib` 中经 `export.arxiv.org` API / IEEE DOI 核验的条目，文末附本章完整引用清单（GB/T 7714-2015 格式）。  
> **学术红线与边界声明**：本章节仅综述已核实学术工作及仓库内已有实验事实（`experiments/baseline-tdmpc2.md` 单 `seed=1` 首批基线记录）；未实现的改进模块明确标注为“设计/拟研究方案”，未运行的指标绝不编造；全文严格限定于 **MuJoCo / Meta-World v3 纯仿真验证边界（无真机部署）**。

---

## 2.1 世界模型在机械臂操作中的形式化框架与决策范式

### 2.1.1 问题形式化

在面向连续控制的机械臂操作任务中，环境通常被建模为马尔可夫决策过程（Markov Decision Process, MDP）或部分可观测马尔可夫决策过程（Partially Observable MDP, POMDP）$\mathcal{M} = (\mathcal{S}, \mathcal{O}, \mathcal{A}, \mathcal{P}, \mathcal{R}, \gamma)$。其中，在离散决策时刻 $t$，系统处于潜在物理状态 $s_t \in \mathcal{S}$，智能体获取观测 $o_t \in \mathcal{O}$（例如第三视角/腕部 RGB 图像、深度图，或如本文基线所采用的包含机械臂末端位姿、夹爪开合状态及物体/目标位姿的低维本体与场景状态向量），输出连续控制动作 $a_t \in \mathcal{A} \subseteq \mathbb{R}^{d_a}$（通常为末端增量位移或关节力矩/位置指令并裁剪至 $[-1, 1]$），环境依物理转移核 $s_{t+1} \sim \mathcal{P}(\cdot \mid s_t, a_t)$ 演化并返回标量奖励 $r_t = \mathcal{R}(s_t, a_t)$，优化目标为最大化折扣累计期望回报：

$$
J(\pi) = \mathbb{E}_{\tau \sim (\mathcal{P}, \pi)}\left[\sum_{t=0}^{T-1} \gamma^t r_t\right], \qquad \gamma \in [0, 1)
$$

相较于无模型强化学习（Model-Free RL）直接将观测映射至动作或价值函数，**世界模型（World Model）**通过构建环境转移过程的可微内部近似，使智能体具备“在执行前推演动作后果”的内部模拟能力。近年针对具身智能与机器人操作的综合综述 `[@li2025embodiedwmsurvey]`、`[@zhang2025maniwmsurvey]`、`[@hou2026robotwmsurvey]` 均指出，一个典型的隐空间世界模型通常包含如下核心算子：

1. **表征编码器（Encoder）**：$z_t = E_\phi(o_t)$，将高维图像或本体状态观测映射至紧致潜在状态空间 $\mathcal{Z}$，过滤与控制决策无关的高频冗余信息（如背景纹理、光照微扰等）；在多任务设定下，可进一步引入可学习任务嵌入 $e$ 形成条件表征 $z_t = E_\phi(o_t, e)$。
2. **动作条件动力学模型（Action-Conditioned Dynamics）**：$\hat{z}_{t+1} = f_\theta(z_t, a_t)$（或基于历史窗口的自回归序列预测 $\hat{z}_{t+1:t+H} = f_\theta(z_{t-k:t}, a_{t:t+H-1})$），刻画机械臂执行动作 $a_t$ 后自身连杆与被操作物体（刚体、滑块或铰接体）的联合演化规律。
3. **结果反馈与任务评估头（Outcome / Evaluation Heads）**：包括即时奖励预测器 $\hat{r}_t = R_\psi(z_t, a_t)$、状态-动作价值函数 $\hat{Q}(z_t, a_t)$ 及可选回合终止预测器 $\hat{d}_t = T_\omega(z_t)$；在无奖励目标驱动场景下，则以预测潜状态与目标观测表征的距离度量 $d(\hat{z}_{t+H}, z_g)$ 替代显式奖励函数。

### 2.1.2 世界模型参与操作决策的三类范式

围绕上述内部动力学模型，现有机械臂操作研究主要形成了三种决策利用范式，其核心数据流与计算分配关系如图 2-1 所示。

```mermaid
flowchart LR
    OBS["当前观测 o_t<br/>(图像 / 3D 本体与物体状态)"] --> ENC["表征编码器<br/>z_t = E_phi(o_t)"]
    ENC --> DYN["世界模型动力学预测<br/>z_{t+1} = f_theta(z_t, a_t)"]

    DYN --> P1["范式一: 想象空间 RL<br/>(训练期生成虚拟轨迹更新策略)"]
    DYN --> P2["范式二: 测试时规划 MPC<br/>(执行期 CEM/MPPI 搜索动作)"]
    DYN --> P3["范式三: 合成数据与评测器<br/>(视频生成扩增策略训练/离线评测)"]

    P1 --> ACT["闭环动作执行 a_t<br/>(仅首步或短动作块)"]
    P2 --> ACT
    P3 -.->|"离线数据/反馈"| P1
```

*图 2-1 机械臂操作中世界模型参与决策的三类核心范式示意*

- **想象空间强化学习（Imagination-based RL）**：在训练阶段，智能体从真实经验池抽取起始隐状态，利用动力学先验在潜空间中展开大量无物理交互代价的虚拟 rollout 轨迹，并据此优化 Actor-Critic 策略。该范式在推理执行阶段仅需一次前馈策略计算，控制延迟极低，同时较无模型 RL 显著降低真实环境或高开销仿真的交互样本需求，典型代表包括 Dreamer 系列 `[@hafner2020dreamer]`、`[@hafner2021dreamerv2]`、`[@hafner2023dreamerv3]` 与 DayDreamer `[@wu2022daydreamer]`。
- **测试时规划（Test-Time Planning / Model Predictive Control, MPC）**：在执行时刻，模型基于当前观测编码 $z_t$ 并行采样大量候选动作序列，通过前向展开动力学模型预测未来 $H$ 步（horizon）内的累计回报与终端价值（或与目标表征的距离），使用交叉熵方法（Cross-Entropy Method, CEM）或信息论驱动的模型预测路径积分（Model Predictive Path Integral, MPPI `[@williams2017mppi]`）等零阶优化器迭代精炼动作分布，最终仅执行最优动作序列的首步动作并在下一时刻重新规划（receding-horizon MPC）。代表工作包括 PlaNet `[@hafner2019planet]`、TD-MPC 家族 `[@hansen2022tdmpc]`、`[@hansen2024tdmpc2]`、DINO-WM `[@zhou2025dinowm]` 与 V-JEPA 2-AC `[@assran2025vjepa2]`。
- **合成数据引擎与策略评测器（Data Engine & Policy Evaluator）**：借助动作条件视频扩散模型生成高逼真度的虚拟机器人交互视频，为下游模仿学习或视觉-语言-动作（VLA）策略扩充训练轨迹，或在无需接入真实硬件的条件下对候选策略进行离线预演与安全性筛选，典型代表包括 UniSim `[@yang2023unisim]`、IRASim `[@zhu2025irasim]`、RoboDreamer `[@zhou2024robodreamer]`、DreamGen `[@jang2025dreamgen]` 与 WorldEval `[@li2025worldeval]`。

---

## 2.2 四大技术范式演进

回顾 2018—2026 年间世界模型在连续控制与机器人操作中的演进脉络，其核心主线表现为**逐步摆脱像素级重建负担、强化面向控制与语义的潜在表征，并在“在线样本效率—跨场景零样本泛化—推理实时性”之间寻求不同权衡**。本节按技术路线将其归纳为四大范式，并结合表 2-1 进行横向对比。

### 2.2.1 重建式世界模型：从循环状态空间模型到通用想象强化学习

Ha 与 Schmidhuber 提出的经典 *World Models* `[@ha2018worldmodels]` 奠定了由视觉压缩模块、循环记忆模型与控制器组成的 V-M-C 架构，证明了智能体可以在“想象梦境”中训练策略并迁回原环境。此后，PlaNet `[@hafner2019planet]` 提出结合确定性循环状态与随机隐变量的循环状态空间模型（Recurrent State-Space Model, RSSM），首次在像素观测下实现紧凑潜空间 CEM 在线规划；Dreamer `[@hafner2020dreamer]` 进一步通过潜空间解析价值梯度优化想象轨迹上的 Actor-Critic；DreamerV2 `[@hafner2021dreamerv2]` 则将随机潜变量离散化为类别分布并引入 KL 平衡（KL balancing）。在机械臂早期的视觉前瞻探索中，Finn 与 Levine 的 Deep Visual Foresight `[@finn2017visualforesight]` 也验证了自监督动作条件视频预测配合 MPC 在物理推物任务上的可行性。

作为重建式世界模型的里程碑工作，Hafner 等人提出的 **DreamerV3** `[@hafner2023dreamerv3]`（2023 年发布预印本 `arXiv:2301.04104`，2025 年发表于 *Nature*）以单一固定超参数配置横跨 Atari、Minecraft 与连续物理控制等多类领域。在架构上，DreamerV3 的 RSSM 包含确定性 GRU 循环路径 $h_t = f_\phi(h_{t-1}, z_{t-1}, a_{t-1})$ 与由 **32 个独立类别分布、每个分布包含 32 个离散类别**（$32 \times 32$）构成的随机离散潜状态 $z_t$，较连续高斯潜变量更能刻画物体接触与状态切换等多模态突变。训练期模型联合优化后验编码器 $q_\phi(z_t \mid h_t, x_t)$、动力学先验 $p_\phi(\hat{z}_t \mid h_t)$、观测重构解码器、奖励头与连续性（continue）头，并引入三项关键稳定化技巧：

1. **对称对数变换（`symlog` / `symexp`）**：通过 $\operatorname{symlog}(x)=\operatorname{sign}(x)\ln(|x|+1)$ 压缩观测、奖励与价值目标的动态范围（原点附近近似线性，大数值处对数压缩），有效避免不同任务间繁琐的奖励手工缩放；
2. **均匀混合（Unimix）**：在所有离散类别分布输出中统一混入 1% 均匀分布，确保概率严格下界非零，抑制过自信与 KL 散度梯度尖峰；
3. **KL 平衡与自由比特（KL Balancing & Free Bits）**：通过截断梯度分别约束动力学先验向后验追赶以及限制后验被未收敛先验过度拉拽，并在 KL 散度低于 1 nat 时截断梯度以防止后验塌缩。

面向真实物理机器人场景，Wu 等人在 **DayDreamer** `[@wu2022daydreamer]`（CoRL 2022）中首次系统展示了将 Dreamer 世界模型直接部署于 4 类物理机器人（Unitree A1 四足机器人、UR5 机械臂、xArm 机械臂与 Sphero Ollie 轮式机器人）从零在线学习的能力。其核心工程贡献在于设计了**异步 Actor-Learner 架构**：将低延迟读取传感器并下发控制动作的 Actor 线程与在 GPU 上持续采样回放池、执行高耗时反向传播更新的 Learner 线程彻底解耦，从而消除实时控制中的计算卡顿隐患并最大化物理交互样本利用率。

尽管重建式世界模型具备监督信号稠密、防表征塌缩能力强及想象轨迹可直接解码可视化等显著优势，但其固有局限也十分明显：**像素级重构解码器迫使模型将大量容量消耗于与机械臂抓取/推动无关的背景纹理、阴影与光照细节**，不仅增大了单卡训练时的显存与计算开销，在视觉干扰剧烈的场景中也容易稀释对关键物体几何位姿的建模精度。这一痛点直接推动了无解码器（Decoder-free）世界模型的兴起。

### 2.2.2 无解码器隐空间判别式世界模型：TD-MPC 家族及其理论基础

与追求“还原完整观测”的重建式路线不同，无解码器隐空间判别式世界模型遵循**决策/价值等价表征（Task-/Value-Equivalent Latent Representation）**原则（在棋类与游戏规划领域亦由 MuZero `[@schrittwieser2020muzero]` 证实其有效性）：隐状态只需充分保留足以预测未来奖励、价值函数与关键状态转移的紧致信息，而无需重构像素本身。

Hansen 等人提出的 **TD-MPC** `[@hansen2022tdmpc]`（ICML 2022）首次将时间差分学习（Temporal Difference Learning）与 MPPI 规划 `[@williams2017mppi]` 统一到端到端学习的无解码器潜空间世界模型中；随后，MoDem `[@hansen2022modem]`（ICLR 2023）与 FOWM `[@feng2023fowm]`（CoRL 2023）分别探索了少量演示冷启动预热和离线世界模型真机微调，加速高维机械臂操作的探索收敛。在此基础上，**TD-MPC2** `[@hansen2024tdmpc2]`（ICLR 2024 Spotlight）在表征归一化、损失函数与多任务缩放上进行了全面重构，使用单一超参数集在 DMControl `[@tassa2018dmcontrol]`、Meta-World `[@yu2019metaworld]`、ManiSkill2 `[@gu2023maniskill2]` 与 MyoSuite 共 104 个连续控制任务上验证了强鲁棒性，并通过任务嵌入与动作维度掩码将多任务模型扩展至 317M 参数。2025—2026 年，TD-MPC 家族继续围绕三大核心痛点演进：TD-M(PC)$^2$ `[@lin2025tdmpc2constraint]` 指出规划器数据分布与策略先验间的结构性失配会导致 Q 值高估并提出策略约束正则；BMPC `[@wang2025bmpc]` 通过将规划动作分布蒸馏回策略先验并结合懒惰重分析提升样本效率；DoublyAware `[@nguyen2025doublyaware]` 面向高维人形控制将不确定性拆分为规划风险与策略约束；Newt `[@hansen2025newt]` 将多任务世界模型进一步扩展至语言条件大规模跨具身设定；而 EfficientTDMPC `[@evers2026efficienttdmpc]` 则探索了多视界聚合规划目标、值等价动力学集成与悲观重分析（pessimistic reanalyze）。

结合本课题本地仓库 `src/tdmpc2/tdmpc2/`（commit `332f19e4`）的源码核查，TD-MPC2 在单任务状态下由五类核心可学习组件（以及面向 `episodic=true` 场景的可选终止预测头）构成：

- **编码器（Encoder）**：$z_t = h(o_t, e)$，在状态观测模式下采用两层 MLP（`enc_dim=256`，输出潜空间维度 `latent_dim=512`），末端施加单纯形归一化 `SimNorm`。
- **潜空间动力学（Dynamics）**：$\hat{z}_{t+1} = d(z_t, a_t, e)$，拼接潜状态与动作后经两层 `NormedLinear(LayerNorm + Mish)` MLP 预测下一潜状态，输出端同样经过 `SimNorm`。
- **奖励预测器（Reward）**：$\hat{r}_t = R(z_t, a_t, e)$，不直接做标量 MSE 回归，而是输出 `num_bins=101` 维 logits，采用源自 DreamerV3 `[@hafner2023dreamerv3]` 的 `symlog` / `symexp` 软双热（two-hot）交叉熵分布回归。
- **集成 Q 函数（Ensemble Q-functions）**：由 `num_q=5` 个向量化并行 MLP 组成（通过 `torch.vmap` 同步前向计算），配合 Polyak 软更新目标网络（`tau=0.01`）预测状态-动作价值分布；其“随机抽取 2 个 Q 抑制高估”机制承袭自 REDQ `[@chen2021redq]`。
- **策略先验（Policy Prior）**：$\hat{a}_t \sim \pi(\cdot \mid z_t, e)$，输出经 `tanh` 压缩的高斯动作分布，在训练中独立于世界模型回传梯度并采用 5%–95% 分位距自适应缩放器 `RunningScale` 归一化 Q 值。

其中，**`SimNorm`（Simplicial Normalization）**是 TD-MPC2 避免潜空间表征塌缩与幅值爆炸的核心几何约束。借鉴 Lavoie 等人的单纯形嵌入思想 `[@lavoie2023simnorm]`（ICLR 2023），它将潜向量 $x \in \mathbb{R}^D$ 均分为 $L = D/V$ 个维度为 $V$ 的分组（源码默认 $D=512, V=8 \Rightarrow L=64$），对每个分组独立执行 softmax 投影至 $(V-1)$ 维概率单纯形 $\Delta^{V-1}$：

$$
\operatorname{SimNorm}(x)_l = \operatorname{softmax}\!\left(x_{(l-1)V+1:lV}\right) \in \Delta^{V-1}, \qquad l = 1, \dots, L
$$

在训练阶段，TD-MPC2 从回放池采样长度为 $H+1$（默认 `horizon=3`）的序列片段，自回归展开潜状态并最小化联合目标函数（目标编码 $\bar{z}_{t+1} = \operatorname{sg}(h(o_{t+1}, e))$ 通过截断梯度抑制平凡解）：

$$
\mathcal{L}_{\text{WM}} = c_{\text{cons}}\frac{1}{H}\sum_{t=0}^{H-1}\rho^t \|\hat{z}_{t+1} - \bar{z}_{t+1}\|_2^2 + c_{\text{rew}}\frac{1}{H}\sum_{t=0}^{H-1}\rho^t \mathcal{L}_{\text{soft\_ce}}(\hat{r}_t, r_t) + c_{\text{val}}\frac{1}{HK}\sum_{t=0}^{H-1}\sum_{k=1}^{K}\rho^t \mathcal{L}_{\text{soft\_ce}}(\hat{q}_{t,k}, y^{\text{TD}}_t)
$$

其中 $\rho=0.5$ 为步长指数衰减因子，默认权重为 $c_{\text{cons}}=20, c_{\text{rew}}=0.1, c_{\text{val}}=0.1$。在测试时规划阶段，TD-MPC2 混合 $N_\pi = 24$ 条策略先验滚动轨迹与 $N - N_\pi = 488$ 条高斯采样轨迹（总计 $N=512$），在 $I=6$ 轮 MPPI 迭代中评估每条候选轨迹 $\tau$ 的 $H$ 步累计预测回报加终端 Q 自举价值：

$$
\hat{V}(\tau) = \sum_{t=0}^{H-1}\gamma^t(1-\hat{d}_t)\hat{r}_t + \gamma^H(1-\hat{d}_H)\,\operatorname{avg}_{i\in\mathcal{I}_2} Q_i(\hat{z}_H, \pi(\hat{z}_H))
$$

并以温度 $\tau=0.5$ 的 softmax 对前 $M=64$ 条精英轨迹加权更新高斯分布均值与方差，最终按精英权重采样首步动作执行。该范式在无需大体积离线数据与像素解码器的条件下实现了出色的连续控制样本效率与极低显存开销（本课题实测 `Meta-World v3` 训练整卡显存仅约 `609–619 MiB`），非常适合单卡 8 GB 算力下的深入复现与可控消融；但与此同时，其纯在线判别式目标对跨场景零样本泛化能力有限，且在奖励设计不当或接触突变任务中仍存在优化波动。

### 2.2.3 冻结预训练视觉表征式世界模型：DINO-WM 与 JEPA 视频表征系

近年来，大规模自监督视觉基础模型 DINOv2 `[@oquab2023dinov2]` 与联合嵌入预测架构 I-JEPA `[@assran2023ijepa]`、V-JEPA `[@bardes2024vjepa]` 启发了第三类世界模型范式：**完全冻结通用预训练视觉/视频编码器，仅在富含空间语义与几何结构的 patch 或时空特征空间中训练动作条件动力学预测器**。

**DINO-WM** `[@zhou2025dinowm]`（ICML 2025）是该范式的代表性工作。它使用冻结的 DINOv2 提取图像稠密 patch token 序列 $z_t = E_{\text{DINO}}(o_t) \in \mathbb{R}^{N_p \times D_p}$（而非丢弃空间布局的全局 CLS 向量），拼接可选的本体感知与动作条件后，通过基于历史帧窗的因果 ViT（Causal ViT）自回归预测下一帧特征 $\hat{z}_{t+1}$。由于目标表征来自**冻结的外部骨干**而非联合优化的编码器，DINO-WM 仅需最小化纯特征空间均方误差 $\|\hat{z}_{t+1} - z_{t+1}\|_2^2$ 即可彻底规避表征塌缩，且完全无需奖励标注。推理时，给定目标图像 $o_g$ 编码为 $z_g$，通过 CEM 在特征距离代价 $\|\hat{z}_T - z_g\|_2^2$ 上执行零样本目标驱动规划。

沿同一“非重建时空特征预测”主线，Meta 团队进一步推出了 **V-JEPA 2** `[@assran2025vjepa2]` 及其动作条件规划分支 **V-JEPA 2-AC**：首先在互联网级无标注视频上通过掩码时空潜特征预测完成大规模自监督预训练，再仅利用少量（不足 62 小时）DROID 机器人交互视频进行动作条件后训练，实现面向机械臂操作的目标图像驱动零样本规划。随后的 **V-JEPA 2.1** `[@murlabadia2026vjepa21]` 进一步引入稠密预测损失与深层自监督机制，增强时空定位表征以更好服务细粒度操作。

冻结表征式世界模型高度契合“去像素重建 + 测试时规划”的前沿趋势，具有出色的视觉干扰不变性，但其在本科毕设单卡条件与 3D 机械臂基准上也面临明确工程约束：（1）DINO-WM 官方开源仓库环境停留在 Python 3.9，内置环境以 2D 任务（如基于 Diffusion Policy 推广的 Push-T `[@chi2023diffusionpolicy]` 及 PointMaze、Wall）为主，缺乏开箱即用的现代 3D 机械臂套件且依赖从云端下载离线数据集；（2）对数百个 patch token 执行 ViT 多步自回归并嵌套 CEM 多轮采样带来较高的规划延迟；（3）V-JEPA 2/2.1 的训练与后训练算力门槛远超单卡 8 GB。此外，单一目标图像在描述连续操作阶段或遮挡场景时也存在表达局限。

### 2.2.4 动作条件视频生成式世界模型与世界-动作模型

第四类范式借助扩散 Transformer（DiT）或自回归视频扩散架构直接在像素或视频压缩隐空间中生成受机器人动作与自然语言指令控制的未来视频帧。早期的 **UniPi** `[@du2023unipi]` 将策略学习转化为文本引导视频生成再经逆动力学抽取动作；**UniSim** `[@yang2023unisim]`（ICLR 2024）构建了通用的真实世界交互式视频仿真器；**AVDC** `[@ko2023avdc]` 则通过视频扩散与稠密光流对应从无动作标注视频中反推可执行控制信号。

在细粒度机械臂操作控制方面，**IRASim** `[@zhu2025irasim]`（ICCV 2025）指出早期视频模型往往忽视夹爪开合等细微控制量导致动作与画面脱节，因此设计了帧级动作条件调制模块（`Frame-Ada`）以实现精细的动作—帧对齐，并探索将其用于策略评测与轨迹规划。在任务组合泛化方面，**RoboDreamer** `[@zhou2024robodreamer]`（ICML 2024）将自然语言指令分解为多个可组合视觉原语并条件化多扩散模型，从而在不依赖穷举示范的前提下想象未见物体与动作的组合。更广泛的 2025 年前沿探索还包括物理世界基础视频模型平台 **NVIDIA Cosmos** `[@nvidia2025cosmos]`、面向多视角操作的分块自回归具身未来空间模型 **EnerVerse** `[@huang2025enerverse]`（NeurIPS 2025）、利用合成神经视频并经逆动力学标注训练下游策略的 **DreamGen** `[@jang2025dreamgen]`，以及将动态区域、深度与语义世界知识预测融入视觉-语言-动作闭环模型的 **DreamVLA** `[@zhang2025dreamvla]`。

然而，动作条件视频生成式模型存在两大核心瓶颈：第一，**极高的算力与延迟门槛**，训练通常依赖多张 24 GB–80 GB GPU，推理速度难以满足实时高频闭环控制；第二，**“视觉逼真但物理失真”的幻觉风险**，生成视频可能在像素层面高度连贯（如高 PSNR / 低 FVD），却出现物体穿模、夹爪空抓物体跟随移动等违背刚体物理规律的现象。

### 2.2.5 四大技术范式综合对比

| 对比维度 | 重建式世界模型（RSSM 系） | 隐空间判别式（TD-MPC 家族） | 冻结预训练视觉表征式（JEPA/DINO 系） | 动作条件视频生成式 / WAM |
| --- | --- | --- | --- | --- |
| **典型代表工作** | DreamerV3 `[@hafner2023dreamerv3]`<br>DayDreamer `[@wu2022daydreamer]` | TD-MPC `[@hansen2022tdmpc]`<br>**TD-MPC2 `[@hansen2024tdmpc2]`**<br>BMPC `[@wang2025bmpc]` / EfficientTDMPC `[@evers2026efficienttdmpc]` | DINO-WM `[@zhou2025dinowm]`<br>V-JEPA 2 `[@assran2025vjepa2]`<br>V-JEPA 2.1 `[@murlabadia2026vjepa21]` | IRASim `[@zhu2025irasim]`<br>RoboDreamer `[@zhou2024robodreamer]`<br>Cosmos `[@nvidia2025cosmos]` / EnerVerse `[@huang2025enerverse]` / DreamVLA `[@zhang2025dreamvla]` |
| **核心预测空间** | 离散/连续隐状态 + 像素重构 | 紧致隐状态 $z_t$（**无解码器**） | 冻结视觉/视频骨干 patch 或时空特征 | 像素或视频潜在扩散空间 |
| **编码器训练方式** | 端到端联合训练（受重建监督） | 端到端联合训练（受动力学/奖励/价值监督） | **完全冻结**（自监督预训练骨干） | 预训练 VAE / 视频分词器 |
| **决策利用方式** | 想象空间 Actor-Critic（前馈执行） | **MPPI 测试时规划 + 策略先验 + 终端 Q** | 目标图驱动 CEM 测试时规划 | 合成数据引擎 / 策略评测 / 规划 |
| **数据与磁盘需求** | 在线交互为主，占用较低 | **在线 RL，无需数十 GB 离线数据** | DINO-WM 依赖离线数据集；V-JEPA 依赖海量视频 | 极高（大量多视角视频与大模型权重） |
| **单卡 8 GB 可行性** | 中—高 | **高（本课题实测整卡峰值 `< 620 MiB`）** | DINO-WM 较高；V-JEPA 2 仅宜推理/云端微调 | 低（训练通常需多卡 24–80 GB） |
| **3D 机械臂开箱适配** | 中 | **高（原生支持 Meta-World）** | 较低（DINO-WM 官方主要为 2D 环境） | 较低 |
| **核心局限** | 容量浪费于无关背景纹理 | 跨场景零样本泛化较弱；依赖奖励 | 目标图表达受限；ViT+CEM 延迟较高 | 算力极高、物理幻觉风险显著 |

*表 2-1 面向机械臂操作的世界模型四大技术范式横向对比*

---

## 2.3 接触丰富操作中的规划不确定性与长时程动力学一致性研究进展

在明确以 TD-MPC2 `[@hansen2024tdmpc2]` 隐空间世界模型作为本课题主攻基线后，需进一步聚焦其在 **3D 机械臂接触丰富与铰接体操作**中的具体薄弱环节，从而确立有理论依据、可独立消融的改进方向。

### 2.3.1 接触丰富操作的动力学挑战与基线实测现象

不同于自由空间运动（如 `mw-reach`），铰接体操作（如 `mw-door-open`、`mw-drawer-open`）与非抓持/抓持接触操作（如 `mw-push`、`mw-pick-place`）涉及瞬时碰撞、静/动摩擦切换、双物耦合以及夹爪接近时的局部几何遮挡。微小的潜状态预测误差或过于乐观的终端价值估计，往往会导致夹爪错失门把手、推动方向偏移或铰接体卡滞。

本课题在前期 `seed=1` 的首批 `Meta-World v3` 50k 步基线复现（详见 `experiments/baseline-tdmpc2.md`，纯仿真验证）中，也直接观察到了上述挑战在 TD-MPC2 学习曲线上的典型表征：
- 在无接触自由到达任务 `mw-reach` 上，TD-MPC2 于 `20k–45k` 步连续 6 次评估（累计 60 回合）取得 `1.0` 成功率，表现稳定（末步 `50k` 轻微波动至 `0.8`）；
- 然而在铰接体接触任务 `mw-door-open` 上，策略虽在 `15k` 步即达到 `1.0` 成功率，却在 `20k` 步骤降至 `0.2`（奖励自 `1417.77` 跌至 `600.20`），并在 `25k–50k` 步持续在 `0.5–0.7` 间震荡；同时出现明显的**奖励与成功率脱节现象（Reward-vs-Success Gap）**——例如 `45k` 步取得全训练最高评估奖励 `1530.63`，成功率却仅为 `0.5`。上述现象虽仍需多随机种子进一步统计验证，但已清晰提示：接触丰富操作中**规划终端价值的乐观高估/高方差波动**以及**潜空间多步转移的拟合滞后/漂移**是亟待深入剖析的核心矛盾。

### 2.3.2 集成不确定性与悲观/保守规划研究

在模型强化学习与 MPC 规划中，由于在线收集的数据在关键接触边界处往往分布稀疏，模型或价值函数在分布外（OOD）状态-动作对上极易出现**利用误差（exploitation error）**与**乐观高估偏差（overestimation bias）**。若优化器（如 MPPI / CEM）盲目追逐未经充分验证的高估轨迹，就会选出在学习模型内部“虚高”、在真实物理仿真中却失败的“幻觉动作”。

已有大量经典与前沿工作通过集成不确定性来抑制此类误差：PETS `[@chua2018pets]` 利用概率动力学网络集成结合轨迹采样区分认知与偶然不确定性；MOPO `[@yu2020mopo]` 在离线 MBRL 中基于动力学集成不确定性对奖励施加悲观惩罚以防利用 OOD 模型误差；REDQ `[@chen2021redq]` 通过随机子采样集成双 Q 最小化抑制价值高估；近期的 DoublyAware `[@nguyen2025doublyaware]` 与 EfficientTDMPC `[@evers2026efficienttdmpc]` 亦分别从保形预测安全筛选与悲观重分析（pessimistic reanalyze）角度强化了 TD-MPC 家族的不确定性处理能力。基于**下置信界（Lower Confidence Bound, LCB）**的保守价值评估可统一写为：

$$
\hat{V}_{\text{LCB}}(z, a) = \mu_Q(z, a) - \beta\,\sigma_Q(z, a), \qquad \beta \ge 0
$$

反观 `src/tdmpc2/tdmpc2/` 源码实现：`WorldModel._Qs`（`common/world_model.py:30`）通过 `torch.vmap` 在单次前向中**已完整计算了全部 $K=5$ 个 Q 网络的预测分布**；然而在 MPPI 规划价值评估函数 `_estimate_value`（`tdmpc2.py:136`）中，代码仅调用 `return_type='avg'` **随机抽取其中 2 个 Q 网络取平均**（`world_model.py:214-218`），既无端丢弃了另外 3 个网络的集成信息，也未对高分歧状态施以不确定性惩罚。这一源码级缺口直接催生了本课题的**拟改进方案一：不确定性感知悲观 MPPI 规划（UA-MPPI）**（详见 `papers/notes/td-mpc2-improvements.md`，目前为设计稿，待编码与零重训快筛验证）。

### 2.3.3 多步自回归误差累积与单纯形几何感知动力学一致性

世界模型规划的另一核心难题是**长时程自回归误差累积（Compounding Error）**。正如 MBPO `[@janner2019mbpo]` 所系统分析的，在多步开环展开 $\hat{z}_{t+1} = f_\theta(\hat{z}_t, a_t)$ 过程中，单步微小偏差会随预测步长 $H$ 逐步放大，迫使规划或想象策略不得不局限于较短视界，进而高度依赖终端 Q 评估的准确性。

针对 TD-MPC2 而言，逐行审阅 `common/layers.py:74-91` 与 `tdmpc2.py:275` 可揭示两层结构性不匹配：

1. **欧氏 MSE 与 `SimNorm` 单纯形几何的不匹配**：经 `SimNorm` `[@lavoie2023simnorm]` 处理后，潜向量实际上处于 $L=64$ 个 $V=8$ 维概率单纯形的乘积流形 $\prod_{l=1}^{L} \Delta^{V-1}$ 上。然而训练损失 `F.mse_loss(z, _next_z)` 在欧氏空间中平等惩罚所有维度偏移，当关键语义分组的概率接近单纯形边界（$0$ 或 $1$）时，欧氏误差对局部概率跃迁（如接触瞬间从 $0.01$ 跃升至 $0.25$）不够敏感。参考信息几何与离散表征学习（如 DreamerV3 `[@hafner2023dreamerv3]` 中的 `unimix` 与 KL 正则），在分组概率单纯形上引入带数值平滑的 **KL 散度或有界对称 KL 散度（SKL）**，更契合单纯形流形的固有几何度量。
2. **缺乏显式差分转移（Delta Transition）监督**：在机械臂连续时间步采样下，相邻两帧中大量静态场景状态保持不变，动力学模型若倾向“复制上一潜状态”（identity shortcut）仍可获得较低的绝对 MSE；而真正决定规划成败的，恰恰是接触触发或物体开始运动瞬间的**状态变化量** $\Delta z_t = z_{t+1} - z_t$ 的方向与幅值。显式监督预测增量与真实编码增量之间的一致性，有望缓解自回归预测中的滞后平滑现象。

基于以上分析，本课题提出了**拟改进方案二：单纯形几何感知的动力学一致性与差分转移正则（Simplicial Geometry-Aware Dynamics Consistency）**，在严格兼容原版 MSE 配置（$\lambda_{\text{mse}}=1, \lambda_{\text{kl}}=0, \lambda_{\Delta}=0$）的前提下支持模块化消融与 `2×2` 正交组合验证（目前仍为设计稿，待实现与多 seed 评测）。

---

## 2.4 机械臂操作仿真基准与评测指标综述

### 2.4.1 主流仿真平台与操作基准选择依据

可靠的评测基准是验证世界模型真实能力的前提。当前机器人操作研究广泛采用多类仿真平台：

- **MuJoCo 生态与 Meta-World / DMControl / robosuite**：MuJoCo `[@todorov2012mujoco]` 物理引擎具备高精度刚体接触求解与轻量 CPU/EGL 无头渲染优势。其中 **DMControl** `[@tassa2018dmcontrol]` 是经典连续控制基准；**robosuite** `[@zhu2020robosuite]` 提供模块化机器人操作仿真框架；**Meta-World** `[@yu2019metaworld]` 聚焦单臂 Sawyer 机械臂的 50 项连续控制操作任务，覆盖到达、开关门、推拉抽屉、推块与抓取放置等典型层级，而 Farama 基金会发布的标准化改进版 **Meta-World+** `[@mclean2025metaworldplus]`（NeurIPS 2025，对应本机安装的 `metaworld==3.1.2` `v3` 接口）修复了历史版本漂移，消除了旧版 `gym` 与 `mujoco-py` 的编译兼容痛点。
- **ManiSkill2 / ManiSkill3**：ManiSkill2 `[@gu2023maniskill2]` 涵盖 20+ 刚/软体操作任务族并支持多模态观测；ManiSkill3 `[@tao2024maniskill3]` 依托 SAPIEN 引擎实现单卡 GPU 高吞吐并行物理仿真与渲染，适合大规模视觉 RL 与并行数据采集。
- **LIBERO / LIBERO-Plus 与 RLBench**：LIBERO `[@liu2023libero]` 面向终身学习设计 130 项语言条件操作任务，LIBERO-Plus `[@fei2025liberopus]` 进一步引入 7 维系统扰动评测鲁棒性；RLBench `[@james2019rlbench]` 基于 CoppeliaSim 提供逾百项多步骤语义任务，但配置与渲染链路较 MuJoCo 更为繁琐。
- **RoboTwin 2.0**：RoboTwin 2.0 `[@chen2025robotwin2]` 面向双臂操作、生成式数字孪生数据生成与强域随机化，适合 Sim-to-Real 抗干扰研究，但资产复杂度与显存开销偏高。

结合本机实测约束（`Ubuntu 24.04.5 LTS`、`NVIDIA GeForce RTX 5060 Laptop 8151 MiB`、`30 GiB RAM`、根分区剩余空间约 `53G`），选用现代 **`Meta-World v3`** 作为主基准能够在物理接触多样性、多随机种子实验周转速度与磁盘/显存安全性之间取得最佳平衡。同时亦须客观指出其局限：状态向量观测模式（39 维）为理想化精确位姿，不包含真实相机的光学噪点、遮挡、标定偏差与通信延迟，因此所得结论严格限定于纯仿真基准范围。

### 2.4.2 世界模型评测指标体系与“视觉—物理鸿沟”

现有研究对世界模型的评估往往分布在三个层次，单一指标不足以反映真实控制性能：

1. **下游控制性能层**：以**任务成功率（Success Rate, SR）**作为核心判据，辅以**累计回合回报（Episode Return）**和达到指定成功率阈值所需的交互步数（**样本效率，Sample Efficiency**）。同时，如本课题在 `mw-door-open` 首批基线中所观察到的奖励—成功率脱节现象所示，仅报告密集奖励可能掩盖未达成目标阈值的失败情况，因此必须以任务成功率为主锚点。
2. **世界模型内部诊断与效率层**：包括按预测步长 $h \in \{1, 2, 3, 5, 10\}$ 统计的**开环潜空间一致性误差（MSE / Simplicial KL 漂移曲线）**、奖励与 Q 值预测偏差、**单步规划延迟（ms/step）**以及**峰值显存占用（MiB）**，用于直接验证改进模块是否按预期机理生效并符合实时与硬件预算。
3. **视觉生成指标与物理可执行性鸿沟**：在视频生成世界模型中常用的 FVD、PSNR、SSIM 等指标主要度量像素分布相似性，却**无法判断生成的未来画面是否满足刚体物理约束与动作可执行性**。近年出现的 **WorldEval** `[@li2025worldeval]` 与 **RoboWM-Bench** `[@jiang2026robowmbench]` 等工作正是尝试将世界模型预测用于闭环策略评测或物理可执行性验真，从而量化“视觉质量”与“操作成功率”之间的落差。对于本课题采用的无解码器世界模型而言，直接在闭环物理仿真中以成功率、开环潜空间误差与扰动鲁棒性作为评测口径，天然契合这一“物理可执行性优先”的评估导向。

---

## 2.5 本章小结

本章系统梳理了世界模型在机械臂操作中的形式化定义与三类决策利用范式，并沿着“去像素重建化、决策导向预测与预训练表征迁移”的演进主线，深入对比了重建式（RSSM）、无解码器隐空间判别式（TD-MPC 家族）、冻结预训练视觉表征式（DINO-WM / JEPA 系）以及动作条件视频生成式四大技术范式。综合算力约束（RTX 5060 8 GB、剩余磁盘约 `53G`）、3D 机械臂基准开箱适配度与本科毕设闭环可控性，本章论证了以 **TD-MPC2 + 现代 Meta-World v3** 作为主攻基线的合理性。

进一步地，结合接触丰富机械臂操作的物理特点、本课题首批 `mw-door-open` 基线实验观察到的骤降震荡与奖励—成功率脱节现象，以及对 `src/tdmpc2/tdmpc2/` 源码的逐行审阅，本章剖析了原版框架的两项结构性缺口——规划期丢弃 5-Q 集成不确定性与欧氏 MSE 失配 `SimNorm` 单纯形几何且缺乏差分转移监督——从而自然引出后续拟实施的两个正交改进方案（**UA-MPPI** 与 **单纯形几何感知动力学一致性**，当前均为设计稿，待实现与多 seed 消融验证）。最后，本章综述了主流仿真基准与评测指标体系，并明确界定本课题全部实验结论均严格限定于 **MuJoCo / Meta-World v3 纯仿真验证边界**，不包含实体机械臂真机部署结论。

---

## 本章参考文献（GB/T 7714-2015 · 与 `papers/references.bib` 逐项对齐）

1. **[ha2018worldmodels]** David Ha, Jürgen Schmidhuber. World Models[EB/OL]. arXiv:1803.10122, 2018.
2. **[hafner2019planet]** Danijar Hafner, Timothy Lillicrap, Ian Fischer, et al. Learning Latent Dynamics for Planning from Pixels[C] // Proceedings of the 36th International Conference on Machine Learning (ICML). 2019. (arXiv:1811.04551)
3. **[hafner2020dreamer]** Danijar Hafner, Timothy Lillicrap, Jimmy Ba, et al. Dream to Control: Learning Behaviors by Latent Imagination[C] // International Conference on Learning Representations (ICLR). 2020. (arXiv:1912.01603)
4. **[hafner2021dreamerv2]** Danijar Hafner, Timothy Lillicrap, Mohammad Norouzi, et al. Mastering Atari with Discrete World Models[C] // International Conference on Learning Representations (ICLR). 2021. (arXiv:2010.02193)
5. **[hafner2023dreamerv3]** Danijar Hafner, Jurgis Pasukonis, Jimmy Ba, et al. Mastering Diverse Domains through World Models[J]. Nature, 2025. (arXiv:2301.04104)
6. **[schrittwieser2020muzero]** Julian Schrittwieser, Ioannis Antonoglou, Thomas Hubert, et al. Mastering Atari, Go, Chess and Shogi by Planning with a Learned Model[J]. Nature, 2020. (arXiv:1911.08265)
7. **[janner2019mbpo]** Michael Janner, Justin Fu, Marvin Zhang, et al. When to Trust Your Model: Model-Based Policy Optimization[C] // Advances in Neural Information Processing Systems (NeurIPS). 2019. (arXiv:1906.08253)
8. **[chua2018pets]** Kurtland Chua, Roberto Calandra, Rowan McAllister, et al. Deep Reinforcement Learning in a Handful of Trials using Probabilistic Dynamics Models[C] // Advances in Neural Information Processing Systems (NeurIPS). 2018. (arXiv:1805.12114)
9. **[williams2017mppi]** Grady Williams, Nolan Wagener, Brian Goldfain, et al. Information theoretic MPC for model-based reinforcement learning[C] // 2017 IEEE International Conference on Robotics and Automation (ICRA). 2017: 1714-1721. (DOI:10.1109/ICRA.2017.7989202)
10. **[lavoie2023simnorm]** Samuel Lavoie, Christos Tsirigotis, Max Schwarzer, et al. Simplicial Embeddings in Self-Supervised Learning and Downstream Classification[C] // International Conference on Learning Representations (ICLR). 2023. (arXiv:2204.00616)
11. **[hansen2022tdmpc]** Nicklas Hansen, Xiaolong Wang, Hao Su. Temporal Difference Learning for Model Predictive Control[C] // Proceedings of the 39th International Conference on Machine Learning (ICML). 2022. (arXiv:2203.04955)
12. **[hansen2022modem]** Nicklas Hansen, Yixin Lin, Hao Su, et al. MoDem: Accelerating Visual Model-Based Reinforcement Learning with Demonstrations[C] // International Conference on Learning Representations (ICLR). 2023. (arXiv:2212.05698)
13. **[feng2023fowm]** Yunhai Feng, Nicklas Hansen, Ziyan Xiong, et al. Finetuning Offline World Models in the Real World[C] // Conference on Robot Learning (CoRL). 2023. (arXiv:2310.16029)
14. **[hansen2024tdmpc2]** Nicklas Hansen, Hao Su, Xiaolong Wang. TD-MPC2: Scalable, Robust World Models for Continuous Control[C] // International Conference on Learning Representations (ICLR). 2024. (arXiv:2310.16828)
15. **[lin2025tdmpc2constraint]** Haotian Lin, Pengcheng Wang, Jeff Schneider, et al. TD-M(PC)$^2$: Improving Temporal Difference MPC Through Policy Constraint[EB/OL]. arXiv:2502.03550, 2025.
16. **[wang2025bmpc]** Yuhang Wang, Hanwei Guo, Sizhe Wang, et al. Bootstrapped Model Predictive Control[C] // International Conference on Learning Representations (ICLR). 2025. (arXiv:2503.18871)
17. **[nguyen2025doublyaware]** Khang Nguyen, An T. Le, Jan Peters, et al. DoublyAware: Dual Planning and Policy Awareness for Temporal Difference Learning in Humanoid Locomotion[EB/OL]. arXiv:2506.12095, 2025.
18. **[hansen2025newt]** Nicklas Hansen, Hao Su, Xiaolong Wang. Learning Massively Multitask World Models for Continuous Control[EB/OL]. arXiv:2511.19584, 2025.
19. **[evers2026efficienttdmpc]** Thomas Evers, Cristian Meo, Wendelin Bohmer, et al. EfficientTDMPC: Improved MPC Objectives for Sample-Efficient Continuous Control[EB/OL]. arXiv:2605.16692, 2026.
20. **[yu2020mopo]** Tianhe Yu, Garrett Thomas, Lantao Yu, et al. MOPO: Model-based Offline Policy Optimization[C] // Advances in Neural Information Processing Systems (NeurIPS). 2020. (arXiv:2005.13239)
21. **[chen2021redq]** Xinyue Chen, Che Wang, Zijian Zhou, et al. Randomized Ensembled Double Q-Learning: Learning Fast Without a Model[C] // International Conference on Learning Representations (ICLR). 2021. (arXiv:2101.05982)
22. **[oquab2023dinov2]** Maxime Oquab, Timothée Darcet, Théo Moutakanni, et al. DINOv2: Learning Robust Visual Features without Supervision[EB/OL]. arXiv:2304.07193, 2023.
23. **[assran2023ijepa]** Mahmoud Assran, Quentin Duval, Ishan Misra, et al. Self-Supervised Learning from Images with a Joint-Embedding Predictive Architecture[C] // Proceedings of the IEEE/CVF International Conference on Computer Vision (ICCV). 2023. (arXiv:2301.08243)
24. **[bardes2024vjepa]** Adrien Bardes, Quentin Garrido, Jean Ponce, et al. Revisiting Feature Prediction for Learning Visual Representations from Video[EB/OL]. arXiv:2404.08471, 2024.
25. **[zhou2025dinowm]** Gaoyue Zhou, Hengkai Pan, Yann LeCun, et al. DINO-WM: World Models on Pre-trained Visual Features enable Zero-shot Planning[C] // Proceedings of the 42nd International Conference on Machine Learning (ICML). 2025. (arXiv:2411.04983)
26. **[assran2025vjepa2]** Mido Assran, Adrien Bardes, David Fan, et al. V-JEPA 2: Self-Supervised Video Models Enable Understanding, Prediction and Planning[EB/OL]. arXiv:2506.09985, 2025.
27. **[murlabadia2026vjepa21]** Lorenzo Mur-Labadia, Matthew Muckley, Amir Bar, et al. V-JEPA 2.1: Unlocking Dense Features in Video Self-Supervised Learning[EB/OL]. arXiv:2603.14482, 2026.
28. **[du2023unipi]** Yilun Du, Mengjiao Yang, Bo Dai, et al. Learning Universal Policies via Text-Guided Video Generation[C] // Advances in Neural Information Processing Systems (NeurIPS). 2023. (arXiv:2302.00111)
29. **[yang2023unisim]** Sherry Yang, Yilun Du, Kamyar Ghasemipour, et al. Learning Interactive Real-World Simulators[C] // International Conference on Learning Representations (ICLR). 2024. (arXiv:2310.06114)
30. **[ko2023avdc]** Po-Chen Ko, Jiayuan Mao, Yilun Du, et al. Learning to Act from Actionless Videos through Dense Correspondences[C] // International Conference on Learning Representations (ICLR). 2024. (arXiv:2310.08576)
31. **[zhou2024robodreamer]** Siyuan Zhou, Yilun Du, Jiaben Chen, et al. RoboDreamer: Learning Compositional World Models for Robot Imagination[C] // Proceedings of the 41st International Conference on Machine Learning (ICML). 2024. (arXiv:2404.12377)
32. **[zhu2025irasim]** Fangqi Zhu, Hongtao Wu, Song Guo, et al. IRASim: A Fine-Grained World Model for Robot Manipulation[C] // Proceedings of the IEEE/CVF International Conference on Computer Vision (ICCV). 2025. (arXiv:2406.14540)
33. **[nvidia2025cosmos]** NVIDIA, Niket Agarwal, et al. Cosmos World Foundation Model Platform for Physical AI[EB/OL]. arXiv:2501.03575, 2025.
34. **[huang2025enerverse]** Siyuan Huang, Liliang Chen, Pengfei Zhou, et al. EnerVerse: Envisioning Embodied Future Space for Robotics Manipulation[C] // Advances in Neural Information Processing Systems (NeurIPS). 2025. (arXiv:2501.01895)
35. **[jang2025dreamgen]** Joel Jang, Seonghyeon Ye, Zongyu Lin, et al. DreamGen: Unlocking Generalization in Robot Learning through Video World Models[EB/OL]. arXiv:2505.12705, 2025.
36. **[zhang2025dreamvla]** Wenyao Zhang, Hongsi Liu, Zekun Qi, et al. DreamVLA: A Vision-Language-Action Model Dreamed with Comprehensive World Knowledge[EB/OL]. arXiv:2507.04447, 2025.
37. **[li2025worldeval]** Yaxuan Li, Yichen Zhu, Junjie Wen, et al. WorldEval: World Model as Real-World Robot Policies Evaluator[EB/OL]. arXiv:2505.19017, 2025.
38. **[jiang2026robowmbench]** Feng Jiang, Yang Chen, Kyle Xu, et al. RoboWM-Bench: A Benchmark for Evaluating World Models in Robotic Manipulation[EB/OL]. arXiv:2604.19092, 2026.
39. **[finn2017visualforesight]** Chelsea Finn, Sergey Levine. Deep Visual Foresight for Planning Robot Motion[C] // 2017 IEEE International Conference on Robotics and Automation (ICRA). 2017. (arXiv:1610.00696)
40. **[wu2022daydreamer]** Philipp Wu, Alejandro Escontrela, Danijar Hafner, et al. DayDreamer: World Models for Physical Robot Learning[C] // Conference on Robot Learning (CoRL). 2022. (arXiv:2206.14176)
41. **[todorov2012mujoco]** Emanuel Todorov, Tom Erez, Yuval Tassa. MuJoCo: A physics engine for model-based control[C] // 2012 IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS). 2012: 5026-5033. (DOI:10.1109/IROS.2012.6386109)
42. **[tassa2018dmcontrol]** Yuval Tassa, Yotam Doron, Alistair Muldal, et al. DeepMind Control Suite[EB/OL]. arXiv:1801.00690, 2018.
43. **[james2019rlbench]** Stephen James, Zicong Ma, David Rovick Arrojo, et al. RLBench: The Robot Learning Benchmark & Learning Environment[EB/OL]. arXiv:1909.12271, 2019.
44. **[yu2019metaworld]** Tianhe Yu, Deirdre Quillen, Zhanpeng He, et al. Meta-World: A Benchmark and Evaluation for Multi-Task and Meta Reinforcement Learning[C] // Conference on Robot Learning (CoRL). 2019. (arXiv:1910.10897)
45. **[mclean2025metaworldplus]** Reginald McLean, Evangelos Chatzaroulas, Luc McCutcheon, et al. Meta-World+: An Improved, Standardized, RL Benchmark[C] // Advances in Neural Information Processing Systems (NeurIPS), Datasets and Benchmarks Track. 2025. (arXiv:2505.11289)
46. **[zhu2020robosuite]** Yuke Zhu, Josiah Wong, Ajay Mandlekar, et al. robosuite: A Modular Simulation Framework and Benchmark for Robot Learning[EB/OL]. arXiv:2009.12293, 2020.
47. **[gu2023maniskill2]** Jiayuan Gu, Fanbo Xiang, Xuanlin Li, et al. ManiSkill2: A Unified Benchmark for Generalizable Manipulation Skills[C] // International Conference on Learning Representations (ICLR). 2023. (arXiv:2302.04659)
48. **[tao2024maniskill3]** Stone Tao, Fanbo Xiang, Arth Shukla, et al. ManiSkill3: GPU Parallelized Robotics Simulation and Rendering for Generalizable Embodied AI[EB/OL]. arXiv:2410.00425, 2024.
49. **[liu2023libero]** Bo Liu, Yifeng Zhu, Chongkai Gao, et al. LIBERO: Benchmarking Knowledge Transfer for Lifelong Robot Learning[C] // Advances in Neural Information Processing Systems (NeurIPS). 2023. (arXiv:2306.03310)
50. **[fei2025liberopus]** Senyu Fei, Siyin Wang, Junhao Shi, et al. LIBERO-Plus: In-depth Robustness Analysis of Vision-Language-Action Models[EB/OL]. arXiv:2510.13626, 2025.
51. **[chen2025robotwin2]** Tianxing Chen, Zanxin Chen, Baijun Chen, et al. RoboTwin 2.0: A Scalable Data Generator and Benchmark with Strong Domain Randomization for Robust Bimanual Robotic Manipulation[EB/OL]. arXiv:2506.18088, 2025.
52. **[chi2023diffusionpolicy]** Cheng Chi, Zhenjia Xu, Siyuan Feng, et al. Diffusion Policy: Visuomotor Policy Learning via Action Diffusion[C] // Robotics: Science and Systems (RSS). 2023. (arXiv:2303.04137)
53. **[li2025embodiedwmsurvey]** Xinqing Li, Xin He, Le Zhang, et al. A Comprehensive Survey on World Models for Embodied AI[EB/OL]. arXiv:2510.16732, 2025.
54. **[zhang2025maniwmsurvey]** Peng-Fei Zhang, Ying Cheng, Xiaofan Sun, et al. A Step Toward World Models: A Survey on Robotic Manipulation[EB/OL]. arXiv:2511.02097, 2025.
55. **[hou2026robotwmsurvey]** Bohan Hou, Gen Li, Jindou Jia, et al. World Model for Robot Learning: A Comprehensive Survey[EB/OL]. arXiv:2605.00080, 2026.
