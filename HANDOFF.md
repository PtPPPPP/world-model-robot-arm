# 交接文档（HANDOFF）— 本科毕业设计「世界模型在机械臂操作中的应用」

> 面向对象：**Codex** 与后续接手开发者
> 主运行环境：**Ubuntu 24.04.5 LTS**（`/home/ptp/world-model-robot-arm`）
> 最后更新：2026-12-30（历史执行流水账已归档至 [docs/CHANGELOG.md](docs/CHANGELOG.md)）

---

## 0. 当前状态与下一步（一屏总览）

- **[2027 届毕业设计要求与提交清单](docs/06-graduation-requirements-2027.md)**：第 2 周提交开题，第 6–7 周中期检查，第 12–13 周送审与查重。Ubuntu 端继续实验时同步核对任务书实物要求、外文译文和论文格式，详见清单第 4 节。
- **Git 与远端**：用 `git status -sb` 检查本地分支，确认在 `main` 且无冲突后执行 `git pull --ff-only origin main`。大体积权重、`logs/`、`outputs/`、`*.mp4` 与第三方克隆 `src/tdmpc2/` 均由 `.gitignore` 忽略。
- **主攻方案**：**方向 B：`TD-MPC2` + 现代 `Meta-World v3`**（上游 `nicklashansen/tdmpc2` commit `332f19e4` + 3 文件补丁 `src/patches/tdmpc2-metaworld-v3.patch`），纯仿真已验证，**默认 `compile=false`**。
- **实测环境快照**：`RTX 5060 Laptop GPU`（`8151 MiB`，`sm_120`，Driver `595.112.07`）、`30 GiB` RAM、根分区 `/` 可用 **`52G`（`82%`）**（`logs/` `296M`，`.venv/` `7.0G`）。详情见 [experiments/env-info.md](experiments/env-info.md)。
- **核心产物最新口径**：
  - 参考文献库：[papers/references.bib](papers/references.bib) **65 条唯一文献**（中英对照 GB/T 7714 手册：[papers/bibliography.md](papers/bibliography.md)）；
  - 论文初稿：[thesis/draft-thesis.pdf](thesis/draft-thesis.pdf) **47 页 A4**（引用 64 条，`main.blg` 零错零警告，Latin Modern + Noto Serif/Sans CJK SC；已同步三种子开门配对结果与最新资源口径）；
  - 到达基线（`mw-reach`，50k 步，`seed=1`）：`20k–45k` 连续 6 次 `1.0`，`50k` `1806.43 / 0.8`（[baseline-tdmpc2.md](experiments/baseline-tdmpc2.md)）；
  - 开门基线（`mw-door-open`，50k 步，**3 个训练种子**）：`50k` 末步成功率 **`76.67%`（样本标准差 `20.82` 个百分点）**，回报 **`1450.36 ± 181.11`**（[door-baseline/README.md](experiments/door-baseline/README.md)）；
  - 固定权重复评（**3 个训练种子已全部补齐**，`101–130` 共 540 回合 + 种子 1 保持诊断 60 回合，详见 [planner-screen/README.md](experiments/planner-screen/README.md)）：
    - `A0` 在三个模型上均 **`30/30` 曾达标**，末步成功 **`16 / 25 / 27`（跨种子均值 `75.56% ± 19.53pp`）**；
    - `policy` 末步成功 **`14 / 25 / 3`（`46.67% ± 36.67pp`）**，种子 3 中 `policy` 有 `24/30` 回落而 `A0` 规划独胜 `24` 次（种子 1 独胜 `7 / 5`，种子 2 独胜 `3 / 3`）；
    - `A1 (β=0)` 五头均值为 `16 / 26 / 29`（`78.89% ± 22.69pp`），`β > 0` 仍无一致正向增益；种子 1 回报倒挂未在种子 2、3 复现。
- **当前外部阻塞**：课题任务书第 4 项要求“在实物中落地应用”，**设备和验收标准均未确定，不得默认获准免做实物**。确认问题模板已备好于 [docs/02-thesis-directions-and-plan.md](docs/02-thesis-directions-and-plan.md) 第 3 节（待用户择机发给导师）。
- **下一步**：
  1. 视需要用全新未筛选评测种子（如 `301–330`）在三个训练种子上统一做确认性主对照（`A0` vs `policy`）；
  2. 并行跟进导师关于实物设备与验收标准的答复（问题模板见 [docs/02-thesis-directions-and-plan.md](docs/02-thesis-directions-and-plan.md) 第 3 节）。

