# 机械臂仿真引擎、操作基准与世界模型评测体系综述

> 文档定位：本科毕业设计「世界模型在机械臂操作中的应用」专题调研（支撑开题报告、第二章相关工作与实验章节设计）。  
> 核验说明：本文引用的全部 arXiv 编号、标题、首作者、发表日期与核心事实均经 `export.arxiv.org` API 或官方文档实时核验；本机硬件与性能数据均引自 [experiments/env-info.md](../experiments/env-info.md) 与 [experiments/baseline-tdmpc2.md](../experiments/baseline-tdmpc2.md) 实测记录，严禁编造任何未测指标。  
> 引用对齐说明：本文全部 **19 篇**引用（含 18 篇 arXiv 文献 + 1 篇 IEEE DOI 文献）均已与 [`papers/references.bib`](../papers/references.bib) 100% 对齐 BibTeX key。

---

## 1. 概述：为何仿真基准与评测指标决定毕设成败

在机械臂世界模型研究中，**仿真基准**决定了任务动力学复杂度、算力与磁盘门槛以及与文献的可比性，而**评测指标**决定了我们衡量的是“画面像不像”“奖励高不高”还是“机器人能不能真正完成操作”。

对于本科毕业设计（纯仿真验证边界、单卡 **RTX 5060 Laptop 8 GB VRAM**、根分区 `/` 可用 **`53G`**），如果盲目选用依赖重型渲染集群、数 GB–数十 GB 离线多视角数据集或双臂复杂资产的平台，很容易在环境搭建和数据 IO 上耗尽周期；反之，如果只使用过于简单的 2D 推块任务，又难以体现 3D 机械臂接触与铰接体操作的真实挑战。

本文从**底层物理引擎 → 主流机械臂操作基准 → 世界模型评测体系与“视觉质量—物理可执行性鸿沟” → 本课题主基准（`Meta-World v3`）选型论证与客观局限**四个层面进行系统梳理。

---

## 2. 底层物理引擎与主流机械臂操作基准多维对比

### 2.1 底层物理仿真引擎概览

| 引擎 | 代表基准 | 核心定位与优势 | 局限性与本机适配情况 |
| --- | --- | --- | --- |
| **MuJoCo**（Todorov et al., IROS 2012, DOI: `10.1109/IROS.2012.6386109`, pp. 5026–5033） | DMControl、robosuite、Meta-World v3、LIBERO | 面向多关节刚体与接触动力学求解的经典引擎，模型轻量、接触求解稳定、开源易装；支持 `MUJOCO_GL=egl` 无头渲染 | 原生单实例 CPU 物理步进为主（虽有 MJX 但复杂接触规模受限）；本机 `.venv` 已实测安装 `mujoco==3.3.0` 并通过 `egl` 渲染 |
| **SAPIEN** | ManiSkill2、ManiSkill3、RoboTwin / 2.0 | 面向具身智能与渲染协同的仿真框架，在 ManiSkill3 中支持 GPU 并行物理仿真与并行渲染 | 对 Vulkan / GPU 显存与驱动配置要求高于轻量 MuJoCo 场景；本机仅确认 `libvulkan.so.1` 存在，**尚未**在 Python 侧实测 Vulkan 渲染 |
| **CoppeliaSim**（原 V-REP） | RLBench | 内置丰富的机械臂逆运动学、路径规划与多传感器插件，适合流程化任务编排 | 无头部署与 WSL2/Linux 容器配置相对繁琐，运行吞吐量通常低于原生 MuJoCo 与 GPU 并行引擎 |

### 2.2 八大主流连续控制与机械臂操作基准对比

> 表格中所有规模与特性均来自对应已核验 arXiv 论文摘要或 Farama 官方文档；本机实测状态单独标注。

