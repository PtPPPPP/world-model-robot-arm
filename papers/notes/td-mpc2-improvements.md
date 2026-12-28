# 面向 TD-MPC2 机械臂操作的聚焦改进方案与消融设计

> 设计原则：**严格基于 `src/tdmpc2/tdmpc2/` 真实源码（commit `332f19e4aba4bffe2dc736f45ea7f7bdc585903a`）**、**体量匹配本科毕业设计**、**适配 RTX 5060 Laptop 8 GB 单卡**、**两个改进点相互正交，支持独立消融与 2×2 组合验证**。  
> 事实边界说明：本文档为改进方案设计稿，**所有改进模块尚未编写代码、尚未产生任何实验指标**；预期收益均标注为假设，待基线跑通与消融实测后以 `experiments/` 原始日志为准。

---

## 0. 源码现状诊断：两个被浪费/忽视的关键点

通过对 `src/tdmpc2/tdmpc2/` 核心代码（`tdmpc2.py`、`common/world_model.py`、`common/layers.py`、`common/math.py`、`config.yaml`）的逐行审阅，发现两个在 Meta-World v3 接触/铰接机械臂操作中**低改动成本、高研究价值**的结构性缺口：

1. **规划期丢弃了已计算的 Q 集成不确定性**：`WorldModel._Qs`（`common/world_model.py:30`）维护 `num_q=5` 个向量化 Q 网络，通过 `torch.vmap` 一次前向同时计算全部 5 个值分布。但在 MPPI 价值评估 `_estimate_value`（`tdmpc2.py:136`）中，代码调用 `self.model.Q(z, action, task, return_type='avg')`，**只随机抽取 2 个 Q 网络取平均**（`world_model.py:214-218`），既白白丢弃了 3 个网络的信息，也没有利用集成离散度来惩罚接触未知/OOD 状态上的乐观高估。
2. **欧氏 MSE 未契合 SimNorm 单纯形几何且缺乏差分转移约束**：`WorldModel._encoder` 与 `_dynamics` 末端均使用 `SimNorm`（`common/layers.py:74-91`，默认将 512 维拆为 `L=64` 个 `V=8` 维概率单纯形）。但 `TDMPC2._update`（`tdmpc2.py:275`）对两个概率分布向量直接计算 `F.mse_loss(z, _next_z)`，当关键特征维度接近单纯形边界（0 或 1）时梯度趋于弱化，且没有显式约束状态变化量 $\Delta z_t = z_{t+1} - z_t$，在接触发生/断开与多步自回归展开时易出现表征滞后或漂移。

---

## 1. 改进方案一：不确定性感知悲观 MPPI 规划（Uncertainty-Aware MPPI）

### 1.1 动机与假设

在机械臂铰接体与接触操作（如 `mw-door-open`、`mw-drawer-open`、`mw-push`、`mw-pick-place`）中，夹爪刚接近物体表面或把手时状态空间分布稀疏，世界模型对部分未充分访问的 $(z_H, a_H)$ 容易产生**虚高且高方差的终端 Q 估计**。原版 MPPI 仅基于随机 2 个 Q 的均值筛选 top-64 精英轨迹，高方差幻觉轨迹可能被选中，导致空抓、滑脱或评估波动。

**研究假设**：在几乎不增加推理开销的前提下，聚合全部 $K=5$ 个 Q 网络并显式惩罚其认知不确定性（LCB，Lower Confidence Bound），能够抑制高风险幻觉轨迹进入精英集，提高评估稳定性和操作成功率。

### 1.2 数学公式

给定潜在展开终点 $(\hat{z}_H, \hat{a}_H)$（其中 $\hat{a}_H \sim \pi(\cdot \mid \hat{z}_H)$），对 `WorldModel._Qs` 全部 $K = \text{num\_q}$ 个网络（默认 $K=5$）通过 `two_hot_inv` 还原标量价值：

