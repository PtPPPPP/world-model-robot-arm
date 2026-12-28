# 专题精读笔记：TD-MPC 家族演进脉络（2022–2026）与本课题改进定位

> 说明：本笔记基于 `export.arxiv.org` API 逐条核验的官方摘要与本地 `src/tdmpc2/`（commit `332f19e4`）源码整理，梳理从 **TD-MPC** 到 **TD-MPC2** 再到 **2025–2026 最新衍生工作**的技术演进，精确定位本课题两个候选改进方案（[td-mpc2-improvements.md](td-mpc2-improvements.md)）在学术版图中的位置。

---

## 1. 技术演进总览图

```mermaid
flowchart LR
    A["PETS (2018) / MPPI (2017)"] --> B["TD-MPC (ICML 2022)<br/>hansen2022tdmpc"]
    B --> C["MoDem (ICLR 2023)<br/>hansen2022modem"]
    B --> D["FOWM (CoRL 2023 Oral)<br/>feng2023fowm"]
    B --> E["TD-MPC2 (ICLR 2024)<br/>hansen2024tdmpc2"]
    L["SimNorm (ICLR 2023) + DreamerV3 symlog + REDQ"] --> E
    E --> F["TD-M(PC)^2 (2025)<br/>lin2025tdmpc2constraint"]
    E --> G["BMPC (ICLR 2025)<br/>wang2025bmpc"]
    E --> H["DoublyAware (2025)<br/>nguyen2025doublyaware"]
    E --> I["Newt (2025)<br/>hansen2025newt"]
    G --> J["EfficientTDMPC (2026)<br/>evers2026efficienttdmpc"]
```

---

## 2. 核心工作逐代演进表（全部键已入 `papers/references.bib`）

| 代表工作（年份 / 会议） | BibTeX Key | 核心瓶颈针对 | 关键技术创新 | 与本课题改进点的直接关系 |
| --- | --- | --- | --- | --- |
| **TD-MPC** (2022, ICML) | `hansen2022tdmpc` | 长视界 MPC 算力昂贵 + 全环境建模难 | 任务导向无解码器隐空间动力学 + 终端 Q 价值引导短期 MPPI，联合 TD 学习；在 DMControl 与 Meta-World 上验证 | 奠定“短视界潜空间规划 + 终端价值”框架 |
| **MoDem** (2023, ICLR) | `hansen2022modem` | 稀疏奖励视觉控制早期探索困难 | 三阶段示范加速：策略 BC 预训练 → 目标导向探索采集 → 示范过采样交互学习（摘要报告低数据 100k 步+5 条示范下稀疏任务成功率提升 `150%–250%`） | 若后续考虑冷启动稀疏操作任务（如 `mw-pick-place`）可作扩展参考 |
| **FOWM** (2023, CoRL Oral) | `feng2023fowm` | 离线预训练世界模型在线微调的外推误差 | 离线预训练 + 真机在线微调，**在测试时规划中平衡预期回报与认知模型不确定性** | **直接佐证本课题方案一（UA-MPPI）在规划期显式惩罚不确定性的学术合理性** |
| **TD-MPC2** (2024, ICLR) | `hansen2024tdmpc2` | 多任务缩放、超参敏感与训练不稳定 | `SimNorm` 单纯形隐空间 + `symlog two-hot` 分布回归 + `5-Q` 向量化集成（沿用 `REDQ` 随机抽 2）+ 无动量简化 MPPI，单一超参覆盖 104 任务（含 317M 参数 80 任务） | **本课题主攻复现基线**（已跑通 `mw-reach`、`mw-door-open` 首批基线） |
| **TD-M(PC)²** (2025) | `lin2025tdmpc2constraint` | 规划器采样数据与 SAC 式策略先验间的结构性失配导致**持续价值高估** | 提出极简策略约束正则项减少 OOD 查询，零额外计算开销，在 61-DoF 人形任务上大幅优于 TD-MPC2 | 印证 TD-MPC2 在高维/接触状态下存在显著**价值高估**痛点 |
| **BMPC** (2025, ICLR) | `wang2025bmpc` | 无模型式策略/价值学习难以匹配复杂任务 | 用 MPC 专家反向蒸馏训练网络策略，再由策略引导 MPC 自举提升，配合**懒惰重分析（lazy reanalyze）**降本 | 展示“规划器与策略先验闭环互促”的新趋势 |
| **DoublyAware** (2025) | `nguyen2025doublyaware` | 高维接触控制中偶然不确定性与认知不确定性耦合 | 显式分解**规划不确定性**（用保形预测 conformal prediction 筛选风险有界轨迹）与**策略不确定性**（GRPC 自适应信任域） | 佐证“不确定性感知筛选候选轨迹”是 TD-MPC 家族 2025 热门前沿 |
| **Newt** (2025) | `hansen2025newt` | 在线 RL 难以跨上百任务/跨具身扩展 | 提出含 200 多样任务的语言条件基准，先示范预训练再多任务联合在线优化（语言条件多任务世界模型） | 代表 TD-MPC 家族向通用具身世界模型演进的最新方向 |
| **EfficientTDMPC** (2026) | `evers2026efficienttdmpc` | 单模型与单视界误差在规划中被放大利用 | 在 BMPC 基础上引入：(1) **多视界聚合规划目标**、(2) **值等价动力学集成**、(3) **悲观重分析（pessimistic reanalyze）**；摘要报告在 HumanoidBench 与 DMControl 上以少 `57%` 环境步数达到 BMPC 聚合性能 | **与本课题 UA-MPPI 形成强呼应**；凸显“规划期惩罚不确定性 + 改善动力学误差”双线切入的正交价值 |

