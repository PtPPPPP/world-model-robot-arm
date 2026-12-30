# 交接文档（HANDOFF）— 本科毕业设计「世界模型在机械臂操作中的应用」

> 面向对象：**Codex** 与后续接手开发者
> 主运行环境：**Ubuntu 24.04.5 LTS**（`/home/ptp/world-model-robot-arm`）
> 最后更新：2026-12-30（历史执行流水账已归档至 [docs/CHANGELOG.md](docs/CHANGELOG.md)）

---

## 0. 当前状态与下一步（一屏总览）

> **2026-12-30 开题报告已完成排版和核验，待签审。** 评测、视频生成和编译进程均已结束，无需重跑 GPU。下方历史记录中的运行状态以此处为准。
>
> **正式开题报告**　[Word 可编辑稿](docs/07-proposal-report.docx) · [PDF 预览](docs/07-proposal-report.pdf) · [正文底稿](docs/07-proposal-report.md)。
>
> [学校要求](docs/06-graduation-requirements-2027.md)与[周计划](docs/03-proposal-outline.md)已补齐。第 2 周开题，第 6–7 周检查 50%–60% 工作量，第 11 周建议完成初稿，12–13 周送审查重。任务书实物项未解决，不能按仿真回合数推算中期完成比例。

- **驱动复查**。12 月 30 日 13:18，nvidia-smi 已正常，模块与驱动均 595.112.13。未进行负载短测，前次卡顿和风扇噪声原因仍待查。[记录](experiments/env-info.md#63-论文校订时复查)。
- **Git 与远端**：本次同步以 [GitHub main](https://github.com/PtPPPPP/world-model-robot-arm/tree/main) 的 `3a22cd9` 为基点，保留学校要求与周计划，纳入开题报告、论文源文件和 PDF、验证与重复采样数据、图表、脚本及测试。虚拟环境、模型权重、日志、视频和第三方克隆仍按 `.gitignore` 排除。
  - 推送前运行 `git diff --cached --check`、`.venv/bin/python -m unittest discover -s tests -v` 和第 4 节的校验命令（分别在 `experiments/door-validation` 和 `experiments/door-resampling` 下执行 `sha256sum -c SHA256SUMS`）。10 项单测、两组共 14 项校验均通过。未重跑仿真。用 `git status -sb`、`git rev-parse HEAD` 和 `git ls-remote origin refs/heads/main` 核对同步状态。
- **主攻方案**：**方向 B：`TD-MPC2` + 现代 `Meta-World v3`**（上游 `nicklashansen/tdmpc2` commit `332f19e4` + 3 文件补丁 `src/patches/tdmpc2-metaworld-v3.patch`），纯仿真已验证，**默认 `compile=false`**。
- **训练时环境快照**：`RTX 5060 Laptop GPU`（`8151 MiB`，`sm_120`，Driver `595.112.07`）、`30 GiB` RAM、根分区 `/` 可用 **`52G`（`82%`）**，22:54 复查可用 81G（`logs/` `296M`，`.venv/` `7.0G`）。详情见 [experiments/env-info.md](experiments/env-info.md)。
- **核心产物最新口径**：
  - 参考文献库：[papers/references.bib](papers/references.bib) **65 条唯一文献**（中英对照 GB/T 7714 手册：[papers/bibliography.md](papers/bibliography.md)）；
  - 论文初稿：[thesis/draft-thesis.pdf](thesis/draft-thesis.pdf) **36 页 A4**（五章净汉字估计 15969，64 条引用，已检查版面，学校指定字体待换用）；
  - 到达基线（`mw-reach`，50k 步，`seed=1`）：`20k–45k` 连续 6 次 `1.0`，`50k` `1806.43 / 0.8`（[baseline-tdmpc2.md](experiments/baseline-tdmpc2.md)）；
  - 开门基线（`mw-door-open`，50k 步，**3 个训练种子**）：`50k` 末步成功率 **`76.67%`（样本标准差 `20.82` 个百分点）**，回报 **`1450.36 ± 181.11`**（[door-baseline/README.md](experiments/door-baseline/README.md)）；
  - 固定权重探索及诊断（**3 个训练种子已全部补齐**，`101–130` 共 540 回合 + 种子 1 保持诊断 60 回合，详见 [planner-screen/README.md](experiments/planner-screen/README.md)）：
    - `A0` 在三个模型上均 **`30/30` 曾达标**，末步成功 **`16 / 25 / 27`（跨种子均值 `75.56% ± 19.53pp`）**；
    - `policy` 末步成功 **`14 / 25 / 3`（`46.67% ± 36.67pp`）**，种子 3 的 24 次规划独胜中有 21 次策略回落，另 3 次策略从未达标（种子 1 独胜 `7 / 5`，种子 2 独胜 `3 / 3`）；
    - `A1 (β=0)` 五头均值为 `16 / 26 / 29`（`78.89% ± 22.69pp`），`β > 0` 仍无一致正向增益；种子 1 回报倒挂未在种子 2、3 复现。
  - **独立场景验证已完成**。[301–330 评测报告](experiments/door-validation/README.md)，90 对、180 回合。在线规划与直接执行策略的末步成功率均值为 76.67% 与 42.22%，逐模型差值 13.33、10、80 个百分点，平均 34.44，样本标准差 39.49 个百分点。保持同一训练模型与仿真分布，不能外推实机。
- **当前外部阻塞**：课题任务书第 4 项要求“在实物中落地应用”，**设备和验收标准均未确定，不得默认获准免做实物**。确认问题模板已备好于 [docs/02-thesis-directions-and-plan.md](docs/02-thesis-directions-and-plan.md) 第 3 节（待用户择机发给导师）。
- **新增采样诊断**。模型 1 在原 301–330 每场景改变规划随机种子 5 次。[150 回合](experiments/door-resampling/episodes.csv)中 78 次末步成功、61 次回落、11 次从未达标。原失败场景 312、315、323 分别成功 1、1、3 次。属于单模型事后诊断，独立场景主对照均值差仍为 34.44 个百分点。
- **下一步按学校节点推进**。详见[校级自查第 4 节](docs/06-graduation-requirements-2027.md)。
  1. 将开题稿与正式任务书逐项核对，补班级（学号）、姓名、指导教师及真实指导、签审记录。按[导师问题模板](docs/02-thesis-directions-and-plan.md)确认实物条件，设备不可用时保留获准替代安排。尚无真机数据。
  2. 确认外文翻译篇目（TD-MPC2 可作候选），备齐原文与至少 5000 汉字译文，按附表 20 准备独立附录。定稿前换学校指定字体、补封面、任务书与签字，核对学院模板及学校查重（≤25%）。
  3. 当前无需重跑评测。原 780 回合与 150 次事后诊断分开统计，重复采样仅涉及第一个模型。模型 2 的窗口对照和模型 3 的答辩回放见[报告](experiments/door-resampling/README.md)。开题稿拟给模型 2、3 各做 30 个场景 × 5 次重复，共 300 回合。尚未执行，先固定随机种子和分析方法。既有 301–330 不得再称作全新场景。

### 2026-12-30 正式开题报告

1. 已核对校级清单、开题大纲、手册印刷第 15–16 页及附表 19（第 41 页，PDF 页 43）。自动化属理工类，不填文管经专用的论文结构项，保留原表进度与参考文献编号及三方签审位。环境见[§6.7](experiments/env-info.md)。
2. 从原始手册 Word 第 13 节提取附表 19 开题模板，保留 A4、页边距及页眉。已写 `docs/07-proposal-report.md`，用 `scripts/{audit_thesis,analyze_validation,analyze_resampling}.py` 复核前期证据。参考文献按正式出版页核对，部分预印本题名、作者顺序及会议年份与出版记录有差异，开题按出版版本著录。
3. 复核 [Diffusion Policy](https://roboticsproceedings.org/rss19/p026.html)、[DreamerV3](https://www.nature.com/articles/s41586-025-08744-2)、[DayDreamer](https://proceedings.mlr.press/v205/wu23c.html)、[TD-MPC](https://proceedings.mlr.press/v162/hansen22a.html) 与 [Meta-World](https://proceedings.mlr.press/v100/yu20a) 出版记录，仅修订开题稿书目。完成 Word 排版及 PDF 六页逐页检查，修正签字栏制表符和首页引文换行。表 1 采用 301–330 验证批次，干预与重复试验分开叙述。本次未增加仿真或实物数据。
4. 已保存 [Word](docs/07-proposal-report.docx)、[PDF](docs/07-proposal-report.pdf)、[Markdown](docs/07-proposal-report.md)，同步 README、大纲及校级清单，未勾选签审或提交。前三项只计正文汉字 2340 个（排除标题、表、计划、书目），Word 各段和表格均与底稿和 PDF 对上。6 页 A4，17 周、11 条引文、3 处签字。表 1、差值均值和样本标准差、耗时均从 [配对](experiments/door-validation/paired.csv)及[汇总](experiments/door-validation/summary.csv)复算，窗口及混合成败场景数见 [validation_tails.csv](experiments/door-resampling/validation_tails.csv)、[by_scene.csv](experiments/door-resampling/by_scene.csv)。在项目根目录可运行 `for name in audit_thesis analyze_validation analyze_resampling; do .venv/bin/python "scripts/$name.py" || break; done`。
5. 修改时以 Word 为排版母稿，同步正文底稿，二者不自动联动。复查命令为 `out=$(mktemp -d) && soffice -env:UserInstallation=file://$out/lo --headless --convert-to pdf --outdir "$out" docs/07-proposal-report.docx && pdfinfo "$out/07-proposal-report.pdf"`。Word 保留宋体、楷体、Times New Roman 设置。本轮 Linux 预览通过临时 fontconfig 指定楷体替代为 AR PL UKai CN，另两种字体分别回退为 Noto Serif CJK SC、Liberation Serif。不同设备分页可能变化。签审前用指定字体检查第 4 页周表和第 6 页签字栏。任务书、实物条件及三方审签仍待核实。

### 2026-12-30 恢复工作

1. 重读 AGENTS、交接与学校清单，复查环境见 [§6.6](experiments/env-info.md)。本次只读原始实验记录，先排查测试，再核对论文成品。

2. `tests/test_resampling.py` 分开检查单条观测错误与同一场景五次观测都偏离原件的情况，未改生产校验。`.venv/bin/python -m unittest discover -s tests -v` 九项通过。只读运行 `scripts/{audit_thesis,analyze_validation,analyze_resampling,count_thesis}.py` 通过，原验证 7 项校验和及续跑前 108 条的 SHA-256 一致。第一章正文实测行距 18 磅，第 4 章小结及参考文献尚有单独占页的少量文字。
3. 扩展 `scripts/analyze_resampling.py`，归档 `window_pairs.csv`、`window_exclusions.csv`。用临时目录重建并比对原两份汇总与插图，字节一致。模型 2 在最后 10 步判据下，规划有 5 次、策略有 1 次末步成功因越界后重入而未通过。测试增至 10 项，全部通过。基线与规划探索汇总从原 CSV 独立重算，结果一致。
4. 第 4.6 节补入模型 2 的 6 条重入记录和末段配对数，摘要与结论已更新。`bash thesis/build.sh` 首轮通过，检查全部页面缩略图和正文行距 18 磅，发现声明签字空白偏小、目录及两个章末有短尾页，继续排版。
5. 补齐[重复采样报告](experiments/door-resampling/README.md)及 SHA256SUMS，七项通过。第二轮 `bash thesis/build.sh` 离线编译通过，36 页 A4。正文 15969 汉字，中文摘要 346 汉字、英文摘要约 338 词，编译引用 64 条。下一步核对渲染和证据索引。
6. 已同步 README、学校清单第 4 节、研究计划、论文工程说明及提纲。`pdffonts` 检出按族名选取的 Noto Serif CJK SC 内部名称含 jp，需核实实际字形。`fc-query` 确认本机 SC 位于 TTC 索引 2，待显式指定后重验。

7. `thesis/preamble.tex` 在 Ubuntu Noto 后备分支显式选择 TTC 索引 2。复编后与前版 36 张渲染图逐一 cmp 完全相同。用 fontTools 对照 PDF 中的 ToUnicode 与 TTC 两套 cmap，常规体 271、粗体 100 个中日字形有别的汉字映射均为 SC。CFF 内部名称共用 jp，单看 pdffonts 名称会误判。正文后备字体仍不等同于学校指定宋体和 Times New Roman。
8. 终检完成。检查 36 页缩略图并抽查封面、声明、摘要、目录、算法和第 4.6–4.7 节。pdftotext -bbox 抽查正文 18 磅，页码 I–III、1–31，无缺字或未解析引用。逐条比对中英文摘要主数据、表 4.10 和 4.11，另以标准库从原始标志核对 12 组配对、49 行窗口排除明细（同一回合可跨窗口重复）。10 项测试通过。仅分析已归档仿真，未新增训练和实物试验。未提交或推送。

### 2026-12-30 校级核查与规划采样诊断

1. 已读 AGENTS、交接和 `git show origin/main:docs/06-graduation-requirements-2027.md`，从 3a22cd9 补齐[校级清单](docs/06-graduation-requirements-2027.md)、README 入口和开题大纲第 6 节周计划。仅应用文档差异，保留工作区修改。对照手册正文与附表 19，发现正文汉字数不足、摘要偏长及版式差异。[环境 §6.5](experiments/env-info.md)已记录。
2. 复查原 CSV，模型 1 在 312、315、323 的最小横向误差依次为 200.89、306.64、269.67 mm。已写[重复采样方案](experiments/door-resampling/protocol.md)，下一步核对原记录后运行。
3. `scripts/screen_planner.py` 新增可选 planner_seed，默认不变。19:25:21 启动 `nice -n 10 .venv/bin/python -u scripts/resample_door.py +out=experiments/door-resampling/episodes.csv`，原三条轨迹逐步复现通过，150 回合正在运行。旧 600 + 180 回合分别用 `scripts/audit_thesis.py`、`scripts/analyze_validation.py` 复核，验证批次七项校验和通过。
4. 新增 `scripts/count_thesis.py`，修改前五章净汉字 12506，摘要 560 汉字、315 英文空白分词，编译文献 64 条顺序一致。`scripts/analyze_resampling.py` 已从原验证记录计算末段窗口，待新数据齐全复核。
5. 依手册附表 19 调整 `thesis/main.tex`、`preamble.tex`、`chapters/{declarations,closing}.tex`，加入未签声明页和结束语，保留原个人致谢源稿备用。`bash thesis/build.sh` 首次离线缺 bk10.clo，自动在线补齐后通过。字体回退为 Noto Serif CJK SC 和 Liberation Serif，待复查行距及内容。
6. `scripts/count_thesis.py` 复核正文新增奖励、回合边界与末段窗口分析后为 14648 字。首轮诊断写完 108 行数据后退出 143，原因未明。原文件移至 `outputs/2026-12-30/19-25-23/prefix.csv`，SHA-256 为 `f197300bf7c97a85635224b74953c09af457d0d1f7f9541538665880081f64ec`。19:29:52 以步骤 3 命令追加 `+previous=outputs/2026-12-30/19-25-23/prefix.csv`，校验连续前缀后续跑。
7. 19:31:26 续跑退出 0，前 108 条记录与原文件经 `head -109 ... | cmp` 逐字节相同。`.venv/bin/python scripts/analyze_resampling.py --write --figure assets/figures/door_resampling.png` 已核验 150 回合，139 曾达标、78 末步成功，16 个场景在五次内末步结果有变。扩展 `scripts/replay_door.py`，启动验证场景 301 模型 3 双路回放。
8. 已另用标准库复算[逐场景分型](experiments/door-resampling/by_scene.csv)及[原验证末段窗口](experiments/door-resampling/validation_tails.csv)。末步结果全成功、混合、全失败的场景各 8、16、6 个。模型 2 在原验证末步规划与策略 24/21，最后 10 步全部达标为 19/20。新增[误差图](assets/figures/door_resampling.png)。原 780 回合和新增 150 回合分开报告。
9. `nice -n 10 .venv/bin/python scripts/replay_door.py task=mw-door-open compile=false seed=301 +scene=301 +model=3 checkpoint=logs/mw-door-open/3/baseline_mw_door_open_s3/models/final.pt` 返回 0，逐步记录与归档相符。[本地演示](logs/door_validation_model3_301.mp4) 经 ffprobe 确认 100 帧、8.33 秒，抽看第 97 步正常。文件被 Git 忽略。
10. 同步摘要、第 1、3、4、5 章。末次编译前 `.venv/bin/python scripts/count_thesis.py` 五章净汉字 16017（不含标题、图表、算法、公式，非校方认证），中文摘要 310 汉字，英文约 321 词，关键词各 5 个，前次编译 64 条引用顺序一致。末次 `bash thesis/build.sh` 退出 0，pdfinfo 为 41 页 A4，main.blg 未见错警，main.log 未见越界、缺字、未定义引用。缺 SimSun 和 Times New Roman，当前使用替代字体。测试失败和收尾见第 0 节，临时日志在 `/tmp/wm-check.yEICqq/`，可能被系统清理。

### 2026-12-30 开门独立场景验证

1. **13:35 前检**。已读本文件及 `scripts/screen_planner.py`，实测见[环境 §6.4](experiments/env-info.md#64-独立场景评测前检查)。`git -C src/tdmpc2 diff | cmp - src/patches/tdmpc2-metaworld-v3.patch` 一致，上游为 332f19e4。用 `sha256sum logs/mw-door-open/*/baseline*/models/final.pt` 核对三个模型与各自 run.json，均匹配。既有评测为 101–130、201–230，下一步锁定新批次协议。
2. **评测前锁定方案**。[protocol.md](experiments/door-validation/protocol.md) 规定 301–330、三个冻结模型、A0 与 policy、末步成功率配对差、辅助指标与新旧初始观测核验。下一步只给原入口增加双方法选项，保持旧模式不变。
3. **双方法入口通过检查**。`scripts/screen_planner.py` 新增 `+primary=true`，与 `+probe=true` 互斥。`.venv/bin/python -m unittest discover -s tests -v` 四项通过，Hydra `--cfg job` 核对参数正确。协议 SHA-256 为 `ee293dffaaa4ed57af98ff222d34b19a073643411175cd79fc508f7527bf73c3`。
4. **13:35:59 启动训练种子 1 的固定权重验证**。`nice -n 10 .venv/bin/python -u scripts/screen_planner.py task=mw-door-open compile=false seed=301 eval_episodes=30 +primary=true checkpoint=logs/mw-door-open/1/baseline_mw_door_open_s1/models/final.pt +csv=experiments/door-validation/seed1.csv`。进度日志 /tmp/wm-validate-1.log。串行执行，等待 60 行及核验。
4a. **核验脚本准备**。`scripts/analyze_validation.py` 已通过 `py_compile`，复用 read_batch 核对轨迹，检查方法轮换、旧批次哈希交集和跨模型配对。等待完整 CSV 验证。
5. **种子 1 数据完成**。13:36:50 写完 [60 回合](experiments/door-validation/seed1.csv)，`.venv/bin/python scripts/analyze_validation.py --check-seed 1` 通过，初始观测与两批旧记录无交集。A0 / policy 曾达标 27 / 18，末步 18 / 14，独胜 8 / 4。临时 zsh 包装命令在 Python 结束后给只读变量 status 赋值，外层退出 1，无法追溯 Python 返回码。日志到 330 且无 traceback，保留通过核验的全量记录。后两次改用 eval_rc。
6. **13:37:02 启动训练种子 2 的固定权重验证**。`nice -n 10 .venv/bin/python -u scripts/screen_planner.py task=mw-door-open compile=false seed=301 eval_episodes=30 +primary=true checkpoint=logs/mw-door-open/2/baseline_mw_door_open_s2/models/final.pt +csv=experiments/door-validation/seed2.csv`。进度日志 /tmp/wm-validate-2.log。串行执行，等待 60 行及核验。
6a. **可视化入口**。`scripts/analyze_validation.py` 增加 `--figure` 参数，拟分两幅图展示探索和验证的逐场景末步配对。语法检查通过，三份轨迹齐全后渲染。
6b. **复核路径**。原 600 回合以 `.venv/bin/python scripts/audit_thesis.py` 复核，旧结果一致。在[新评测页](experiments/door-validation/README.md)写入单模型核验、隔离目录复跑以及汇总命令。
7. **13:37:55 种子 2 完成**。退出 0，53 秒，[60 回合](experiments/door-validation/seed2.csv)。`scripts/analyze_validation.py --check-seed 2` 通过。A0 / policy 均 30 次曾达标，末步 24 / 21，独胜 8 / 5，差 10.00 个百分点。
8. **13:38:00 启动训练种子 3 的固定权重验证**。`nice -n 10 .venv/bin/python -u scripts/screen_planner.py task=mw-door-open compile=false seed=301 eval_episodes=30 +primary=true checkpoint=logs/mw-door-open/3/baseline_mw_door_open_s3/models/final.pt +csv=experiments/door-validation/seed3.csv`。进度日志 /tmp/wm-validate-3.log。串行执行，等待 60 行及核验。
8a. **核验逻辑回归**。新增 `tests/test_validation.py`，覆盖独胜方向、失败分型以及缺行、跨批次重复初始观测的拒绝。执行 `.venv/bin/python -m unittest discover -s tests -v` 六项通过。
8b. **配置与权重核验**。归档 [种子 1 Hydra 配置](experiments/door-validation/seed1_config.yaml)。`outputs/2026-12-30/{13-36-01,13-37-04,13-38-09}/.hydra/config.yaml` 之间仅 checkpoint 和 csv 路径不同。与前一天 16-17-41、21-48-05、21-54-17 对应三份探索配置分别比对，仅 seed、primary 和 csv 不同。三次评测日志首行、当前权重和 run.json 三方哈希匹配。
9. **13:39:00 种子 3 完成**。退出 0，60 秒，[60 回合](experiments/door-validation/seed3.csv)。`scripts/analyze_validation.py --check-seed 3` 通过。A0 / policy 曾达标 30 / 28，末步 27 / 3，独胜 24 / 0。其中 22 次策略回落、2 次从未达标。三次进程均已结束。
10. **汇总通过**。`.venv/bin/python scripts/analyze_validation.py --write --figure assets/figures/door_validation.png` 后再无参只读核验。三模型的 30 组初始观测一致，组间互异，和 101–130、201–230 均无交集。[汇总](experiments/door-validation/summary.csv)、[配对表](experiments/door-validation/paired.csv)显示 A0 与 policy 平均末步成功率 76.67% 和 42.22%，差值均值 34.44、样本标准差 39.49 个百分点。下一步独立复算和同步论文。
11. **独立复算通过**。另用 Python 标准库 csv、statistics 逐一复查 18,000 个采样点、6 行方法结果、3 行配对统计及差值。旧两批 60 个、验证批 30 个不同初始观测无重叠。种子 1 的 A0 在 312、315、323 从未达标。已查看[逐场景图](assets/figures/door_validation.png)，符号与录入方向一致。
12. **实验页归档**。[README](experiments/door-validation/README.md)收录主结果、失败类型、运行异常和复跑路径，`cd experiments/door-validation && sha256sum -c SHA256SUMS` 七项通过。下一步写入正文和中英文摘要。
13. **正文数据已补入**。第 1、4 章区分 540 回合探索、60 回合干预和 180 回合验证。新增第 4.5 节、两张表和一幅配对图，解释两次 76.67% 的不同统计口径与规划组未达标的反例。下一步改写摘要和结论、编译核验。
14. **中英文摘要及第 5 章同步**。分别报告探索与新场景结果，明确配对差值和样本标准差按未舍入计数计算。结论限定为固定权重同任务新初始条件，保留未复现现象，未将实物或新模型验证写成已完成。启动 `bash thesis/build.sh` 检查。
15. **复核入口与编译**。README、研究计划、开题大纲、探索页、论文提纲和工程说明已同步新评测。`bash thesis/build.sh` 返回 0，已用 `pdftotext -layout` 提取文字，待终检版面与引用。
16. **PDF 版面检查完成**。`pdfinfo` 显示 40 页 A4。用 `pdftoppm` 抽查第 2、3、28–31 页，中英文摘要、表 4.8、4.9、图 4.4 与结论排版正常。引用 64 条，`main.blg` 无警告错误，未发现未解析引用或缺字。Tectonic 提示本机字体路径。已更新本文件总览、证据与复核命令。
17. **交接停点**。`scripts/audit_thesis.py`、`scripts/analyze_validation.py` 在项目 .venv 下复核通过。核对两张新表全部 9 行、中英文摘要与 PDF 第 29 页关键值、64 个引用键、文档本地路径、七项校验和及六项单测，`git diff --check` 通过。无训练或评测进程待收尾。论文、脚本、图与 CSV 保存在工作区，未提交或推送。下一位接手者先看第 0 节，实物设备及验收仍待确定。

### 2026-12-30 论文校订

1. **现稿审读与环境复查**。读交接与 LaTeX 初稿，对照 [原始记录](experiments/planner-screen/README.md)。论文保留本科封面，按研究生论文的论证和表述要求校订。发现绪论仍写单模型，结论将末步达标等同连续保持，方法章节混有未实施设计。环境复查已记入 §6.3。下一步从原始轨迹复核配对差异。
2. **统计复核完成**。新增只读 [scripts/audit_thesis.py](scripts/audit_thesis.py)，运行 `.venv/bin/python scripts/audit_thesis.py` 核对 540 + 60 回合逐步标志、观测配对及主批 18 行汇总。三个模型末步成功率配对差为 6.67、0、80.00 个百分点，均值 28.89，样本标准差 44.39。种子 3 的 24 次规划独胜中，策略回落 21 次、从未达标 3 次。按原始回报计算 A4 跨种子标准差 126.16437，保留两位为 126.16。下一步据此修订。
3. **中英文摘要、绪论和结论已改写**。在 `thesis/chapters/{00,01,05}-*.tex` 中明确主指标、模型间差异、配对解释及证据边界，保留实物待验。下一步重整相关工作和方法。
4. **相关工作已重整**。[第 2 章](thesis/chapters/02-related-work.tex)按模型参与决策的阶段、预测对象、误差来源与评价指标组织。删去与第 3 章重复的推导和缺少对照的优劣断言，区分价值分歧与真实预测误差。下一步核对第 3 章公式、架构与执行逻辑。
5. **方法与代码核对完成**。依据 `src/tdmpc2/tdmpc2/{tdmpc2.py,common/world_model.py,envs/metaworld.py}`、`scripts/screen_planner.py` 和 `seed1/config.yaml` 修订第 3 章和流程图。区分 TD 目标最小值与规划均值、分布分数与解码标量、策略均值经 tanh 变换与随机动作期望。未实测的动力学正则仍在原设计笔记中，不作为本文实证方法。
6. **实验与分析已重写**。第 4 章补齐逐步标志、配对差值、跨模型标准差和计时定义，增加按场景配对的结果表、失败构成及重新进入目标区的计数。复现参数保留在正文，运行流水与备选任务留在仓库记录中。下一步编译和检查 PDF。
7. **首轮编译与抽查**。`bash thesis/build.sh` 返回 0，BibTeX 无错误或警告，引用 64 条。`pdftotext -layout` 未见未解析引用或替代字符。`pdftoppm` 查看 PDF 第 3、16、19、26–28 页，发现伪代码单独占页、两分支箭头汇合不清，下一步调整版面并同步实验说明。
8. **版面修订**。调整图 3.1 的两条执行路径、算法字号与浮动位置，改由现有 float 宏包定义算法环境，修正摘要与方法个别长句。已启动第二轮 `bash thesis/build.sh`，待复核输出。
9. **论文说明与证据入口同步**。更新 [实验报告](experiments/planner-screen/README.md)、[论文工程说明](thesis/README.md)、[提纲](docs/thesis/00-outline.md)及研究计划、开题大纲中已过期的评测状态。A4 回报标准差和 A3 耗时统一从逐回合数据舍入。第二轮编译已完成，下一步做终检。
10. **终检通过**。`bash thesis/build.sh` 生成 [38 页 A4 修订稿](thesis/draft-thesis.pdf)。用 `pdfinfo`、`pdftotext -layout` 及 `pdftoppm` 核对页数、摘要和图文排版，检查 64 个引用键和编译日志，未见未解析引用、缺字或越界。Tectonic 提示中文字体依赖本机绝对路径。运行 `.venv/bin/python scripts/audit_thesis.py`，再以标准库从 CSV 独立核对表 4.5–4.7、重新进入计数及两份摘要。三项单测和 `git diff --check` 通过。本轮未训练、未做新场景或真机试验。后续按第 0 节开展独立验证，定稿时按学校模板填封面及个人致谢。

---

## 1. 已完成里程碑速查表

| 阶段 | 状态 | 权威证据入口 |
| --- | --- | --- |
| Ubuntu 硬件实测、Python 3.11 隔离环境、CUDA (`sm_120`) 与 EGL 渲染验证 | 已完成 | [experiments/env-info.md](experiments/env-info.md) |
| `TD-MPC2 + Meta-World v3` 3 文件最小补丁、`smoke test` 与 `compile` 探测 | 已完成 | [src/README.md](src/README.md)、[env-info.md §5.4](experiments/env-info.md#54-mw-reach-独立复测2026-12-28纯仿真) |
| 首批 50k 步基线（`mw-reach` 与 `mw-door-open`，`seed=1`） | 已完成 | [experiments/baseline-tdmpc2.md](experiments/baseline-tdmpc2.md) |
| 开门三种子 50k 步基线（`seed=1,2,3`）与归档验收 | 已完成 | [experiments/door-baseline/README.md](experiments/door-baseline/README.md)、[曲线图](assets/figures/door_baseline_seeds.png) |
| 三个训练种子固定权重配对评测（`101–130`，540 回合）+ 种子 1 保持诊断（60 回合）+ 3 项单测 | 已完成 | [experiments/planner-screen/README.md](experiments/planner-screen/README.md)、[all_seeds_summary.csv](experiments/planner-screen/all_seeds_summary.csv)、[诊断图](assets/figures/door_retention.png) |
| 模块化工程框架（`configs/`、`src/wm_robot/`、`scripts/`、`tests/`） | 已完成 | [README.md](README.md) |
| 65 篇核验文献库、Tier 1/2 精读笔记、基准综述、开题大纲及逐周计划、学生导读 | 已完成 | [papers/references.bib](papers/references.bib)、[docs/03-proposal-outline.md](docs/03-proposal-outline.md)、[docs/00-start-here.html](docs/00-start-here.html) |
| 手册附表 19 开题报告，17 周计划、11 条参考文献 | 已成稿，待签审 | [Word 可编辑稿](docs/07-proposal-report.docx) · [PDF 预览](docs/07-proposal-report.pdf) · [正文底稿](docs/07-proposal-report.md) |
| 5 章 LaTeX 本科毕业论文初稿与实编 PDF（36 页，64 条正文引用，2026-12-30 版面复核） | 已完成 | [thesis/draft-thesis.pdf](thesis/draft-thesis.pdf)、[thesis/README.md](thesis/README.md) |
| 固定权重独立场景主对照（301–330） | 已完成 | [预定方案](experiments/door-validation/protocol.md)、[汇总](experiments/door-validation/summary.csv)、[配对表](experiments/door-validation/paired.csv)、[配对图](assets/figures/door_validation.png) |
| 模型 1 重复采样与末段窗口分析 | 数据、测试与报告已核验 | [方案](experiments/door-resampling/protocol.md)、[逐场景结果](experiments/door-resampling/by_scene.csv) |
| 实物落地验证 | **待完成** | 详见第 0 节与 [docs/02-thesis-directions-and-plan.md](docs/02-thesis-directions-and-plan.md) |

---

## 2. 约束与决策矩阵

| 约束维度 | 当前状态 | 已知信息 / 决策口径 |
| --- | --- | --- |
| **选题与阶段** | 已确定 | 本科毕业设计：「世界模型在机械臂操作中的应用」（面向自动化专业） |
| **实验载体** | 仿真已验证，实物待定 | 设备与验收要求均未确定，**不能推定获准免做实物**；未落实前严格区分纯仿真结论与实物缺口 |
| **主攻基线** | 已确定 | `TD-MPC2` + `Meta-World v3`（已完成到达 1 种子、开门 3 种子 50k 基线与三模型固定权重 540 回合对照及种子 1 的 60 回合诊断） |
| **硬件与磁盘** | 已实测 | `Ubuntu 24.04.5 LTS`，`RTX 5060 Laptop 8 GB`（`sm_120`），`30 GiB` RAM，`/` 12 月 30 日 23:30 复查剩余 **`151G`（已用 `47%`）**；`compile=false` |
| **进度周期** | 已对齐 | 按学校进程建议第 11 周完成初稿，第 12–13 周送审查重，第 14–15 周答辩，详见 [docs/03-proposal-outline.md](docs/03-proposal-outline.md) |
| **改进与多模态** | 候选 / 背景定位 | 原两项改进方案已降级为候选；多模态感知/VLA 当前覆盖在理论综述，仿真主实验为 39 维纯状态 |

---

## 3. 仓库目录索引

| 路径 | 用途 |
| --- | --- |
| `AGENTS.md` / `HANDOFF.md` / `README.md` | 工作指令、活交接文档与项目总入口 |
| `configs/` | `base.yaml`、`tasks.yaml`、`ablations.yaml` 默认配置与任务分层 |
| `src/README.md`、`src/patches/` | 上游 `TD-MPC2` 检出与 3 文件 `Meta-World v3` 适配补丁（`src/tdmpc2/` 本地忽略） |
| `src/wm_robot/` | 自有轻量框架包（`paths.py`、`metrics.py`、`plotting.py`、`hooks/`） |
| `scripts/` | `setup_tdmpc2.sh`、`run_train.py`、`run_eval.py`、`summarize_results.py`、`train_door_seed.sh`、`verify_door_seed.py`、`summarize_door.py`、`screen_planner.py`、`analyze_planner.py`、`analyze_validation.py`、`audit_thesis.py`、`replay_door.py`、`resample_door.py`、`analyze_resampling.py`、`count_thesis.py` |
| `tests/` | `test_planner.py`、`test_validation.py`、`test_resampling.py`（10 项） |
| `experiments/` | `env-info.md`、`baseline-tdmpc2.md`、`door-baseline/`、`planner-screen/`、`door-validation/`、`door-resampling/`、`templates/` |
| `papers/` | `references.bib`（65 条）、`bibliography.md`、`reading-list.md`、`notes/`（9 篇精读与改进设计） |
| `docs/` | `00-start-here.html`（学生导读）、`01-literature-survey.md`、`02-thesis-directions-and-plan.md`、`03-proposal-outline.md`、`04-related-work-draft.md`（早期稿）、`05-benchmarks-and-metrics-survey.md`、`06-graduation-requirements-2027.md`、`CHANGELOG.md`（历史归档）、`thesis/00-outline.md` |
| `thesis/` | 模块化 5 章 LaTeX 论文工程、`build.sh` 与成品 `draft-thesis.pdf` |
| `assets/figures/` | 论文与报告静态图（`baseline_learning_curves.png`、`door_baseline_seeds.png`、`door_retention.png`、`door_validation.png`、`door_resampling.png`） |

---

## 4. 接手顺序与常用命令

1. 先读本文件第 0 节与 [docs/02-thesis-directions-and-plan.md](docs/02-thesis-directions-and-plan.md)；同机直接沿用 `.venv/bin/python`（换机按 `lsb_release -a` / `nvidia-smi` / `df -h` 实测后重建 Python 3.11 环境，必要时运行 `bash scripts/setup_tdmpc2.sh`）。
2. 常用复核命令（项目根目录执行）：
   ```bash
   .venv/bin/python -m unittest discover -s tests -v      # 规划钩子回归测试
   .venv/bin/python scripts/summarize_door.py             # 从归档复算开门三种子均值±标准差
   .venv/bin/python scripts/analyze_planner.py            # 复核种子 1 的 240 回合配对记录
   .venv/bin/python scripts/audit_thesis.py               # 从 600 回合归档复核论文统计
   .venv/bin/python scripts/analyze_validation.py         # 复核 301–330 的 180 回合及汇总
   .venv/bin/python scripts/analyze_resampling.py         # 核验额外 150 回合和原验证末段窗口
   (cd experiments/door-resampling && sha256sum -c SHA256SUMS)
   bash thesis/build.sh                                   # 重编论文 PDF（编译后务必查 thesis/main.blg）
   .venv/bin/python scripts/count_thesis.py               # 编译后核对正文、摘要及引用顺序
   ```
3. 每次里程碑更新时同步更新本文件第 0–1 节；细碎过程日志记入 [docs/CHANGELOG.md](docs/CHANGELOG.md)。

---

## 5. 交接约束与学术红线

- **事实优先，严禁虚构**：不得编造论文 arXiv 编号、作者信息、未执行的命令输出或未经验证的指标；已核实文献统一以 [papers/references.bib](papers/references.bib)（65 条）为准。
- **严格区分验证边界**：明确区分「已实现 / 已验证 / 未验证」、「训练中评估 / 固定权重复评」与「仿真验证 / 真机验证」，保留负结果与波动现象。
- **统计与命名口径**：正式对比至少基于 3 个独立训练种子报均值 ± 样本标准差（不得将回合数混作训练种子数）；配对胜负统一表述为「规划独胜 / 策略独胜」（相对基线 `A0` 时注明方向）。
- **可复现与目录纪律**：最小必要改动；不提交 `.venv/`、`logs/`、`outputs/`、`*.pt`、`*.mp4` 与第三方上游克隆 `src/tdmpc2/`；高风险/不可逆操作前先确认。
