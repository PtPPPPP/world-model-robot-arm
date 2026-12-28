# 精读笔记：TD-MPC2（可扩展、鲁棒的连续控制隐空间世界模型）

## 1. 论文基本信息（已核实）

- **标题**：*TD-MPC2: Scalable, Robust World Models for Continuous Control*
- **作者**：Nicklas Hansen, Hao Su, Xiaolong Wang
- **发表**：ICLR 2024（Spotlight Poster）
- **论文链接**：<https://arxiv.org/abs/2310.16828>
- **官方代码**：<https://github.com/nicklashansen/tdmpc2>
- **本地核对版本**：`src/tdmpc2/`（commit `332f19e4aba4bffe2dc736f45ea7f7bdc585903a`）
- **核心定位**：面向连续控制（含机械臂操作）的**无解码器（Decoder-free）隐空间世界模型 + 测试时局部轨迹优化（MPPI）**强基线；在本课题中已选定为主攻复现与改进基线（方向 B）。

---

## 2. 核心动机与方法贡献

TD-MPC2 在无需像素重构（pixel reconstruction）的前提下，联合学习紧致潜空间内的动力学、奖励、终止条件、价值集合与策略先验，在决策时通过结合策略先验的 MPPI（Model Predictive Path Integral）进行短期潜空间滚动规划。论文报告的核心工程与建模结论包括：

1. **单一超参集跨领域扩展**：在 4 个连续控制基准（DMControl、Meta-World、ManiSkill2、MyoSuite）共 **104 个任务**上使用统一的超参数配置完成评估。
2. **多任务模型缩放**：通过可学习任务嵌入与动作维度掩码（action masking），将单一多任务世界模型扩展至 **317M 参数**、同时覆盖 **80 个跨本体与跨动作空间任务**（对应仓库 `common/__init__.py` 中的 `MODEL_SIZE[317]` 与 `TASK_SET['mt80']`）。
3. **无解码器稳定性设计**：通过 **SimNorm** 约束隐状态几何结构，结合 **symlog two-hot 离散分布回归**稳定奖励与价值预测，避免传统像素重建浪费模型容量或潜空间坍缩。

---

## 3. 五组件隐空间世界模型与关键公式

> 本节公式与超参默认取值均逐行核对自 `src/tdmpc2/tdmpc2/` 源码。

### 3.1 世界模型五组件（外加可选终止头与多任务嵌入）

| 组件 | 数学表示 | 源码位置 | 实现细节 |
| --- | --- | --- | --- |
| **编码器（Encoder）** | $z_t = h(o_t, e)$ | `common/world_model.py:25, 105-114`<br>`common/layers.py:136-164` | `state` 观测使用 `mlp`（默认 2 层、`enc_dim=256`、`latent_dim=512`）；`rgb` 观测使用 `ShiftAug` + `PixelPreprocess` + 4 层 CNN（硬编码假设 $64\times 64$，见 `layers.py:141`）；末端均接 `SimNorm` |
| **潜在动力学（Dynamics）** | $\hat{z}_{t+1} = d(z_t, a_t, e)$ | `common/world_model.py:26, 116-123` | 拼接 $[z_t, a_t]$（多任务再拼 $e$）经 2 层 `mlp_dim=512` 的 `NormedLinear(LayerNorm + Mish)`，输出过 `SimNorm` |
| **奖励预测器（Reward）** | $\hat{r}_t = R(z_t, a_t, e)$ | `common/world_model.py:27, 125-132` | 输出 `num_bins=101` 维 logits，最后一层权重初始化为 0（`world_model.py:32`） |
| **终端 Q 集合（Q-functions）** | $\hat{q}_{i} = Q_i(z_t, a_t, e)$ | `common/world_model.py:30, 188-218`<br>`common/layers.py:8-33` | 由 `num_q=5` 个独立 MLP 组成的向量化 `Ensemble`（基于 `torch.vmap`），首层可选 `dropout=0.01`，输出 `num_bins=101` logits，最后一层权重零初始化；额外维护 `_target_Qs`（Polyak 软更新 `tau=0.01`）与 `_detach_Qs` |
| **策略先验（Policy Prior）** | $\hat{a}_t \sim \pi(\cdot \mid z_t, e)$ | `common/world_model.py:29, 146-186` | 输出高斯均值与对数标准差（经 `tanh` 映射到 $[\text{log\_std\_min}, \text{log\_std\_max}]=[-10, 2]$），重参数化后经 `tanh` 压缩（`math.squash`） |
| **终止预测器（可选）** | $\hat{d}_t = \sigma(T(z_t, e))$ | `common/world_model.py:28, 134-143` | 仅在 `cfg.episodic=true` 时创建；Meta-World 固定时域任务默认 `episodic=false` |
| **任务嵌入与掩码（多任务）** | $e = E_{\text{task}}(\text{id})$ | `common/world_model.py:20-24, 90-103` | `nn.Embedding(len(tasks), task_dim, max_norm=1)` 与 `_action_masks` 屏蔽填充动作维 |

