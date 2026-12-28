# 精读笔记：DreamerV3（跨领域通用重建式隐空间世界模型）

## 1. 论文基本信息（已核实）

- **标题**：*Mastering Diverse Domains through World Models*
- **作者**：Danijar Hafner, Jurgis Pasukonis, Jimmy Ba, Timothy Lillicrap
- **发表**：arXiv 2023 年 1 月；期刊发表于 *Nature*（2025）
- **论文链接**：<https://arxiv.org/abs/2301.04104>
- **官方代码**：<https://github.com/danijar/dreamerv3>
- **核心定位**：**重建式 RSSM 世界模型 + 想象空间 Actor-Critic** 的里程碑工作，以单一固定超参集横跨 Atari、Minecraft、连续控制等多种领域；也是 TD-MPC2 中 `symlog` / `symexp` 变换的直接来源。

---

## 2. 核心架构：RSSM（Recurrent State-Space Model）

DreamerV3 通过循环状态空间模型将环境动力学分解为**确定性循环路径**与**随机离散潜在变量**两部分：

- **确定性隐状态** $h_t = f_\phi(h_{t-1}, z_{t-1}, a_{t-1})$（基于 GRU），承担历史记忆与部分可观测环境（POMDP）中的信息整合。
- **随机离散隐状态** $z_t$：由 **32 个独立的类别分布（categorical distributions），每个分布 32 个类别**组成（`32 × 32`），相比连续高斯潜变量更善于建模多模态突变事件与离散交互逻辑。
- **后验（Encoder）**：$z_t \sim q_\phi(z_t \mid h_t, x_t)$，结合当前真实观测 $x_t$ 推断潜在状态。
- **先验（Dynamics Predictor）**：$\hat{z}_t \sim p_\phi(\hat{z}_t \mid h_t)$，仅依赖历史隐状态与动作在想象空间中前瞻预测。
- **多预测头**：
  - 图像/观测解码器：$\hat{x}_t \sim p_\phi(\hat{x}_t \mid h_t, z_t)$（重建原始观测以提供稠密表征监督）；
  - 奖励预测器：$\hat{r}_t \sim p_\phi(\hat{r}_t \mid h_t, z_t)$（symlog two-hot 预测）；
  - 连续性（Continue）预测器：$\hat{c}_t \sim p_\phi(\hat{c}_t \mid h_t, z_t)$（Bernoulli 预测回合是否继续）。

决策阶段，DreamerV3 不在测试时执行在线轨迹搜索（MPC），而是在训练阶段从真实状态出发利用先验模型在**想象空间（imagination）**中展开虚拟轨迹，直接训练 Actor 与 Critic 网络（并引入回报分位距归一化以稳定策略梯度）。

---

## 3. 跨领域稳定化核心技巧

### 3.1 symlog / symexp 归一化

面对跨越多个数量级的观测、奖励与价值目标，DreamerV3 定义对称对数函数压缩动态范围：

$$
\operatorname{symlog}(x) = \operatorname{sign}(x)\ln(|x| + 1), \qquad \operatorname{symexp}(x) = \operatorname{sign}(x)\bigl(\exp(|x|) - 1\bigr)
$$

在原点附近近似线性（$\operatorname{symlog}(x)\approx x$），在大数值处呈现对数压缩，从而避免针对不同任务手工缩放奖励。**源码衔接**：在本地 `src/tdmpc2/tdmpc2/common/math.py:42-55` 中，`symlog` 与 `symexp` 的实现明确标注 `# Adapted from https://github.com/danijar/dreamerv3`。

### 3.2 Unimix（1% 均匀混合）

对编码器、动力学先验及离散策略输出的所有类别分布概率 $p$，DreamerV3 统一混入 **1% 的均匀分布**（$99\%$ 网络 softmax + $1\%$ 均匀分布），保证任一类别的概率下界严格大于 0，防止出现极端过自信与 KL 散度梯度尖峰。

### 3.3 KL Balancing 与 Free Bits

世界模型总损失分解为预测/重建损失 $\mathcal{L}_{\text{pred}}$、动力学损失 $\mathcal{L}_{\text{dyn}}$ 与表征损失 $\mathcal{L}_{\text{rep}}$：

$$
\mathcal{L}_{\text{dyn}} = \max\!\bigl(1,\; D_{\mathrm{KL}}[\operatorname{sg}(q_\phi) \parallel p_\phi]\bigr), \qquad
\mathcal{L}_{\text{rep}} = \max\!\bigl(1,\; D_{\mathrm{KL}}[q_\phi \parallel \operatorname{sg}(p_\phi)]\bigr)
$$

- **Stop-gradient 双向平衡**（通常动力学损失权重高于表征损失，如社区常用配比 $\beta_{\text{dyn}}=0.5, \beta_{\text{rep}}=0.1$）：让动力学先验更快追赶后验表征，同时限制编码器被未经训练的先验过度拉拽向平凡常值。
- **Free Bits（下界 1 nat）**：当 KL 散度小于 1 时截断梯度，避免模型耗费容量去拟合已经足够简单的转移或发生后验塌缩（posterior collapse）。

---

## 4. 重建式（DreamerV3）vs 无解码器（TD-MPC2 / DINO-WM）优劣对比

| 对比维度 | 重建式世界模型（DreamerV3） | 无解码器世界模型（TD-MPC2 / DINO-WM） |
| --- | --- | --- |
| **监督信号密度** | 极高（逐像素/逐维重构提供稠密梯度） | 依赖任务奖励/TD 价值（TD-MPC2）或冻结视觉目标特征（DINO-WM） |
| **背景与无关纹理** | 容易耗费大量容量拟合阴影、光照与背景细节 | 仅聚焦控制相关特征或冻结语义空间，抗扰动潜力更强 |
| **表征塌缩风险** | 低（重建迫使隐状态保留完整观测信息） | 中（需依靠 SimNorm + EMA/Stop-grad 或冻结骨干防塌缩） |
| **想象轨迹可视化** | **极直观**（可直接解码出未来 RGB 视频） | 需借助额外解码器或特征相似性热图间接观察 |
| **单卡算力与显存** | 解码器与 GRU 序列化计算增加训练耗时与显存开销 | **TD-MPC2 轻量高效**（纯 MLP 无解码器），更适合作多 seed 消融 |
| **测试时控制方式** | 前馈策略网络（单次前向，极快） | 在线潜空间规划（MPPI / CEM），能随实时误差修正动作 |

---

## 5. 对本课题的启发

1. **已直接继承的稳定件**：本课题主基线 TD-MPC2 已经复用了 DreamerV3 的 `symlog` / `symexp` 与 two-hot 离散分布回归技巧。
2. **明确排除像素解码器的取舍理由**：对于本科毕设单卡 `RTX 5060 8GB` + Meta-World v3 状态/操作任务，引入像素解码器会增加算力负担且对接触控制本身收益有限；但 DreamerV3 的 **unimix 防尖峰**与 **KL 下界/平衡正则**思想对我们改进 TD-MPC2 的 SimNorm 单纯形 KL 一致性损失（见 [td-mpc2-improvements.md](td-mpc2-improvements.md)）具有直接参考价值（例如通过 `eps` 平滑与对称 KL 避免尖峰梯度）。
3. **想象策略 vs 规划策略**：在论文第 2 章相关工作中，DreamerV3 作为“想象空间 RL + 重建式 RSSM”的代表，与 TD-MPC2（“无解码器 + 测试时规划”）及 DINO-WM（“冻结视觉特征 + 零样本目标规划”）形成清晰的三元对照。