---

## 1. 已完成里程碑速查表

| 阶段 | 状态 | 权威证据入口 |
| --- | --- | --- |
| 2027 年手册要求与开题进度 | 已整理，已检查文档相对路径、逐周计划和关键数值。未重跑仿真或编译论文 | [提交清单](docs/06-graduation-requirements-2027.md)、[开题大纲第 6 节](docs/03-proposal-outline.md) |
| Ubuntu 硬件实测、Python 3.11 隔离环境、CUDA (`sm_120`) 与 EGL 渲染验证 | 已完成 | [experiments/env-info.md](experiments/env-info.md) |
| `TD-MPC2 + Meta-World v3` 3 文件最小补丁、`smoke test` 与 `compile` 探测 | 已完成 | [src/README.md](src/README.md)、[env-info.md §5.4](experiments/env-info.md#54-mw-reach-独立复测2026-12-28纯仿真) |
| 首批 50k 步基线（`mw-reach` 与 `mw-door-open`，`seed=1`） | 已完成 | [experiments/baseline-tdmpc2.md](experiments/baseline-tdmpc2.md) |
| 开门三种子 50k 步基线（`seed=1,2,3`）与归档验收 | 已完成 | [experiments/door-baseline/README.md](experiments/door-baseline/README.md)、[曲线图](assets/figures/door_baseline_seeds.png) |
| 三个训练种子固定权重配对评测（`101–130`，540 回合）+ 种子 1 保持诊断（60 回合）+ 3 项单测 | 已完成 | [experiments/planner-screen/README.md](experiments/planner-screen/README.md)、[all_seeds_summary.csv](experiments/planner-screen/all_seeds_summary.csv)、[诊断图](assets/figures/door_retention.png) |
| 模块化工程框架（`configs/`、`src/wm_robot/`、`scripts/`、`tests/`） | 已完成 | [README.md](README.md) |
| 65 篇核验文献库、Tier 1/2 精读笔记、基准综述、15 周开题大纲、学生导读 | 已完成 | [papers/references.bib](papers/references.bib)、[docs/03-proposal-outline.md](docs/03-proposal-outline.md)、[docs/00-start-here.html](docs/00-start-here.html) |
| 5 章 LaTeX 本科毕业论文初稿与实编 PDF（47 页，0 错 0 警告，已同步种子 2/3 配对结果） | 已完成 | [thesis/draft-thesis.pdf](thesis/draft-thesis.pdf)、[thesis/README.md](thesis/README.md) |
| 全新评测种子确认性对照 / 实物落地验证 | **待完成** | 详见第 0 节与 [docs/02-thesis-directions-and-plan.md](docs/02-thesis-directions-and-plan.md) |

---

## 2. 约束与决策矩阵

| 约束维度 | 当前状态 | 已知信息 / 决策口径 |
| --- | --- | --- |
| **选题与阶段** | 已确定 | 本科毕业设计：「世界模型在机械臂操作中的应用」（面向自动化专业） |
| **实验载体** | 仿真已验证，实物待定 | 设备与验收要求均未确定，**不能推定获准免做实物**；未落实前严格区分纯仿真结论与实物缺口 |
| **主攻基线** | 已确定 | `TD-MPC2` + `Meta-World v3`（已完成到达 1 种子、开门 3 种子 50k 基线与种子 1 固定权重 240 回合配对） |
| **硬件与磁盘** | 已实测 | `Ubuntu 24.04.5 LTS`，`RTX 5060 Laptop 8 GB`（`sm_120`），`30 GiB` RAM，`/` 剩余 **`52G`（`82%`）**；`compile=false` |
| **进度周期** | 已按校级进程倒排 | 建议第 11 周完成初稿，第 12–13 周送审与查重，第 14–15 周答辩。原截图安排与新版[逐周计划](docs/03-proposal-outline.md)均保留在第 6 节。 |
| **改进与多模态** | 候选 / 背景定位 | 原两项改进方案已降级为候选；多模态感知/VLA 当前覆盖在理论综述，仿真主实验为 39 维纯状态 |

---

## 3. 仓库目录索引

| 路径 | 用途 |
| --- | --- |
| `AGENTS.md` / `HANDOFF.md` / `README.md` | 工作指令、活交接文档与项目总入口 |
| `configs/` | `base.yaml`、`tasks.yaml`、`ablations.yaml` 默认配置与任务分层 |
| `src/README.md`、`src/patches/` | 上游 `TD-MPC2` 检出与 3 文件 `Meta-World v3` 适配补丁（`src/tdmpc2/` 本地忽略） |
| `src/wm_robot/` | 自有轻量框架包（`paths.py`、`metrics.py`、`plotting.py`、`hooks/`） |
| `scripts/` | `setup_tdmpc2.sh`、`run_train.py`、`run_eval.py`、`summarize_results.py`、`train_door_seed.sh`、`verify_door_seed.py`、`summarize_door.py`、`screen_planner.py`、`analyze_planner.py`、`replay_door.py` |
| `tests/` | `test_planner.py`（规划钩子聚合与异常恢复单测） |
| `experiments/` | `env-info.md`、`baseline-tdmpc2.md`、`door-baseline/`、`planner-screen/`、`templates/` |
| `papers/` | `references.bib`（65 条）、`bibliography.md`、`reading-list.md`、`notes/`（9 篇精读与改进设计） |
| `docs/` | `00-start-here.html`（学生导读）、`01-literature-survey.md`、`02-thesis-directions-and-plan.md`、`03-proposal-outline.md`、`04-related-work-draft.md`（早期稿）、`05-benchmarks-and-metrics-survey.md`、`CHANGELOG.md`（历史归档）、`thesis/00-outline.md` |
| `thesis/` | 模块化 5 章 LaTeX 论文工程、`build.sh` 与成品 `draft-thesis.pdf` |
| `assets/figures/` | 论文与报告静态图（`baseline_learning_curves.png`、`door_baseline_seeds.png`、`door_retention.png`） |

---

## 4. 接手顺序与常用命令

1. 先读本文件第 0 节与 [docs/02-thesis-directions-and-plan.md](docs/02-thesis-directions-and-plan.md)；同机直接沿用 `.venv/bin/python`（换机按 `lsb_release -a` / `nvidia-smi` / `df -h` 实测后重建 Python 3.11 环境，必要时运行 `bash scripts/setup_tdmpc2.sh`）。
2. 常用复核命令（项目根目录执行）：
   ```bash
   .venv/bin/python -m unittest discover -s tests -v      # 规划钩子回归测试
   .venv/bin/python scripts/summarize_door.py             # 从归档复算开门三种子均值±标准差
   .venv/bin/python scripts/analyze_planner.py            # 复核种子 1 的 240 回合配对记录
   bash thesis/build.sh                                   # 重编论文 PDF（编译后务必查 thesis/main.blg）
   ```
3. 每次里程碑更新时同步更新本文件第 0–1 节；细碎过程日志记入 [docs/CHANGELOG.md](docs/CHANGELOG.md)。

---

## 5. 交接约束与学术红线

- **事实优先，严禁虚构**：不得编造论文 arXiv 编号、作者信息、未执行的命令输出或未经验证的指标；已核实文献统一以 [papers/references.bib](papers/references.bib)（65 条）为准。
- **严格区分验证边界**：明确区分「已实现 / 已验证 / 未验证」、「训练中评估 / 固定权重复评」与「仿真验证 / 真机验证」，保留负结果与波动现象。
- **统计与命名口径**：正式对比至少基于 3 个独立训练种子报均值 ± 样本标准差（不得将回合数混作训练种子数）；配对胜负统一表述为「规划独胜 / 策略独胜」（相对基线 `A0` 时注明方向）。
- **可复现与目录纪律**：最小必要改动；不提交 `.venv/`、`logs/`、`outputs/`、`*.pt`、`*.mp4` 与第三方上游克隆 `src/tdmpc2/`；高风险/不可逆操作前先确认。
