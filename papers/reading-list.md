# 论文精读清单（世界模型 × 机械臂操作）

> 参考文献库共 65 条，见 [references.bib](references.bib) 和[分类手册](bibliography.md)。精读后在 `papers/notes/` 保存笔记并打勾。

## 课题补充阅读（已核对出处，未逐篇精读）

- [ ] [vaswani2017attention](https://arxiv.org/abs/1706.03762)　注意力如何表示序列中各位置的关系？
- [ ] [brown2020gpt3](https://arxiv.org/abs/2005.14165)　大规模语言预训练如何支持上下文示例学习？
- [ ] [radford2021clip](https://proceedings.mlr.press/v139/radford21a.html)　用图文对比学习区分场景与指令。
- [ ] [zitkovich2023rt2](https://proceedings.mlr.press/v229/zitkovich23a.html)　说明如何把机器人动作转换为离散词元。
- [ ] [kim2024openvla](https://arxiv.org/abs/2406.09246)　说明视觉编码器和语言模型如何配合，并如何利用示范适配任务。
- [ ] [black2024pi0](https://arxiv.org/abs/2410.24164)　对比连续动作段生成和逐词元预测。

## Tier 1：必读奠基与直接基线（已完成精读）

- [x] **DINO-WM** (2024/2025) — *DINO-WM: World Models on Pre-trained Visual Features enable Zero-shot Planning* (`zhou2025dinowm`)
  - 论文：<https://arxiv.org/abs/2411.04983>
  - 代码：<https://github.com/gaoyuezhou/dino_wm>
  - 精读重点：冻结 DINOv2 patch 特征的动力学预测器结构、为何放弃像素重建、目标图像驱动的 CEM 测试时规划流程、局限性与计算耗时。
  - 精读笔记：[notes/dino-wm.md](notes/dino-wm.md)
- [x] **TD-MPC2** (2023/2024) — *TD-MPC2: Scalable, Robust World Models for Continuous Control* (`hansen2024tdmpc2`)
  - 论文：<https://arxiv.org/abs/2310.16828>
  - 代码：<https://github.com/nicklashansen/tdmpc2>
  - 精读重点：无解码器隐空间世界模型组成（编码器、动力学、奖励、Q 函数、策略先验）、MPPI 规划与终端价值引导、连续控制多任务缩放方法。
  - 精读笔记：[notes/td-mpc2.md](notes/td-mpc2.md)（含改进方案：[notes/td-mpc2-improvements.md](notes/td-mpc2-improvements.md)；家族演进：[notes/td-mpc-family.md](notes/td-mpc-family.md)）
- [x] **DreamerV3** (2023/2025) — *Mastering Diverse Domains through World Models* (`hafner2023dreamerv3`)
  - 论文：<https://arxiv.org/abs/2301.04104>
  - 代码：<https://github.com/danijar/dreamerv3>
  - 精读重点：RSSM 世界模型结构、离散潜在表征与 symlog 归一化、跨任务超参稳定技巧、想象轨迹训练 actor-critic 的样本效率来源。
  - 精读笔记：[notes/dreamerv3.md](notes/dreamerv3.md)
- [x] **DayDreamer** (2022) — *DayDreamer: World Models for Physical Robot Learning* (`wu2022daydreamer`)
  - 论文：<https://arxiv.org/abs/2206.14176>
  - 代码：<https://github.com/danijar/daydreamer>
  - 精读重点：世界模型直接在真实物理机器人（包括机械臂/四足）上在线学习的工程实现与异步控制设计。
  - 精读笔记：[notes/daydreamer.md](notes/daydreamer.md)

---

## Tier 2：2024–2026 前沿拓展（已完成精读）

- [x] **V-JEPA 2** (2025) — *V-JEPA 2: Self-Supervised Video Models Enable Understanding, Prediction and Planning*（含 **V-JEPA 2-AC**，`assran2025vjepa2`）
  - 论文：<https://arxiv.org/abs/2506.09985>
  - 代码：<https://github.com/facebookresearch/vjepa2>
  - 精读重点：无动作视频自监督预训练如何通过少量机器人交互数据（DROID `<62h`）后训练为动作条件规划器，以及零样本真机部署策略。
  - 精读笔记：[notes/v-jepa-2.md](notes/v-jepa-2.md)
- [x] **V-JEPA 2.1** (2026) — *V-JEPA 2.1: Unlocking Dense Features in Video Self-Supervised Learning* (`murlabadia2026vjepa21`)
  - 论文：<https://arxiv.org/abs/2603.14482>
  - 代码：<https://github.com/facebookresearch/vjepa2>
  - 精读重点：稠密预测损失与深层自监督如何增强时空定位能力，对机器人细粒度操作的启发。
  - 精读笔记：[notes/v-jepa-2.md](notes/v-jepa-2.md)（与 V-JEPA 2 联合精读）
- [x] **IRASim** (2024/ICCV 2025) — *IRASim: A Fine-Grained World Model for Robot Manipulation* (`zhu2025irasim`)
  - 论文：<https://arxiv.org/abs/2406.14540>
  - 代码：<https://github.com/bytedance/IRASim>
  - 精读重点：Diffusion Transformer 与帧级动作条件模块（`Frame-Ada`）如何实现精确动作-帧对齐，以及基于视频世界模型的测试时规划/策略评测。
  - 精读笔记：[notes/irasim.md](notes/irasim.md)
- [x] **RoboDreamer** (2024, ICML) — *RoboDreamer: Learning Compositional World Models for Robot Imagination* (`zhou2024robodreamer`)
  - 论文：<https://arxiv.org/abs/2404.12377>
  - 代码：<https://github.com/UMass-Embodied-AGI/robodreamer>
  - 精读重点：如何将自然语言指令分解为可组合原语并条件化多扩散模型，实现未见物体/动作组合的想象与泛化。
  - 精读笔记：[notes/robodreamer.md](notes/robodreamer.md)

---

## Tier 3：前沿线索与仿真基准（已完成 arXiv / DOI 核验建库，未单篇精读）

> 以下条目已于 `2026-12-28` 全部核验真实 arXiv 编号 / DOI 与官方仓库并收录至 [references.bib](references.bib) 与 [bibliography.md](bibliography.md)。

- [ ] **NVIDIA Cosmos** (`nvidia2025cosmos`) — *Cosmos World Foundation Model Platform for Physical AI* · <https://arxiv.org/abs/2501.03575> · <https://github.com/NVIDIA/cosmos>
- [ ] **EnerVerse** (`huang2025enerverse`, NeurIPS 2025) — *EnerVerse: Envisioning Embodied Future Space for Robotics Manipulation* · <https://arxiv.org/abs/2501.01895> · <https://sites.google.com/view/enerverse>
- [ ] **DreamGen** (`jang2025dreamgen`) — *DreamGen: Unlocking Generalization in Robot Learning through Video World Models* · <https://arxiv.org/abs/2505.12705> · <https://github.com/NVIDIA/GR00T-Dreams>
- [ ] **DreamVLA** (`zhang2025dreamvla`) — *DreamVLA: A Vision-Language-Action Model Dreamed with Comprehensive World Knowledge* · <https://arxiv.org/abs/2507.04447> · <https://github.com/Zhangwenyao1/DreamVLA>
- [ ] **WorldEval** (`li2025worldeval`) — *WorldEval: World Model as Real-World Robot Policies Evaluator* · <https://arxiv.org/abs/2505.19017> · <https://worldeval.github.io>
- [ ] **RoboWM-Bench** (`jiang2026robowmbench`) — *RoboWM-Bench: A Benchmark for Evaluating World Models in Robotic Manipulation* · <https://arxiv.org/abs/2604.19092> · <https://github.com/fffstrong/RoboWM-Bench>
- [ ] **仿真引擎与操作基准官方论文**：
  - MuJoCo (`todorov2012mujoco`, IROS 2012): <https://doi.org/10.1109/IROS.2012.6386109> · <https://github.com/google-deepmind/mujoco>
  - DMControl (`tassa2018dmcontrol`): <https://arxiv.org/abs/1801.00690> · <https://github.com/google-deepmind/dm_control>
  - Meta-World (`yu2019metaworld`, CoRL 2019): <https://arxiv.org/abs/1910.10897> · <https://github.com/Farama-Foundation/Metaworld>
  - Meta-World+ (`mclean2025metaworldplus`, NeurIPS 2025 D&B): <https://arxiv.org/abs/2505.11289> · <https://github.com/Farama-Foundation/Metaworld>
  - robosuite (`zhu2020robosuite`): <https://arxiv.org/abs/2009.12293> · <https://github.com/ARISE-Initiative/robosuite>
  - RLBench (`james2019rlbench`): <https://arxiv.org/abs/1909.12271> · <https://github.com/stepjam/RLBench>
  - ManiSkill2 (`gu2023maniskill2`, ICLR 2023): <https://arxiv.org/abs/2302.04659> · <https://github.com/haosulab/ManiSkill2>
  - ManiSkill3 (`tao2024maniskill3`): <https://arxiv.org/abs/2410.00425> · <https://github.com/haosulab/ManiSkill>
  - LIBERO (`liu2023libero`, NeurIPS 2023): <https://arxiv.org/abs/2306.03310> · <https://github.com/Lifelong-Robot-Learning/LIBERO>
  - LIBERO-Plus (`fei2025liberopus`): <https://arxiv.org/abs/2510.13626> · <https://github.com/sylvestf/LIBERO-plus>
  - RoboTwin (`mu2025robotwin`, CVPR 2025 Highlight): <https://arxiv.org/abs/2504.13059> · <https://robotwin-benchmark.github.io/>
  - RoboTwin 2.0 (`chen2025robotwin2`): <https://arxiv.org/abs/2506.18088> · <https://github.com/RoboTwin-Platform/RoboTwin>
  - Diffusion Policy / Push-T (`chi2023diffusionpolicy`, RSS 2023): <https://arxiv.org/abs/2303.04137> · <https://github.com/real-stanford/diffusion_policy>
