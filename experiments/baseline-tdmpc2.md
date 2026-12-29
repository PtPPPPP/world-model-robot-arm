# TD-MPC2 + Meta-World v3 基线实验记录（baseline-tdmpc2）

> 更新日期：`2026-12-28`  
> 验证边界：**纯仿真验证**（MuJoCo `3.3.0` + Meta-World `3.1.2` v3，`MUJOCO_GL=egl`，无真机部署）  
> 状态说明：本文档严格区分 **Smoke Test（连通性与编译探测）** 与 **正式基线（首批单 `seed=1` 50k 步训练）**。所有数字均直接取自本机 `logs/` 下原始 `eval.csv`、`train.log` 与 `gpu_mem.log`，未进行任何插值、平滑或虚构。  
> 统计限制：本页保留 12 月 28 日首轮单种子数据。12 月 29 日已完成[开门三种子基线](door-baseline/README.md)，到达任务仍为单种子。

---

## 1. 基线代码与关键配置

- **官方仓库**：`src/tdmpc2`（`nicklashansen/tdmpc2`，commit `332f19e4aba4bffe2dc736f45ea7f7bdc585903a`）
- **Python 环境**：`/home/ptp/world-model-robot-arm/.venv/bin/python`（`CPython 3.11.18`, `torch==2.7.1+cu128`, `mujoco==3.3.0`, `gymnasium==1.4.0`, `metaworld==3.1.2`, `numpy==1.26.4`），详见 [env-info.md](env-info.md)
- **最小适配改动**（`git -C src/tdmpc2 diff --stat`：`3 files changed, 37 insertions(+), 23 deletions(-)`）：
  - `src/tdmpc2/tdmpc2/envs/metaworld.py`：适配 `gymnasium`、`ALL_V3_ENVIRONMENTS_GOAL_OBSERVABLE`（`-v3-goal-observable`）、`render_mode="rgb_array"`、`corner2` 相机位姿 `[0.75, 0.075, 0.7]`、`MujocoRenderer(..., width=384, height=384)`、`_freeze_rand_vec = False`、2 元组 `reset()`（含 1 步零动作）与 5 元组 `step()`（`action repeat=2`），移除无 setter 的 `env.max_episode_steps` 赋值。
  - `src/tdmpc2/tdmpc2/envs/__init__.py`：`gym.logger.set_level(40)` → `gym.logger.min_level = 40`；`env.max_episode_steps` → `env.get_wrapper_attr('max_episode_steps')`。
  - `src/tdmpc2/tdmpc2/common/logger.py`：`enable_wandb=false` 时保留 `save_video` 并用 `imageio.mimsave` 导出本地 `eval_video/<step>.mp4`；若 `episode_success` 存在则一并写入 `eval.csv`。

### 默认模型与训练超参（`src/tdmpc2/tdmpc2/config.yaml` + 运行时派生）

| 类别 | 关键参数 | 取值 |
| --- | --- | --- |
| 环境 | `obs` / `obs_shape` / `action_dim` / `episode_length` / `seed_steps` | `state` / `(39,)` / `4` / `100`（`action repeat=2`，200 次环境动作调用，重置时另有零动作）/ `1000` |
| 模型 | 可学习参数量 / `latent_dim` / `mlp_dim` / `enc_dim` / `num_enc_layers` / `num_q` / `simnorm_dim` / `dropout` | `4,955,238` / `512` / `512` / `256` / `2` / `5` / `8` / `0.01` |
| 优化 | `batch_size` / `lr` / `enc_lr_scale` / `grad_clip_norm` / `tau` / `discount` | `256` / `3e-4` / `0.3` / `20` / `0.01` / `0.95`（派生自 `ep_len=100, discount_denom=5, discount_min=0.95`） |
| 损失权重 | `consistency_coef` / `reward_coef` / `value_coef` / `termination_coef` / `rho` / `episodic` | `20` / `0.1` / `0.1` / `1` / `0.5` / `false` |
| 规划（MPPI） | `mpc` / `horizon` / `iterations` / `num_samples` / `num_elites` / `num_pi_trajs` / `temperature` / `min_std` / `max_std` | `true` / `3` / `6` / `512` / `64` / `24` / `0.5` / `0.05` / `2` |
| Critic 离散回归 | `num_bins` / `vmin` / `vmax` | `101` / `-10` / `+10` |
| 其他 | `compile`（正式基线）/ `enable_wandb` / `save_video` / `save_agent` / TF32 | `false` / `false` / `true` / `true` / `train.py` 内置 `set_float32_matmul_precision('high')` |

