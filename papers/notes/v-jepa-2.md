# 精读笔记：V-JEPA 2 / V-JEPA 2-AC 与 V-JEPA 2.1（视频自监督表征世界模型）

## 1. 论文基本信息（均经 `export.arxiv.org` API 核实）

- **V-JEPA 2（含 V-JEPA 2-AC）** — BibTeX: `assran2025vjepa2`
  - **标题**：*V-JEPA 2: Self-Supervised Video Models Enable Understanding, Prediction and Planning*
  - **作者**：Mido Assran, Adrien Bardes, David Fan, et al.（共 30 人，Meta FAIR）
  - **论文链接**：<https://arxiv.org/abs/2506.09985>（2025 年 6 月）
  - **官方代码**：<https://github.com/facebookresearch/vjepa2>
- **V-JEPA 2.1** — BibTeX: `murlabadia2026vjepa21`
  - **标题**：*V-JEPA 2.1: Unlocking Dense Features in Video Self-Supervised Learning*
  - **作者**：Lorenzo Mur-Labadia, Matthew Muckley, Amir Bar, et al.（共 9 人，Meta FAIR）
  - **论文链接**：<https://arxiv.org/abs/2603.14482>（2026 年 3 月）
  - **官方代码**：<https://github.com/facebookresearch/vjepa2>

---

## 2. 核心思想：互联网无动作视频预训练 + 少量机器人交互后训练

继承 I-JEPA（`assran2023ijepa`，arXiv:2301.08243）与 V-JEPA（`bardes2024vjepa`，arXiv:2404.08471）的**联合嵌入预测架构（JEPA）**路线，V-JEPA 2 将“去像素重建表征预测”扩展到百万小时级视频规模，并首次展示其在无任务奖励、无目标场景数据采集条件下的**零样本真机机械臂操作规划**：

1. **阶段一：大规模无动作视频自监督预训练（V-JEPA 2）**
   - 在超过 **100 万小时**的互联网视频与图像数据上预训练无动作 JEPA 编码器与预测器。
   - 不预测原始像素，而是预测被掩码时空区域在特征空间的抽象表示，从而聚焦物理运动、物体交互与因果演化而非背景纹理。
   - 在多项视频理解与动作预测基准上取得强性能（论文摘要报告：Something-Something v2 top-1 准确率 `77.3`，Epic-Kitchens-100 动作预测 Recall@5 `39.7`；对齐 LLM 后在 8B 规模下 PerceptionTest `84.0`、TempCompass `76.9`）。
2. **阶段二：轻量动作条件世界模型后训练（V-JEPA 2-AC）**
   - 利用**不足 62 小时**的 DROID 无标注机器人交互视频，在冻结/预训练视觉骨干之上后训练潜在**动作条件世界模型（V-JEPA 2-AC）**。
   - 在决策时结合图像目标（image goals）与潜空间规划搜索动作序列，在两个不同实验室的 **Franka 机械臂**上实现**零样本**物体抓取与放置（pick-and-place），无需在目标环境中采集额外数据，也无需任务专属训练或奖励函数。

---

## 3. 从 V-JEPA 2 到 V-JEPA 2.1：面向细粒度操作的稠密表征升级

V-JEPA 2.1（`murlabadia2026vjepa21`）针对“全局视频理解强但像素级/时空细粒度定位相对弱”的痛点，提出四项关键改进：

1. **稠密预测损失（Dense Predictive Loss）**：在掩码预测目标中同时让**可见 token 与掩码 token** 共同贡献训练信号，增强显式的空间与时间定位能力。
2. **深层自监督（Deep Self-Supervision）**：将自监督预测目标分层施加于编码器的**多个中间层**，改善多尺度表征质量。
3. **多模态分词器（Multi-modal Tokenizers）**：实现图像与视频的统一联合训练。
4. **模型容量与数据协同扩展**：同时带来空间结构化、语义连贯且时间一致的稠密特征。

论文摘要报告的关键量化收益：
- 相比 V-JEPA 2-AC，**真机抓取成功率提升 20 个百分点（20-point improvement）**；
- 短时物体交互预测 Ego4D `7.71 mAP`、高层动作预测 EPIC-KITCHENS `40.8 Recall@5`；
- 机器人导航 TartanDrive `5.687 ATE`、线性探测深度估计 NYUv2 `0.307 RMSE`、全局识别 Something-Something-V2 `77.7`。

---

## 4. 与 DINO-WM 及 TD-MPC2 的横向定位对比

| 维度 | V-JEPA 2-AC / 2.1 | DINO-WM（`zhou2025dinowm`） | TD-MPC2（`hansen2024tdmpc2`，本课题主基线） |
| --- | --- | --- | --- |
| **骨干预训练模态** | 百万小时互联网视频（时空特征） | 大规模静态图像（DINOv2） | 无预训练（任务内从零端到端学习） |
| **机器人动作适配数据** | `<62h` DROID 离线视频 | 仿真离线轨迹数据集 | 纯在线交互（Meta-World v3） |
| **像素解码器** | 无（Decoder-free） | 无（Decoder-free） | 无（Decoder-free） |
| **决策驱动信号** | 目标图像潜特征距离 | 目标图像潜特征距离（CEM） | 奖励预测 + 5-Q 终端价值 + 策略先验（MPPI） |
| **RTX 5060 8GB 可行性** | **低**（预训练极高，后训练/大骨干仍需 24GB+ 显存） | 中–高（仅适合 2D 起步，缺现成 3D 机械臂数据） | **极高**（实测峰值显存 `~619 MiB`，多 seed 消融友好） |

---

## 5. 对本课题的启发与边界说明

- **为什么不作为本课题主基线**：本机实测为 `RTX 5060 Laptop 8 GB VRAM` + 剩余磁盘 `53G`（见 `experiments/env-info.md`），属于单卡保底档位，无法承担 V-JEPA 2-AC 的大规模视频骨干微调与真机部署，因此按方向 B 锁定 `TD-MPC2 + Meta-World v3`。
- **对本课题的学术价值**：在毕业论文第 2 章相关工作中，V-JEPA 2 / 2.1 与 DINO-WM 共同支撑“去像素重建表征预测 + 互联网视频先验”这一 2024–2026 最核心的技术演进脉络；V-JEPA 2.1 中“多中间层自监督与时空一致性”思想亦提示未来若向视觉 `TD-MPC2` 扩展，应优先考量时空稠密特征而非单帧全局池化。