| 基准 | 论文与已核实编号 | 底层引擎 | 机械臂 / 形态 | 任务规模与套件特性 | 观测 / 条件接口 | 磁盘与 8 GB 显存友好度 | 在世界模型研究中的典型定位 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **DMControl** | *DeepMind Control Suite*（Tassa et al., 2018, `arXiv:1801.00690`） | MuJoCo | 通用连续控制（倒立摆、行走、四足、简单手指等） | 标准化连续控制任务集，API 统一 | 状态 / 像素 | **极高** | RL 与世界模型（DreamerV3、TD-MPC2）算法稳定性与样本效率基准；但**缺少**典型桌面机械臂操作（开关门、抓放） |
| **Meta-World（v1 / v2 / v3 / Meta-World+）** | *Meta-World*（Yu et al., 2019, `arXiv:1910.10897`）；*Meta-World+*（McLean et al., 2025, `arXiv:2505.11289`） | MuJoCo | Sawyer 单臂（桌面） | **50 个**操作任务；含 `MT1/MT10/MT50`（多任务）与 `ML1/ML10/ML45`（元学习） | `state`（39 维）/ 可渲染 RGB；支持 `reward_func_version` `v1`/`v2` 与 Gymnasium 标准 `v3` 接口 | **极高**（在线 RL 免离线数据集；本机实测 50k 步峰值显存 `609–619 MiB`，`logs/` 总计 `127M`） | 多任务/在线 MBRL 经典强基线；**本课题已锁定主基准** |
| **robosuite** | *robosuite*（Zhu et al., 2020, `arXiv:2009.12293`） | MuJoCo | 模块化多机型单/双臂 | 模块化仿真框架，支持多传感器与多机械臂基准构建（LIBERO 底层依托） | 状态 / 多视角 RGB-D / 本体 | **高** | 灵活自定义操作任务、控制器与模仿学习基准 |
| **ManiSkill2** | *ManiSkill2*（Gu et al., 2023, `arXiv:2302.04659`） | SAPIEN | 单臂 / 移动操作等 | 统一可泛化操作基准，强调物体拓扑与几何多样性及全动态仿真 | 状态 / 点云 / RGB-D | **中高** | 面向几何泛化操作技能与刚体/铰接体操作评测 |
| **ManiSkill3** | *ManiSkill3*（Tao et al., 2024, `arXiv:2410.00425`） | SAPIEN（GPU 并行） | 单臂、双臂、移动操作、人形、灵巧手 | 覆盖 **12 个领域**、写实资产与数字孪生，论文报告基准环境达 `30,000+ FPS`、比其他平台快 `10–1000×` 且显存降 `2–3×`；含百万级演示帧 | 状态 / RGB / 点云 / 体素 | **高**（但需实测 Vulkan 并行渲染；下载演示帧会增加磁盘压力） | 下一代高吞吐视觉 RL 与世界模型训练/评测平台 |
| **LIBERO** | *LIBERO*（Liu et al., 2023, `arXiv:2306.03310`） | MuJoCo / robosuite | Franka Panda 单臂 | **130 个**语言条件任务：`LIBERO-Spatial`（10）、`LIBERO-Object`（10）、`LIBERO-Goal`（10）、`LIBERO-Long`（10）及 `LIBERO-90`（与 Long 合并称 `LIBERO-100`） | 语言指令 + 多视角 RGB + 本体状态 | **中高**（下载演示数据集占用额外磁盘，原版部分套件对前沿 VLA 已近饱和） | 终身学习、语言条件策略与多任务迁移评测 |
| **LIBERO-Plus** | *LIBERO-Plus*（Fei et al., 2025, `arXiv:2510.13626`） | MuJoCo / robosuite | Franka Panda 单臂 | 沿 **7 个扰动维度**（物体布局、相机视角、机器人初始状态、语言指令、光照、背景纹理、传感器噪声）系统压力测试；论文揭示多款 SOTA VLA 成功率可从 `95%` 骤降至 `30%` 以下 | 同 LIBERO（增加受控 OOD 扰动） | **中高**（偏重评测鲁棒性与扰动敏感度） | 揭示高基准分下的脆性与抗扰动泛化能力 |
| **RLBench** | *RLBench*（James et al., 2019, `arXiv:1909.12271`） | CoppeliaSim | 单臂 | **100 个**程序化操作任务，覆盖多步骤、语言条件与稀疏/密集奖励 | 语言指令 + 多视角 RGB-D / 点云 | **中**（CoppeliaSim 部署维护成本高） | 语义丰富的多步骤模仿学习与小样本操作评测 |
| **RoboTwin** | *RoboTwin*（Mu et al., 2025, `arXiv:2504.13059`） | SAPIEN | 双臂 | 生成式数字孪生双臂基准，结合 3D 生成基础模型与 LLM 自动生成多样化专家数据 | 多视角视觉 + 双臂动作 | **中** | 双臂协调与真实对齐数字孪生评测 |
| **RoboTwin 2.0** | *RoboTwin 2.0*（Chen et al., 2025, `arXiv:2506.18088`） | SAPIEN | **5 种**机器人本体（双臂） | **50 个**双臂任务；含 `RoboTwin-OD`（**147 类 / 731 个**带语义与操作标注的物体实例）；沿 **5 轴**域随机化（杂物、光照、背景、桌面高度、语言） | 多视角视觉 + 语言 + 双臂动作 | **中**（复杂资产与生成式数据对显存/磁盘压力较高） | 强域随机化双臂操作数据合成与 Sim-to-Real 泛化 |