$$
\hat{Q}_k = \operatorname{two\_hot\_inv}\!\left(Q_k(\hat{z}_H, \hat{a}_H, e)\right), \qquad k = 1, \dots, K
$$

计算集成均值与总体标准差（作为认知不确定性代理）：

$$
\mu_Q = \frac{1}{K}\sum_{k=1}^{K} \hat{Q}_k, \qquad
\sigma_Q = \sqrt{\frac{1}{K}\sum_{k=1}^{K}\left(\hat{Q}_k - \mu_Q\right)^2 + \epsilon}
$$

构造不确定性感知的终端价值函数替代 `tdmpc2.py:136`：

$$
\hat{V}_{\text{UA}}(\tau) = \sum_{t=0}^{H-1}\gamma^t (1-\hat{d}_t)\hat{r}_t + \gamma^H (1-\hat{d}_H)\bigl(\mu_Q - \beta\,\sigma_Q\bigr)
$$

其中：
- $\beta = 0$：退化为全集成均值（5-Q Mean，消除随机双抽样方差）；
- $\beta > 0$：悲观规划（LCB，惩罚不确定轨迹，适用于评测与保守在线决策）；
- （可选对比）训练交互期取 $\beta_{\text{train}} < 0$（UCB 乐观探索）、评测期切换回 $\beta_{\text{eval}} \ge 0$（LCB 稳健执行）。

### 1.3 具体源码改动位置

改动极小（< 25 行代码），**无需重训即可在同一 checkpoint 上做零重训快速验证**，也可开启全流程在线训练对比：

1. **`src/tdmpc2/tdmpc2/common/world_model.py`** — `WorldModel.Q`（第 188–218 行）：
   - 断言允许列表扩展为 `{'min', 'avg', 'all', 'mean_std'}`；
   - 新增分支：当 `return_type == 'mean_std'` 时，直接对已算出的 `out` 执行 `Q_all = math.two_hot_inv(out, self.cfg)`，返回 `(Q_all.mean(0), Q_all.std(0, unbiased=False))`。
2. **`src/tdmpc2/tdmpc2/tdmpc2.py`** — `TDMPC2._estimate_value`（第 123–136 行）与 `_plan`（第 139–184 行）：
   - 透传 `eval_mode` 给 `_estimate_value`；
   - 若 `cfg.q_uncertainty_mode == 'none'`，保持原版 `return_type='avg'`；
   - 若为 `'all_mean'` / `'lcb'` / `'ucb_train_lcb_eval'`，调用 `return_type='mean_std'`，按当前模式系数计算 `q_mean - beta * q_std`。
3. **`src/tdmpc2/tdmpc2/config.yaml`**（第 33–42 行 planning 区域）：
   - 新增：`q_uncertainty_mode: none`、`q_uncertainty_beta_train: 0.0`、`q_uncertainty_beta_eval: 0.5`。

### 1.4 消融矩阵

| 组别 | 模式 | `beta_train` | `beta_eval` | 验证目的 |
| --- | --- | --- | --- | --- |
| A0（Baseline） | `none`（随机 2-Q `avg`） | — | — | 还原官方 TD-MPC2 |
| A1（5-Q Mean） | `all_mean` | `0.0` | `0.0` | 剥离“用全 5 个 Q”vs“随机抽 2 个 Q”的纯方差缩减收益 |
| A2（LCB 轻度） | `lcb` | `0.25` | `0.25` | 验证轻度不确定性惩罚效果 |
| A3（LCB 中度） | `lcb` | `0.5` | `0.5` | 主推默认悲观系数 |
| A4（LCB 强惩罚） | `lcb` | `1.0` | `1.0` | 探测过度保守拐点 |
| A5（UCB+LCB，可选） | `ucb_train_lcb_eval` | `-0.25` | `0.5` | 探索期鼓励接触、评测期稳健执行 |

> **快速预筛技巧**：先取基线 `baseline_mw_door_open` 的 `final.pt` 在不重训的情况下跑 A0–A4 评测（各 30–50 episodes），可直接观察规划端不确定性惩罚对成功率与方差的影响，并实测每步规划耗时增量。

