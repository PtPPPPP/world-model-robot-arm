# 精读笔记：DINO-WM（基于冻结预训练视觉特征的无解码器世界模型）

## 1. 论文基本信息（已核实）

- **标题**：*DINO-WM: World Models on Pre-trained Visual Features enable Zero-shot Planning*
- **作者**：Gaoyue Zhou, Hengkai Pan, Yann LeCun, Lerrel Pinto
- **发表**：ICML 2025（Proceedings of the 42nd International Conference on Machine Learning）
- **论文链接**：<https://arxiv.org/abs/2411.04983>
- **官方代码**：<https://github.com/gaoyuezhou/dino_wm>
- **核心定位**：面向目标图像驱动零样本规划的**冻结视觉表征 + 无解码器 ViT 动力学世界模型**（本课题前期评估的方向 A，现作为重要范式对比对象）。

---

## 2. 核心思想与架构解析

DINO-WM 的核心假设是：**大规模自监督视觉预训练模型（如 DINOv2）已经具备丰富的空间几何、物体边界与语义对应关系，因此世界模型无需再从零学习视觉编码器，更无需通过像素解码器重建背景纹理。**

### 2.1 三模块组成

1. **冻结视觉编码器（Frozen DINOv2 Encoder）**：
   - 将每一帧 RGB 观测 $o_t$ 编码为空间稠密 patch token 序列 $z_t = E_{\text{DINO}}(o_t) \in \mathbb{R}^{N_p \times D_p}$（例如使用冻结的 DINOv2 ViT-S/14 提取空间 patch 特征），训练全程**不微调**视觉骨干。
   - 保留空间 patch 结构（而非压缩为单一全局 CLS 向量）对操作任务至关重要，因为物体的精确相对位置与姿态体现在局部 patch 排布之中。
2. **可选本体感知与动作条件输入**：
   - 将动作 $a_t$ 以及可选的机器人本体感知状态 $p_t$（proprioception）通过轻量 MLP 编码后融入预测器条件（论文与官方实现探讨了拼接与条件注入等方式），补足纯图像对末端位姿/接触状态的描述。
3. **因果 ViT 动力学预测器（Causal ViT Predictor）**：
   - 在长度为 $k$（例如历史帧窗 `num_hist=3`）的历史 patch 特征与动作序列上，采用**帧级因果注意力掩码（causal attention mask）**自回归预测下一时刻的 patch 特征 $\hat{z}_{t+1}$，使模型能够隐式捕捉速度、动量等二阶物理状态，同时避免未来信息泄漏。

### 2.2 训练目标：纯特征空间 Teacher-Forcing MSE

与 DreamerV3 的像素重建 + KL 散度不同，DINO-WM 直接在离线轨迹数据集上最小化预测 patch 特征与冻结编码器抽取的真实 patch 特征之间的均方误差（MSE）：

$$
\mathcal{L}_{\text{DINO-WM}} = \bigl\|\hat{z}_{t+1} - z_{t+1}\bigr\|_2^2, \qquad z_{t+1} = E_{\text{DINO}}(o_{t+1})
$$

- **无需奖励标注**：模型完全与具体任务奖励解耦（task-agnostic），可利用多样化离线/探索轨迹训练。
- **不会发生表征坍缩**：因为目标表征 $z_{t+1}$ 来自**冻结**的 DINOv2，而非联合训练的在线编码器，不需要 SimNorm、Stop-Gradient 复杂平衡或像素解码器来维持表征非退化。

### 2.3 测试时零样本规划：CEM 目标图代价优化

在推理阶段，给定初始观测 $o_0$ 与**目标图像 $o_g$**（编码为 $z_g = E_{\text{DINO}}(o_g)$），使用交叉熵方法（CEM, Cross-Entropy Method）在动作序列空间反复采样、调用 ViT 预测器展开至目标时刻 $T$，并以潜空间特征距离作为规划代价：

$$
\mathcal{C}(a_{0:T-1}) = \bigl\|\hat{z}_T - z_g\bigr\|_2^2
$$