*(补充说明：2D 物理操作基准 **Push-T** 随 *Diffusion Policy*（Chi et al., 2023, `arXiv:2303.04137`）广泛流行，并被 `DINO-WM`（`arXiv:2411.04983`）用作核心 2D 测试平台，但它属于平面推块任务，不含 3D 机械臂运动学与夹爪交互，因此不作为本课题 3D 操作主基准。)*

---

## 3. Meta-World v1 / v2 / v3 与 Meta-World+ 演进厘清

在阅读与复现 TD-MPC2 等历史文献时，极易混淆 Meta-World 的 `v1`、`v2`、`v3` 后缀。结合 *Meta-World*（`arXiv:1910.10897`）、*Meta-World+*（`arXiv:2505.11289`）与 Farama 官方维护文档，核心区别如下：

1. **奖励版本（`v1` vs `v2`）**：
   - `v1`（`reward_func_version='v1'`）：早期原始密集塑形奖励，不同任务间量纲跨度极大（部分任务累计回报高达数十万），易使多任务算法偏向高回报量级任务。
   - `v2`（`reward_func_version='v2'`）：重新设计的归一化/塑形更合理的密集奖励，使 `MT1/MT10/MT50` 多任务学习更稳定、成功率更高。
2. **环境与 API 版本（`v3` 与 `Meta-World+`）**：
   - Farama 接手维护的现代 `metaworld`（本机实测 `metaworld==3.1.2`）中，`reach-v3`、`door-open-v3-goal-observable` 等 **`v3` 后缀主要指面向 `Gymnasium` 标准重构的代码与环境 API 层**（移除历史遗留的 `gym==0.21` 与 `mujoco-py` 依赖，统一 `reset()` 2 元组与 `step()` 5 元组 `obs, reward, terminated, truncated, info` 返回签名），同时保留显式指定 `reward_func_version` 以复现历史 `v1`/`v2` 实验的能力。
   - *Meta-World+*（McLean et al., 2025, `arXiv:2505.11289`）系统梳理了 2019 年以来文献中大量未记录的环境改动导致的不可比问题，提供标准化、可复现的任务集合与更清晰的工程接口。