### 1.5 预期收益与失败风险

- **预期收益**：显著降低同一策略在接触任务上的评估方差，提升铰接体/推动/抓取任务的成功率；因 `vmap` 原本已前向全部 5 个 Q，额外计算耗时几乎可忽略。
- **失败风险与应对**：
  1. 若 $\beta$ 过大导致**过度保守**（机械臂停在安全区不敢触碰物体）：通过 A2–A4 曲线定位最优区间，或在训练早期对 $\beta$ 加线性 warmup。
  2. 训练极早期 5 个 Q 尚未分化，集成方差信噪比偏低：可配合 A5 或记录 $\sigma_Q$ 随训练步数的演化曲线辅助诊断。
  3. 仅覆盖终端 Q 不确定性，未覆盖中间步奖励/动力学本身的不确定性（需由方案二补足）。

---

## 2. 改进方案二：单纯形几何感知的动力学一致性与差分转移正则（Simplicial Geometry-Aware Dynamics Consistency）

### 2.1 动机与假设

在 `src/tdmpc2/tdmpc2/common/layers.py:74-91` 中，`SimNorm` 将 512 维潜向量约束为 $L=64$ 个维度为 $V=8$ 的概率单纯形 $\Delta^{V-1}$ 的乘积。然而 `tdmpc2.py:275` 仅使用欧氏 MSE：

$$
\mathcal{L}_{\text{orig}} = \frac{1}{H}\sum_{t=0}^{H-1}\rho^t \bigl\|\hat{z}_{t+1} - \operatorname{sg}(\bar{z}_{t+1})\bigr\|_2^2
$$

存在两点结构不匹配：
1. **概率几何失配**：MSE 对概率分布靠近边界（0 或 1，即 SimNorm 鼓励的稀疏语义组）不敏感，无法有效区分“低概率关键状态从 $0.01$ 跃变至 $0.25$”与常规微扰。
2. **缺少差分转移（Delta Transition）显式监督**：机械臂操作中相邻帧大多数背景/静态状态维度变化极小，动力学模型若倾向“复制上一状态”也能获得较低 MSE；而在接触发生/物体开始运动瞬间，状态变化量 $\Delta z_t = z_{t+1} - z_t$ 的方向和幅值才是决定规划准确性的核心。

**研究假设**：在保留原版 MSE 兼容性的前提下，引入尊重 `SimNorm` 单纯形结构的 **分组 KL（或对称 KL）散度** 与 **潜空间差分转移一致性损失**，可以显著压低多步开环 rollout 漂移误差（$h = 1, 2, 3, 5, 10$），进而提升 MPPI 规划决策质量与复杂接触任务成功率。

### 2.2 数学公式

将预测潜状态 $\hat{z}_{t+1}$ 与 stop-grad 目标编码 $\bar{z}_{t+1} = \operatorname{sg}(h(o_{t+1}, e))$ 分别按 `simnorm_dim`（默认 $V=8$）重排为 $L = D / V$ 个概率单纯形（默认 $64 \times 8$），并做下界裁剪 $\tilde{p} = \operatorname{clip}(p, \epsilon, 1)$（归一化，$\epsilon=10^{-6}$）保证数值稳定。

1. **单纯形分组 KL 一致性**（提供正向 KL 与有界对称 KL 两个变体）：
   $$
   \mathcal{L}_{\text{KL}}^{(t)} = \frac{1}{L}\sum_{l=1}^{L} D_{\mathrm{KL}}\!\left(\bar{z}_{t+1}^{(l)} \;\Big\|\; \hat{z}_{t+1}^{(l)}\right), \qquad
   \mathcal{L}_{\text{SKL}}^{(t)} = \frac{1}{2L}\sum_{l=1}^{L}\Bigl[D_{\mathrm{KL}}\!\left(\bar{z}_{t+1}^{(l)} \;\|\; \hat{z}_{t+1}^{(l)}\right) + D_{\mathrm{KL}}\!\left(\hat{z}_{t+1}^{(l)} \;\|\; \bar{z}_{t+1}^{(l)}\right)\Bigr]
   $$

