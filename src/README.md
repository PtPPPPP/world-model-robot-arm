# 源码与上游基线复现说明

本目录用于存放第三方基线补丁、后续改进模块与评测脚本。为避免在主仓库中嵌套第三方 Git 子仓库，官方上游克隆 `src/tdmpc2/` 已被 `.gitignore` 忽略，本仓库仅跟踪最小化适配补丁。

## 复现 `TD-MPC2 + Meta-World v3` 适配

1. 克隆官方上游 `nicklashansen/tdmpc2` 并检出已验证的 commit：

```bash
git clone https://github.com/nicklashansen/tdmpc2.git src/tdmpc2
git -C src/tdmpc2 checkout 332f19e4aba4bffe2dc736f45ea7f7bdc585903a
```

2. 应用本仓库的 Meta-World v3 与本地录像/日志适配补丁：

```bash
git -C src/tdmpc2 apply ../patches/tdmpc2-metaworld-v3.patch
```

## 补丁改动范围（3 个文件，`+37 / -23` 行）

- `tdmpc2/envs/metaworld.py`：迁移至 `gymnasium` 与 `metaworld==3.1.2`（`ALL_V3_ENVIRONMENTS_GOAL_OBSERVABLE`、`-v3-goal-observable`、`corner2` 相机位姿 `[0.75, 0.075, 0.7]` 与 `MujocoRenderer(384×384)`、`_freeze_rand_vec=False`、2-tuple `reset` 与 5-tuple `step` `repeat=2`）。
- `tdmpc2/envs/__init__.py`：`gym.logger.min_level = 40`、`env.get_wrapper_attr('max_episode_steps')`。
- `tdmpc2/common/logger.py`：`enable_wandb=false` 时保留 `save_video` 经 `imageio.mimsave` 导出本地 `.mp4`，并将 `episode_success` 一并写入 `eval.csv`。

环境搭建与基线训练命令见 [experiments/env-info.md](../experiments/env-info.md) 与 [experiments/baseline-tdmpc2.md](../experiments/baseline-tdmpc2.md)。