3. **本课题适配口径**：上游 `src/tdmpc2`（commit `332f19e4`）原代码调用 `ALL_V2_ENVIRONMENTS_GOAL_OBSERVABLE['...-v2-goal-observable']`（旧版 `gym` 签名）；我们在本机已适配为 `ALL_V3_ENVIRONMENTS_GOAL_OBSERVABLE['...-v3-goal-observable']` + `mujoco==3.3.0` + `gymnasium==1.4.0`（保留 `action repeat=2`、`max_episode_steps=100`、`obs=(39,)`、`action_dim=4`）。在论文实验章节中**必须显式声明**这一版本口径，确保与旧文献 `v2` 曲线比较时学术表述严谨。

---

## 4. 世界模型评测体系：从视频保真度到物理可执行性

世界模型的评测不能仅停留在“训练 loss 下降”或“生成视频清晰”，而应覆盖**闭环控制效能、模型内部动力学质量、计算实时性**以及**视觉质量与物理可执行性之间的鸿沟**四个维度。

### 4.1 闭环操作与计算效率指标（本课题核心定量指标）

| 指标维度 | 具体指标 | 定义与计算口径 | 在本课题中的作用与注意事项 |
| --- | --- | --- | --- |
| **任务完成能力** | **成功率（Success Rate, `episode_success`）** | 评估回合结束时环境原生 `info['success']` 的均值（本课题每评测点 `eval_episodes=10`，正式对比建议多 seed `>= 3` 报均值 ± 标准差） | 最直观、最不易被奖励作弊（reward hacking）欺骗的主指标；例如 `mw-door-open` 实测出现过 `45k` 步奖励最高（`1530.63`）但成功率仅 `0.5` 的显著脱节现象 |
| **策略质量** | **累积回报（Episode Return, `episode_reward`）** | 回合内所有环境步（经 `action repeat=2` 累加）密集奖励之和 | 反映任务推进进度，但必须与 `episode_success` 并列报告，严禁仅凭回报宣称任务成功 |
| **样本效率** | **环境交互步数 / 达到阈值步数** | 到达目标成功率（如 `0.5`、`0.8`、`0.9`）所需的环境步数与整条学习曲线下面积（AUC） | 体现 Model-Based RL（如 TD-MPC2）的核心优势；须统一 `action repeat` 与 `seed_steps` 计数口径 |
| **动力学建模精度** | **开环潜空间漂移误差（Open-loop Rollout Error）** | 从真实编码 $z_t = E(o_t)$ 出发仅凭动作序列自回归展开 $h=1\dots H$ 步，比较 $\hat{z}_{t+h}$ 与真实编码 $E(o_{t+h})$ 的 MSE / 分组 KL / 余弦距离，及奖励预测误差 | 直接诊断**长时程自回归误差累积**与接触突变处模型失准，适合作为 `SimNorm` 单纯形一致性改进的直接机理指标 |
| **规划与推理效率** | **单步规划延迟（ms/act）、训练吞吐（s/100 步）、峰值显存（MiB）** | 同步 CUDA 计时的单次 `agent.act()` 与 `agent.update()` 耗时；`nvidia-smi` 整卡显存 vs PyTorch `max_memory_allocated` 须分开标注 | 决定闭环控制实时性与单卡复现成本；本课题已实测 `compile=false` 下约 `19.0ms/act`、`16.6ms/upd`（未开 TF32），整卡峰值 `609–619 MiB` |
| **鲁棒性与泛化** | **受控扰动下降幅度（Performance Drop）** | 借鉴 *LIBERO-Plus*（`arXiv:2510.13626`）思路，在状态观测噪声、初始位姿偏移、轻度动力学扰动下统计成功率保持率 | 检验模型是否仅记忆了固定轨迹，还是真正捕获了可泛化动力学 |

### 4.2 视频生成指标 vs 物理可执行性鸿沟

对于动作条件视频生成类世界模型（如 IRASim、Cosmos、EnerVerse），早期研究普遍借用通用视频生成指标：
- **FVD（Fréchet Video Distance）**：由 Unterthiner et al.（2018, `arXiv:1812.01717`）提出，利用预训练时空网络（如 I3D）提取特征分布的 Fréchet 距离衡量视频视觉质量、时序连贯性与多样性。
- **PSNR / SSIM / LPIPS**：逐帧像素误差或感知相似度指标，擅长发现模糊与重影，但对**物理错误**极不敏感——例如物体在未接触夹爪时提前移动、夹爪穿模或物体尺寸异常缩放，在像素/分布指标上仍可能得分很高。

