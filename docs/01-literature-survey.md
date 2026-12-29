# 文献综述：世界模型在机械臂操作中的应用

> 文档定位：开题与论文撰写阶段的领域总览。所有标注 BibTeX key 与 arXiv 编号的文献均已通过 `export.arxiv.org` API 或 IEEE DOI 实时核验，并与 [`papers/references.bib`](../papers/references.bib) / [`papers/bibliography.md`](../papers/bibliography.md) 保持一致；未编造任何未经核实的编号或实验指标。  
> 专题延伸：主流仿真平台、基准版本演进（Meta-World v1/v2/v3）与世界模型评测体系详见 [05-benchmarks-and-metrics-survey.md](05-benchmarks-and-metrics-survey.md)。

---

## 1. 世界模型在机械臂操作中的形式化定义与作用

在机器人控制语境下，**世界模型（World Model）**通常学习环境的潜在状态转移与结果反馈（经典奠基：`ha2018worldmodels` `arXiv:1803.10122`、`hafner2019planet` `arXiv:1811.04551`；2025–2026 领域综述：`li2025embodiedwmsurvey` `arXiv:2510.16732`、`zhang2025maniwmsurvey` `arXiv:2511.02097`、`hou2026robotwmsurvey` `arXiv:2605.00080`）：

- **观测编码**：$z_t = E_\phi(o_t)$，将高维视觉观测 $o_t$（RGB、深度或多视角图像）及可选的本体感知状态（关节角、末端位姿、夹爪开合）映射到紧致表征 $z_t$。
- **动作条件动力学预测**：$\hat{z}_{t+1} = f_\theta(z_t, a_t)$（或序列自回归 / 扩散形式 $\hat{z}_{t+1:t+H} = f_\theta(z_{t-k:t}, a_{t:t+H-1})$），刻画机械臂执行动作 $a_t$ 后环境与被操作物体的状态演化。
- **奖励 / 价值 / 目标距离度量**：$\hat{r}_t = R_\psi(z_t, a_t)$、$\hat{V}(z_t)$，或在无奖励场景下直接计算预测表征与目标表征的距离 $d(\hat{z}_{t+H}, z_g)$。

在机械臂操作任务中，世界模型主要以三种方式参与决策：

1. **想象空间强化学习（Imagination-based RL）**：在学习到的动力学模型中生成大量虚拟 rollout 轨迹，训练 actor-critic 策略，显著降低真实环境/高开销仿真的交互样本需求（代表：`hafner2020dreamer`、`hafner2021dreamerv2`、`hafner2023dreamerv3`、`wu2022daydreamer`）。
2. **测试时规划（Test-Time Planning / Model-Based Planning）**：在执行时刻给定任务奖励或目标图像，使用 CEM（Cross-Entropy Method）或 MPPI（Model Predictive Path Integral，`williams2017mppi`）在潜空间或特征空间搜索最优动作序列，以 MPC 方式滚动执行（代表：`chua2018pets`、`hansen2022tdmpc`、`hansen2024tdmpc2`、`zhou2025dinowm`、`assran2025vjepa2`）。
3. **合成数据引擎与策略评测器（Data Engine & Policy Evaluator）**：利用动作条件视频生成模型为下游策略合成带动作标注的虚拟轨迹，或在不启动真实机械臂/物理仿真的前提下预演与评测候选策略（代表：`yang2023unisim`、`zhu2025irasim`、`nvidia2025cosmos`、`huang2025enerverse`、`jang2025dreamgen`、`li2025worldeval`）。

---

## 2. 四大主流技术范式对比

2022–2026 年，机械臂世界模型正明显从“像素级重建”转向“解码器无关的语义/特征空间预测”以及“大规模预训练视频基础模型 + 轻量动作条件适配”。

