# 开门任务独立场景评测

逐个模型比较默认在线规划（A0）与直接执行策略（policy）。[评测前方案](protocol.md)指定评测种子 301–330。此处只检验固定模型在同一任务新初始场景下的表现。

## 结果

2026-12-30，训练种子 1、2、3 对应三个冻结模型。每个模型 30 对，共 180 回合。原始逐步记录见 [模型 1](seed1.csv)、[模型 2](seed2.csv)、[模型 3](seed3.csv)，统计见[分方法汇总](summary.csv)和[逐模型配对](paired.csv)。

| 训练种子 | 规划曾达标 / 末步 | 策略曾达标 / 末步 | 均成功 | 规划独胜 | 策略独胜 | 均失败 | 末步差（百分点） |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 27 / 18 | 18 / 14 | 10 | 8 | 4 | 8 | 13.33 |
| 2 | 30 / 24 | 30 / 21 | 16 | 8 | 5 | 1 | 10.00 |
| 3 | 30 / 27 | 28 / 3 | 3 | 24 | 0 | 3 | 80.00 |

末步成功率的跨模型均值为 A0 76.67%、policy 42.22%，样本标准差分别为 15.28 和 30.25 个百分点。先按模型计算差再取均值为 **34.44 个百分点**，样本标准差 39.49 个百分点。计算基于原始计数，展示值最后舍入。每组平均回报分别为 1451.99 ± 134.18 和 1205.63 ± 217.36。各模型单步耗时中位数的均值为 11.27 和 0.43 ms。

- 与[探索批次](../planner-screen/README.md)一致，平均差值为正且第三个模型差值最大。三个模型净增加 4、3、24 个末步成功回合。三个模型的规划独胜场景中，策略曾达标后回落与从未达标的次数分别为 1 / 7、8 / 0、22 / 2。
- 探索批次中每个模型的规划组都曾在所有场景达标，这一点未复现。模型 1 在 312、315、323 始终未达标。模型 1 验证批次中，规划末步成功数增加 4 次，但回落数比策略多 5 次（9 对 4），需区分进入目标区和末步结果。
- 新批次 30 个初始观测逐一核对 SHA-256，同一场景的六条记录一致，30 个场景互异，与探索和位移诊断的 60 个初始观测无重合。只有 3 次独立训练，初始观测的差异不能证明与全部训练轨迹无重合。未作真机或分布外验证。

![探索与验证两批的逐场景配对结果](../../assets/figures/door_validation.png)

上三角表示仅规划末步成功，下三角表示仅策略成功，圆点表示均成功，叉号表示均失败。两幅图的横轴属于不同场景。

## 执行记录

[配置快照](seed1_config.yaml)为种子 1 的 Hydra 启动配置。其余两份仅替换 checkpoint 与 csv 路径，按下方循环指定。与对应探索运行相比，仅变更 seed、primary、csv，训练参数未改。权重哈希与 [三次训练记录](../door-baseline/README.md) 一致，评测环境见[环境记录](../env-info.md#64-独立场景评测前检查)。核验清单见 [SHA256SUMS](SHA256SUMS)。

种子 1 在写完 60 回合后，外层 zsh 计时命令因给只读变量 status 赋值退出 1，Python 退出码未留存。日志完整到 330，CSV 逐步核验通过，保留首次结果。种子 2、3 外层计时改用 eval_rc，两次均退出 0，用时 53 和 60 秒。

## 复核与复跑

在仓库根目录执行。前两条命令复核原始轨迹并比对已有汇总，无需 GPU。

```bash
.venv/bin/python scripts/audit_thesis.py
.venv/bin/python scripts/analyze_validation.py
# 从归档重建汇总与论文插图
.venv/bin/python scripts/analyze_validation.py --write --figure assets/figures/door_validation.png
```

复跑需要原始权重与已适配的 TD-MPC2 环境。使用新目录，原脚本拒绝覆盖已有 CSV。

```bash
set -e
out=outputs/validation-$(date +%Y%m%d-%H%M%S)
for k in 1 2 3; do
  nice -n 10 .venv/bin/python -u scripts/screen_planner.py task=mw-door-open compile=false \
    seed=301 eval_episodes=30 +primary=true \
    checkpoint="logs/mw-door-open/$k/baseline_mw_door_open_s$k/models/final.pt" \
    +csv="$out/seed$k.csv"
  .venv/bin/python scripts/analyze_validation.py --data "$out" --check-seed "$k"
done
.venv/bin/python scripts/analyze_validation.py --data "$out" --write --figure "$out/validation.png"
```