针对这一“**视觉质量高 ≠ 物理可执行**”的核心鸿沟，2025–2026 年出现了一批专门面向世界模型的评测基准：

| 评测基准 | 论文与已核实编号 | 核心评测机制 | 揭示的关键问题 |
| --- | --- | --- | --- |
| **WorldModelBench** | Li et al., 2025, `arXiv:2502.20694` | 针对机器人与自动驾驶等应用领域，围绕指令遵循与物理遵循维度众包收集 **67K** 人类偏好标注（评测 14 个前沿模型），并微调 **2B** 自动化裁判模型（较 GPT-4o 准确率提升 `8.6%`） | 通用视频质量指标会漏判物体尺寸异常变化等违反质量守恒的细微物理违背 |
| **EWMBench** | Yue et al., 2025, `arXiv:2505.09694` | 针对具身世界模型（EWM），从**视觉场景一致性、运动正确性、语义对齐**三个维度构建多维评测工具包与策展数据集 | 通用感知指标无法充分反映具身场景中的动作一致与运动正确性 |
| **WorldEval** | Li et al., 2025, `arXiv:2505.19017` | 提出 `Policy2Vec` 将视频生成模型转化为遵循潜动作的在线世界模拟器，对不同策略/checkpoint 进行排序并充当危险动作安全检测器 | 在真实机器人成对评测中验证了与真机表现的强相关性，探索世界模型替代部分真机评测的可行性 |
| **RoboWM-Bench** | Jiang et al., 2026, `arXiv:2604.19092` | **以具身可执行性为核心**：基于 real-to-sim 场景重建，将生成的人手/机器人操作视频转化为具身动作序列，并在物理仿真环境中闭环执行验证 | 明确观测到**视觉合理性与具身可执行性并不总是一致**；空间推理、接触预测与非物理几何畸变是复杂长时程操作失败的主因 |

**对本课题的方法论启示**：
- 虽然本课题主基线 `TD-MPC2` 属于无像素解码器的隐空间判别式世界模型（不直接生成未来 RGB 视频，因此**不适用** FVD/PSNR 等视频生成指标），但上述前沿基准揭示的规律完全相通：**“代理指标高（视频 FVD 好 / 密集奖励高）≠ 物理操作成功”**。
- 在我们的 `mw-door-open`（`seed=1`）基线实验中已经实证了这一现象：`45k` 步取得了最高评估奖励 **`1530.63`**，成功率却仅为 **`0.5`**（低于 `15k` 步奖励 `1417.77` 时的 **`1.0`**）。因此，本课题必须坚持**以物理仿真原生成功率 `episode_success` 为核心主指标**，并辅以开环潜空间漂移误差、单步规划耗时与失败 rollout 视频分析形成闭环证据链。

---

## 5. 本课题选择 `Meta-World v3` 作为主基准的论证与客观局限

### 5.1 结合本机实测条件的合理性论证

根据 [experiments/env-info.md](../experiments/env-info.md) 与 [experiments/baseline-tdmpc2.md](../experiments/baseline-tdmpc2.md) 的实测数据，本课题运行环境为 **Ubuntu 24.04.5 LTS + RTX 5060 Laptop（`8151 MiB`, `sm_120`）+ RAM `30 GiB` + 根分区 `/` 剩余 `53G`（`82%`）**：