| 技术范式 | 典型代表工作（BibTeX Key / Verified ID） | 预测空间 | 算力需求 | 单卡 8GB 可行性 | 样本效率与特点 | 主要优缺点 |
| --- | --- | --- | --- | --- | --- | --- |
| **1. 隐空间动力学 + Model-Based RL** | **DreamerV3**（`hafner2023dreamerv3`, `arXiv:2301.04104`）、**DayDreamer**（`wu2022daydreamer`, `arXiv:2206.14176`）、**TD-MPC**（`hansen2022tdmpc`, `arXiv:2203.04955`）、**TD-MPC2**（`hansen2024tdmpc2`, `arXiv:2310.16828`）及衍生 **BMPC**（`wang2025bmpc`, `arXiv:2503.18871`）、**TD-M(PC)²**（`lin2025tdmpc2constraint`, `arXiv:2502.03550`）、**Newt**（`hansen2025newt`, `arXiv:2511.19584`） | 紧致隐状态 $z_t$（Dreamer 系带图像解码器，TD-MPC 系无像素解码器、采用 `SimNorm` `lavoie2023simnorm`） | 中–低 | **高**（本机实测 `TD-MPC2` + `Meta-World v3` 峰值显存仅 `609–619 MiB`） | 交互样本效率显著高于无模型 RL；TD-MPC2 面向连续控制且可多任务扩展 | 优点：工程链路成熟、推理快、易做严格消融<br>缺点：跨场景零样本泛化较弱，强依赖任务定义或奖励函数 |
| **2. 非重建表征预测 / JEPA 与预训练视觉特征 WM** | **DINOv2**（`oquab2023dinov2`, `arXiv:2304.07193`）、**I-JEPA**（`assran2023ijepa`, `arXiv:2301.08243`）、**V-JEPA**（`bardes2024vjepa`, `arXiv:2404.08471`）、**DINO-WM**（`zhou2025dinowm`, `arXiv:2411.04983`）、**V-JEPA 2 / 2-AC**（`assran2025vjepa2`, `arXiv:2506.09985`）、**V-JEPA 2.1**（`murlabadia2026vjepa21`, `arXiv:2603.14482`） | 冻结视觉/视频骨干的 patch 或时空特征空间（Decoder-free） | DINO-WM：中–低<br>V-JEPA 2 预训练：极高；AC 微调/推理：中高 | **DINO-WM 较高**<br>V-JEPA 2 仅建议推理或用云端卡微调 | 避免把模型容量浪费在背景纹理与光照像素重建上，支持目标图像驱动的零样本测试时规划 | 优点：对视觉干扰更鲁棒、语义/空间表征强、切合 2025–2026 主流趋势<br>缺点：目标图像指定限制部分任务表达；多步长时程规划耗时较高 |
| **3. 动作条件视频生成世界模型** | **UniPi**（`du2023unipi`, `arXiv:2302.00111`）、**UniSim**（`yang2023unisim`, `arXiv:2310.06114`）、**AVDC**（`ko2023avdc`, `arXiv:2310.08576`）、**RoboDreamer**（`zhou2024robodreamer`, `arXiv:2404.12377`）、**IRASim**（`zhu2025irasim`, `arXiv:2406.14540`）、**NVIDIA Cosmos**（`nvidia2025cosmos`, `arXiv:2501.03575`）、**EnerVerse**（`huang2025enerverse`, `arXiv:2501.01895`）、**DreamGen**（`jang2025dreamgen`, `arXiv:2505.12705`） | 像素/视频隐空间（DiT / Video Diffusion / 自回归视频扩散） | 高–极高 | **低**（训练通常需多卡 24GB–80GB；单卡仅适合轻量推理/小分辨率验证） | 可视化直观，能充当神经物理仿真器与合成“神经轨迹”数据引擎 | 优点：多视角与真实感强、可与数据扩增/策略评测无缝结合<br>缺点：训练与推理成本极高，易出现“视觉逼真但物理失真”幻觉 |
| **4. 世界模型与 VLA 融合（World-Action Models）** | **DreamVLA**（`zhang2025dreamvla`, `arXiv:2507.04447`，联合预测动态、空间、语义世界知识与扩散动作块） | 多模态视觉-语言-动作联合空间 | 高 | **低**（需云端算力做微调） | 将结构化世界知识预测（动态区域引导的动态/空间/语义线索）融入 VLA 闭环决策 | 优点：兼顾语言指令理解与物理动态前瞻<br>缺点：系统复杂、数据与显存门槛高，定位问题难度大 |

### 前沿原 Tier 3 重点工作核验摘要

原开题阶段列为待核验线索的前沿工作均已完成 `export.arxiv.org` API 核验：

