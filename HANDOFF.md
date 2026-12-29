# 交接文档（HANDOFF）— 本科毕业设计「世界模型在机械臂操作中的应用」

> 面向对象：**Codex** 与后续接手开发者  
> 目标运行环境：**Ubuntu**（当前起步文档在 Windows 侧初始化）  
> 最后更新：2026-12-29

---

## 0. 当前接手入口（2026-12-29，按课题要求校准）

**当前约束**：用户提供的课题截图列有 4 项内容及 15 周安排。用户明确回复“设备和验收要求还没确定”。实物落地列为项目目标，尚未实施，现有数据均属仿真。不得默认获准免做实物。每完成一步更新本节。

1. **对照完成**。核对截图、开题大纲、论文第 1–5 章、三种子报告与固定模型评测。保留 TD-MPC2 + Meta-World v3。当前不足为 VLA 和多模态感知介绍零散、旧计划排除实物并过度承诺两项改进、进度多出第 16 周。下一步先修订范围和计划，再同步正文与核验记录。
2. **范围和计划已更新**。[研究计划](docs/02-thesis-directions-and-plan.md)列出四项要求、实物接口差距和待导师确认问题。[开题大纲](docs/03-proposal-outline.md)第 6 节按截图排至第 15 周，实物并行安排为项目建议。已将两项算法改进降为候选。下一步同步接手入口与论文章节。
3. **补充文献已核对**。[阅读清单](papers/reading-list.md)与[分类手册](papers/bibliography.md)新增 Transformer、GPT-3、CLIP、RT-2、OpenVLA、π₀。按 PMLR 会议录两篇和 arXiv 原文页四篇录入，已检查跨行作者和 65 个唯一引用键。未标为完成精读。下一步写入正文并核验编译。
4. **题目与前三章已调整**。[论文](thesis/main.tex)恢复课题名称，第 1 章明确比较在线规划的研究问题，第 2 章加入大模型发展、多模态对齐和 VLA，第 3 章分开写仿真控制与待确认的实物适配。尚未编译。下一步同步摘要、实测数据和结论。
5. **论文实验部分已同步**。[第 4 章](thesis/chapters/04-experiments.tex)加入三种子表格和曲线，将训练中评估与种子 1 冻结权重对照分开。中英文摘要和结论已同步，保留惩罚与暂停位移的负结果。下一步编译并交叉核对原始数据。
6. **初次编译检查**。`bash thesis/build.sh` 返回 0，但 `thesis/main.blg` 指出 GPT-3 条目作者字段末尾漏逗号。已修复字段、调整等宽字重并移除致谢模板中未经确认的导师指导描述，保留个人致谢占位。下一步重编并检查日志与成图。
7. **接手入口已同步**。更新 README、学生导读、论文提纲、论文工程说明和本文件第 1、2、5 节。后续优先开门配对复评和实物协调，既有基线不用重训。
8. **重编与版面抽查通过**。`bash thesis/build.sh` 生成 [46 页 PDF](thesis/draft-thesis.pdf)，`main.blg` 无报错和警告，`main.log` 无缺字、未定义引用或溢出版心。`pdftotext -layout` 核对 GPT-3 年份，`pdftoppm` 查看 PDF 第 2、8、27、33、34、39 页。文献库 65 条，本稿引用 64 条。Tectonic 仍提示本机字体路径、部分行的字间距提示和 algorithm.sty 编码，抽查未见缺字。
9. **旧文档提示已同步**。在 [AGENTS.md](AGENTS.md) 仅调整课题工作量说明，[综述](docs/01-literature-survey.md)新增三个问题对照，早期第二章 Markdown 稿指向当前 LaTeX，保留旧稿可查。
10. **终检完成，当前停点**。用 `.venv/bin/python` 的 `csv` 和 `statistics` 从三份 `eval.csv` 复算 50k 成功率 76.67%（样本标准差 20.82 个百分点）及回报 1450.36 ± 181.11。从 `episodes.csv` 逐步成功串与初始状态哈希核实 30 对，A0 / policy 曾达标 30 / 20，末步 16 / 14，单方成功 7 / 5。核对正文引用、PDF 关键值和本轮 Markdown 本地链接通过。`git diff --check` 及 `.venv/bin/python -m unittest discover -s tests -v` 三项通过。仅调整计划和写作，未改训练代码，未新增训练、评测或实物试验。