通过 MPC 滚动执行最优动作序列首段，从而在没有奖励函数与策略网络的情况下实现**零样本目标达成（zero-shot goal reaching）**。

---

## 3. 与 TD-MPC2 及重建式世界模型的范式对比

| 对比维度 | 重建式 WM（DreamerV3） | 冻结表征 WM（DINO-WM） | 判别/价值隐空间 WM（TD-MPC2） |
| --- | --- | --- | --- |
| **编码器训练** | 端到端联合训练（受重建损失监督） | **完全冻结**（DINOv2） | 端到端联合训练（受动力学/奖励/价值损失监督） |
| **像素解码器** | 有（CNN/ViT 解码器） | **无**（Decoder-free） | **无**（Decoder-free） |
| **动力学骨干** | RSSM（GRU + 离散随机隐变量） | Causal ViT（patch token 序列） | MLP + SimNorm（紧致向量） |
| **任务信号 / 驱动** | 奖励预测 + 想象空间 Actor-Critic | **无奖励**，目标图像驱动 | 奖励 + 终端 Q 集合 + 策略先验 |
| **规划 / 决策方式** | 策略网络前馈执行（无测试时搜索） | 测试时 CEM（高耗时但零样本） | 测试时 MPPI + 策略先验（快且强） |
| **主要数据形态** | 在线交互为主 | 离线轨迹数据集为主 | 在线交互为主（亦支持离线多任务） |
| **视觉干扰鲁棒性** | 易浪费容量拟合背景与光照纹理 | 强（继承 DINOv2 语义不变性） | 纯 state 无视觉干扰；纯 rgb 依赖 CNN+`ShiftAug` |

---

## 4. 为何本课题以 TD-MPC2 为主基线、DINO-WM 为范式对比？

结合本机实测环境（见 `experiments/env-info.md`）：

1. **硬件与磁盘约束匹配**：本机为 `RTX 5060 Laptop 8 GB VRAM`、根分区最新实测剩余约 `53G`（初测搭环境后为 `56G`）。TD-MPC2 在线 RL 无需下载数十 GB 离线轨迹数据集，显存与磁盘压力显著小于 DINO-WM（后者依赖从 OSF 下载离线数据集）。
2. **3D 机械臂环境开箱适配度**：`gaoyuezhou/dino_wm` 官方 `env/` 主要覆盖 `pointmaze`、`pusht`（2D）、`wall`、`deformable_env`（需旧版 PyFleX Docker），且官方环境停留在 Python 3.9，缺少现代 MuJoCo 3D 机械臂操作套件；而 `nicklashansen/tdmpc2` 已更新至 Python 3.11 + `torch==2.7.1`，并可直接配合现代 `metaworld` v3 开展 3D 机械臂到达/开关门/推拉/抓取操作实验。
3. **消融清晰度与闭环速度**：TD-MPC2 的单步规划延迟远低于在 patch token 序列上跑完整 ViT 自回归 + CEM 的耗时，可在单卡 8GB 上完成多 seed（$\ge 3$）主对比与模块消融实验。

---

## 5. 局限性与对本课题的启发

- **目标图像表达局限**：并非所有机械臂操作任务都易于提供单一“目标终帧图像”（例如连续动态任务或存在多解遮挡的装配任务）。
- **推理规划开销大**：ViT 对数百个空间 patch 逐帧自回归并嵌套 CEM 多轮采样，实时闭环控制频率明显受限。
- **纯 2D 视觉缺乏显式 3D 几何与接触先验**：在机械臂手眼/第三视角自遮挡阶段，2D patch 特征容易丢失精确深度与接触状态（这与 `docs/01-literature-survey.md` 指出的挑战一致）。
- **后续启发**：若后续时间与算力充裕，可在本课题的视觉扩展章节探讨将冻结视觉表征（如 DINOv2）替代 TD-MPC2 原生 `64x64` CNN 编码器，作为“表征范式迁移”的探索性对比。