---

## 2. Smoke Test 与 `torch.compile` 探测（非正式基线指标）

> **注意**：本节仅用于验证工程闭环与 RTX 5060（`sm_120`）编译兼容性，**不可**用于论文性能对比。

| 实验名 | 命令关键参数 | 步数 | `eval_freq` / `eval_ep` | 墙钟耗时 | Trainer `T` | `eval.csv` 原始记录（`step / reward / success`） | 产物 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `smoke_mw_reach` | `task=mw-reach obs=state compile=false save_video=true save_agent=true seed=1` | `1,500` | `1000` / `1` | `40.934s` | `0:00:36` | `0 / 121.02 / 0.0`；`1000 / 146.00 / 0.0` | `eval.csv`（`93B`）、`models/final.pt`（`42M`）、`eval_video/{0,1000}.mp4`（`133K` / `146K`，101 帧 `384x384`） |
| `smoke_mw_reach_compile` | `task=mw-reach obs=state compile=true save_video=false save_agent=false seed=1` | `1,200` | `1200` / `1` | `3m21.442s` | `0:03:10` | `0 / 129.91 / 0.0`；`1200 / 308.80 / 0.0` | `eval.csv`（无视频与模型保存） |

**完整命令**：
```bash
time MUJOCO_GL=egl .venv/bin/python src/tdmpc2/tdmpc2/train.py task=mw-reach obs=state steps=1500 eval_freq=1000 eval_episodes=1 enable_wandb=false save_video=true save_agent=true compile=false seed=1 exp_name=smoke_mw_reach
time MUJOCO_GL=egl .venv/bin/python src/tdmpc2/tdmpc2/train.py task=mw-reach obs=state steps=1200 eval_freq=1200 eval_episodes=1 enable_wandb=false save_video=false save_agent=false compile=true seed=1 exp_name=smoke_mw_reach_compile
```

**编译对比与稳态 microbenchmark（选择 `compile=false` 的依据）**：
- `compile=true` 在 RTX 5060（`sm_120`）上可运行且无报错，但出现 `Not enough SMs to use max_autotune_gemm mode`、`skipping cudagraphs due to cpu device (output)` 及多次 `torch._dynamo` recompile（`t0`、`eval_mode`、`tensordict` `grad_mode`、`optimizer`），`1,200` 步总耗时比 `compile=false` 的 `1,500` 步慢约 **5 倍**（`201.4s` vs `40.9s`）。
- 稳态 microbenchmark（未开启 TF32，`mw-reach`，100 次 `update` + 100 次 `act`）：
  - `compile=false`：`update=1.66s`（`16.6ms/upd`），`act=1.90s`（`19.0ms/act`），合计 `3.56s/100步`，PyTorch `peak_alloc=187.6MB`。
  - `compile=true`（预热后）：`update=1.37s`（`13.7ms/upd`），`act=1.63s`（`16.3ms/act`），合计 `3.00s/100步`，PyTorch `peak_alloc=178.0MB`。
- 实际 `train.py` 已开启 TF32，`compile=false` 在 50k 步训练中稳态速度已约 `~3.0s/100步`（50k 步总计 `27m–30m`），因此首批正式基线统一选用 **`compile=false`**。

---

## 3. 正式基线实验总览（单任务串行，`seed=1`）

由于 100k 步预计约 55–60 分钟（超出单次快速闭环 15 分钟估算阈值），按实验方案先对两个代表性 3D 机械臂任务各跑满 **`50,000` 步**（`eval_freq=5000`，共 11 个评测点，每个点 `eval_episodes=10`）：

