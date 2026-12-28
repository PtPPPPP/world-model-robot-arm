# 本科毕业论文正文结构骨架

> 状态：**框架占位稿**（具体实验数据、方法细节与最终表述待用户确认并完成对应实验后逐章填充）。  
> 学术红线：严格区分「纯仿真验证」与「真机验证」；未运行实验一律保留占位符，严禁编造指标。

## 摘要 / Abstract
- 背景与核心问题（机械臂操作的样本效率、接触非线性与规划稳定性）
- 本文方案（基于 `TD-MPC2` 隐空间世界模型与 `Meta-World v3` 3D 机械臂操作）
- 主要工作与仿真结论（待实验完成后填写实测数字）
- 关键词：世界模型；机械臂操作；TD-MPC2；模型预测控制；Meta-World

---

## 第 1 章 绪论
- **1.1** 研究背景与意义（挂接：[01-literature-survey.md](../01-literature-survey.md)）
- **1.2** 国内外研究现状概述
- **1.3** 本文主要研究内容与结构安排

## 第 2 章 相关工作与理论基础
- **2.1** 机器人操作世界模型四大技术范式（重建式 / 隐空间判别式 / 冻结预训练视觉表征式 / 动作条件视频生成式）
  - 参考笔记：[dreamerv3.md](../../papers/notes/dreamerv3.md)、[td-mpc2.md](../../papers/notes/td-mpc2.md)、[dino-wm.md](../../papers/notes/dino-wm.md)、[daydreamer.md](../../papers/notes/daydreamer.md)
- **2.2** `TD-MPC2` 隐空间世界模型理论基础（五组件结构、`SimNorm`、`symlog` two-hot 分布回归、MPPI 规划）
- **2.3** 本章小结

## 第 3 章 方法设计（框架占位）
- **3.1** 问题形式化与系统总体架构（后续插入架构图 `assets/figures/`）
- **3.2** 基线框架与 `Meta-World v3` 仿真适配（对应补丁 `src/patches/tdmpc2-metaworld-v3.patch`）
- **3.3** 改进模块一：`<待用户拍板具体方案>`（候选设计见 [td-mpc2-improvements.md](../../papers/notes/td-mpc2-improvements.md)）
- **3.4** 改进模块二：`<待用户拍板具体方案>`（可选）
- **3.5** 本章小结

## 第 4 章 仿真实验与结果分析
> 验证边界声明：本章所有实验均基于 MuJoCo / Meta-World v3 **纯仿真环境**完成，不代表已完成实体机械臂真机部署。

- **4.1** 实验环境与基准设置（硬件环境见 [env-info.md](../../experiments/env-info.md)，任务配置见 [tasks.yaml](../../configs/tasks.yaml)）
- **4.2** 基线复现结果（已获 `seed=1` 首批记录：[baseline-tdmpc2.md](../../experiments/baseline-tdmpc2.md)；曲线图：`assets/figures/baseline_learning_curves.png`）
- **4.3** 主对比实验（正式多 seed `>= 3` 均值 ± 标准差，待补跑）
- **4.4** 消融实验（按 [ablations.yaml](../../configs/ablations.yaml) 定义逐项剥离，待实施）
- **4.5** 鲁棒性与泛化实验（挂接 `src/wm_robot/hooks/env_perturb.py`，待实施）
- **4.6** 定性可视化与失败案例分析（rollout 对比与典型失败模式拆解，待补充）
- **4.7** 本章小结

## 第 5 章 总结与展望
- **5.1** 全文工作总结
- **5.2** 局限性分析（纯仿真与 Sim-to-Real 差距、单卡算力与步数预算、长时程累积误差等）
- **5.3** 未来工作展望

---

## 参考文献
- 以 [reading-list.md](../../papers/reading-list.md) 及 [03-proposal-outline.md](../03-proposal-outline.md) 中已核实 arXiv 编号的文献为准。
