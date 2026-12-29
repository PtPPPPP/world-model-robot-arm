# 参考文献分类手册（中英对照 · GB/T 7714-2015）

> 收录范围：共 **65 篇**文献，覆盖世界模型奠基、TD-MPC 家族与不确定性控制、非重建预训练表征、视频生成与世界-动作模型、真机操作、仿真基准以及 2025–2026 最新综述。
> 核验口径：本次增补见第八节。初版中 **57 篇** arXiv 文献的标题、完整作者与首次提交年份均于 `2026-12-28` 通过 `https://export.arxiv.org/api/query` 逐条拉取核验；另 **2 篇**经典 IEEE 会议论文（`MuJoCo`、`MPPI`）通过 DOI 核验。
> 统一 BibTeX 库：[references.bib](references.bib)（所有 `key` 唯一，可直接供论文 LaTeX / Markdown 引用对齐）。

---

## 分类统计概览

| 类别 | 数量 | 代表工作（BibTeX Key） |
| --- | ---: | --- |
| 一、世界模型与 MBRL 奠基 | 10 | `ha2018worldmodels`, `hafner2023dreamerv3`, `williams2017mppi`, `lavoie2023simnorm` |
| 二、TD-MPC 家族与不确定性控制 | 11 | `hansen2022tdmpc`, `hansen2024tdmpc2`, `wang2025bmpc`, `evers2026efficienttdmpc` |
| 三、非重建预训练表征世界模型 | 6 | `oquab2023dinov2`, `zhou2025dinowm`, `assran2025vjepa2`, `murlabadia2026vjepa21` |
| 四、视频生成 WM、WAM 与评测 | 14 | `zhou2024robodreamer`, `zhu2025irasim`, `nvidia2025cosmos`, `jiang2026robowmbench`, `yue2025ewmbench` |
| 五、真机世界模型与接触操作 | 2 | `finn2017visualforesight`, `wu2022daydreamer` |
| 六、仿真引擎与机械臂操作基准 | 13 | `todorov2012mujoco`, `yu2019metaworld`, `mclean2025metaworldplus`, `tao2024maniskill3`, `mu2025robotwin` |
| 七、2025–2026 综述 | 3 | `li2025embodiedwmsurvey`, `zhang2025maniwmsurvey`, `hou2026robotwmsurvey` |
| 八、语言模型、多模态与 VLA | 6 | `vaswani2017attention`, `brown2020gpt3`, `radford2021clip`, `zitkovich2023rt2`, `kim2024openvla`, `black2024pi0` |
| **合计** | **65** | **61 arXiv + 2 IEEE DOI + 2 PMLR** |

---

## 一、世界模型与基于模型强化学习（MBRL）奠基（10 篇）