| 任务 | 分层类型 | 实验目录 | 步数 / `seed` | 墙钟耗时 | Trainer `T` | GPU 显存峰值 / 均值（`nvidia-smi`） | 功耗 / 温度峰值（均值） | 最高成功率（对应步数） | 末步 `50k` 奖励 / 成功率 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `mw-reach` | 基础到达 | `logs/mw-reach/1/baseline_mw_reach_s1` | `50,000` / `1` | `1790s`（`29m50s`） | `0:29:44` | `609 MiB` / `603.7 MiB`（179 次采样） | `55.1W`（`50.4W`）/ `70°C`（`65.2°C`） | **`1.0`**（`20k–45k` 连续 6 次） | `1806.43` / **`0.8`** |
| `mw-door-open` | 铰接体 / 接触操作 | `logs/mw-door-open/1/baseline_mw_door_open_s1` | `50,000` / `1` | `1658s`（`27m38s`） | `0:27:34` | `619 MiB` / `614.4 MiB`（166 次采样） | `54.8W`（`52.7W`）/ `68°C`（`66.7°C`） | **`1.0`**（`15k`） | `1241.32` / **`0.7`** |

> 说明：`nvidia-smi` 报告的是 GPU 整卡瞬时显存占用（约 `609–619 MiB / 8151 MiB`，`< 8%`），与 PyTorch 张量分配峰值（microbenchmark 中约 `178–188 MB`）口径不同，均如实区分记录。

### 3.1 完整复现命令

```bash
# 任务 1：mw-reach（基础到达）
MUJOCO_GL=egl PYTHONUNBUFFERED=1 .venv/bin/python src/tdmpc2/tdmpc2/train.py \
  task=mw-reach obs=state steps=50000 eval_freq=5000 eval_episodes=10 \
  enable_wandb=false save_video=true save_agent=true compile=false \
  seed=1 exp_name=baseline_mw_reach_s1

# 任务 2：mw-door-open（铰接体 / 接触操作）
MUJOCO_GL=egl PYTHONUNBUFFERED=1 .venv/bin/python src/tdmpc2/tdmpc2/train.py \
  task=mw-door-open obs=state steps=50000 eval_freq=5000 eval_episodes=10 \
  enable_wandb=false save_video=true save_agent=true compile=false \
  seed=1 exp_name=baseline_mw_door_open_s1
```

---

## 4. 原始 `eval.csv` 里程碑数据

### 4.1 `mw-reach`（`logs/mw-reach/1/baseline_mw_reach_s1/eval.csv`）

| `step` | `episode_reward`（原始值） | `episode_success`（10 ep 均值） | Trainer 累计耗时 `T` |
| --- | --- | --- | --- |
| `0` | `125.8862533569336` | `0.0` | `0:00:13` |
| `5000` | `1474.1885986328125` | `0.5` | `0:04:50` |
| `10000` | `1851.727783203125` | `0.9` | `0:07:36` |
| `15000` | `1804.0189208984375` | `0.9` | `0:10:21` |
| `20000` | `1862.5240478515625` | `1.0` | `0:13:07` |
| `25000` | `1862.0718994140625` | `1.0` | `0:15:53` |
| `30000` | `1869.7584228515625` | `1.0` | `0:18:40` |
| `35000` | `1868.0989990234375` | `1.0` | `0:21:28` |
| `40000` | `1858.562744140625` | `1.0` | `0:24:14` |
| `45000` | `1869.1253662109375` | `1.0` | `0:27:00` |
| `50000` | `1806.4306640625` | `0.8` | `0:29:44` |

### 4.2 `mw-door-open`（`logs/mw-door-open/1/baseline_mw_door_open_s1/eval.csv`）

| `step` | `episode_reward`（原始值） | `episode_success`（10 ep 均值） | Trainer 累计耗时 `T` |
| --- | --- | --- | --- |
| `0` | `167.99420166015625` | `0.0` | `0:00:14` |
| `5000` | `604.708740234375` | `0.0` | `0:02:45` |
| `10000` | `1161.846435546875` | `0.1` | `0:05:30` |
| `15000` | `1417.76611328125` | `1.0` | `0:08:15` |
| `20000` | `600.2039184570312` | `0.2` | `0:11:03` |
| `25000` | `852.5227661132812` | `0.5` | `0:13:47` |
| `30000` | `905.4447021484375` | `0.5` | `0:16:39` |
| `35000` | `1330.9039306640625` | `0.7` | `0:19:26` |
| `40000` | `1484.6898193359375` | `0.5` | `0:22:09` |
| `45000` | `1530.626708984375` | `0.5` | `0:24:51` |
| `50000` | `1241.324462890625` | `0.7` | `0:27:34` |

