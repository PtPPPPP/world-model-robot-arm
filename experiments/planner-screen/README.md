# 固定权重下的开门规划对照（2026-12-29）

在 Ubuntu 项目根目录运行，依赖见 [环境记录](../env-info.md)。纯仿真，TD-MPC2 上游提交 `332f19e4` 加项目原补丁。唯一权重是训练种子 1、预算 50k 的最终保存文件，SHA-256 为 `2c97e13b7eb83e9992cf766415d20e7e7601f1f4b0393a1a8c17fec0d6d87695`。训练循环在 50k 评估后还执行一次交互与更新才保存，不能将该文件当作 50k 评估瞬间的完全相同权重。Git 不含权重，缺失时仍可用 CSV 重新分析。

## 已验证结果

两批共 240 回合。详见 [汇总表](summary.csv)、[第一批原始轨迹](episodes.csv)、[第二批原始轨迹](hold.csv) 与 [诊断图](../../assets/figures/door_retention.png)。

| 批次与方法 | 末步达标 | 曾达标后回落 | 从未达标 | 与同批原版相比，改善 / 退步 | 平均回报 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 101–130 原版 | 16 | 14 | 0 | — | 1327.82 |
| 五头均值 | 16 | 13 | 1 | 5 / 5 | 1328.81 |
| β = 0.25 | 13 | 15 | 2 | 4 / 7 | 1322.38 |
| β = 0.5 | 14 | 16 | 0 | 5 / 7 | 1329.23 |
| β = 1 | 14 | 15 | 1 | 3 / 5 | 1349.76 |
| 前馈 | 14 | 6 | 10 | 5 / 7 | 1060.76 |
| 201–230 原版 | 18 | 10 | 2 | — | 1283.78 |
| 位置保持 | 12 | 16 | 2 | 0 / 6 | 1262.62 |

第一批原版回落的 14 个回合平均回报 1355.46，末步达标的 16 个回合平均 1303.63。以种子 102 为例，第 51–95 步连续达标，最后 5 步未达标。三档惩罚均未超过五头均值。第二批保持规则未挽回失败，反而使 6 个原本成功的场景在末步失败。不能把本次回落归因于 Q 高估，也不能据此否定其他任务或训练权重上的效果。建议先补独立训练种子，再决定是否投入训练期消融。

## 复现

原始输出目录是 `experiments/planner-screen/`。以下复跑写入新的 `outputs/` 子目录，脚本拒绝覆盖 CSV。保持整个批次的起始 seed 不变。

```bash
ckpt=logs/mw-door-open/1/baseline_mw_door_open_s1/models/final.pt
out=outputs/door-$(date +%Y%m%d-%H%M%S)
.venv/bin/python -u scripts/screen_planner.py task=mw-door-open compile=false seed=101 eval_episodes=30 checkpoint="$ckpt" +csv="$out/episodes.csv"
.venv/bin/python -u scripts/screen_planner.py task=mw-door-open compile=false seed=201 eval_episodes=30 checkpoint="$ckpt" +probe=true +csv="$out/hold.csv"
.venv/bin/python scripts/analyze_planner.py --data "$out" --figure "$out/door_retention.png"
```

仅复核已保存的两批 CSV 并重建论文插图时，在根目录运行 `.venv/bin/python scripts/analyze_planner.py`。不需要 GPU。两批的评测种子与训练种子分开，不把不同评测回合当作独立训练。

## 口径

- 同一批内逐个场景重建环境、设置 NumPy、PyTorch、环境随机种子并核对初始 39 维观测哈希。各方法轮换执行顺序。沿用训练端 `eval_mode=True`、矩阵精度 `high`、100 个控制步与动作重复 2。规划仍有候选抽样、策略先验采样和精英采样。
- A0 为原版随机双 Q 均值。A1–A4 对全部五头逐头解码，取均值减去 β 倍总体标准差（方差加 1e-8），β 依次为 0、0.25、0.5、1。保留随机排列调用以对齐采样。policy 直接输出策略均值。详见 [原设想 §1.4](../../papers/notes/td-mpc2-improvements.md)，本次只测推理端。
- 观察第一批早期失败后，另选种子 201–230 做保持动作诊断。连续三个控制步观测到把手与目标横向距离 ≤80 mm，下一步将三维位移命令归零，沿用上一夹爪命令。离开目标区立即恢复规划动作。每步仍调用原规划器，不改变奖励或提前终止。依据可见位置和已知任务阈值，未把环境成功标志输入控制器。这是任务特定对照，不能作为通用世界模型改进。
- `success_trace` 从左到右是 100 个控制步的二值结果，按字符串读取并保留前导零。`error_mm` 为逐步绝对横向误差，保留 0.01 mm。每步只取第二次环境调用结果。`ever` 是这些采样点中是否至少一次成功，`hits` 为成功步数，`final` 取最后一步。回报为两次环境奖励在全回合的总和。
- `summary.csv` 的 final、lost、never 分别为末步达标、曾达标但末步失败、全程采样点未达标的回合数。wins/losses 是相对同批 A0 的失败转成功和成功转失败数。median_ms 是各回合 100 次 `act` 调用耗时中位数再跨回合取中位数，包含动作返回 CPU，不含环境步进和额外动作处理。存在偶发长延迟，保留全部样本，不据此宣称速度优势。

## 回放

选取第二批按编号排序第一个原版成功而保持规则失败的场景 206。执行下面的命令会重建本地 `logs/door_comparison_206.mp4`。逐步误差、成功标志、总回报和初始观测哈希必须与记录一致才能导出。画面旋转 180° 方便观看，不改变仿真坐标，时间条绿色表示达标，橙色表示未达标。

```bash
.venv/bin/python scripts/replay_door.py task=mw-door-open compile=false seed=201 +scene=206 checkpoint=logs/mw-door-open/1/baseline_mw_door_open_s1/models/final.pt
```