1. **[ha2018worldmodels]** David Ha, Jürgen Schmidhuber. World Models[EB/OL]. arXiv:1803.10122, 2018.  
   - 摘要：提出经典的 V-M-C（视觉 VAE、记忆 MDN-RNN、控制器）世界模型架构，验证智能体可在“想象梦境”中训练策略并迁回真实环境。  
   - 链接：[arXiv:1803.10122](https://arxiv.org/abs/1803.10122) · [Code/Project](https://worldmodels.github.io/)
2. **[hafner2019planet]** Danijar Hafner, Timothy Lillicrap, Ian Fischer, et al. Learning Latent Dynamics for Planning from Pixels[C] // Proceedings of the 36th International Conference on Machine Learning (ICML). 2019.  
   - 摘要：提出循环状态空间模型（RSSM），结合确定性循环状态与随机隐变量，在像素观测下实现紧凑潜空间 CEM 在线规划。  
   - 链接：[arXiv:1811.04551](https://arxiv.org/abs/1811.04551) · [Code/Project](https://github.com/google-research/planet)
3. **[hafner2020dreamer]** Danijar Hafner, Timothy Lillicrap, Jimmy Ba, et al. Dream to Control: Learning Behaviors by Latent Imagination[C] // International Conference on Learning Representations (ICLR). 2020.  
   - 摘要：提出 Dreamer 算法，在学习到的 RSSM 潜空间中通过解析价值梯度反向传播实现想象轨迹 Actor-Critic 策略优化。  
   - 链接：[arXiv:1912.01603](https://arxiv.org/abs/1912.01603) · [Code/Project](https://github.com/danijar/dreamer)
4. **[hafner2021dreamerv2]** Danijar Hafner, Timothy Lillicrap, Mohammad Norouzi, et al. Mastering Atari with Discrete World Models[C] // International Conference on Learning Representations (ICLR). 2021.  
   - 摘要：将 RSSM 随机潜变量改为离散类别分布并引入 KL balancing，在 Atari 基准上首次以纯世界模型达到人类级水平。  
   - 链接：[arXiv:2010.02193](https://arxiv.org/abs/2010.02193) · [Code/Project](https://github.com/danijar/dreamerv2)
5. **[hafner2023dreamerv3]** Danijar Hafner, Jurgis Pasukonis, Jimmy Ba, et al. Mastering Diverse Domains through World Models[J]. Nature, 2025.  
   - 摘要：引入 symlog 归一化、1% unimix 与 free bits KL 平衡等鲁棒技巧，以单一固定超参集横跨 Atari、Minecraft 与连续控制等多领域。  
   - 链接：[arXiv:2301.04104](https://arxiv.org/abs/2301.04104) · [Code/Project](https://github.com/danijar/dreamerv3)
6. **[schrittwieser2020muzero]** Julian Schrittwieser, Ioannis Antonoglou, Thomas Hubert, et al. Mastering Atari, Go, Chess and Shogi by Planning with a Learned Model[J]. Nature, 2020.  
   - 摘要：在无像素重建的前提下仅学习价值等价的隐空间动力学、奖励与策略预测，证明隐空间模型可直接支撑高效树搜索规划。  
   - 链接：[arXiv:1911.08265](https://arxiv.org/abs/1911.08265)
7. **[janner2019mbpo]** Michael Janner, Justin Fu, Marvin Zhang, et al. When to Trust Your Model: Model-Based Policy Optimization[C] // Advances in Neural Information Processing Systems (NeurIPS). 2019.  
   - 摘要：系统分析长步模型 rollout 的累积误差，提出从真实状态出发的短步分支 rollout（MBPO）显著提升连续控制样本效率。  
   - 链接：[arXiv:1906.08253](https://arxiv.org/abs/1906.08253) · [Code/Project](https://github.com/JannerM/mbpo)
8. **[chua2018pets]** Kurtland Chua, Roberto Calandra, Rowan McAllister, et al. Deep Reinforcement Learning in a Handful of Trials using Probabilistic Dynamics Models[C] // Advances in Neural Information Processing Systems (NeurIPS). 2018.  
   - 摘要：结合概率动力学网络集成与轨迹采样（TS）的 PETS 框架，有效区分认知不确定性与偶然不确定性并配合 CEM 规划。  
   - 链接：[arXiv:1805.12114](https://arxiv.org/abs/1805.12114) · [Code/Project](https://sites.google.com/view/drl-in-a-handful-of-trials)
9. **[williams2017mppi]** Grady Williams, Nolan Wagener, Brian Goldfain, et al. Information theoretic MPC for model-based reinforcement learning[C] // 2017 IEEE International Conference on Robotics and Automation (ICRA). 2017: 1714-1721.  
   - 摘要：提出基于信息论加权采样的模型预测路径积分（MPPI）控制算法，是 TD-MPC 与 TD-MPC2 测试时规划器的理论基础。  
   - 链接：[DOI:10.1109/ICRA.2017.7989202](https://doi.org/10.1109/ICRA.2017.7989202)
10. **[lavoie2023simnorm]** Samuel Lavoie, Christos Tsirigotis, Max Schwarzer, et al. Simplicial Embeddings in Self-Supervised Learning and Downstream Classification[C] // International Conference on Learning Representations (ICLR). 2023.  
   - 摘要：提出单纯形嵌入（SEM/SimNorm），通过分组 softmax 将表征投影至多个概率单纯形以诱导组稀疏性，被 TD-MPC2 直接采纳。  
   - 链接：[arXiv:2204.00616](https://arxiv.org/abs/2204.00616)

## 二、TD-MPC 家族与不确定性感知 / 悲观控制（11 篇）

11. **[hansen2022tdmpc]** Nicklas Hansen, Xiaolong Wang, Hao Su. Temporal Difference Learning for Model Predictive Control[C] // Proceedings of the 39th International Conference on Machine Learning (ICML). 2022.  
   - 摘要：提出任务导向的隐空间动力学模型 + 终端 Q 价值引导短期 MPPI 规划（TD-MPC），兼顾样本效率与渐近控制性能。  
   - 链接：[arXiv:2203.04955](https://arxiv.org/abs/2203.04955) · [Code/Project](https://nicklashansen.github.io/td-mpc)
12. **[hansen2022modem]** Nicklas Hansen, Yixin Lin, Hao Su, et al. MoDem: Accelerating Visual Model-Based Reinforcement Learning with Demonstrations[C] // International Conference on Learning Representations (ICLR). 2023.  
   - 摘要：在 TD-MPC 基础上利用少量演示轨迹做策略预热与示范重放，显著加速高维视觉灵巧/机械臂操作的在线学习。  
   - 链接：[arXiv:2212.05698](https://arxiv.org/abs/2212.05698) · [Code/Project](https://github.com/nicklashansen/modem)
13. **[feng2023fowm]** Yunhai Feng, Nicklas Hansen, Ziyan Xiong, et al. Finetuning Offline World Models in the Real World[C] // Conference on Robot Learning (CoRL). 2023.  
   - 摘要：提出离线预训练世界模型后的真机在线微调框架（FOWM），缓解纯在线从零探索在真实机械臂上的安全与样本成本。  
   - 链接：[arXiv:2310.16029](https://arxiv.org/abs/2310.16029) · [Code/Project](https://github.com/yunhaif/fowm)
14. **[hansen2024tdmpc2]** Nicklas Hansen, Hao Su, Xiaolong Wang. TD-MPC2: Scalable, Robust World Models for Continuous Control[C] // International Conference on Learning Representations (ICLR). 2024.  
   - 摘要：本课题主攻基线：提出无解码器隐空间世界模型、SimNorm、symlog two-hot 分布回归与 5-Q 集成 + MPPI 规划，单超参覆盖 104 任务。  
   - 链接：[arXiv:2310.16828](https://arxiv.org/abs/2310.16828) · [Code/Project](https://github.com/nicklashansen/tdmpc2)
15. **[lin2025tdmpc2constraint]** Haotian Lin, Pengcheng Wang, Jeff Schneider, et al. TD-M(PC)$^2$: Improving Temporal Difference MPC Through Policy Constraint[EB/OL]. arXiv:2502.03550, 2025.  
   - 摘要：指出 TD-MPC2 中规划器数据分布与策略先验间的结构性失配会导致 Q 值高估，提出极简策略约束正则项 TD-M(PC)²。  
   - 链接：[arXiv:2502.03550](https://arxiv.org/abs/2502.03550)
16. **[wang2025bmpc]** Yuhang Wang, Hanwei Guo, Sizhe Wang, et al. Bootstrapped Model Predictive Control[C] // International Conference on Learning Representations (ICLR). 2025.  
   - 摘要：在 TD-MPC2 框架上提出自举式模型预测控制（BMPC），用规划器生成的动作分布蒸馏策略先验并结合懒惰重分析提升样本效率。  
   - 链接：[arXiv:2503.18871](https://arxiv.org/abs/2503.18871) · [Code/Project](https://github.com/wertyuilife2/bmpc)
17. **[nguyen2025doublyaware]** Khang Nguyen, An T. Le, Jan Peters, et al. DoublyAware: Dual Planning and Policy Awareness for Temporal Difference Learning in Humanoid Locomotion[EB/OL]. arXiv:2506.12095, 2025.  
   - 摘要：针对 TD-MPC 在高维人形控制中的不确定性，将不确定性拆分为规划风险与策略约束，引入保形预测（conformal prediction）筛选安全轨迹。  
   - 链接：[arXiv:2506.12095](https://arxiv.org/abs/2506.12095)
18. **[hansen2025newt]** Nicklas Hansen, Hao Su, Xiaolong Wang. Learning Massively Multitask World Models for Continuous Control[EB/OL]. arXiv:2511.19584, 2025.  
   - 摘要：将 TD-MPC2 扩展为语言条件的大规模多任务世界模型 Newt，进一步探索单一世界模型跨具身与跨任务迁移能力。  
   - 链接：[arXiv:2511.19584](https://arxiv.org/abs/2511.19584) · [Code/Project](https://www.nicklashansen.com/NewtWM)
19. **[evers2026efficienttdmpc]** Thomas Evers, Cristian Meo, Wendelin Bohmer, et al. EfficientTDMPC: Improved MPC Objectives for Sample-Efficient Continuous Control[EB/OL]. arXiv:2605.16692, 2026.  
   - 摘要：在 BMPC/TD-MPC 基础上提出多视界聚合规划目标、值等价动力学集成与悲观重分析（pessimistic reanalyze），直接呼应本课题 UA-MPPI 思路。  
   - 链接：[arXiv:2605.16692](https://arxiv.org/abs/2605.16692)
20. **[yu2020mopo]** Tianhe Yu, Garrett Thomas, Lantao Yu, et al. MOPO: Model-based Offline Policy Optimization[C] // Advances in Neural Information Processing Systems (NeurIPS). 2020.  
   - 摘要：在离线 MBRL 中基于动力学集成不确定性对奖励施加悲观下界惩罚（MOPO），防止策略利用分布外模型误差。  
   - 链接：[arXiv:2005.13239](https://arxiv.org/abs/2005.13239)
21. **[chen2021redq]** Xinyue Chen, Che Wang, Zijian Zhou, et al. Randomized Ensembled Double Q-Learning: Learning Fast Without a Model[C] // International Conference on Learning Representations (ICLR). 2021.  
   - 摘要：提出随机子采样集成双 Q 目标最小化（REDQ）抑制价值高估，其“K 中随机抽 2”机制被 TD-MPC2 的 Q 集合直接沿用。  
   - 链接：[arXiv:2101.05982](https://arxiv.org/abs/2101.05982)

## 三、非重建预训练表征世界模型（DINO / JEPA 系）（6 篇）

22. **[oquab2023dinov2]** Maxime Oquab, Timothée Darcet, Théo Moutakanni, et al. DINOv2: Learning Robust Visual Features without Supervision[EB/OL]. arXiv:2304.07193, 2023.  
   - 摘要：提出自监督视觉基础模型 DINOv2，其冻结空间 patch 特征具备强几何与语义一致性，成为 DINO-WM 等无解码器世界模型的首选编码器。  
   - 链接：[arXiv:2304.07193](https://arxiv.org/abs/2304.07193) · [Code/Project](https://github.com/facebookresearch/dinov2)
23. **[assran2023ijepa]** Mahmoud Assran, Quentin Duval, Ishan Misra, et al. Self-Supervised Learning from Images with a Joint-Embedding Predictive Architecture[C] // Proceedings of the IEEE/CVF International Conference on Computer Vision (ICCV). 2023.  
   - 摘要：提出联合嵌入预测架构 I-JEPA，通过预测掩码图像块的抽象表征而非原始像素，奠定去像素重建表征预测范式。  
   - 链接：[arXiv:2301.08243](https://arxiv.org/abs/2301.08243) · [Code/Project](https://github.com/facebookresearch/ijepa)
24. **[bardes2024vjepa]** Adrien Bardes, Quentin Garrido, Jean Ponce, et al. Revisiting Feature Prediction for Learning Visual Representations from Video[EB/OL]. arXiv:2404.08471, 2024.  
   - 摘要：将 JEPA 范式推广至视频领域（V-JEPA），证明纯时空特征预测即可学到兼顾外观与运动的强通用视频表征。  
   - 链接：[arXiv:2404.08471](https://arxiv.org/abs/2404.08471) · [Code/Project](https://github.com/facebookresearch/jepa)
25. **[zhou2025dinowm]** Gaoyue Zhou, Hengkai Pan, Yann LeCun, et al. DINO-WM: World Models on Pre-trained Visual Features enable Zero-shot Planning[C] // Proceedings of the 42nd International Conference on Machine Learning (ICML). 2025.  
   - 摘要：在冻结 DINOv2 patch 特征上训练无解码器因果 ViT 动力学预测器，结合目标图像与 CEM 实现零样本测试时规划。  
   - 链接：[arXiv:2411.04983](https://arxiv.org/abs/2411.04983) · [Code/Project](https://github.com/gaoyuezhou/dino_wm)
26. **[assran2025vjepa2]** Mido Assran, Adrien Bardes, David Fan, et al. V-JEPA 2: Self-Supervised Video Models Enable Understanding, Prediction and Planning[EB/OL]. arXiv:2506.09985, 2025.  
   - 摘要：以互联网大规模无动作视频预训练 V-JEPA 2，并用少量（<62 小时）DROID 机器人视频后训练出 V-JEPA 2-AC 动作条件规划器。  
   - 链接：[arXiv:2506.09985](https://arxiv.org/abs/2506.09985) · [Code/Project](https://github.com/facebookresearch/vjepa2)
27. **[murlabadia2026vjepa21]** Lorenzo Mur-Labadia, Matthew Muckley, Amir Bar, et al. V-JEPA 2.1: Unlocking Dense Features in Video Self-Supervised Learning[EB/OL]. arXiv:2603.14482, 2026.  
   - 摘要：通过稠密预测损失与深层自监督强化视频骨干时空定位表征（V-JEPA 2.1），为细粒度机器人操作特征预测提供新底座。  
   - 链接：[arXiv:2603.14482](https://arxiv.org/abs/2603.14482) · [Code/Project](https://github.com/facebookresearch/vjepa2)

## 四、动作条件视频生成世界模型、世界-动作模型与评测（14 篇）

28. **[du2023unipi]** Yilun Du, Mengjiao Yang, Bo Dai, et al. Learning Universal Policies via Text-Guided Video Generation[C] // Advances in Neural Information Processing Systems (NeurIPS). 2023.  
   - 摘要：将决策表述为文本引导视频生成（UniPi），结合逆动力学模型从生成视频中抽取可执行机器人动作序列。  
   - 链接：[arXiv:2302.00111](https://arxiv.org/abs/2302.00111) · [Code/Project](https://universal-policy.github.io/)
29. **[yang2023unisim]** Sherry Yang, Yilun Du, Kamyar Ghasemipour, et al. Learning Interactive Real-World Simulators[C] // International Conference on Learning Representations (ICLR). 2024.  
   - 摘要：提出面向真实世界的通用交互式视频仿真器 UniSim（ICLR 2024 Outstanding Paper），支持在生成环境中训练并零样本迁移策略。  
   - 链接：[arXiv:2310.06114](https://arxiv.org/abs/2310.06114) · [Code/Project](https://universal-simulator.github.io)
30. **[ko2023avdc]** Po-Chen Ko, Jiayuan Mao, Yilun Du, et al. Learning to Act from Actionless Videos through Dense Correspondences[C] // International Conference on Learning Representations (ICLR). 2024.  
   - 摘要：提出 AVDC，通过视频扩散模型预测未来帧并利用稠密光流对应关系反推无动作标注视频中的可执行控制动作。  
   - 链接：[arXiv:2310.08576](https://arxiv.org/abs/2310.08576) · [Code/Project](https://flow-diffusion.github.io/)
31. **[zhou2024robodreamer]** Siyuan Zhou, Yilun Du, Jiaben Chen, et al. RoboDreamer: Learning Compositional World Models for Robot Imagination[C] // Proceedings of the 41st International Conference on Machine Learning (ICML). 2024.  
   - 摘要：将自然语言指令分解为可组合原语并条件化多个扩散模型，实现对未见物体与动作组合的机器人想象泛化。  
   - 链接：[arXiv:2404.12377](https://arxiv.org/abs/2404.12377) · [Code/Project](https://github.com/UMass-Embodied-AGI/robodreamer)
32. **[zhu2025irasim]** Fangqi Zhu, Hongtao Wu, Song Guo, et al. IRASim: A Fine-Grained World Model for Robot Manipulation[C] // Proceedings of the IEEE/CVF International Conference on Computer Vision (ICCV). 2025.  
   - 摘要：提出面向机械臂细粒度操作的扩散 Transformer 世界模型 IRASim，设计帧级动作条件模块 Frame-Ada 强化动作-帧精确对齐。  
   - 链接：[arXiv:2406.14540](https://arxiv.org/abs/2406.14540) · [Code/Project](https://github.com/bytedance/IRASim)
33. **[nvidia2025cosmos]** NVIDIA, Niket Agarwal, Arslan Ali, et al. Cosmos World Foundation Model Platform for Physical AI[EB/OL]. arXiv:2501.03575, 2025.  
   - 摘要：发布面向物理 AI 的世界基础视频模型平台 NVIDIA Cosmos，涵盖视频分词器、扩散/自回归世界模型与后训练管线。  
   - 链接：[arXiv:2501.03575](https://arxiv.org/abs/2501.03575) · [Code/Project](https://github.com/NVIDIA/cosmos)
34. **[huang2025enerverse]** Siyuan Huang, Liliang Chen, Pengfei Zhou, et al. EnerVerse: Envisioning Embodied Future Space for Robotics Manipulation[C] // Advances in Neural Information Processing Systems (NeurIPS). 2025.  
   - 摘要：提出面向机器人操作的分块自回归多视角具身未来空间生成模型 EnerVerse，兼顾数据引擎与策略辅助。  
   - 链接：[arXiv:2501.01895](https://arxiv.org/abs/2501.01895) · [Code/Project](https://sites.google.com/view/enerverse)
35. **[jang2025dreamgen]** Joel Jang, Seonghyeon Ye, Zongyu Lin, et al. DreamGen: Unlocking Generalization in Robot Learning through Video World Models[EB/OL]. arXiv:2505.12705, 2025.  
   - 摘要：利用视频世界模型合成神经轨迹并经逆动力学标注伪动作，驱动机器人策略实现新行为与新环境泛化（DreamGen）。  
   - 链接：[arXiv:2505.12705](https://arxiv.org/abs/2505.12705) · [Code/Project](https://github.com/NVIDIA/GR00T-Dreams)
36. **[zhang2025dreamvla]** Wenyao Zhang, Hongsi Liu, Zekun Qi, et al. DreamVLA: A Vision-Language-Action Model Dreamed with Comprehensive World Knowledge[EB/OL]. arXiv:2507.04447, 2025.  
   - 摘要：提出融合动态区域、深度与语义等多维世界知识预测的视觉-语言-动作闭环模型 DreamVLA。  
   - 链接：[arXiv:2507.04447](https://arxiv.org/abs/2507.04447) · [Code/Project](https://github.com/Zhangwenyao1/DreamVLA)
37. **[li2025worldeval]** Yaxuan Li, Yichen Zhu, Junjie Wen, et al. WorldEval: World Model as Real-World Robot Policies Evaluator[EB/OL]. arXiv:2505.19017, 2025.  
   - 摘要：提出利用动作条件世界模型作为真实机器人策略在线评测代理的框架 WorldEval，降低实机评测风险与成本。  
   - 链接：[arXiv:2505.19017](https://arxiv.org/abs/2505.19017) · [Code/Project](https://worldeval.github.io)
38. **[jiang2026robowmbench]** Feng Jiang, Yang Chen, Kyle Xu, et al. RoboWM-Bench: A Benchmark for Evaluating World Models in Robotic Manipulation[EB/OL]. arXiv:2604.19092, 2026.  
   - 摘要：提出面向机械臂操作的具身闭环评测基准 RoboWM-Bench，揭示视频视觉指标（如 FVD）与真实物理可执行性之间的鸿沟。  
   - 链接：[arXiv:2604.19092](https://arxiv.org/abs/2604.19092) · [Code/Project](https://github.com/fffstrong/RoboWM-Bench)
39. **[unterthiner2018fvd]** Thomas Unterthiner, Sjoerd van Steenkiste, Karol Kurach, et al. Towards Accurate Generative Models of Video: A New Metric & Challenges[EB/OL]. arXiv:1812.01717, 2018.  
   - 摘要：提出视频生成常用分布质量指标 FVD（Fréchet Video Distance），常被用作视频世界模型视觉保真度对照指标。  
   - 链接：[arXiv:1812.01717](https://arxiv.org/abs/1812.01717) · [Code/Project](https://github.com/google-research/google-research/tree/master/frechet_video_distance)
40. **[li2025worldmodelbench]** Dacheng Li, Yunhao Fang, Yukang Chen, et al. WorldModelBench: Judging Video Generation Models As World Models[EB/OL]. arXiv:2502.20694, 2025.  
   - 摘要：面向视频生成世界模型的物理一致性与指令遵循评测基准 WorldModelBench，聚焦检验生成视频是否符合世界规律。  
   - 链接：[arXiv:2502.20694](https://arxiv.org/abs/2502.20694)
41. **[yue2025ewmbench]** Hu Yue, Siyuan Huang, Yue Liao, et al. EWMBench: Evaluating Scene, Motion, and Semantic Quality in Embodied World Models[EB/OL]. arXiv:2505.09694, 2025.  
   - 摘要：从场景、运动与语义三维质量综合评估具身世界模型的基准 EWMBench，补充传统像素指标的不足。  
   - 链接：[arXiv:2505.09694](https://arxiv.org/abs/2505.09694) · [Code/Project](https://github.com/AgibotTech/EWMBench)

## 五、真机世界模型与接触丰富操作（2 篇）

42. **[finn2017visualforesight]** Chelsea Finn, Sergey Levine. Deep Visual Foresight for Planning Robot Motion[C] // 2017 IEEE International Conference on Robotics and Automation (ICRA). 2017.  
   - 摘要：深度视觉前瞻（Deep Visual Foresight）奠基作，利用自监督无标注机械臂推物数据学习动作条件视频预测并配合 MPC 规划。  
   - 链接：[arXiv:1610.00696](https://arxiv.org/abs/1610.00696) · [Code/Project](https://sites.google.com/site/robotforesight/)
43. **[wu2022daydreamer]** Philipp Wu, Alejandro Escontrela, Danijar Hafner, et al. DayDreamer: World Models for Physical Robot Learning[C] // Conference on Robot Learning (CoRL). 2022.  
   - 摘要：首次通过异步 Actor-Learner 架构将 Dreamer 世界模型直接部署于 UR5、xArm、Unitree A1 等物理机器人从零在线学习。  
   - 链接：[arXiv:2206.14176](https://arxiv.org/abs/2206.14176) · [Code/Project](https://github.com/danijar/daydreamer)

## 六、仿真引擎与机械臂操作基准（13 篇）

44. **[todorov2012mujoco]** Emanuel Todorov, Tom Erez, Yuval Tassa. MuJoCo: A physics engine for model-based control[C] // 2012 IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS). 2012: 5026-5033.  
   - 摘要：本课题底层物理引擎：面向接触动力学与模型控制的轻量高性能仿真器 MuJoCo。  
   - 链接：[DOI:10.1109/IROS.2012.6386109](https://doi.org/10.1109/IROS.2012.6386109) · [Code/Project](https://github.com/google-deepmind/mujoco)
45. **[tassa2018dmcontrol]** Yuval Tassa, Yotam Doron, Alistair Muldal, et al. DeepMind Control Suite[EB/OL]. arXiv:1801.00690, 2018.  
   - 摘要：基于 MuJoCo 的标准化连续控制评测套件 DMControl，广泛用于 TD-MPC2 与 DreamerV3 等世界模型对比。  
   - 链接：[arXiv:1801.00690](https://arxiv.org/abs/1801.00690) · [Code/Project](https://github.com/google-deepmind/dm_control)
46. **[james2019rlbench]** Stephen James, Zicong Ma, David Rovick Arrojo, et al. RLBench: The Robot Learning Benchmark & Learning Environment[EB/OL]. arXiv:1909.12271, 2019.  
   - 摘要：基于 CoppeliaSim 的 100+ 多步骤语言条件机械臂操作基准 RLBench。  
   - 链接：[arXiv:1909.12271](https://arxiv.org/abs/1909.12271) · [Code/Project](https://github.com/stepjam/RLBench)
47. **[yu2019metaworld]** Tianhe Yu, Deirdre Quillen, Zhanpeng He, et al. Meta-World: A Benchmark and Evaluation for Multi-Task and Meta Reinforcement Learning[C] // Conference on Robot Learning (CoRL). 2019.  
   - 摘要：经典 50 任务单臂操作多任务与元强化学习基准 Meta-World（本课题任务分层底座）。  
   - 链接：[arXiv:1910.10897](https://arxiv.org/abs/1910.10897) · [Code/Project](https://github.com/Farama-Foundation/Metaworld)
48. **[mclean2025metaworldplus]** Reginald McLean, Evangelos Chatzaroulas, Luc McCutcheon, et al. Meta-World+: An Improved, Standardized, RL Benchmark[C] // Advances in Neural Information Processing Systems (NeurIPS), Datasets and Benchmarks Track. 2025.  
   - 摘要：Farama 基金会发布的 Meta-World 标准化与改进版（Meta-World+），修复历史版本漂移并提升复现一致性（对应本课题 Meta-World v3 环境）。  
   - 链接：[arXiv:2505.11289](https://arxiv.org/abs/2505.11289) · [Code/Project](https://github.com/Farama-Foundation/Metaworld)
49. **[zhu2020robosuite]** Yuke Zhu, Josiah Wong, Ajay Mandlekar, et al. robosuite: A Modular Simulation Framework and Benchmark for Robot Learning[EB/OL]. arXiv:2009.12293, 2020.  
   - 摘要：基于 MuJoCo 的模块化机器人操作仿真框架 robosuite，为 LIBERO 等上层基准提供支持。  
   - 链接：[arXiv:2009.12293](https://arxiv.org/abs/2009.12293) · [Code/Project](https://github.com/ARISE-Initiative/robosuite)
50. **[gu2023maniskill2]** Jiayuan Gu, Fanbo Xiang, Xuanlin Li, et al. ManiSkill2: A Unified Benchmark for Generalizable Manipulation Skills[C] // International Conference on Learning Representations (ICLR). 2023.  
   - 摘要：涵盖 20+ 操作任务族与刚/软体资产的通用操作基准 ManiSkill2，支持多模态观测与 TD-MPC2 官方评估。  
   - 链接：[arXiv:2302.04659](https://arxiv.org/abs/2302.04659) · [Code/Project](https://github.com/haosulab/ManiSkill2)
51. **[tao2024maniskill3]** Stone Tao, Fanbo Xiang, Arth Shukla, et al. ManiSkill3: GPU Parallelized Robotics Simulation and Rendering for Generalizable Embodied AI[EB/OL]. arXiv:2410.00425, 2024.  
   - 摘要：基于 SAPIEN GPU 并行物理与渲染的新一代高吞吐具身仿真框架 ManiSkill3。  
   - 链接：[arXiv:2410.00425](https://arxiv.org/abs/2410.00425) · [Code/Project](https://github.com/haosulab/ManiSkill)
52. **[liu2023libero]** Bo Liu, Yifeng Zhu, Chongkai Gao, et al. LIBERO: Benchmarking Knowledge Transfer for Lifelong Robot Learning[C] // Advances in Neural Information Processing Systems (NeurIPS). 2023.  
   - 摘要：面向终身机械臂操作知识迁移的 130 任务基准 LIBERO（含空间、物体、目标与长时程套件）。  
   - 链接：[arXiv:2306.03310](https://arxiv.org/abs/2306.03310) · [Code/Project](https://github.com/Lifelong-Robot-Learning/LIBERO)
53. **[fei2025liberopus]** Senyu Fei, Siyin Wang, Junhao Shi, et al. LIBERO-Plus: In-depth Robustness Analysis of Vision-Language-Action Models[EB/OL]. arXiv:2510.13626, 2025.  
   - 摘要：在 LIBERO 上引入物体布局、视角、光照、背景、噪声等 7 维系统扰动的鲁棒性评测基准 LIBERO-Plus。  
   - 链接：[arXiv:2510.13626](https://arxiv.org/abs/2510.13626) · [Code/Project](https://github.com/sylvestf/LIBERO-plus)
54. **[mu2025robotwin]** Yao Mu, Tianxing Chen, Zanxin Chen, et al. RoboTwin: Dual-Arm Robot Benchmark with Generative Digital Twins[C] // Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR). 2025.  
   - 摘要：CVPR 2025 Highlight：基于生成式数字孪生的双臂机械臂操作基准 RoboTwin。  
   - 链接：[arXiv:2504.13059](https://arxiv.org/abs/2504.13059) · [Code/Project](https://robotwin-benchmark.github.io/)
55. **[chen2025robotwin2]** Tianxing Chen, Zanxin Chen, Baijun Chen, et al. RoboTwin 2.0: A Scalable Data Generator and Benchmark with Strong Domain Randomization for Robust Bimanual Robotic Manipulation[EB/OL]. arXiv:2506.18088, 2025.  
   - 摘要：面向双臂机械臂操作的生成式数字孪生数据生成器与强域随机化基准 RoboTwin 2.0。  
   - 链接：[arXiv:2506.18088](https://arxiv.org/abs/2506.18088) · [Code/Project](https://github.com/RoboTwin-Platform/RoboTwin)
56. **[chi2023diffusionpolicy]** Cheng Chi, Zhenjia Xu, Siyuan Feng, et al. Diffusion Policy: Visuomotor Policy Learning via Action Diffusion[C] // Robotics: Science and Systems (RSS). 2023.  
   - 摘要：提出动作扩散策略 Diffusion Policy，并推广 Push-T 等多模态接触操作基准（广泛用于 DINO-WM 等模型对比）。  
   - 链接：[arXiv:2303.04137](https://arxiv.org/abs/2303.04137) · [Code/Project](https://github.com/real-stanford/diffusion_policy)

## 七、2025–2026 世界模型与具身智能综述（3 篇）

57. **[li2025embodiedwmsurvey]** Xinqing Li, Xin He, Le Zhang, et al. A Comprehensive Survey on World Models for Embodied AI[EB/OL]. arXiv:2510.16732, 2025.  
   - 摘要：提出面向具身智能世界模型的三轴分类体系（功能性、时间建模与空间表征），配套 AwesomeWorldModels 仓库。  
   - 链接：[arXiv:2510.16732](https://arxiv.org/abs/2510.16732) · [Code/Project](https://github.com/Li-Zn-H/AwesomeWorldModels)
58. **[zhang2025maniwmsurvey]** Peng-Fei Zhang, Ying Cheng, Xiaofan Sun, et al. A Step Toward World Models: A Survey on Robotic Manipulation[EB/OL]. arXiv:2511.02097, 2025.  
   - 摘要：聚焦机器人操作任务的世界模型专题综述，系统梳理决策辅助与数据生成两类核心作用。  
   - 链接：[arXiv:2511.02097](https://arxiv.org/abs/2511.02097)
59. **[hou2026robotwmsurvey]** Bohan Hou, Gen Li, Jindou Jia, et al. World Model for Robot Learning: A Comprehensive Survey[EB/OL]. arXiv:2605.00080, 2026.  
   - 摘要：2026 年机器人学习世界模型综合综述，串联策略耦合、学习型仿真器、想象生成与基础视频世界模型。  
   - 链接：[arXiv:2605.00080](https://arxiv.org/abs/2605.00080)

---

## 八、语言模型、多模态与 VLA（6 篇）

2026-12-29 对照 PMLR 会议录及 arXiv 论文页核对元数据。

60. **[vaswani2017attention]** Ashish Vaswani, Noam Shazeer, Niki Parmar, et al. [Attention Is All You Need](https://arxiv.org/abs/1706.03762)[EB/OL]. arXiv:1706.03762, 2017.
61. **[brown2020gpt3]** Tom B. Brown, Benjamin Mann, Nick Ryder, et al. [Language Models are Few-Shot Learners](https://arxiv.org/abs/2005.14165)[EB/OL]. arXiv:2005.14165, 2020.
62. **[radford2021clip]** Alec Radford, Jong Wook Kim, Chris Hallacy, et al. [Learning Transferable Visual Models From Natural Language Supervision](https://proceedings.mlr.press/v139/radford21a.html)[C] // Proceedings of the 38th International Conference on Machine Learning. PMLR, 2021, 139: 8748-8763.
63. **[zitkovich2023rt2]** Brianna Zitkovich, Tianhe Yu, Sichun Xu, et al. [RT-2: Vision-Language-Action Models Transfer Web Knowledge to Robotic Control](https://proceedings.mlr.press/v229/zitkovich23a.html)[C] // Proceedings of The 7th Conference on Robot Learning. PMLR, 2023, 229: 2165-2183.
64. **[kim2024openvla]** Moo Jin Kim, Karl Pertsch, Siddharth Karamcheti, et al. [OpenVLA: An Open-Source Vision-Language-Action Model](https://arxiv.org/abs/2406.09246)[EB/OL]. arXiv:2406.09246, 2024.
65. **[black2024pi0]** Kevin Black, Noah Brown, Danny Driess, et al. [π₀: A Vision-Language-Action Flow Model for General Robot Control](https://arxiv.org/abs/2410.24164)[EB/OL]. arXiv:2410.24164, 2024.

## 引用规范说明

- 论文正文与开题报告中建议统一引用 `papers/references.bib` 中的 BibTeX key（例如 `@hansen2024tdmpc2` 或 `\cite{hansen2024tdmpc2}`）。
- 本手册中 GB/T 7714-2015 格式超过 3 名作者的条目按标准保留前 3 名并加 `et al`；完整作者列表见 `references.bib`。
- 严禁引用未收录于本库且未经原文或出版方核验的编号。