2. **差分转移（Delta / Velocity）一致性**：令 $\hat{z}_0 = \bar{z}_0 = h(o_0, e)$，约束每步预测增量与真实编码增量一致：
   $$
   \mathcal{L}_{\Delta}^{(t)} = \bigl\|(\hat{z}_{t+1} - \hat{z}_t) - \operatorname{sg}(\bar{z}_{t+1} - \bar{z}_t)\bigr\|_2^2
   $$
   （注：当 $t=0$ 时因 $\hat{z}_0 = \bar{z}_0$ 退化为 MSE；当 $t \ge 1$ 时强制自回归预测在每一步的演化方向与真实轨迹同步，抑制滞后平滑与误差累积。）

3. **联合动力学一致性损失**：
   $$
   \mathcal{L}_{\text{consistency}} = \frac{1}{H}\sum_{t=0}^{H-1}\rho^t \Bigl[\lambda_{\text{mse}}\|\hat{z}_{t+1} - \bar{z}_{t+1}\|_2^2 + \lambda_{\text{kl}}\mathcal{L}_{\text{(S)KL}}^{(t)} + \lambda_{\Delta}\mathcal{L}_{\Delta}^{(t)}\Bigr]
   $$
   当 $\lambda_{\text{mse}}=1, \lambda_{\text{kl}}=0, \lambda_{\Delta}=0$ 时，**严格退化为原版 TD-MPC2**。

> **可选附加结构消融（默认关闭，仅作余力扩展）**：在 `WorldModel.next`（`common/world_model.py:116-123`）引入对数空间残差动力学 $\hat{z}_{t+1} = \operatorname{SimNorm}\!\bigl(\alpha\log(z_t+\epsilon) + f_\theta(z_t, a_t)\bigr)$（等价于每个单纯形上的乘性门控更新 $\hat{z}_{t+1,i} \propto z_{t,i}^\alpha \exp(f_\theta(z_t,a_t)_i)$），保持严格处于同一对数概率空间中，避免直接将概率向量 $z_t$ 与无界 logits 相加的几何冲突。

### 2.3 具体源码改动位置

1. **`src/tdmpc2/tdmpc2/common/math.py`**（末尾新增，约 12 行）：
   - 新增 `simplicial_kl(pred, target, simnorm_dim, eps=1e-6, symmetric=False)`：重排为 `(..., L, V)`，safe clamp 后重新归一化，逐分组计算 KL / 对称 KL 并对分组求均值。
2. **`src/tdmpc2/tdmpc2/tdmpc2.py`** — `TDMPC2._update`（第 268–277 行与第 320–327 行）：
   - 记录上一步自回归状态 `prev_z = z` 与上一步真实目标编码 `prev_target_z = z.detach()`；
   - 在 `for t, (_action, _next_z)` 循环中按需累加 `consistency_mse`、`consistency_kl`、`consistency_delta`；
   - 将三项分项指标写入返回字典 `info`，便于绘制训练诊断曲线。
3. **`src/tdmpc2/tdmpc2/config.yaml`**（第 17–21 行训练超参区）：
   - 新增：`consistency_mse_coef: 1.0`、`consistency_kl_coef: 0.0`、`consistency_kl_symmetric: true`、`consistency_delta_coef: 0.0`（可选：`residual_dynamics: false`）。
4. **配套评测脚本（后续新建于 `src/` 外或 `src/tdmpc2/` 辅助脚本）**：
   - 离线采样若干测试轨迹，固定初始真实帧编码，开环展开 $h \in \{1, 2, 3, 5, 10\}$ 步，统计 MSE 与 Simplicial KL 随步长的误差累积曲线，形成定量支撑。

### 2.4 消融矩阵

