# 《世界模型在机械臂操作中的应用》论文提纲

正文以 [LaTeX 工程](../../thesis/main.tex) 为准，另有[编译版](../../thesis/draft-thesis.pdf)。开题进度见[大纲第 6 节](../03-proposal-outline.md)。

| 章节 | 要回答的问题 | 现有材料与限制 |
| --- | --- | --- |
| [1 绪论](../../thesis/chapters/01-introduction.tex) | 世界模型怎样帮助机械臂选择动作？ | 比较到达与开门，区分曾达标和末步达标 |
| [2 相关工作](../../thesis/chapters/02-related-work.tex) | 从示教、图文对齐到 VLA，动作生成和后果预测如何分工？ | 图文与指令属于文献背景。实验只读模拟器状态 |
| [3 方法](../../thesis/chapters/03-method.tex) | 如何编码、预测、评分并逐步执行？ | TD-MPC2 与 Python 仿真接口。说明训练与规划的不同评分方式及干预条件 |
| [4 实验](../../thesis/chapters/04-experiments.tex) | 在线规划对打开和保持各有多大影响？ | 到达一次训练、开门三次训练。三个模型均已完成配对评测，末段分析复用验证轨迹，位移置零与额外 150 回合重复采样仅测训练种子 1 |
| [5 结论](../../thesis/chapters/05-conclusion.tex) | 哪些结论有证据，哪些尚待验证？ | 结论限于仿真，实物任务与验收未定 |

[结束语](../../thesis/chapters/closing.tex)置于参考文献前。正式主册组成与提交缺口见[校级核查记录](../06-graduation-requirements-2027.md)。

## 定稿前

- 用 `.venv/bin/python scripts/audit_thesis.py` 复核前两批 600 回合，另用 `.venv/bin/python scripts/analyze_validation.py` 复核[独立场景 180 回合](../../experiments/door-validation/README.md)。引用[三种子基线](../../experiments/door-baseline/README.md)及[固定权重记录](../../experiments/planner-screen/README.md)，避免把在线评估和复评合并。
- 按[实物应用计划](../02-thesis-directions-and-plan.md)确认验收。完成后在第 3 章补实际装置、测量与控制接口，在第 4 章单列实物任务、试验条件、逐次结果与失败原因，同步摘要与结论。若未完成，应明确缺口和导师确认的处理方式。
- 用 `.venv/bin/python scripts/analyze_resampling.py` 复核[窗口配对及采样重复](../../experiments/door-resampling/README.md)，禁止将重复运行计为新增训练模型。
- 按学校模板核对封面、字体、声明、作者信息和致谢。运行 `bash thesis/build.sh`，同时核对 `main.blg`、`main.log` 和 PDF。
