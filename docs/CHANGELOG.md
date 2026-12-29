# 项目进展归档日志（CHANGELOG）

> 说明：本文件完整归档了原 `HANDOFF.md` 中 2026-12-28 至 2026-12-29 的逐条执行流水账与阶段快照，以便主交接文档 `HANDOFF.md` 保持简洁、无新旧口径冲突。当前最新状态与接手指令请以根目录 [HANDOFF.md](../HANDOFF.md) 为准。

---

## 2026-12-29：按课题任务书截图校准（原 HANDOFF §0）

1. **对照完成**：核对截图、开题大纲、论文第 1–5 章、三种子报告与固定模型评测。保留 `TD-MPC2 + Meta-World v3`。识别出 VLA 和多模态感知介绍零散、旧计划排除实物并过度承诺两项改进、进度多出第 16 周等问题。
2. **范围和计划已更新**：[研究计划](02-thesis-directions-and-plan.md)列出四项要求、实物接口差距和待导师确认问题。[开题大纲](03-proposal-outline.md)第 6 节按截图排至第 15 周，实物并行安排为项目建议，两项算法改进降为候选。
3. **补充文献已核对**：[阅读清单](../papers/reading-list.md)与[分类手册](../papers/bibliography.md)新增 Transformer、GPT-3、CLIP、RT-2、OpenVLA、π₀（按 PMLR 会议录两篇和 arXiv 原文页四篇录入），共 65 个唯一引用键（未标为完成精读）。
4. **题目与前三章已调整**：[论文](../thesis/main.tex)恢复课题名称，第 1 章明确比较在线规划的研究问题，第 2 章加入大模型发展、多模态对齐和 VLA，第 3 章分开写仿真控制与待确认的实物适配。
5. **论文实验部分已同步**：[第 4 章](../thesis/chapters/04-experiments.tex)加入三种子表格和曲线，将训练中评估与种子 1 冻结权重对照分开；中英文摘要和结论已同步，保留惩罚与暂停位移的负结果。
6. **初次编译检查**：`bash thesis/build.sh` 返回 0，修复 `main.blg` 指出的 GPT-3 条目作者字段末尾漏逗号，调整等宽字重并移除致谢模板中未经确认的导师指导描述。
7. **接手入口已同步**：更新 README、学生导读、论文提纲、论文工程说明。
8. **重编与版面抽查通过**：生成 46 页 [PDF](../thesis/draft-thesis.pdf)，`main.blg` 无报错和警告，`main.log` 无缺字、未定义引用或溢出版心。`pdftotext -layout` 核对 GPT-3 年份，`pdftoppm` 查看第 2、8、27、33、34、39 页。文献库 65 条，本稿引用 64 条。
9. **旧文档提示已同步**：调整 `AGENTS.md` 课题工作量说明，综述新增三个问题对照，早期第二章 Markdown 稿指向当前 LaTeX。
10. **终检完成**：从三份 `eval.csv` 复算 50k 成功率 `76.67% ± 20.82pp` 及回报 `1450.36 ± 181.11`；从 `episodes.csv` 核实 30 对（规划 / 策略曾达标 `30 / 20`，末步 `16 / 14`，规划独胜 / 策略独胜 `7 / 5`）；`git diff --check` 及 `unittest` 3 项通过。

---

## 2026-12-29：开门三种子 50k 基线训练与归档（原 HANDOFF §0.1）

完整报告与复算脚本见 [experiments/door-baseline/README.md](../experiments/door-baseline/README.md)。

1. **16:29 训练前检查**：核对上游提交 `332f19e4`、三文件补丁、`.venv` 及 CUDA，`unittest` 3 项通过，`analyze_planner.py` 复核旧 240 回合一致，两个种子训练入口均 dry-run 通过。
2. **16:30:04 启动种子 2**：通过 `systemd-run --user --collect --unit=wm-door-s2` 调用 `scripts/train_door_seed.sh 2`。
3. **配置比对**：补丁 `cmp` 一致；种子 2 与 1 的实际 Hydra 配置仅 `exp_name`、`seed` 不同。
4. **16:32 归档和验收工具验证**：新增 `scripts/verify_door_seed.py`（修正 TensorDict 6 条元数据误计为张量的问题），核验种子 1（11 个评测点、11 段 101 帧 384×384 录像、72 个有限张量、166 次整卡采样）并归档至 `experiments/door-baseline/seed1/`。
5. **16:33 运行波动排查**：采样 `ps` 所在核频率与 `nvidia-smi`（例如 4.60 GHz / GPU 60% 与 400 MHz / GPU 6%），未改系统电源或训练参数，不能确定波动原因。
6. **16:35–17:01 种子 2 完成（退出 0）**：墙钟 `1,909s`，Trainer `0:31:42`，25k 最高成功率 `1.0`，50k 回报 `1549.35` / 成功率 `0.6`。191 次整卡采样峰值 `844 MiB` / 均值 `618.6 MiB`（含其他活动）。验收通过并归档至 `experiments/door-baseline/seed2/`。
7. **17:02:14–17:27:57 种子 3 完成（退出 0）**：墙钟 `1,543s`，Trainer `0:25:39`，10k/40k/50k 成功率 `1.0`，45k 为 `0.4`，50k 回报 `1560.40`。155 次整卡采样峰值 `619 MiB` / 均值 `614.1 MiB`。验收通过并归档至 `experiments/door-baseline/seed3/`。
8. **汇总与终检**：运行 `scripts/summarize_door.py` 生成 [summary.csv](../experiments/door-baseline/summary.csv) 与 [三种子曲线](../assets/figures/door_baseline_seeds.png)。50k 成功率 `70%、60%、100%`（均值 `76.67%`，样本标准差 `20.82pp`），回报 `1450.36 ± 181.11`。最高均值在 15k/25k/35k/40k/50k 并列（各 23/30）。