**下一步**。按[第一轮命令](experiments/planner-screen/README.md)替换训练种子 2、3 的权重路径，分别指定全新的 CSV 路径。`scripts/screen_planner.py` 当前默认跑全部六种模式，`seed=101` 是评测起点，训练种子由权重决定。先分析 A0 与 policy，其他为探索性结果。实物任务和验收等导师确认，未对外发送消息。

## 0.1 已完成的开门多种子基线（历史记录）

[三种子报告](experiments/door-baseline/README.md) 可用 `.venv/bin/python scripts/summarize_door.py` 从归档复算。种子 2、3 不需要重训。

### 本轮执行记录

1. **16:29 训练前检查完成**。详见 [环境记录 §6.1](experiments/env-info.md)。上游提交 332f19e4、三文件适配补丁、隔离环境及 CUDA 已核对。原来只有种子 1，目标目录不存在。运行 `.venv/bin/python -m unittest discover -s tests -v` 三项通过，`.venv/bin/python scripts/analyze_planner.py` 复核旧的 240 回合，结果一致。两个种子训练入口均已 dry-run。
2. **16:30:04 启动种子 2**。新增并通过 `bash -n` 检查的 [单种子启动脚本](scripts/train_door_seed.sh) 调用 `scripts/run_train.py`、拒绝覆盖已有实验目录、每 10 秒采整卡显存/利用率/功耗/温度，记录退出码与墙钟。运行 `systemd-run --user --collect --unit=wm-door-s2 --working-directory="$PWD" --setenv=PYTHONUNBUFFERED=1 /usr/bin/bash scripts/train_door_seed.sh 2`。可用 `tail logs/mw-door-open/2/baseline_mw_door_open_s2/train.log` 查看进度；结束后核验模型、CSV、视频并记录，再串行启动种子 3。
3. **配置比对**。`git -C src/tdmpc2 diff | cmp - src/patches/tdmpc2-metaworld-v3.patch` 相同。`diff -u outputs/2026-12-28/17-56-36/.hydra/config.yaml outputs/2026-12-29/16-30-07/.hydra/config.yaml` 对比实际启动配置，种子 2 与 1 仅 `exp_name`、`seed` 不同。首评与 `eval_video/0.mp4` 已写出，已进入正式更新。
4. **16:32 归档和验收工具验证完成**。新增 [verify_door_seed.py](scripts/verify_door_seed.py)。初版把 TensorDict 的 6 条元数据也计为张量，误报数量不符，已改为只统计张量。执行 `.venv/bin/python scripts/verify_door_seed.py 1 outputs/2026-12-28/17-56-36/.hydra/config.yaml`，核对 11 个评测点、11 段 101 帧 384×384 录像、72 个有限张量、日志及 166 次整卡采样，种子 1 原始配置、评估 CSV 和摘要已存 [seed1](experiments/door-baseline/seed1/)。种子 2 训练中，2.2k→2.3k 训练日志耗时曾由 1:08 增至 1:39，保留波动，原因未查明。
5. **16:33 运行波动排查**。16:32:42–16:33:39 每约 5 秒读取 `ps -p 15103 -o psr=` 所在核的 `scaling_cur_freq` 与 `nvidia-smi`。例如 16:32:42 约 4.60 GHz、GPU 利用率 60%，16:33:03 约 400 MHz、GPU 利用率 6%。进度继续，未调整系统电源、频率或训练参数，不能确定波动原因。GPU 完整的 10 秒采样在每个实验目录的 `gpu_mem.log`。
6. **16:35 评测进度同步**。种子 2 第 5k 步为 566.19 / 0.0。已用临时本地 `logs/door_handoff_watch.py 2`（用户级服务 `wm-door-watch-s2`）按评测 CSV 更新下表，训练服务退出后同步停止。表中空格以破折号表示，最终验收以原始 CSV、退出码和工件核验为准。
7. **汇总脚本准备完成**。[summarize_door.py](scripts/summarize_door.py) 使用各种子验收后归档的 11 点 CSV，逐步调用现有 `aggregate_runs`（样本标准差）并绘制各自曲线和均值。`py_compile` 通过；种子 2、3 未验收时已验证脚本停止且不生成不完整的三种子统计。两轮都结束后再运行 `.venv/bin/python scripts/summarize_door.py`。
8. **17:01:53 种子 2 完成，退出 0**。墙钟 1,909 秒，Trainer 0:31:42。25k 最高成功率 1.0，50k 回报 1549.35、成功率 0.6。191 次整卡采样峰值 844 MiB、平均 618.6 MiB（整卡含其他活动，不能视为进程峰值）。运行 `.venv/bin/python scripts/verify_door_seed.py 2 outputs/2026-12-29/16-30-07/.hydra/config.yaml` 通过，11 个评测点及录像、72 个模型张量均已核验。[归档](experiments/door-baseline/seed2/) 包含配置、评测与运行摘要。原模型、录像、日志在 `logs/mw-door-open/2/baseline_mw_door_open_s2/`。
9. **17:02:14 启动种子 3**。运行 `systemd-run --user --collect --unit=wm-door-s3 --working-directory="$PWD" --setenv=PYTHONUNBUFFERED=1 /usr/bin/bash scripts/train_door_seed.sh 3`，`wm-door-watch-s3` 跟踪进度。实际 `outputs/2026-12-29/17-02-15/.hydra/config.yaml` 对比种子 1，仍只有实验名和种子两处区别。日志 `logs/mw-door-open/3/baseline_mw_door_open_s3/train.log`。
10. **17:27:57 种子 3 完成，退出 0**。墙钟 1,543 秒，Trainer 0:25:39。10k、40k、50k 成功率 1.0，45k 为 0.4，50k 回报 1560.40。155 次整卡采样峰值 619 MiB、平均 614.1 MiB。`.venv/bin/python scripts/verify_door_seed.py 3 outputs/2026-12-29/17-02-15/.hydra/config.yaml` 通过，11 个评测点及录像、72 个有限张量均已核验。[归档](experiments/door-baseline/seed3/) 与本地 `logs/mw-door-open/3/baseline_mw_door_open_s3/`。两轮训练和两项进度同步服务均已结束。
11. **三种子汇总完成**。运行 `.venv/bin/python scripts/summarize_door.py` 生成 [逐点评估汇总](experiments/door-baseline/summary.csv) 和 [三种子曲线](assets/figures/door_baseline_seeds.png)，已查看成图，并用 `.venv/bin/python scripts/summarize_results.py --tasks mw-door-open --no-plot` 从原始目录交叉核对。50k 成功率为 70%、60%、100%，跨训练种子均值 76.67%，样本标准差 20.82 个百分点。平均回报 1450.36 ± 181.11。最高均值在 15k、25k、35k、40k、50k 并列（各为 23/30），通用脚本只列最早的 15k。
12. **实验报告和索引同步**。新增 [三种子实验记录](experiments/door-baseline/README.md)，更新 `configs/tasks.yaml`、`README.md` 和旧基线页指引。保留初稿和导读中的历史单种子图，不用全量日志覆盖原图。
13. **终检完成**。逐字节对比三份归档与本机 `eval.csv`，以 Python 标准库 `statistics.mean/stdev` 从原始 CSV 独立复算 44 个均值及样本标准差，核对下表 33 个单元格、三份模型哈希和文档链接，全部一致。`git diff --check`、`python -m unittest discover -s tests -v`（项目 .venv，3 项）通过。