- **NVIDIA Cosmos**（`nvidia2025cosmos`, `arXiv:2501.03575`, 2025）：面向 Physical AI 的世界基础模型平台，包含视频策展管线、扩散/自回归预训练世界基础模型、定制视频分词器及机器人/驾驶后训练示例。
- **EnerVerse**（`huang2025enerverse`, `arXiv:2501.01895`, NeurIPS 2025）：采用分块自回归视频扩散与稀疏上下文记忆的多视角具身世界模型，配套 `EnerVerse-D`（结合 4DGS 的数据引擎）与 `EnerVerse-A`（动作块策略头）。
- **DreamGen**（`jang2025dreamgen`, `arXiv:2505.12705`, 2025）：四阶段管线——微调图像到视频模型、生成多样化合成视频、通过逆动力学模型恢复伪动作序列形成“神经轨迹”，再训练下游视觉运动策略以实现跨行为/跨环境泛化。
- **DreamVLA**（`zhang2025dreamvla`, `arXiv:2507.04447`, 2025）：避免冗余像素级预测，利用块状结构化注意力将动态、空间与语义世界知识解耦并与扩散动作 Transformer 结合，形成感知-预测-行动闭环。
- **WorldEval**（`li2025worldeval`, `arXiv:2505.19017`, 2025）与 **RoboWM-Bench**（`jiang2026robowmbench`, `arXiv:2604.19092`, 2026）：分别从“在线真实策略评估代理（`Policy2Vec`）”与“物理仿真闭环可执行性验证”切入，弥补通用视频指标的不足。

### 核心范式演进趋势

1. **去像素重建化（Decoder-free Shift）**：仅预测像素容易耗费容量拟合背景纹理、阴影等与控制无关的细节；`zhou2025dinowm` 和 `assran2025vjepa2` 证明，在冻结的强视觉/视频表征空间里预测动力学，更能聚焦物体位置、形状与交互关系；`hansen2024tdmpc2` 则在连续控制在线 RL 中验证了无解码器隐空间预测的高样本效率。
2. **决策时计算（Test-Time Planning）回归**：相比单纯的前馈模仿学习策略（OOD 场景易失效），利用世界模型在推理阶段做 CEM/MPPI 规划搜索（含 `wang2025bmpc`、`lin2025tdmpc2constraint` 等后续改进），正在成为提升泛化与鲁棒性的关键途径。
3. **互联网无标注视频 + 少量机器人动作数据**：`assran2025vjepa2` 与 `murlabadia2026vjepa21` 展示了“大规模无动作视频自监督预训练 + 少量机器人交互视频动作条件后训练”的范式优势，降低了对大规模真机遥操作数据的依赖。
4. **合成数据引擎化与物理可执行性评测兴起**：`huang2025enerverse`、`jang2025dreamgen` 推动视频世界模型成为数据引擎，而 `li2025worldeval`、`jiang2026robowmbench` 则标志着社区开始系统正视生成视频的物理一致性与闭环可执行性。

---

## 3. 机械臂操作场景的核心技术挑战

在将该领域转化为毕业设计问题时，建议聚焦以下 1–2 个具体瓶颈，而不是试图“面面俱到”：

1. **接触丰富动力学建模与价值估计不稳定**：推滑、抓握、开关门、插孔等操作包含瞬时碰撞、摩擦突变与双物耦合，微小的预测误差或 Q 值过估计会导致抓取滑脱或训练中段振荡（本课题 `mw-door-open` 实测基线即在 15k 步达到 `1.0` 成功率后于 20k 步骤降至 `0.2`）。
2. **视觉遮挡与 3D 几何 / 本体感知对齐**：机械臂在靠近目标时常出现手眼/第三视角自遮挡；纯 2D RGB 潜特征缺少显式深度与 3D 刚体变换先验，容易丢失精确位姿信息。
3. **长时程自回归误差累积（Compounding Error）**：随着预测步长 $H$ 增大，隐空间或视频隐空间中的单步偏差会被逐步放大（参考 `janner2019mbpo`、`yu2020mopo` 对模型误差与悲观/短步长控制的经典分析），使多阶段操作规划失效。
4. **动作-帧精确对齐（Fine-Grained Action-Frame Alignment）**：早期视频模型经常忽视夹爪开合状态或混用双臂动作，因此 `zhu2025irasim` 引入了帧级动作条件模块（`Frame-Ada`）。
5. **规划效率与实时性矛盾**：CEM/MPPI 在每次决策时需要并行展开大量候选轨迹，如果世界模型本身是大型 Transformer 或扩散模型，闭环控制频率会显著下降。
6. **评测鸿沟与 Sim-to-Real 迁移**：高视频生成指标（FVD/PSNR/SSIM）甚至高密集塑形奖励，都**不等于**真实操作物理可执行。`jiang2026robowmbench` 通过将预测视频转化为可执行动作并在仿真中验证，揭示了视觉合理性与具身可执行性之间的落差；本课题 `mw-door-open` 实测中同样观察到 `45k` 步奖励最高（`1530.63`）但成功率仅 `0.5` 的奖励—成功率脱节现象。