| 控制步 | 种子 1（回报 / 成功率） | 种子 2（回报 / 成功率） | 种子 3（回报 / 成功率） |
| ---: | ---: | ---: | ---: |
| 0 | 167.99 / 0.0 | 268.58 / 0.0 | 104.17 / 0.0 |
| 5,000 | 604.71 / 0.0 | 566.19 / 0.0 | 632.47 / 0.0 |
| 10,000 | 1161.85 / 0.1 | 1077.94 / 0.2 | 1407.97 / 1.0 |
| 15,000 | 1417.77 / 1.0 | 1388.29 / 0.6 | 1377.70 / 0.7 |
| 20,000 | 600.20 / 0.2 | 1463.14 / 0.7 | 1406.07 / 0.6 |
| 25,000 | 852.52 / 0.5 | 1526.50 / 1.0 | 1408.87 / 0.8 |
| 30,000 | 905.44 / 0.5 | 1489.71 / 0.9 | 1472.29 / 0.7 |
| 35,000 | 1330.90 / 0.7 | 1427.89 / 0.7 | 1439.14 / 0.9 |
| 40,000 | 1484.69 / 0.5 | 1483.75 / 0.8 | 1582.54 / 1.0 |
| 45,000 | 1530.63 / 0.5 | 1494.24 / 0.5 | 1517.10 / 0.4 |
| 50,000 | 1241.32 / 0.7 | 1549.35 / 0.6 | 1560.40 / 1.0 |

---

## 2026-12-29：训练种子 1 固定权重配对评测（原 HANDOFF §0.2）

完整报告见 [experiments/planner-screen/README.md](../experiments/planner-screen/README.md)。

1. 核对 `metaworld/envs/sawyer_door_v3.py`：成功条件为把手与目标横向距离 ≤ 80 mm；每个控制步取第二次动作重复结果；回合成功只取第 100 步。
2. 实现 `src/wm_robot/hooks/planner.py`（`ua_mppi`）、`scripts/screen_planner.py`、`scripts/analyze_planner.py`、`scripts/replay_door.py` 与 `tests/test_planner.py`（3 项单测通过）。
3. **第一批（评测种子 101–130，180 回合）**：A0 / A1 / A2 / A3 / A4 / policy 末步成功各 `16 / 16 / 13 / 14 / 14 / 14` 次，A0 全部曾达标且 14 次回落（平均回报 `1355.46` 高于末步达标回合的 `1303.63`）。
4. **第二批（评测种子 201–230，60 回合）**：原版末步成功 `18/30`，达标三步后保持位移 `12/30`（0 改善 / 6 退步）。场景 206 回放核验完成并旋转 180° 校正倒置画面，导出至本地 `logs/door_comparison_206.mp4`。
5. 生成 [汇总表](../experiments/planner-screen/summary.csv) 与 [诊断图](../assets/figures/door_retention.png)，当期重编论文 47 页（后在任务书校准阶段调整为 46 页）。

---

## 2026-12-28：初始化、环境搭建、首批基线与文献建库（原 HANDOFF §1 历史记录）

- 初始化纯 ASCII 仓库并推送至 GitHub `https://github.com/PtPPPPP/world-model-robot-arm`（`d535e98`）。
- 实测 Ubuntu 24.04.5 + RTX 5060 Laptop（8151 MiB，`sm_120`），用 `uv 0.14.0` 搭建 `.venv`（CPython 3.11.18、`torch==2.7.1+cu128`、`mujoco==3.3.0`、`metaworld==3.1.2`），锁定方向 B（`TD-MPC2 + Meta-World v3`，`src/tdmpc2` commit `332f19e4` + 3 文件最小补丁 `src/patches/tdmpc2-metaworld-v3.patch`）。
- 完成 `mw-reach` smoke test、`compile=true` 探测（选用 `compile=false`）及独立复测（`env-info.md §5.4`）。
- 完成首批 50k 步 `seed=1` 基线（[baseline-tdmpc2.md](../experiments/baseline-tdmpc2.md)）：`mw-reach`（`20k–45k` 连续 6 次 `1.0`，`50k` `1806.43 / 0.8`，`1790s`）、`mw-door-open`（`15k` `1.0`，`20k` `0.2`，`50k` `1241.32 / 0.7`，`1658s`）。（提交 `19ed115`）
- 搭建四层模块化工程与论文框架（`configs/`、`src/wm_robot/`、`scripts/`、`docs/thesis/`、`assets/`）。（提交 `5d5a39f`）
- Swarm 并行核验首版 59 篇参考文献库（后扩展至 65 篇）、完成 Tier 1/2 共 8 篇精读笔记与改进候选设计稿、基准综述及第二章初稿。（提交 `1ef04b1`）
- 完成首版 5 章 LaTeX 论文实编（49 页，`tectonic 0.16.3`，Latin Modern + Noto Serif/Sans CJK SC）。（提交 `24ca5fc`）
- 2026-12-29 整理面向学生的离线导读页 [docs/00-start-here.html](../docs/00-start-here.html)（含 Chrome 交互检查与本地录像指引）。
- 2026-12-29 将上述本地成果分 4 批提交并推送至 GitHub（`0d6596e`、`960aa64`、`eb3b59c`、`9350265`）。