1. **算力与显存裕度极大**：在线单任务 `TD-MPC2` + `Meta-World v3` 实测整卡峰值显存仅 **`609–619 MiB`**（不足 8 GB 的 8%），`50,000` 步训练实测仅需 **`27m38s–29m50s`**，完全支持在单卡笔记本上完成多任务、多 seed（`>= 3`）和 `2×2` 消融实验矩阵。
2. **磁盘开销极小（适应 `53G` 剩余空间）**：无需下载数十 GB 的离线专家轨迹或视频生成数据集；已完成 smoke test 与两个 50k 基线的 `logs/` 总计仅 **`127M`**（含 2 个 `42M` `final.pt` 与全部评估 `.mp4` 视频）。
3. **工程生态现代化与可复现性强**：`metaworld==3.1.2` + `mujoco==3.3.0` + `gymnasium==1.4.0` 彻底摆脱了旧版 `mujoco-py` / `gym==0.21` 的编译与依赖地狱，在 `MUJOCO_GL=egl` 下可直接无头渲染 `384×384` `corner2` 视角视频；且 `Meta-World+`（`arXiv:2505.11289`）为标准化对比提供了权威依据。
4. **任务层次丰富且梯队清晰**：50 个桌面操作任务可自然划分难度梯队——如基础到达（`mw-reach`）、铰接体/接触操作（`mw-door-open`、`mw-drawer-open`）、推动与抓放（`mw-push`、`mw-pick-place`），适合系统验证改进方法在不同接触复杂度下的收益边界。
5. **与主基线高度契合**：`TD-MPC2` 官方仓库（`nicklashansen/tdmpc2`）本身即覆盖 Meta-World 系列任务，可做最小化适配（3 文件 37+/23-）直接复现。

### 5.2 客观局限性与缓解策略（学术诚实声明）

在毕业论文中应主动、如实披露 `Meta-World v3` 主基准的以下局限，切忌过度外推：

1. **纯仿真边界（无真机部署）**：所有结论严格限定于 MuJoCo 刚体接触仿真验证；在未接入实体机械臂的情况下，绝不宣称 Sim-to-Real 物理迁移有效性。
2. **单一机械臂本体与桌面场景**：仅使用 Sawyer 单臂与相对规整的桌面刚体/铰接体，缺乏双臂协调（如 RoboTwin 2.0）、软体/可形变物体（如 ManiSkill3 部分任务）以及复杂家庭杂物背景。
3. **状态观测为主（`obs=state`）**：当前 39 维本体与物体状态观测省略了视觉感知噪声、背景纹理变化与自遮挡挑战；若后续算力与周期允许，可补充轻度观测噪声/初始状态扰动评测或选做小规模视觉观测拓展。
4. **密集塑形奖励可能导致代理指标脱节**：如 `mw-door-open` 实测显示的 reward-vs-success gap；缓解方式是同时报告 `episode_success` 与 `episode_reward`，并保留失败视频与诊断曲线。
5. **版本口径差异**：相比 2023–2024 年文献常引用的 `v2` 环境接口，本课题使用现代 `v3`（`metaworld==3.1.2`）API 与 `mujoco==3.3.0`，因此在横向对比时以**同一本地环境下的自复现基线**为严格公平参照，引用原论文数字时显式注明版本与步数差异。
6. **评测回合数与随机种子成本**：单卡串行下每 50k 步耗时约 28–30 分钟，因此正式对比必须合理规划任务子集与 seed 数量（建议核心任务至少 `seed=1,2,3` 报均值 ± 标准差），避免用单 seed 偶然结果下统计结论。

---

## 6. 本章节引用文献核验清单（与 `papers/references.bib` 对齐）