---

## 5. 产物路径与磁盘占用

- **根分区 `/`**：可用 `53G`（`227G / 295G`，`82%`），`logs/` 总计 `127M`（`logs/mw-reach` `84M`、`logs/mw-door-open` `43M`）。
- **`mw-reach` 正式基线**：
  - Checkpoint：`logs/mw-reach/1/baseline_mw_reach_s1/models/final.pt`（`42M`）
  - 日志：`logs/mw-reach/1/baseline_mw_reach_s1/{eval.csv,train.log,gpu_mem.log}`
  - 评估视频：`logs/mw-reach/1/baseline_mw_reach_s1/eval_video/{0,5000,10000,...,50000}.mp4`（共 11 段，`1.3M`，已抽检 `0/45000/50000.mp4` 均为 `101` 帧 `(384, 384, 3) uint8 [0, 255]`）
- **`mw-door-open` 正式基线**：
  - Checkpoint：`logs/mw-door-open/1/baseline_mw_door_open_s1/models/final.pt`（`42M`）
  - 日志：`logs/mw-door-open/1/baseline_mw_door_open_s1/{eval.csv,train.log,gpu_mem.log}`
  - 评估视频：`logs/mw-door-open/1/baseline_mw_door_open_s1/eval_video/{0,5000,10000,...,50000}.mp4`（共 11 段，`1.4M`，已抽检 `0/15000/50000.mp4` 均为 `101` 帧 `(384, 384, 3) uint8 [0, 255]`）
- **注意**：`logs/`、`*.pt`、`*.mp4` 均已按 `.gitignore` 规则排除在 Git 版本控制之外。

---

## 6. 观察现象与失败模式分析（如实记录）

1. **`mw-reach` 末步轻微回落**：`20k–45k` 步连续 6 次评测（累计 60 episode）均取得 `1.0` 成功率且奖励稳定在 `1858.56–1869.76`；`50k` 步评测小幅回落至 `1806.43 / 0.8`（8/10 成功）。由于每次仅评估 10 个随机化目标位置，暂不能区分抽样波动与策略回退，后续需补多 seed 与更大 `eval_episodes` 验证。
2. **`mw-door-open` 中段骤降与振荡**：`15k` 步即达到 `1417.77 / 1.0`，但在 `20k` 步骤降至 `600.20 / 0.2`，随后在 `25k–50k` 步间于 `0.5–0.7` 波动。仅凭汇总数据无法判断是否由策略或价值估计不稳定引起（可作为后续不确定性感知悲观规划 `UA-MPPI` 与动力学一致性正则消融的直接动机）。
3. **奖励与成功率脱节（Reward-vs-Success Gap）**：在 `mw-door-open` 中，`45k` 步取得全训练**最高**评估奖励 `1530.63`，但成功率仅为 `0.5`（低于 `15k` 步奖励 `1417.77` 时的 `1.0` 和 `50k` 步奖励 `1241.32` 时的 `0.7`）。训练日志同样出现类似现象（如 `E:473/474/493` 奖励 `1539–1597` 但 `S: 0.0`），本机开门成功取决于把手与目标横向距离是否不超过 80 mm，日志仅计最后一步。原始汇总无法判定中途是否成功，另见 [固定权重复测](planner-screen/README.md)。
4. **早期耗时波动**：`mw-reach` 的 `1k–5k` 步耗时 `4m36s`（含 `E:18` 处出现约 `28s` 的单 episode 耗时尖峰），而稳态每 `5k` 步约 `2m45s–2m48s`；`mw-door-open` 全程稳态每 `5k` 步约 `2m31s–2m52s`，推测为本机早期系统调度抖动。
5. **后续待办（未执行）**：
   - 将 `mw-reach` 补齐至 `>= 3` 个 seed（`seed=1,2,3`）报告均值 ± 标准差，并按需扩展 `mw-drawer-open`、`mw-push`、`mw-pick-place`。
   - 在独立训练权重上复核已完成的规划预筛及保持行为诊断。
   - 如需保存最佳 checkpoint 而非仅 `final.pt`，可在后续改进分支最小化增加 `best.pt` 逻辑。
