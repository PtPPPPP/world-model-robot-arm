# 开门时的连续达标和规划采样

两项事后分析分别回答“同一条轨迹换一个判据，结果会怎样”和“同一个场景换一组规划随机数，结果会怎样”。两项都保留[原验证](../door-validation/README.md)的主指标、原记录和结论。没有新增训练模型或真机数据。

## 1. 回合结束前持续达标了多久

复用三个模型、场景 301–330、两种决策规则的 180 回合。最后 w 个控制步采样点都达标才算通过。每格给出 30 个场景中的通过次数，顺序为在线规划 A0 / 直接执行策略 policy。

| 训练种子 | 末步 | 最后 5 步 | 最后 10 步 | 最后 20 步 |
| --- | ---: | ---: | ---: | ---: |
| 1 | 18 / 14 | 17 / 11 | 15 / 9 | 14 / 7 |
| 2 | 24 / 21 | 20 / 20 | 19 / 20 | 16 / 18 |
| 3 | 27 / 3 | 26 / 3 | 26 / 3 | 26 / 2 |

第二个模型的排序在 10 步窗口下反转。两组都成功 11 次，规划独胜 8 次，策略独胜 9 次，两组都失败 2 次。由末步成功转为未通过的 6 条记录都曾越界后重入。规划组的场景 316、320、324、327、329 分别从第 100、95、97、98、100 步开始最后一段达标，策略组的场景 308 从第 100 步开始。净差由 +3 变为 −1，尚不能断定哪种方法更适于持续开门。

- [分方法计数](validation_tails.csv)与[逐窗口配对](window_pairs.csv)对应论文第 4.6 节。窗口共享轨迹，不累加为独立样本。
- [未通过更长窗口的记录](window_exclusions.csv)只包括末步成功的回合。控制步从 1 起算。首次达标步 `first_hit` 等于最后一段达标起点 `final_run_start` 时记为 `late_first`，早于该起点记为 `reentry`。同一回合可能在多个窗口中出现。离散采样无法证明两步间一直达标。
- 模型 3 场景 301 的本地演示为 `logs/door_validation_model3_301.mp4`，按场景选择的示例，100 帧、12 fps。规划从第 34 步持续达标至结束，策略只在第 50–66 步达标。视频未提交 Git，生成命令见下。

## 2. 原来的失败能否重现

按[采样方案](protocol.md)，以[模型 1 原配置](../door-validation/seed1_config.yaml)加载固定权重。重放三个原失败场景时，初始观测摘要、100 步标志、误差记录和回报均与原件一致。所有 30 个场景各做五次新规划，环境按场景编号重置，随后只重设 PyTorch 种子。回合内不再重设。

| 原全程未达标场景 | 原最小横向误差（mm） | 新 5 次曾达标 | 末步成功 | 回落 | 从未达标 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 312 | 200.89 | 3 | 1 | 2 | 2 |
| 315 | 306.64 | 2 | 1 | 1 | 3 |
| 323 | 269.67 | 4 | 3 | 1 | 1 |

[逐回合记录](episodes.csv)和[逐场景计数](by_scene.csv)对应论文第 4.7 节。150 次中，139 次曾达标，78 次末步成功，61 次回落，11 次从未达标。仅看五次重复，7 个场景曾达标标志有变化，16 个场景末步结果有变化，8 个全部成功，6 个全部失败。尤其是 329，原回合末步成功，五次重复全部回落。三个原失败场景均能成功，但五次重复不足以精确估计单个场景的成功概率。

![三个原失败场景的五次重新采样与原回合](../../assets/figures/door_resampling.png)

## 3. 复核与复跑

2026-12-30，在[环境 §6.5](../env-info.md)运行。首个进程写完 108 条后退出 143，原因未确定。保留原件 `outputs/2026-12-30/19-25-23/prefix.csv` 后用 `+previous` 校验并续跑剩余 42 条，退出 0。最终文件含表头的前 109 行与原件逐字节一致，SHA-256 为 `f197300bf7c97a85635224b74953c09af457d0d1f7f9541538665880081f64ec`。重复核查用的回放不计入样本。中断前后不比较运行耗时。

从项目根目录执行，下列复核无需 GPU。无参分析会从轨迹重算，再比对四份派生表。

```bash
(cd experiments/door-validation && sha256sum -c SHA256SUMS)
(cd experiments/door-resampling && sha256sum -c SHA256SUMS)
head -n 109 experiments/door-resampling/episodes.csv | sha256sum
.venv/bin/python scripts/analyze_validation.py
.venv/bin/python scripts/analyze_resampling.py
.venv/bin/python -m unittest discover -s tests -v
```

仅复跑仿真或生成视频时需要已适配的 TD-MPC2、GPU 和相应的原始权重。使用独立目录。若中断，为下一次运行另选输出文件，并追加 `+previous=先前文件路径`，原始文件须为完整连续记录。

```bash
set -e
out=$(mktemp -d)
nice -n 10 .venv/bin/python -u scripts/resample_door.py +out="$out/episodes.csv"
.venv/bin/python scripts/analyze_resampling.py --data "$out" --write --figure "$out/figure.png"
.venv/bin/python scripts/analyze_resampling.py --data "$out"
nice -n 10 .venv/bin/python scripts/replay_door.py task=mw-door-open compile=false \
  seed=301 +scene=301 +model=3 checkpoint=logs/mw-door-open/3/baseline_mw_door_open_s3/models/final.pt
```