| 简称 | BibTeX Key | 完整核验标题 | 首作者（作者数） | 发表日期 | 标识符 |
| --- | --- | --- | --- | --- | --- |
| MuJoCo | `todorov2012mujoco` | MuJoCo: A physics engine for model-based control | E. Todorov et al. | 2012 (IROS) | DOI: `10.1109/IROS.2012.6386109` (pp. 5026–5033) |
| DMControl | `tassa2018dmcontrol` | DeepMind Control Suite | Yuval Tassa et al. (12) | 2018-01-02 | `arXiv:1801.00690` |
| FVD | `unterthiner2018fvd` | Towards Accurate Generative Models of Video: A New Metric & Challenges | Thomas Unterthiner et al. (6) | 2018-12-03 | `arXiv:1812.01717` |
| RLBench | `james2019rlbench` | RLBench: The Robot Learning Benchmark & Learning Environment | Stephen James et al. (4) | 2019-09-26 | `arXiv:1909.12271` |
| Meta-World | `yu2019metaworld` | Meta-World: A Benchmark and Evaluation for Multi-Task and Meta Reinforcement Learning | Tianhe Yu et al. (10) | 2019-10-24 | `arXiv:1910.10897` |
| robosuite | `zhu2020robosuite` | robosuite: A Modular Simulation Framework and Benchmark for Robot Learning | Yuke Zhu et al. (9) | 2020-09-25 | `arXiv:2009.12293` |
| ManiSkill2 | `gu2023maniskill2` | ManiSkill2: A Unified Benchmark for Generalizable Manipulation Skills | Jiayuan Gu et al. (15) | 2023-02-09 | `arXiv:2302.04659` |
| Diffusion Policy | `chi2023diffusionpolicy` | Diffusion Policy: Visuomotor Policy Learning via Action Diffusion | Cheng Chi et al. (8) | 2023-03-07 | `arXiv:2303.04137` |
| LIBERO | `liu2023libero` | LIBERO: Benchmarking Knowledge Transfer for Lifelong Robot Learning | Bo Liu et al. (7) | 2023-06-05 | `arXiv:2306.03310` |
| ManiSkill3 | `tao2024maniskill3` | ManiSkill3: GPU Parallelized Robotics Simulation and Rendering for Generalizable Embodied AI | Stone Tao et al. (23) | 2024-10-01 | `arXiv:2410.00425` |
| DINO-WM | `zhou2025dinowm` | DINO-WM: World Models on Pre-trained Visual Features enable Zero-shot Planning | Gaoyue Zhou et al. (4) | 2024-11-07 | `arXiv:2411.04983` |
| WorldModelBench | `li2025worldmodelbench` | WorldModelBench: Judging Video Generation Models As World Models | Dacheng Li et al. (13) | 2025-02-28 | `arXiv:2502.20694` |
| RoboTwin | `mu2025robotwin` | RoboTwin: Dual-Arm Robot Benchmark with Generative Digital Twins | Yao Mu et al. (14) | 2025-04-17 | `arXiv:2504.13059` |
| EWMBench | `yue2025ewmbench` | EWMBench: Evaluating Scene, Motion, and Semantic Quality in Embodied World Models | Hu Yue et al. (8) | 2025-05-14 | `arXiv:2505.09694` |
| Meta-World+ | `mclean2025metaworldplus` | Meta-World+: An Improved, Standardized, RL Benchmark | Reginald McLean et al. (12) | 2025-05-16 | `arXiv:2505.11289` |
| WorldEval | `li2025worldeval` | WorldEval: World Model as Real-World Robot Policies Evaluator | Yaxuan Li et al. (5) | 2025-05-25 | `arXiv:2505.19017` |
| RoboTwin 2.0 | `chen2025robotwin2` | RoboTwin 2.0: A Scalable Data Generator and Benchmark with Strong Domain Randomization for Robust Bimanual Robotic Manipulation | Tianxing Chen et al. (26) | 2025-06-22 | `arXiv:2506.18088` |
| LIBERO-Plus | `fei2025liberopus` | LIBERO-Plus: In-depth Robustness Analysis of Vision-Language-Action Models | Senyu Fei et al. (13) | 2025-10-15 | `arXiv:2510.13626` |
| RoboWM-Bench | `jiang2026robowmbench` | RoboWM-Bench: A Benchmark for Evaluating World Models in Robotic Manipulation | Feng Jiang et al. (11) | 2026-04-21 | `arXiv:2604.19092` |