| 组别 | `mse_coef` | `kl_coef`（模式） | `delta_coef` | 验证目的 |
| --- | --- | --- | --- | --- |
| B0（Baseline） | `1.0` | `0.0` | `0.0` | 还原官方 TD-MPC2 |
| B1（+KL 单向） | `1.0` | `c_kl`（`sym=false`） | `0.0` | 验证正向单纯形 KL 贡献 |
| B2（+SKL 对称） | `1.0` | `c_kl`（`sym=true`） | `0.0` | 对比对称 KL 的有界稳定性 |
| B3（+Delta only） | `1.0` | `0.0` | `c_delta` | 验证差分转移一致性单独贡献 |
| B4（SKL + Delta） | `1.0` | `c_kl`（`sym=true`） | `c_delta` | 完整几何感知一致性组合 |
| B5（可选：纯 KL 替代） | `0.0` | `c_kl`（`sym=true`） | `0.0` | 检验是否可完全替代欧氏 MSE |

> **超参量级校准提示**：因 `consistency_coef=20` 乘在总 `consistency_loss` 上，而单步单纯形 KL 的数值量级通常明显大于逐维均值 MSE（`F.mse_loss` 除去了 `latent_dim=512`），`c_kl` 建议先在单任务单 seed（如 `mw-door-open`）做小网格试探（如 `{0.005, 0.01, 0.05}`），确认 `consistency_kl * c_kl` 与 `consistency_mse` 量级相当后再锁定正式多 seed 矩阵。

### 2.5 预期收益与失败风险

- **预期收益**：多步开环 rollout（$h \ge 2$）潜空间漂移显著下降；在含明显状态切换的铰接体与接触操作任务上提高样本效率与最终成功率。
- **失败风险与应对**：
  1. **稀疏边界梯度尖峰**：KL 在概率趋近 0 处导数发散；通过 `eps=1e-6` 下界裁剪、优先使用对称 KL（或借鉴 DreamerV3 的 1% unimix 思路做平滑）以及现有的 `grad_clip_norm=20` 缓解。
  2. **量级失衡压制价值/奖励学习**：若总一致性权重过大，编码器可能退化为易预测的常值特征；通过记录 `consistency_mse`、`value_loss`、`reward_loss` 与开环 rollout 误差曲线同步监控。

---

## 3. 正交组合 2×2 总消融与推进建议

两个改进点完全正交（方案一作用于规划期 Q 集成聚合，方案二作用于训练期隐空间动力学监督），可构成极具说服力的本科毕设核心实验表：

| 实验编号 | 方案一（UA-MPPI） | 方案二（Simplicial Cons.） | 代表意义 | 种子要求 |
| --- | --- | --- | --- | --- |
| E0 | ✗ | ✗ | 官方 TD-MPC2 基线 | $\ge 3$ seeds |
| E1 | ✓ | ✗ | 单独验证不确定性感知悲观规划 | $\ge 3$ seeds |
| E2 | ✗ | ✓ | 单独验证单纯形几何感知动力学一致性 | $\ge 3$ seeds |
| E3 | ✓ | ✓ | 完整改进模型（预期最优） | $\ge 3$ seeds |

### 推荐执行节奏（待 baseline-runner 实测耗时后排期）
1. 先用 `baseline-runner` 产出的 `mw-reach` / `mw-door-open` 基线权重完成 **方案一的零重训快速评测（A0–A4）**，确认趋势与耗时；
2. 在单个代表性接触/铰接任务（首选 `mw-door-open`）上完成 **方案二的单 seed 量级校准（B0–B4）** 与开环 rollout 误差诊断；
3. 锁定最优超参后，在分层任务集（如 `mw-reach`、`mw-door-open`、`mw-drawer-open`、`mw-push` / `mw-pick-place`）上运行正式 E0–E3（$\ge 3$ seeds，报均值 ± 标准差）。
4. 所有实验耗时与显存以实测 `experiments/` 日志为准，此处不做提前估算或虚构。