---

## 3. 理论基石补充：`PETS`、`MOPO` 与 `REDQ`

- **`chua2018pets`（PETS, NeurIPS 2018）**：确立“概率模型集成 + 轨迹采样”刻画认知不确定性的经典范式。
- **`yu2020mopo`（MOPO, NeurIPS 2020）**：从理论下界角度证明，在奖励/价值评估中减去不确定性惩罚项（LCB 思想）可抑制分布外模型误差被策略利用。
- **`chen2021redq`（REDQ, ICLR 2021）**：提出“大集成 Q + 随机抽 2 个取最小值”抑制 Q 值高估；本地 `src/tdmpc2/tdmpc2/common/world_model.py:214-218` 正是采用了 `num_q=5` 中随机抽 2 个（TD-target 取 `min`，规划端取 `avg`），这恰恰暴露了 **规划端丢弃其余 3 个 Q 网络及集成方差信息** 的改进机会！

---

## 4. 本课题两个改进方案在家族脉络中的差异化定位

对比上述最新文献，本课题面向本科毕设体量（单卡 RTX 5060 8GB、`Meta-World v3` 3D 机械臂操作）所设计的两个正交改进点具有清晰边界与差异化：

1. **方案一：不确定性感知悲观 MPPI 规划（UA-MPPI）**
   - 不同于 `EfficientTDMPC` 需要额外训练多头动力学集成或 `DoublyAware` 引入保形预测校准集，本课题方案直接**复用 `TD-MPC2` 源码已通过 `torch.vmap` 计算出的全部 5 个 Q 网络输出**（几乎零额外计算开销），将规划端随机 2-Q `avg` 替换为 $\mu_Q - \beta\sigma_Q$，支持**同 checkpoint 零重训快筛消融**。
2. **方案二：单纯形几何感知的动力学一致性与差分转移正则（Simplicial Consistency + Delta Loss）**
   - 不同于多数衍生工作仅改策略正则或规划器，本课题方案从 `TD-MPC2` 核心表征组件 **`SimNorm`（`L=64` 个 `V=8` 维概率单纯形，`lavoie2023simnorm`）的流形几何**出发，补充单纯形分组 KL / 对称 KL 散度与差分转移 $\Delta z_t = z_{t+1}-z_t$ 一致性约束，聚焦缓解接触切换与多步开环 rollout 漂移。
3. **验证严谨性边界**：全部结论严格限定于 **Meta-World v3 纯仿真环境**，与 `FOWM`、`DayDreamer` 等包含真机部署的工作保持清晰区分。
