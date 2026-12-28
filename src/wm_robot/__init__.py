"""本课题（世界模型 × 机械臂操作）自有轻量实验框架。

与上游第三方基线仓库 `src/tdmpc2/` 解耦，提供：
- 统一路径管理（paths.py）
- eval.csv 读取与多 seed 汇总（metrics.py）
- 训练曲线自动绘制（plotting.py）
- 可插拔算法与扰动扩展钩子接口（hooks/）
"""