<!-- door-online-start -->
### 已落盘的在线评估（平均回报 / 末步成功率，每格 10 回合）

| 控制步 | 种子 1 | 种子 2 | 种子 3 |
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
<!-- door-online-end -->

## 0.2 前一轮固定权重评测（2026-12-29，历史记录）

**交接习惯**：按用户最新要求，每完成一步立即更新此文档，保留复现入口、验证状态与下一步。已同步进 [AGENTS.md](AGENTS.md)。本轮从主仓库 `24ca5fc` 继续，改动在本地工作区，权重与视频由 Git 忽略。并行整理的入门导读见第 7 节，保留其对 README 和导读文件的修改。

前次仅对训练种子 1 的模型完成两批共 240 回合配对评测。种子 2、3 的训练已在本轮完成，最新状态和下一步请看第 0 节。训练变体仍为占位，未完成 E1–E3。

### 本轮逐步记录

1. **环境复核完成**。Ubuntu、GPU、磁盘、Python、CUDA 和依赖检查见 [环境记录 §6](experiments/env-info.md#6-2026-12-29-开门规划评测前复核)。继续用 `.venv/bin/python`，上游仍为 `332f19e4` 加原三文件补丁。
2. **源码核对完成**。查本机 `metaworld/envs/sawyer_door_v3.py`、上游 `envs/metaworld.py` 和 `trainer/online_trainer.py`。开门成功取把手与目标横向距离 ≤80 mm；每个控制步读取第二次动作重复后的结果，回合成功只取第 100 步。训练期评估启用 `eval_mode=True`，上游独立 `evaluate.py` 默认带探索噪声，本轮不走该入口。
3. **规划评测代码已实现**。[规划钩子](src/wm_robot/hooks/planner.py) 与 [评测脚本](scripts/screen_planner.py) 仅作用于冻结模型推理，训练代码未改。复用本机 `logs/mw-door-open/1/baseline_mw_door_open_s1/models/final.pt`。两批独立配对，具体命令见 [实验说明](experiments/planner-screen/README.md)。CSV 按回合写入，不要覆盖原始文件。
4. **论文第一轮核对完成**。修正第 2、3 章 MSE 按潜维平均的公式、长公式越界和方法状态，第 4 章删除“角度阈值”和未验证的因果解释。运行 `bash thesis/build.sh` 通过。
5. **分析与回放已实现**。[汇总脚本](scripts/analyze_planner.py) 和 [回放脚本](scripts/replay_door.py)。验证见第 8、9 步。
6. **第一批完成，退出 0**。[180 回合原始记录](experiments/planner-screen/episodes.csv) 经分析脚本的 read_batch 校验通过，种子 101–130，每种方法 30 回合。A0、A1、A2、A3、A4、前馈末步各成功 16、16、13、14、14、14 次。A0 全部曾达标，14 次随后回落。未观察到惩罚带来的末步增益。第二批另行记录。

7. **第一批结果已写入论文源码**。[第 4 章](thesis/chapters/04-experiments.tex) 的固定模型对照表和逐步失败分析基于第一批 CSV。选取种子 206 回放，该场景是第二批按序首个原版成功、保持规则失败的例子。

8. **第二批完成，退出 0，汇总校验通过**。[60 回合](experiments/planner-screen/hold.csv) 使用种子 201–230，原版末步成功 18/30，连续达标三步后保持位置为 12/30，6 次由成功转失败，0 次相反。运行 `.venv/bin/python scripts/analyze_planner.py` 核验两批共 240 回合、24,000 个控制步的记录与配对，含干预前位置误差一致性。产物为 [汇总表](experiments/planner-screen/summary.csv) 和 [诊断图](assets/figures/door_retention.png)。

9. **场景 206 回放核验完成**。两条重放轨迹均通过初始哈希、逐步成功标志、误差与回报比对。原版末步 74.27 mm，保持规则 123.86 mm。首次导出 816×544、100 帧、12 fps，末帧检查发现环境相机倒置，已将展示画面旋转 180° 后重新比对数据并检查末帧通过。视频在 [本地 logs](logs/door_comparison_206.mp4)。生成命令见实验说明。

10. **实验报告已同步**。[首轮基线记录](experiments/baseline-tdmpc2.md) 已修正判定口径，[开门报告](experiments/planner-screen/README.md) 已补全两批结果、重跑与视频命令。

11. **第二批结果与论文同步完成**。中英文摘要、第四章独立对照和第五章总结现已覆盖两批观察，校正封面页锚点。运行 `bash thesis/build.sh` 重新编译并检查版面。

12. **编译及下一轮入口检查通过**。Tectonic 生成 47 页 A4 [论文 PDF](thesis/draft-thesis.pdf)，58 条引用文献，未发现缺字、未定义引用或越界框。仍有字体替代和行内间距提示。`.venv/bin/python -m compileall -q scripts src/wm_robot` 通过，训练种子 2、3 仅验证启动命令（--dry-run）。

13. **版面检查**。用 pdftoppm 抽查 PDF 第 2、3、35、36 页，中英文摘要、表 4.6、图 4.2 可读。原始评测 CSV 仅统一换行为 LF，未改变记录。

14. **数值与回归测试通过**。`.venv/bin/python -m unittest discover -s tests -v` 运行 [3 项测试](tests/test_planner.py)，核对五头解码聚合、输出维度、随机数消耗、模式切换和异常后恢复。换行统一后再次运行分析脚本，汇总不变。

15. **交接收尾**。本轮代码、指标和论文在同一工作区，未提交或推送。下次进场优先看本节停点及第 7 节并行导读记录。下方保留前期里程碑与环境搭建说明。

## 1. 项目概述与当前状态

研究世界模型如何参与机械臂操作。完成原理与 VLA 综述、Python 仿真对照及约定的实物应用。下列早期成果按发生时间保留，当前状态以第 0 节为准。

### 状态清单（严格区分已完成与未完成）

- **已完成**：
  - 建立纯 ASCII 无空格项目目录：`world-model-robot-arm/`（Ubuntu 实测路径：`/home/ptp/world-model-robot-arm`；初始化于 Windows `C:\Users\PtP\pt-program\world-model-robot-arm`）。
  - 编写领域文献综述与仿真基准对比：[docs/01-literature-survey.md](docs/01-literature-survey.md)。
  - 编写三条毕设切入方向与实验设计原则：[docs/02-thesis-directions-and-plan.md](docs/02-thesis-directions-and-plan.md)。
  - 整理已核实 arXiv 编号与官方仓库的分级精读清单：[papers/reading-list.md](papers/reading-list.md)。
  - 配置 `.gitignore`、仓库说明 `README.md`、Codex 根级指令 `AGENTS.md` 与本交接文档 `HANDOFF.md`。
  - 初始化 Git 仓库并推送至 GitHub 公开仓库 `https://github.com/PtPPPPP/world-model-robot-arm`（`main` 分支）。
  - 在 Ubuntu 完成首轮硬件与渲染后端实测，结果已记录至 [experiments/env-info.md](experiments/env-info.md)。
  - 锁定主攻基线为 **方向 B：`TD-MPC2` + 现代 `Meta-World` v3**（`nicklashansen/tdmpc2` commit `332f19e4aba4bffe2dc736f45ea7f7bdc585903a` 克隆至 `src/tdmpc2`）。
  - 使用 `uv 0.14.0` 搭建项目内 Python `3.11.18` 隔离环境 `.venv/`（`torch==2.7.1+cu128`、`torchvision==0.22.1+cu128`、`mujoco==3.3.0`、`gymnasium==1.4.0`、`metaworld==3.1.2`、`numpy==1.26.4`、`tensordict==0.8.3`、`torchrl==0.8.1`、`pandas==2.0.3` 等），已验证 RTX 5060（`sm_120`）CUDA 张量计算与 `MUJOCO_GL=egl` 无头渲染可用。
  - 完成 `src/tdmpc2` 最小化 Meta-World v3 适配（仅改 3 个文件，`+37/-23` 行：`tdmpc2/envs/metaworld.py`、`tdmpc2/envs/__init__.py`、`tdmpc2/common/logger.py`），跑通 `mw-reach` smoke test（`compile=false`）与 `compile=true` 兼容探测（实测可用但存在大量 dynamo recompile 与 `Not enough SMs` 警告，当前正式基线选用 `compile=false`）。
  - 2026-12-28 复测 `mw-reach`（纯仿真，`seed=1`，`steps=1500`，`eval_freq=1500`）。已核对官方提交及 v3 补丁，沿用原 `.venv`，89 个包通过依赖检查。两次训练均退出 0，模型和录像可读。训练进程显存采样峰值均为 575 MiB，排除并发 CUDA 自检后第二轮整卡峰值 607 MiB。第 1500 步单回合奖励 1055.88，`episode_success=0.0`。**工程测试通过，评估未达成目标**。命令、上游依赖冲突及两轮采样见 [env-info.md §5.4](experiments/env-info.md#54-mw-reach-独立复测2026-12-28纯仿真)。
  - 2026-12-29 完成开门三种子 50k 训练与统一验收，详见 [逐种子记录](experiments/door-baseline/README.md)。
  - 完成首批两个 3D 机械臂任务的 `seed=1` 基线复现（50k 步、纯仿真、峰值显存 ~609–619 MiB），完整记录与 `eval.csv` 摘要见 [experiments/baseline-tdmpc2.md](experiments/baseline-tdmpc2.md)：
    - `mw-reach`：`20k–45k` 步连续 6 次成功率 `1.0`（最高奖励 `1869.76`），`50k` 步 `1806.43 / 0.8`（耗时 `1790s`）。
    - `mw-door-open`：`15k` 步达 `1417.77 / 1.0`，`20k` 步回落至 `600.20 / 0.2`，`25k–50k` 步在 `0.5–0.7` 区间波动（`50k` 步 `1241.32 / 0.7`，耗时 `1658s`）。
  - 完成 4 篇 Tier 1 核心论文精读笔记（[papers/notes/td-mpc2.md](papers/notes/td-mpc2.md)、[papers/notes/dino-wm.md](papers/notes/dino-wm.md)、[papers/notes/dreamerv3.md](papers/notes/dreamerv3.md)、[papers/notes/daydreamer.md](papers/notes/daydreamer.md)），并已更新 [papers/reading-list.md](papers/reading-list.md) 勾选状态。
  - 完成基于 `src/tdmpc2` 源码的 2 个正交改进方案设计稿（`UA-MPPI` 与 `Simplicial Geometry-Aware Dynamics Consistency`）：[papers/notes/td-mpc2-improvements.md](papers/notes/td-mpc2-improvements.md)。
  - 初版开题报告大纲（当时对齐 59 篇文献库与 32 篇 GB/T 7714 核心文献）：[docs/03-proposal-outline.md](docs/03-proposal-outline.md)（已对齐 2 个改进方案、分层 Meta-World v3 实验设计与纯仿真边界）。
  - 完成全面文献调研、核验建库与相关工作初稿（Swarm 并行产出，已通过 `verifier` 自动化 arXiv API 逐条核验：`57/57` arXiv 匹配 + `2/2` IEEE DOI，跨 15 个文档 `bad arXiv = 0`、`bad BibTeX keys = 0`）：
    - 首版参考文献库（**59 条唯一文献**）：[papers/references.bib](papers/references.bib)、[papers/bibliography.md](papers/bibliography.md)（中英对照 GB/T 7714-2015）
    - 新增 4 篇 Tier 2 / TD-MPC 家族精读笔记：[papers/notes/v-jepa-2.md](papers/notes/v-jepa-2.md)、[papers/notes/irasim.md](papers/notes/irasim.md)、[papers/notes/robodreamer.md](papers/notes/robodreamer.md)、[papers/notes/td-mpc-family.md](papers/notes/td-mpc-family.md)（Tier 1 与 Tier 2 共 8 篇已全部在 [papers/reading-list.md](papers/reading-list.md) 勾选，Tier 3 线索已补齐真实 arXiv/DOI 与仓库链接）
    - 仿真基准与评测体系专题综述（论证 `Meta-World v3` 选型与“视觉—物理鸿沟”）：[docs/05-benchmarks-and-metrics-survey.md](docs/05-benchmarks-and-metrics-survey.md)，并已同步升级总综述 [docs/01-literature-survey.md](docs/01-literature-survey.md)
    - 本科毕业论文第二章「相关工作与理论基础」正文初稿（**7,602 汉字**，55 篇引用全覆盖）：[docs/04-related-work-draft.md](docs/04-related-work-draft.md)。
  - 搭建模块化毕设工程与论文框架（训练内核未改，规划预筛见第 0 节）：
    - 配置层：`configs/base.yaml`、`configs/tasks.yaml`、`configs/ablations.yaml`
    - 可插拔框架包：`src/wm_robot/`（`paths.py`、`metrics.py`、`plotting.py` 与 `hooks/` 接口骨架）
    - 统一脚本入口：`scripts/setup_tdmpc2.sh`、`scripts/run_train.py`、`scripts/run_eval.py`、`scripts/summarize_results.py`（均已通过语法与 `--dry-run` 验证）
    - 模板与论文骨架：`experiments/templates/experiment-record.md`、`docs/thesis/00-outline.md`、`assets/README.md`
    - 已基于本地真实基线 `eval.csv` 自动生成首张汇总曲线图：[assets/figures/baseline_learning_curves.png](assets/figures/baseline_learning_curves.png)。
  - 完成本科毕业论文 **LaTeX 初稿**与本地 PDF 实编验证（`tectonic 0.16.3`，0 errors、0 undefined citations/refs、58 篇 GB/T 7714 参考文献 `main.blg` 0 errors/warnings，已通过 `verifier` 只读核查 PASS）：
    - 工程目录：[thesis/README.md](thesis/README.md)、`thesis/main.tex`、`thesis/preamble.tex`、`thesis/build.sh`、`thesis/chapters/`（中英文摘要 + 完整第 1–5 章 + 致谢模板）
    - 字体配置：西文与数学采用正宗 LaTeX 字体（`Latin Modern Roman / Sans / Mono / Math`、`MSBM10`），中文采用本机简体 `Noto Serif CJK SC` / `Noto Sans CJK SC`（`FontIndex=2`）与 `AR PL UKai CN`
    - 早期版本有 49 页和 47 页。旧记录对应当时的 [thesis/draft-thesis.pdf](thesis/draft-thesis.pdf)（**47 页**，A4；未运行实验均明确标注 `[待实测]`，全篇严格声明纯仿真验证边界）
    - 同步修复 [papers/references.bib](papers/references.bib) 中两处未转义 `&`（`unterthiner2018fvd`、`james2019rlbench`）。
  - 上述代码 diff、原始 `eval.csv`/日志/产物、论文笔记源码映射、59 篇参考文献库与开题/第二章/LaTeX 论文文稿均已通过 Swarm 独立只读核查（PASS）。
- **待完成**。先补开门训练种子 2、3 的固定权重对照，同时协调实物设备和验收。待完成实物应用与论文定稿。新增任务与训练期消融按需要选做。

---

## 2. 已知约束与待定项（决策矩阵）

| 约束维度 | 当前状态 | 已知信息 / 保底决策策略 |
| --- | --- | --- |
| **选题方向** | 已确定 | 世界模型在机械臂操作中的应用 |
| **学历阶段** | 已确定 | **本科毕业设计**（优先保证完整可复现闭环、可视化直观、消融清晰） |
| **后续工作流** | 已确定 | 迁移至 **Ubuntu** 环境，后续交由 **Codex** 继续研究与开发 |
| **实验载体** | 仿真已验证，实物待定 | 用户确认设备与验收要求均未定，不能推定获准免做实物 |
| **主攻基线** | 已确定 | **方向 B：`TD-MPC2` + 现代 `Meta-World` v3**（`src/tdmpc2`，`compile=false` 跑通首批 50k 步 `seed=1` 基线） |
| **Ubuntu GPU / 显存** | 已实测 | `Ubuntu 24.04.5 LTS`（内核 `7.0.0-56-generic`）、CPU `Intel Core Ultra 5 225H`（14 核）、RAM `30 GiB`、`/` 总计 `295G`（安装 `TD-MPC2`/`metaworld` 并跑完首批基线后剩余 **`53G`** / `82%`）；GPU `NVIDIA GeForce RTX 5060 Laptop GPU`（**`8151 MiB`**、`sm_120`、Driver `595.112.07`、Driver CUDA `13.2`、无系统 `nvcc`），详情见 [experiments/env-info.md](experiments/env-info.md) |
| **开题 / 中期 / 答辩时间** | 日历待定 | 依据截图按 15 周安排，第 13–14 周交初稿，第 15 周答辩 |

## 3. 关键文档与目录索引

| 路径 | 用途 |
| --- | --- |
| `AGENTS.md` | Codex 仓库根级工作指令（自动加载） |
| `HANDOFF.md` | 本交接文档：状态、决策矩阵、Ubuntu 自检与执行剧本 |
| `README.md` | 项目总入口、目录说明与阶段路线 |
| `docs/01-literature-survey.md` | 形式化定义、四大技术范式对比、核心挑战与仿真基准对比 |
| `docs/02-thesis-directions-and-plan.md` | 课题要求与证据、配对评测、实物准备及待导师确认的问题 |
| `papers/reading-list.md` | 分级精读清单（Tier 1/2 附已核实 arXiv 与 GitHub；Tier 3 为待核对线索） |
| `src/` | 后续存放克隆的基线代码、改进模块与评测脚本 |
| `experiments/` | 后续存放 `env-info.md`、实验配置、日志摘要、seed 与指标表 |
| `assets/` | 后续存放架构图、训练/成功率曲线、rollout 可视化图片或视频 |
| `.gitignore` | 忽略虚拟环境、模型权重、大体积数据/视频与日志 |

---

## 4. Ubuntu 研究环境交接清单（面向 Codex 执行）

### 4.1 跨平台迁移注意事项
- 保持**纯 ASCII、无空格路径**（例如 `~/projects/world-model-robot-arm`）。
- 仅迁移文档、配置与源码，**不要复制 Windows 下的 `.venv/` 或 `conda` 环境**；在 Ubuntu 侧重新创建隔离环境。
- 若使用 Git 同步，注意统一文本文件为 `LF` 换行符。在 Ubuntu 推荐直接拉取本仓库：
  ```bash
  git clone https://github.com/PtPPPPP/world-model-robot-arm.git
  cd world-model-robot-arm
  ```

### 4.2 迁入 Ubuntu 后的首轮自检命令
> 不要默认沿用 Windows 侧硬件记录，先在 Ubuntu 目标机实测并把输出摘要写入 `experiments/env-info.md`。

```bash
lsb_release -a
uname -a
nvidia-smi
nvcc --version || true
df -h
git --version
which uv conda python3 || true
python3 --version
```

### 4.3 Python 隔离环境与依赖建议
1. **固定 Python 3.10 或 3.11**：优先使用 `uv`（轻量）或 Miniconda 创建独立环境，避免直接使用过新的系统 Python（如 Windows 侧遇到的 Python 3.14.8）导致 MuJoCo / SAPIEN / PyTorch 缺少预编译 wheel。
2. **核对 GPU 架构与 PyTorch CUDA 版本**：若 Ubuntu 机器为 RTX 5060（Blackwell 架构）或其他新一代显卡，安装 PyTorch 时务必选择官方支持对应 CUDA 算力的版本，并在安装后执行最小验证：
   ```bash
   python -c "import torch; print(torch.__version__, torch.cuda.is_available(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'no-cuda'); x = torch.randn(64,64,device='cuda' if torch.cuda.is_available() else 'cpu'); print((x@x).shape)"
   ```
3. **无头渲染与图形依赖提醒**：运行 MuJoCo / ManiSkill3 / LIBERO 等仿真基准前，检查并按需安装常见依赖：
   - 系统库：`ffmpeg`、`libegl1`、`libgl1`、`libglfw3`、`libosmesa6`（按所选引擎需要）。
   - 无头环境变量：MuJoCo 常用 `export MUJOCO_GL=egl`（无 GPU 渲染时再考虑 `osmesa`）。
   - 若选用 ManiSkill3 / SAPIEN，需同时检查 Vulkan / EGL 驱动可用性。

---

## 5. 接手顺序

1. 读第 0 节、[研究计划](docs/02-thesis-directions-and-plan.md)及[第一轮评测记录](experiments/planner-screen/README.md)。同机沿用 .venv 和已归档的训练结果，换机按第 4 节核对环境。
2. 核对三个最终权重与 run.json。检查 scripts/screen_planner.py 对权重、模式和输出目录的处理，为种子 2、3 分设输出，保留种子 1 原数据。先比较 A0 与 policy，核验同组初始状态与逐步记录，按训练种子分开汇总。
3. 与实物准备并行。用户已确认当前缺少具体设备与验收标准，条件未变时继续仿真评测。设备确定后按研究计划第 3 节核对接口，获准后开展对应验证。
4. 每完成一步立即更新本文件，保留命令、证据路径、失败和下一步。论文编译后还要查看 main.blg，脚本返回 0 不能单独证明引用正确。

---

## 6. 交接约束与学术红线

- **事实优先，严禁虚构**：不得编造论文 arXiv 编号、作者信息、未执行的命令输出或未经验证的实验指标；现有已核实论文以 `papers/reading-list.md` 中 Tier 1 / Tier 2 为准。
- **严格区分验证边界**：明确区分「已实现 / 已验证 / 未验证」，以及「仿真验证」与「真机验证」，绝不把仿真结果写成实机结果。
- **可复现性原则**：关键实验至少固定并记录随机种子（正式对比建议 ≥ 3 个 seed 报均值 ± 标准差）、配置参数、运行命令与硬件规格。
- **代码与目录纪律**：优先最小必要改动；不提交大体积权重、数据集与视频文件到 Git；涉及高风险/不可逆操作前先向用户确认。

## 7. 面向学生的项目导读（2026-12-29）

1. 已整理 [首次阅读入口](docs/00-start-here.html) 并在 [README](README.md) 顶部导航。原文件位置保持不变。在项目根目录执行 `xdg-open docs/00-start-here.html`，本地录像依赖原 `logs/`，无需启动训练或服务器。
2. 已核对两份基线训练日志与 `final.pt` 的模块参数量，每个单任务模型 4,955,238 个可学习参数。对照 TD-MPC2 原论文默认单任务规模，并在导读第 2 节列出五类代表方法的论文入口和比较条件。运行 `.venv/bin/python scripts/summarize_results.py --prefix baseline_ --no-plot` 核对末步与峰值，Chrome 已验证四组录像、22 个评测点、惩罚系数交互与窄屏布局。导读数据为固定快照，新增训练结果需单独核对更新。
3. 已补齐 README 目录与导读第 4 节的开门对照。只读核对 `experiments/planner-screen/{episodes,hold,summary}.csv`，两批共 240 回合。重算末步与曾达标次数、核对同批初始观测配对及评测种子 102 的第 51–95 步。两批分开解释，保留未获提升的结果。已复查导读本地链接与交互。后续如补多训练种子，请区分本轮固定权重和新训练结果。