### 3.2 SimNorm（单纯形归一化）

借鉴 Lavoie et al. 的 Simplicial Embeddings（*Simplicial Embeddings in Self-Supervised Learning and Downstream Classification*, ICLR 2023, [arXiv:2204.00616](https://arxiv.org/abs/2204.00616)），`common/layers.py:74-91` 将潜在向量 $x \in \mathbb{R}^{D}$ 划分为 $L = D / V$ 个维度为 $V = \text{simnorm\_dim}$ 的子向量（默认 $D=512, V=8 \Rightarrow L=64$），并对每个子向量独立施加 softmax：

$$
\operatorname{SimNorm}(x)_l = \operatorname{softmax}\bigl(x_{(l-1)V+1 : lV}\bigr) \in \Delta^{V-1}, \quad l = 1, \dots, L
$$

- **作用**：将隐空间约束到 $L$ 个概率单纯形的乘积流形上，天然诱导组稀疏性（group sparsity）与有界范数，抑制自回归展开中的隐向量幅值爆炸与表征塌缩。
- **注意**：由于每个分组都是严格和为 1 的概率分布，这直接启发了后文 `td-mpc2-improvements.md` 中关于单纯形几何一致性损失（KL / 对称 KL）的设计。

### 3.3 symlog / symexp 与 Two-Hot 分布回归

为消除不同任务间奖励与回报量纲差异，`common/math.py:42-83` 借鉴 DreamerV3（注释明确标注改编自 `danijar/dreamerv3`）实现对称对数变换及软双热离散回归：

$$
\operatorname{symlog}(x) = \operatorname{sign}(x)\ln(1 + |x|), \qquad \operatorname{symexp}(x) = \operatorname{sign}(x)\bigl(\exp(|x|) - 1\bigr)
$$

给定等距桶中心 $b_0, \dots, b_{B-1} \in [v_{\min}, v_{\max}]$（默认 `num_bins=101`, `vmin=-10`, `vmax=10`, `bin_size=0.2`），标量目标 $y$ 经裁剪 $y_c = \operatorname{clip}(\operatorname{symlog}(y), v_{\min}, v_{\max})$ 后映射为软双热分布 $p^{\text{two-hot}}(y)$：

$$
k = \left\lfloor \frac{y_c - v_{\min}}{\Delta b} \right\rfloor, \quad \delta = \frac{y_c - v_{\min}}{\Delta b} - k
$$

在索引 $k$ 与 $(k+1) \bmod B$ 处分别赋予概率 $1-\delta$ 与 $\delta$（`math.py:69-70`；注：当 $y_c = v_{\max}$ 时 $\delta=0$，因此取模后的索引权重为 0，属边界安全技巧）。

训练时最小化软交叉熵损失（`math.py:5-9`）：

$$
\mathcal{L}_{\text{soft\_ce}}(\ell, y) = -\sum_{j=0}^{B-1} p^{\text{two-hot}}_j(y)\,\log\operatorname{softmax}(\ell)_j
$$

推理时由 `two_hot_inv`（`math.py:74-83`）还原标量期望：

$$
\hat{y} = \operatorname{symexp}\!\left(\sum_{j=0}^{B-1} \operatorname{softmax}(\ell)_j \, b_j\right)
$$

### 3.4 训练目标函数

在 `tdmpc2.py:259-316` 中，从经验池采样长度为 $H+1$（默认 `horizon=3`）的轨迹切片 $(o_{0:H}, a_{0:H-1}, r_{0:H-1}, d_{0:H-1})$，计算目标隐状态 $\bar{z}_{t+1} = \operatorname{sg}(h(o_{t+1}, e))$ 与 TD-target：

$$
y^{\text{TD}}_t = r_t + \gamma (1 - d_t) \min_{i \in \mathcal{I}_2} Q^{\text{target}}_i(\bar{z}_{t+1}, a'_{t+1}, e), \qquad a'_{t+1} \sim \pi(\cdot \mid \bar{z}_{t+1}, e)
$$

其中 $\mathcal{I}_2$ 为从 $\{1,\dots,\text{num\_q}\}$ 中**随机无放回抽取的 2 个索引**（`world_model.py:214-217`）。

从 $\hat{z}_0 = h(o_0, e)$ 出发自回归展开 $H$ 步 $\hat{z}_{t+1} = d(\hat{z}_t, a_t, e)$，以指数衰减系数 $\rho^t$（默认 `rho=0.5`）加权联合优化：

$$
\mathcal{L}_{\text{WM}} = c_{\text{cons}}\underbrace{\frac{1}{H}\sum_{t=0}^{H-1}\rho^t \|\hat{z}_{t+1} - \bar{z}_{t+1}\|_2^2}_{\text{consistency\_loss}}
+ c_{\text{rew}}\underbrace{\frac{1}{H}\sum_{t=0}^{H-1}\rho^t \mathcal{L}_{\text{soft\_ce}}(\hat{r}_t, r_t)}_{\text{reward\_loss}}
+ c_{\text{val}}\underbrace{\frac{1}{H\cdot K}\sum_{t=0}^{H-1}\sum_{k=1}^{K}\rho^t \mathcal{L}_{\text{soft\_ce}}(\hat{q}_{t,k}, y^{\text{TD}}_t)}_{\text{value\_loss}}
+ c_{\text{term}}\mathcal{L}_{\text{term}}
$$

默认权重（`config.yaml:17-21`）：$c_{\text{cons}}=20$、$c_{\text{rew}}=0.1$、$c_{\text{val}}=0.1$、$c_{\text{term}}=1$（仅 episodic 模式启用 BCE）、$\rho=0.5$。值得注意的工程细节包括：
- 编码器单独使用缩放学习率 `lr * enc_lr_scale`（`3e-4 * 0.3 = 9e-5`，`tdmpc2.py:23`）；
- 策略先验损失在截断梯度后的 `zs.detach()` 上独立反向传播（`tdmpc2.py:208-239, 313`），并通过 `RunningScale`（`common/scale.py`，5%–95% 分位距 EMA，下限 1.0）归一化 Q 值，加熵正则 `entropy_coef=1e-4`；
- 折扣因子由启发式公式计算（`tdmpc2.py:69-70`）：$\gamma = \operatorname{clip}\!\bigl((L/5 - 1)/(L/5),\, 0.95,\, 0.995\bigr)$。对于 Meta-World（`max_episode_steps=100`），$\gamma = \operatorname{clip}(0.95, 0.95, 0.995) = 0.95$。

### 3.5 MPPI + 策略先验测试时规划

在 `tdmpc2.py:138-206` 中，给定当前观测 $o_t$，先编码 $z_0 = h(o_t, e)$：

1. **策略先验轨迹**：用 $\pi$ 与 $d$ 前向展开 $N_\pi = 24$ 条长度为 $H=3$ 的先验轨迹。
2. **高斯采样轨迹**：在 $I=6$ 次迭代中，从 $\mathcal{N}(\mu, \sigma^2)$ 采样 $N - N_\pi = 488$ 条动作序列并裁剪到 $[-1, 1]$，与 $N_\pi$ 条策略轨迹拼接成总计 $N=512$ 条候选序列。若 `t0=False`，则用上一时间步结果热启动 $\mu_{0:H-2} \leftarrow \mu^{\text{prev}}_{1:H-1}$。
3. **潜空间价值估计**（`tdmpc2.py:123-136`）：
   $$
   \hat{V}(\tau) = \sum_{t=0}^{H-1}\gamma^t (1 - \hat{d}_t) \hat{r}_t + \gamma^H (1 - \hat{d}_H)\,\operatorname{avg}_{i\in\mathcal{I}_2} Q_i(\hat{z}_H, \pi(\hat{z}_H))
   $$
4. **精英加权更新（无动量简化版）**：取价值最高的 $M=64$ 条精英轨迹，按温度 $\tau=0.5$ 计算 softmax 权重 $w_m = \frac{\exp(\tau(V_m - V_{\max}))}{\sum_j \exp(\tau(V_j - V_{\max}))}$，直接更新 $\mu, \sigma$（将 $\sigma$ 裁剪至 $[0.05, 2.0]$）。
5. **动作执行**：通过 `math.gumbel_softmax_sample` 按权重 $w$ 抽选一条精英轨迹，取其首步动作 $a_0$；非评测模式叠加探索噪声 $\sigma_0 \odot \epsilon$，最后裁剪至 $[-1, 1]$。

---

## 4. 源码模块逐一映射表（`src/tdmpc2/tdmpc2/`）

| 论文概念 / 流程 | 对应文件 | 关键类 / 函数与行号 |
| --- | --- | --- |
| 超参数与默认配置 | `config.yaml` | 全局超参（`horizon=3`, `num_samples=512`, `num_q=5`, `simnorm_dim=8`, `num_bins=101`） |
| 模型尺寸与任务集 | `common/__init__.py` | `MODEL_SIZE` (`1M/5M/19M/48M/317M`), `TASK_SET` (`mt30/mt80`) |
| 隐空间世界模型主体 | `common/world_model.py` | `WorldModel`（`encode`, `next`, `reward`, `termination`, `pi`, `Q`, `soft_update_target_Q`） |
| SimNorm / MLP / CNN / Ensemble | `common/layers.py` | `Ensemble` (L8-33), `ShiftAug` (L36-59), `SimNorm` (L74-91), `NormedLinear` (L94-118), `mlp` (L121-133), `conv` (L136-150), `enc` (L153-164) |
| symlog / two-hot / soft_ce / Gumbel | `common/math.py` | `soft_ce` (L5-9), `symlog` (L42-47), `symexp` (L50-55), `two_hot` (L58-71), `two_hot_inv` (L74-83), `gumbel_softmax_sample` (L86-94) |
| Q 值自适应缩放 | `common/scale.py` | `RunningScale`（5%–95% 分位距 EMA） |
| 训练、TD 目标、规划 | `tdmpc2.py` | `TDMPC2`（`act`, `_estimate_value`, `_plan`, `update_pi`, `_td_target`, `_update`, `update`） |
| 在线经验池 | `common/buffer.py` | `Buffer`（基于 `torchrl` 的 `SliceSampler`，按 `horizon+1` 切片） |
| 单任务在线训练循环 | `trainer/online_trainer.py` | `OnlineTrainer`（`train`, `eval`, 收集 `seed_steps` 后预训练再每步 1 次更新） |
| Meta-World 环境封装 | `envs/metaworld.py` | `MetaWorldWrapper`, `make_env`（上游为 v2，本仓库将适配为 `metaworld==3.1.2` v3） |

---

## 5. 在机械臂接触/稀疏操作任务中的已知局限（改进切入点）

1. **规划期丢弃 Q 集成不确定性信息**：`WorldModel` 已通过 `vmap` 同时算出全部 5 个 Q 网络的预测分布，但 `_estimate_value`（`tdmpc2.py:136`）调用 `return_type='avg'` 仅随机抽取 2 个求均值，未利用集成方差抑制高风险接触状态上的乐观高估（易导致空抓、撞偏或精英轨迹被幻觉高值劫持）。
2. **欧氏 MSE 未尊重 SimNorm 单纯形几何且无显式差分约束**：`_update`（`tdmpc2.py:275`）对两个概率单纯形向量直接计算 MSE，在稀疏激活（概率接近 0/1）时梯度变弱，对接触突变引起的局部子空间跃迁不够敏感，且缺乏显式的状态变化量 $\Delta z_t = z_{t+1}-z_t$ 一致性约束。
3. **短视界依赖与远步梯度衰减**：默认 `horizon=3`、`rho=0.5`（第 3 步权重仅为 `0.25`），面对需要多阶段协同的操作任务（如靠近把手→抓持→拉开门），规划高度依赖终端 Q 函数精度。
4. **纯状态输入与视觉扩展边界**：上游 `envs/metaworld.py:47` 断言 `cfg.obs == 'state'`（39 维位姿与目标向量），不含视觉自遮挡与背景扰动建模；若切换 `rgb` 模态，默认 `conv` 仅支持 `64x64` 像素输入。
5. **稀疏奖励与早期探索困难**：若初期缺乏有效奖励梯度，策略先验和 Q 集合无法引导 MPPI 快速定位接触区域（与有演示冷启动的方案形成对比）。

---

## 6. 与本课题的关联

- 支撑论文第 2 章（无解码器隐空间世界模型综述）与第 3 章（基线方法形式化与源码实现）。
- 为 [td-mpc2-improvements.md](td-mpc2-improvements.md) 中提出的 **不确定性感知悲观 MPPI** 与 **单纯形几何感知多步动力学一致性** 两个改进点提供精确的源码级依据。