---

## 4. 主流仿真平台与评测基准概览

> 完整多维对比（含 `DMControl`、`robosuite`、`ManiSkill2`、`Meta-World v1/v2/v3` 演进及 `WorldModelBench`/`EWMBench`/`RoboWM-Bench` 评测指标分析）详见专题综述 [05-benchmarks-and-metrics-survey.md](05-benchmarks-and-metrics-survey.md)。

| 仿真平台 / 基准 | 代表文献（BibTeX Key / Verified ID） | 底层引擎 | 任务与特性 | 8GB 显存 / 53G 磁盘友好度 | 在本课题中的定位 |
| --- | --- | --- | --- | --- | --- |
| **Meta-World v3 / Meta-World+** | `yu2019metaworld`（`arXiv:1910.10897`）、`mclean2025metaworldplus`（`arXiv:2505.11289`） | MuJoCo（`todorov2012mujoco`） | 50 个 Sawyer 单臂桌面操作任务，标准化 Gymnasium `v3` API | **极高**（在线 RL 免大数据集；实测峰值显存 `609–619 MiB`） | **已锁定主基准**（纯仿真验证） |
| **ManiSkill2 / ManiSkill3** | `gu2023maniskill2`（`arXiv:2302.04659`）、`tao2024maniskill3`（`arXiv:2410.00425`） | SAPIEN（GPU 并行） | 覆盖 12 领域刚体/软体/移动操作/灵巧手，ManiSkill3 达 `30,000+ FPS` | **高**（需实测 Vulkan；下载演示帧占磁盘） | 后续高吞吐视觉扩展候选 |
| **LIBERO / LIBERO-Plus** | `liu2023libero`（`arXiv:2306.03310`）、`fei2025liberopus`（`arXiv:2510.13626`） | MuJoCo / robosuite（`zhu2020robosuite`） | 130 个语言条件任务；LIBERO-Plus 增加 7 维 OOD 扰动压力测试 | **中高**（偏重 VLA 与语言扰动评测） | 鲁棒性扰动评测方法论借鉴 |
| **RLBench** | `james2019rlbench`（`arXiv:1909.12271`） | CoppeliaSim | 100 个程序化多步骤、语言条件操作任务 | **中**（CoppeliaSim 部署较繁琐） | 多步骤语义任务参照 |
| **RoboTwin 2.0** | `chen2025robotwin2`（`arXiv:2506.18088`） | SAPIEN | 50 个双臂任务、5 种本体、`RoboTwin-OD`（731 实例）、5 轴域随机化 | **中**（资产与合成数据开销较高） | 双臂协调与域随机化参照 |

*(注：`tassa2018dmcontrol` 用于连续控制算法对比；`chi2023diffusionpolicy` 所引入的 2D Push-T 常被 `zhou2025dinowm` 用于早期原型验证，因缺少 3D 机械臂运动学不作为本课题主基准。)*

---

## 5. 小结：面向毕业设计的文献判断

[论文第 2 章](../thesis/chapters/02-related-work.tex)补充了从视觉示教、语言预训练到视觉语言动作模型（VLA）的发展。代表方法和原文见[补充阅读](../papers/reading-list.md)。答辩中可以用同一个开门例子区分三类问题。

| 问题 | 方法与作用 | 本课题的实现边界 |
| --- | --- | --- |
| 指令中的门在哪里？ | 图文对齐建立语义联系，实际定位还需要几何或学习方法 | 由仿真器给定状态和目标，未做视觉定位 |
| 下一步做什么？ | RT-2、OpenVLA 等从指令和图像生成动作，π₀ 可生成连续动作段 | TD-MPC2 的策略先验从潜状态产生候选动作，未训练 VLA |
| 这样做会发生什么？ | 动作条件世界模型推演状态变化，供规划器对候选动作评分 | 以在线规划和直接执行策略均值的配对比较为重点，区分开门和保持 |

[开门三次训练](../experiments/door-baseline/README.md)显示，首轮中段的明显回落没有在其他种子的同一时段重现。价值过估计和动力学误差仍是假设。优先复核在线规划的作用，按[研究计划](02-thesis-directions-and-plan.md)落实实物条件，原[改进方案](../papers/notes/td-mpc2-improvements.md)保留作备选。
