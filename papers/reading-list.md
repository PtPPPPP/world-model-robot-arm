# 论文精读清单（世界模型 × 机械臂操作）

> 说明：本清单仅收录已核实论文编号与官方开源地址的文献；其他前沿线索列在文末“待补充检索”栏，不编造链接。每精读完一篇，可在 `papers/` 下新建对应笔记并在下方打勾 `[x]`。

---

## Tier 1：必读奠基与直接基线（建议开题前优先精读）

- [x] **DINO-WM** (2024/2025) — *DINO-WM: World Models on Pre-trained Visual Features enable Zero-shot Planning*
  - 论文：<https://arxiv.org/abs/2411.04983>
  - 代码：<https://github.com/gaoyuezhou/dino_wm>
  - 精读重点：冻结 DINOv2 patch 特征的动力学预测器结构、为何放弃像素重建、目标图像驱动的 CEM 测试时规划流程、局限性与计算耗时。
  - 精读笔记：[notes/dino-wm.md](notes/dino-wm.md)
- [x] **TD-MPC2** (2023/2024) — *TD-MPC2: Scalable, Robust World Models for Continuous Control*
  - 论文：<https://arxiv.org/abs/2310.16828>
  - 代码：<https://github.com/nicklashansen/tdmpc2>
  - 精读重点：无解码器隐空间世界模型组成（编码器、动力学、奖励、Q 函数、策略先验）、MPPI 规划与终端价值引导、连续控制多任务缩放方法。
  - 精读笔记：[notes/td-mpc2.md](notes/td-mpc2.md)（含改进方案：[notes/td-mpc2-improvements.md](notes/td-mpc2-improvements.md)）
- [x] **DreamerV3** (2023) — *Mastering Diverse Domains through World Models*
  - 论文：<https://arxiv.org/abs/2301.04104>
  - 代码：<https://github.com/danijar/dreamerv3>
  - 精读重点：RSSM 世界模型结构、离散潜在表征与 symlog 归一化、跨任务超参稳定技巧、想象轨迹训练 actor-critic 的样本效率来源。
  - 精读笔记：[notes/dreamerv3.md](notes/dreamerv3.md)
- [x] **DayDreamer** (2022) — *DayDreamer: World Models for Physical Robot Learning*
  - 论文：<https://arxiv.org/abs/2206.14176>
  - 代码：<https://github.com/danijar/daydreamer>
  - 精读重点：世界模型直接在真实物理机器人（包括机械臂/四足）上在线学习的工程实现与异步控制设计。
  - 精读笔记：[notes/daydreamer.md](notes/daydreamer.md)

---

## Tier 2：2024–2026 前沿拓展（重点关注架构演进与创新灵感）

- [ ] **V-JEPA 2** (2025) — *V-JEPA 2: Self-Supervised Video Models Enable Understanding, Prediction and Planning*（含 **V-JEPA 2-AC**）
  - 论文：<https://arxiv.org/abs/2506.09985>
  - 代码：<https://github.com/facebookresearch/vjepa2>
  - 精读重点：无动作视频自监督预训练如何通过少量机器人交互数据（如 DROID）后训练为动作条件规划器，以及零样本真机部署策略。
- [ ] **V-JEPA 2.1** (2026) — *V-JEPA 2.1: Unlocking Dense Features in Video Self-Supervised Learning*
  - 论文：<https://arxiv.org/abs/2603.14482>
  - 精读重点：稠密预测损失与深层自监督如何增强时空定位能力，对机器人细粒度操作的启发。
- [ ] **IRASim** (2024) — *IRASim: A Fine-Grained World Model for Robot Manipulation*
  - 论文：<https://arxiv.org/abs/2406.14540>
  - 代码：<https://github.com/bytedance/IRASim>
  - 精读重点：Diffusion Transformer 与帧级动作条件模块（`Frame-Ada`）如何实现精确动作-帧对齐，以及基于视频世界模型的测试时规划/策略评测。
- [ ] **RoboDreamer** (2024) — *RoboDreamer: Learning Compositional World Models for Robot Imagination*
  - 论文：<https://arxiv.org/abs/2404.12377>
  - 代码：<https://github.com/UMass-Embodied-AGI/robodreamer>
  - 精读重点：如何将自然语言指令分解为可组合原语并条件化多扩散模型，实现未见物体/动作组合的想象与泛化。

---

## Tier 3：前沿线索与仿真基准（待进一步核对具体论文全文）

> 以下方向已在初步调研中定位核心概念，后续选定细分方向后再定向检索对应原论文、arXiv 编号与开源代码：

- [ ] **NVIDIA Cosmos**：物理世界基础视频模型家族（合成数据扩增与世界仿真）
- [ ] **EnerVerse**：分块自回归多视角具身世界模型（含数据引擎与动作头）
- [ ] **DreamGen**：借助视频世界模型生成合成神经轨迹训练下游机器人策略
- [ ] **DreamVLA**：将世界知识（动态/空间/语义）预测融入 VLA 闭环决策
- [ ] **RoboWM-Bench**：评估视频世界模型预测结果是否物理可执行的闭环仿真基准
- [ ] **仿真平台官方论文/文档**：ManiSkill3（SAPIEN）、LIBERO / LIBERO-Plus、RLBench（CoppeliaSim）、RoboTwin / RoboTwin 2.0、Meta-World
