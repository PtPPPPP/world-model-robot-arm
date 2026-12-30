# Ubuntu 运行环境实测与基线选型记录（env-info）

> 采集日期：`2026-12-28`  
> 工作区路径：`/home/ptp/world-model-robot-arm`（纯 ASCII 无空格路径）  
> 状态说明：本文档中所有硬件参数、包版本与验证输出均为本机实测结果；未验证项已显式标注。

---

## 1. 主机与系统信息（已实测）

| 项目 | 实测值 |
| --- | --- |
| 操作系统 | `Ubuntu 24.04.5 LTS`（`noble`） |
| 内核版本 | `Linux PtP 7.0.0-56-generic #56~24.04.1-Ubuntu SMP PREEMPT_DYNAMIC x86_64` |
| CPU | `Intel(R) Core(TM) Ultra 5 225H`（`14` 逻辑核） |
| 内存 | 总计 `30Gi`（采样时可用 `23Gi`），Swap `23Gi` |
| 磁盘（`/`，`/dev/nvme0n1p5`） | 总计 `295G`；环境搭建前已用 `218G` / 可用 `63G`（`78%`）；基础环境后已用 `224G` / 可用 `56G`（`81%`）；补齐 TD-MPC2 与 Meta-World v3 依赖及 smoke test 后已用 `227G` / 可用 `53G`（`82%`） |
| 隔离环境占用 | `.venv`：`7.0G`；`src/tdmpc2`：`15M`；`logs`：`127M`（含 smoke test 与两个 50k 基线产物）；`~/.cache/uv`：`82M`（初始采样） |
| Git | `git version 2.43.0`；主仓库远端 `https://github.com/PtPPPPP/world-model-robot-arm.git`；基线 `src/tdmpc2`（`nicklashansen/tdmpc2`）commit `332f19e4aba4bffe2dc736f45ea7f7bdc585903a` |
| 网络代理 | 已配置 `http_proxy` / `https_proxy` = `http://127.0.0.1:7890` |

> **磁盘提示**：根分区 `/` 当前剩余 `53G`（已用 `82%`），后续应避免拉取数十 GB 的多任务离线大数据集，优先选择在线训练或轻量级子集，并及时清理无用缓存与 checkpoint。

---

## 2. GPU、驱动与 CUDA（已实测）

| 项目 | 实测值 |
| --- | --- |
| GPU 型号 | `NVIDIA GeForce RTX 5060 Laptop GPU` |
| 显存 | `8151 MiB`（约 `8 GB`） |
| Compute Capability | `12.0`（Blackwell 架构，`sm_120`） |
| NVIDIA 驱动版本 | `595.112.07` |
| Driver CUDA 版本 | `13.2`（`nvidia-smi` 输出） |
| 系统 `nvcc` / `/usr/local/cuda*` | **未安装**（当前仅依赖 PyTorch wheel 自带的 `cu128` CUDA 运行时；若后续需要编译 CUDA 扩展再按需安装） |
| 采样时功耗上限 | `55W`（空闲 `11W` / `44°C`，`15MiB / 8151MiB`） |

---

## 3. 系统工具链与图形渲染后端（已实测）

### 3.1 开发与媒体工具
- **已安装**：`python3`（系统 `Python 3.12.3`）、`pip3`、`git`（`2.43.0`）、`gcc`、`g++`、`cmake`、`ffmpeg`、`curl`、`wget`
- **本次新安装**：`uv 0.14.0`（安装至 `/home/ptp/.local/bin/uv`）
- **未安装**：`conda` / `mamba` / `micromamba`、`patchelf`、`xvfb-run`

### 3.2 图形与无头渲染库（`ldconfig -p`）
- **已就绪**：`libEGL.so.1`、`libEGL_nvidia.so.0`、`libEGL_mesa.so.0`、`libGL.so.1`、`libGLX_nvidia.so.0`、`libGLX_mesa.so.0`、`libGLEW.so.2.2`、`libGLU.so.1`、`libvulkan.so.1`（含 `libvulkan_intel.so` / `libvulkan_lvp.so` 等 ICD）
- **未安装**：系统级 `libglfw3`（Python 包已安装 `glfw==2.11.1`）、`libOSMesa`

---

## 4. Python 隔离环境与核心包版本（已搭建）

- **环境管理**：`uv 0.14.0`
- **环境路径**：`/home/ptp/world-model-robot-arm/.venv`（已在 `.gitignore` 中忽略）
- **Python 版本**：`CPython 3.11.18`（避免使用系统 `Python 3.12.3`）
- **选型理由**：`Python 3.11` 与 `torch==2.7.1+cu128` 同时兼容 `TD-MPC2` 官方环境与 `DINO-WM` 基础需求，且原生支持 RTX 5060 Blackwell（`sm_120`）。

### 已安装关键包（实测版本）

| 包名 | 版本 | 备注 |
| --- | --- | --- |
| `torch` | `2.7.1+cu128` | PyTorch `cu128` 源 |
| `torchvision` | `0.22.1+cu128` | PyTorch `cu128` 源 |
| `triton` | `3.3.1` | 随 PyTorch 安装 |
| `numpy` | `1.26.4` | 锁定 `<2` 以避免机器人仿真 ABI 冲突 |
| `mujoco` | `3.3.0` | 为适配 `metaworld==3.1.2` 从初始 `4.2.0` 调整至 `3.3.0` |
| `gymnasium` | `1.4.0` | 需适配 `gym.logger.min_level` 与 `get_wrapper_attr` |
| `metaworld` | `3.1.2` | 现代 Meta-World v3（`ALL_V3_ENVIRONMENTS_GOAL_OBSERVABLE`） |
| `tensordict` | `0.8.3` | TD-MPC2 依赖 |
| `torchrl` | `0.8.1` | TD-MPC2 依赖 |
| `pandas` | `2.0.3` | TD-MPC2 日志 CSV |
| `kornia` | `0.7.2` | TD-MPC2 数据增强依赖 |
| `moviepy` | `1.0.3` | TD-MPC2 视频依赖 |
| `wandb` | `0.17.4` | TD-MPC2 日志依赖（当前实验均设 `enable_wandb=false`） |
| `hydra-submitit-launcher` | `1.2.0` | TD-MPC2 Hydra launcher |
| `submitit` | `1.5.1` | Hydra launcher 依赖 |
| `termcolor` | `2.4.0` | TD-MPC2 终端着色 |
| `scipy` | `1.17.1` | 科学计算 |
| `matplotlib` | `3.11.2` | 绘图 |
| `imageio` | `2.39.0` | 图像/视频读写（本地 MP4 录制使用） |
| `imageio-ffmpeg` | `0.8.2` | 视频编码 |
| `hydra-core` | `1.3.8` | 配置管理 |
| `omegaconf` | `2.3.1` | 配置管理 |
| `glfw` | `2.11.1` | Python 绑定 |

> **版本兼容说明**：当前 `mujoco` 已实测安装为 `3.3.0`（与 `metaworld==3.1.2` 兼容），基础环境早期验证（第 5.2 节）运行于 `mujoco==4.2.0`；第 5.3 节 Meta-World v3 渲染与 TD-MPC2 smoke test 均运行于 `mujoco==3.3.0`。

---

## 5. 最小验证结果

### 5.1 PyTorch CUDA（`sm_120`）验证 — **已验证**
执行命令：
```bash
.venv/bin/python -c "import torch, torchvision; print('torch:', torch.__version__, 'torchvision:', torchvision.__version__); print('cuda_available:', torch.cuda.is_available()); print('device:', torch.cuda.get_device_name(0), 'capability:', torch.cuda.get_device_capability(0)); print('cuda_version_torch:', torch.version.cuda, 'cudnn:', torch.backends.cudnn.version()); x = torch.randn(64, 64, device='cuda'); y = x @ x; torch.cuda.synchronize(); print('matmul_shape:', tuple(y.shape), 'mean:', round(y.mean().item(), 6))"
```
实测输出：
```text
torch: 2.7.1+cu128 torchvision: 0.22.1+cu128
cuda_available: True
device: NVIDIA GeForce RTX 5060 Laptop GPU capability: (12, 0)
cuda_version_torch: 12.8 cudnn: 90701
matmul_shape: (64, 64) mean: -0.092661
```
结论：PyTorch `2.7.1+cu128` 正常识别 RTX 5060 (`sm_120`) 并完成 CUDA 矩阵乘法，无架构不兼容报错。

### 5.2 MuJoCo 无头渲染（`MUJOCO_GL=egl`）验证 — **已验证**
执行命令：
```bash
MUJOCO_GL=egl .venv/bin/python -c "import mujoco, gymnasium, numpy, imageio, hydra, scipy, matplotlib, omegaconf; m = mujoco.MjModel.from_xml_string('<mujoco><worldbody><light pos=\"0 0 2\"/><geom type=\"plane\" size=\"1 1 0.1\"/><body pos=\"0 0 0.5\"><geom type=\"box\" size=\"0.1 0.1 0.1\"/></body></worldbody></mujoco>'); d = mujoco.MjData(m); mujoco.mj_step(m, d); r = mujoco.Renderer(m, height=64, width=64); r.update_scene(d); img = r.render(); r.close(); print('mujoco:', mujoco.__version__, 'gymnasium:', gymnasium.__version__, 'numpy:', numpy.__version__, 'scipy:', scipy.__version__, 'matplotlib:', matplotlib.__version__, 'imageio:', imageio.__version__, 'hydra:', hydra.__version__, 'omegaconf:', omegaconf.__version__, 'render:', img.shape, img.dtype, 'min/max:', int(img.min()), int(img.max()))"
```
实测输出：
```text
mujoco: 4.2.0 gymnasium: 1.4.0 numpy: 1.26.4 scipy: 1.17.1 matplotlib: 3.11.2 imageio: 2.39.0 hydra: 1.3.8 omegaconf: 2.3.1 render: (64, 64, 3) uint8 min/max: 0 145
```
结论：`MUJOCO_GL=egl` 无头渲染正常工作，输出 `(64, 64, 3) uint8` 非全黑图像（像素范围 `0`–`145`）。

### 5.3 TD-MPC2 + Meta-World v3 适配与 Smoke Test — **已验证**
- **基线仓库**：`src/tdmpc2`（`nicklashansen/tdmpc2`，commit `332f19e4aba4bffe2dc736f45ea7f7bdc585903a`）。
- **最小改动文件**：
  - `src/tdmpc2/tdmpc2/envs/metaworld.py`：切换至 `gymnasium`、`ALL_V3_ENVIRONMENTS_GOAL_OBSERVABLE`（`-v3-goal-observable`）、`render_mode="rgb_array"`、`cam_id = model.camera("corner2").id` 位姿 `[0.75, 0.075, 0.7]`、`_freeze_rand_vec = False`、`MujocoRenderer(..., width=384, height=384)`、适配 2 元组 `reset()` 与 5 元组 `step()`（action repeat=2），移除无 setter 的 `env.max_episode_steps = ...` 赋值。
  - `src/tdmpc2/tdmpc2/envs/__init__.py`：`gym.logger.set_level(40)` → `gym.logger.min_level = 40`；`env.max_episode_steps` → `env.get_wrapper_attr('max_episode_steps')`（适配 Gymnasium 1.4.0）。
  - `src/tdmpc2/tdmpc2/common/logger.py`：`enable_wandb=false` 时保留 `save_video` 并通过 `imageio.mimsave` 导出本地 `eval_video/<step>.mp4`；若 `episode_success` 存在则同步写入 `eval.csv`。
- **单步与渲染校验**（`mujoco==3.3.0`, `metaworld==3.1.2`, `MUJOCO_GL=egl`）：`mw-reach` 与 `mw-door-open` 均为 `obs_shape={'state': (39,)}`、`act_dim=4`、`ep_len=100`、`seed_steps=1000`、`render=(384, 384, 3) uint8 [0, 255]`，第 100 步正确触发 `done=True`。
- **端到端 Smoke Test（`compile=false`）**：
  - 命令：`MUJOCO_GL=egl .venv/bin/python src/tdmpc2/tdmpc2/train.py task=mw-reach obs=state steps=1500 eval_freq=1000 eval_episodes=1 enable_wandb=false save_video=true save_agent=true compile=false seed=1 exp_name=smoke_mw_reach`
  - 结果：**通过**，`exit code 0`，墙钟耗时 `40.934s`（trainer `elapsed_time` `36s`）；生成 `logs/mw-reach/1/smoke_mw_reach/eval.csv`（含 `step,episode_reward,episode_success`）、`models/final.pt`（`42M`）、`eval_video/0.mp4`（`133K`，101 帧 `384x384`）、`eval_video/1000.mp4`（`146K`，101 帧 `384x384`）。
- **`torch.compile` 探测（`compile=true`）**：
  - 命令：`MUJOCO_GL=egl .venv/bin/python src/tdmpc2/tdmpc2/train.py task=mw-reach obs=state steps=1200 eval_freq=1200 eval_episodes=1 enable_wandb=false save_video=false save_agent=false compile=true seed=1 exp_name=smoke_mw_reach_compile`
  - 结果：**RTX 5060（`sm_120`）上可运行无崩溃**，`exit code 0`，但墙钟耗时 **`3m21.442s`**（trainer `elapsed_time` `3m10s`），较 `compile=false` 慢约 5 倍；日志出现 `Not enough SMs to use max_autotune_gemm mode`、`skipping cudagraphs due to cpu device (output)` 及多次 `torch._dynamo` recompile（`t0`、`eval_mode`、`tensordict` `grad_mode`、`optimizer`）。
- **稳态 microbenchmark（未设置 `torch.set_float32_matmul_precision('high')`，`mw-reach`，100 次 `update` + 100 次 `act`）**：
  - `compile=false`：`update=1.66s`（`16.6ms/upd`），`act=1.90s`（`19.0ms/act`），合计 **`3.56s/100步`**，PyTorch `peak_alloc=187.6MB`。
  - `compile=true`（预热后）：`update=1.37s`（`13.7ms/upd`），`act=1.63s`（`16.3ms/act`），合计 **`3.00s/100步`**，PyTorch `peak_alloc=178.0MB`。
  - 结论：`train.py` 已开启 TF32（`set_float32_matmul_precision('high')`），实测 `compile=false` 稳态速度已达 `~3.0s/100步`（如 `smoke_mw_reach` 中 `I:1100→1500` 每 100 步 `3s`），且无 ~160s 编译预热开销与 dynamo 重编译风险，因此**正式基线统一选用 `compile=false`**。

### 5.4 mw-reach 独立复测（2026-12-28，纯仿真）

从项目根目录执行。复查 `nvidia-smi`、`lsb_release -a`、`df -h`、`python3 --version`，系统为 Ubuntu 24.04.5 LTS，根分区剩余 53G，系统 Python 3.12.3。沿用项目 `.venv`（Python 3.11.18，`include-system-site-packages = false`），未安装或降级任何包。

```bash
git -C src/tdmpc2 remote -v
git -C src/tdmpc2 rev-parse HEAD
git -C src/tdmpc2 diff HEAD | cmp - src/patches/tdmpc2-metaworld-v3.patch
uv pip check --python .venv/bin/python
.venv/bin/python -c "import torch; print(torch.__version__,torch.cuda.is_available(),torch.cuda.get_device_name(0),torch.cuda.get_device_capability(0)); x=torch.ones(64,64,device='cuda'); print((x@x).unique())"
.venv/bin/python -c "from importlib.metadata import requires; print(requires('metaworld')[:3])"
```

- 已有克隆的 `origin` 为 `https://github.com/nicklashansen/tdmpc2.git`，HEAD 与 §5.3 一致，`cmp` 返回 0。三处改动与保存在主仓库的补丁逐字节一致。没有重新克隆或覆盖已有修改。
- `uv pip check` 检查 89 个包，未发现已安装依赖冲突。PyTorch `2.7.1+cu128` 返回 `True`，RTX 5060 Laptop 算力 `(12, 0)`，矩阵乘积唯一值为 `64.`（`cuda:0`）。
- 对照上游 `docker/environment.yaml`，其 `gymnasium==0.29.1`、`mujoco==3.1.2` 与已安装的 `metaworld==3.1.2` 在 Python 3.11 上声明的 `gymnasium>=1.1`、`mujoco==3.3.0` 冲突。实跑沿用 `gymnasium==1.4.0`、`mujoco==3.3.0`。

单独探测上游未打补丁的环境模块及其 v2 导入，以下两条命令各自退出 1，分别报 `ModuleNotFoundError: No module named 'gym'` 和 `ImportError: cannot import name 'ALL_V2_ENVIRONMENTS_GOAL_OBSERVABLE'`。训练均使用已适配的 v3 接口。

```bash
git -C src/tdmpc2 show HEAD:tdmpc2/envs/metaworld.py | MUJOCO_GL=egl PYTHONPATH=src/tdmpc2/tdmpc2 .venv/bin/python -
.venv/bin/python -c "from metaworld.envs import ALL_V2_ENVIRONMENTS_GOAL_OBSERVABLE"
```

**训练与监控**　两轮分别在 `logs/mw-reach/1/smoke_mw_reach_recheck_1840/` 和 `logs/mw-reach/1/smoke_mw_reach_recheck_1841/` 留存 `run.sh`、`train.log`、`result.txt`、`before.csv`、`gpu.csv`、`process.csv` 和训练产物（本地 `logs/` 不进 Git）。以下将第二轮建目录命令与实跑脚本合并，第一轮仅将实验名后缀改为 `1840`。复跑时请将两处 `1841` 换成同一个新后缀，保存为 Bash 脚本后执行。

```bash
#!/usr/bin/env bash
set -eu
run=logs/mw-reach/1/smoke_mw_reach_recheck_1841
mkdir "$run"
test ! -e "$run/train.log"
nvidia-smi -i 0 --query-gpu=timestamp,name,memory.used,memory.total --format=csv > "$run/before.csv"
start=$(date +%s.%N)
MUJOCO_GL=egl .venv/bin/python -u src/tdmpc2/tdmpc2/train.py task=mw-reach obs=state steps=1500 eval_freq=1500 eval_episodes=1 enable_wandb=false save_video=true save_agent=true compile=false seed=1 exp_name=smoke_mw_reach_recheck_1841 > "$run/train.log" 2>&1 &
pid=$!
nvidia-smi -i 0 --query-gpu=timestamp,memory.used --format=csv,noheader,nounits -lms 250 > "$run/gpu.csv" &
gpu=$!
nvidia-smi -i 0 --query-compute-apps=timestamp,pid,used_gpu_memory --format=csv,noheader,nounits -lms 250 > "$run/process.csv" &
apps=$!
rc=0
wait "$pid" || rc=$?
end=$(date +%s.%N)
kill "$gpu" "$apps" || true
wait "$gpu" "$apps" || true
awk -v start="$start" -v end="$end" -v pid="$pid" -v rc="$rc" 'BEGIN {printf "pid=%s exit=%s wall=%.3fs\n",pid,rc,end-start}' | tee "$run/result.txt"
cat "$run/before.csv" "$run/train.log"
exit "$rc"
```

| 后缀 | 训练 PID | 退出码 | 墙钟耗时 | 训练进程峰值（样本数） | 整卡峰值（样本数） |
| --- | ---: | ---: | ---: | ---: | ---: |
| `1840` | 36275 | 0 | 37.756 s | 575 MiB（143） | 764 MiB（151） |
| `1841` | 36688 | 0 | 67.610 s | 575 MiB（259） | 607 MiB（270） |

两轮启动前整卡均为 15 / 8151 MiB。按 250 ms 间隔采样，进程列仅统计训练 PID，均取采样最大值。首轮 CUDA 矩阵自检与训练短暂重叠，另一个进程（PID 36570）有两条 152 MiB 记录。第二轮仅采到训练 PID，整卡占用以该轮为参考。两轮耗时差异原因未核实。

**结果**　两轮日志均出现 `Pretraining agent on seed data...` 和 `Training completed successfully`。任务为 Meta-World `reach-v3-goal-observable`，状态维度 39，动作维度 4，每回合 100 步。将评估间隔从 §5.3 的 1000 改为 1500，覆盖预训练后的评估。两轮 `eval.csv` 读数相同：

```csv
step,episode_reward,episode_success
0.0,121.01879119873047,0.0
1500.0,1055.8822021484375,0.0
```

两个 `models/final.pt` 均为 43,090,991 字节，经 `torch.load(..., map_location="cpu", weights_only=True)` 读取，各有 72 个张量，逐一通过 `torch.isfinite` 检查。两轮的 `eval_video/{0,1500}.mp4` 经 `ffprobe -count_frames` 检查均为 384×384、101 帧。**仿真训练、评估、保存和录像通过，评估回合均未达成任务目标**。同一 seed 重跑，每个评估点仅 1 回合，不用于推断策略成功率。

### 5.5 尚未验证项
- 尚未验证 ManiSkill3 / SAPIEN 的 Vulkan 渲染（当前仅验证了 `libvulkan.so.1` 存在，未在 Python 侧实测）。
- 首批单 seed（`seed=1`）50k 步基线（`mw-reach`、`mw-door-open`）已完成并记录于 [experiments/baseline-tdmpc2.md](baseline-tdmpc2.md)；多 seed（`>= 3`）统计与更高难度任务（`mw-drawer-open`、`mw-push`、`mw-pick-place`）尚待运行。

---

## 6. 结合实测硬件的主攻基线对比与推荐

按 `HANDOFF.md` 第 2 节保底原则，本机实测为 **RTX 5060 Laptop 8 GB VRAM + 30 GiB RAM + 53 GB 可用磁盘**，属于**单卡 8 GB 保底档位**，排除方向 C（`V-JEPA 2-AC` / `IRASim`，需 24 GB+ 显存），在 **方向 B（`TD-MPC2`）** 与 **方向 A（`DINO-WM`）** 中二选一。

已于 `2026-12-28` 核查两个官方仓库的 README、依赖文件与 `env/` 目录，对比如下：

| 维度 | 方向 B：`TD-MPC2`（`nicklashansen/tdmpc2`） | 方向 A：`DINO-WM`（`gaoyuezhou/dino_wm`） |
| --- | --- | --- |
| 官方环境适配 | `docker/environment.yaml` 已更新为 **`python=3.11` + `torch==2.7.1` + `mujoco 3.x` + `gymnasium`**，与本机 `.venv` 高度对齐 | `environment.yaml` 为 **`python=3.9.19`** 旧环境，且 README 仍包含旧版 `mujoco210` / `PyFleX` Docker 说明 |
| 硬件需求（官方说明） | 单任务在线 RL 推荐 `≥ 8 GB VRAM`、`≥ 12 GB RAM`（完全匹配本机 `8 GB / 30 GiB`） | 冻结 DINOv2 骨干后仅训练轻量潜空间预测器，8 GB 显存可跑，但需注意 batch size 与图像分辨率 |
| **3D 机械臂环境支持** | **直接覆盖** Meta-World / ManiSkill2 / MyoSuite 等 3D 机械臂/灵巧手操作基准，支持 `state` 与 `rgb` 观测 | 官方 `env/` 仅含 `pointmaze`、`pusht`（2D）、`wall`、`deformable_env`（需 Docker+PyFleX），**不含开箱即用的 3D 机械臂环境** |
| 数据与磁盘压力（剩余 `53G`） | 在线 RL **无需下载数十 GB 离线数据集**，磁盘压力小 | 依赖从 OSF 下载离线轨迹数据集；若扩展至 3D 机械臂需自行采集/适配数据集 |
| 后续工程风险 | 旧版 Meta-World / ManiSkill2 适配分支依赖 `gym==0.21.0` / `mujoco-py`；若选用将优先评估现代 Farama `metaworld`（基于 `mujoco>=3` + `gymnasium`）或 `ManiSkill3` / Gymnasium MuJoCo 适配 | 需先在 2D Push-T 完成复现，再自行构建 3D 机械臂（MuJoCo / Meta-World）数据采集与规划封装，额外工作量较大 |
| 学术故事与创新空间 | 经典强基线，样本效率曲线与多任务/消融指标非常清晰；可围绕动力学一致性/接触正则、视觉+本体融合或少量演示冷启动做改进 | 非常贴合 2025–2026 前沿（无解码器冻结视觉表征 + 零样本测试时 CEM 规划）；可做本体感知融合、CEM/MPPI 效率改进或骨干鲁棒性对比 |

### 最终选型（已锁定）
- **已锁定：方向 B（`TD-MPC2` + 现代 `Meta-World v3`）**。
- 选型理由：在本机 `8 GB VRAM + 53 GB 可用磁盘 + Python 3.11 + torch 2.7.1+cu128` 条件下，它对 **3D 机械臂操作课题**的开箱适配度最高、磁盘负担最小、在线复现闭环最稳健。
- **当前状态**：`src/tdmpc2` 已克隆（commit `332f19e4aba4bffe2dc736f45ea7f7bdc585903a`）并完成 `Meta-World v3` 适配与 smoke test；`compile=false` 作为正式基线默认配置，首批基线训练记录于 [experiments/baseline-tdmpc2.md](baseline-tdmpc2.md)。
- **对比备选：方向 A（`DINO-WM`）**。保留在综述与开题报告对比范式中，作为「冻结预训练视觉表征 + 零样本测试时 CEM 规划」的参照系。

## 6. 2026-12-29 开门规划评测前复核

在仓库根目录运行 `lsb_release -a`、`uname -r`、`df -h`、`nvidia-smi`、`python3 --version`。Ubuntu 24.04.5 LTS，内核 7.0.0-56-generic，根分区可用 53G。RTX 5060 Laptop GPU，8151 MiB，驱动 595.112.07，驱动显示 CUDA 13.2。系统 Python 3.12.3，实测使用项目 `.venv` Python 3.11.18 和 PyTorch 2.7.1+cu128，CUDA 可用，两个 2×2 全 1 CUDA 张量矩阵乘积各元素为 2。`uv pip check` 通过 89 个包。沿用原环境，未安装依赖。评测期间观察到整卡使用 251 MiB 的采样点，未连续采样峰值。

### 6.1 同日 16:29 开门 seed 2、3 训练前检查

再次运行 `lsb_release -a`、`nvidia-smi`、`df -h /`、`python3 --version` 与 `.venv/bin/python --version`，Ubuntu 24.04.5 LTS，根分区余 53G，RTX 5060 Laptop 8151 MiB、驱动 595.112.07，训练前整卡占用 15 MiB。系统 Python 3.12.3，项目隔离环境 3.11.18，PyTorch 2.7.1+cu128，CUDA 可用，2×2 全 1 矩阵乘积各元素为 2，89 个包依赖检查通过。

### 6.2 训练卡顿排查

2026-12-29 22:54，用户反馈训练全程桌面卡顿、风扇响或发热。用 `lsb_release -a`、`uname -r`、`df -h / /dev/shm`、`free -h`、`python3 --version` 复核。Ubuntu、内核和 Python 版本同 §6，根分区余 81G，内存可用 20 GiB。当时未发现项目训练进程。`powerprofilesctl get` 返回 performance，`prime-select query` 返回 on-demand，内屏 eDP-1 接 i915。不能据此推定训练时的电源模式。

- `nvidia-smi` 报 `Failed to initialize NVML: Driver/library version mismatch`。查 `/var/log/dpkg.log`，22:40 更新驱动。用 `cat /sys/module/nvidia/version` 实测已加载 595.112.07，`modinfo -F version nvidia` 与 `readlink -f /lib/x86_64-linux-gnu/libnvidia-ml.so.1` 显示磁盘模块和库均为 595.112.13。内核日志确认 API mismatch，存在 `/var/run/reboot-required`。项目 PyTorch 报 NVML 警告，CUDA 可用性仍为 True，`(torch.ones(2, device="cuda")+1).tolist()` 得 [2.0, 2.0]。按 [Ubuntu 的排查说明](https://ubuntu.com/server/docs/how-to/graphics/install-nvidia-drivers/#driver-library-version-mismatch-error)，保存工作后重启，复核 `nvidia-smi` 及模块版本。未重启。此更新晚于下午的实验。
- 回看开门三次训练 `logs/mw-door-open/*/baseline*/gpu_mem.log`，按每个文件第 3 列算术平均，整卡功耗依次为 52.75、49.54、53.62 W。每约 10 秒采样，最高温度 70°C，最高显存 844 MiB。用 `LC_ALL=C sar -u -r -W -q PSI -s 16:30:01 -e 17:30:03 -f /var/log/sysstat/sa29` 回看覆盖种子 2、3 的时段，各 10 分钟区间 CPU 总体空闲 74.28%–83.83%，未见换页，存在 I/O 等待。sysstat 日志会轮转。缺少同期 CPU 温度和桌面帧延迟，无法确定卡顿原因。CPU 热限频计数为开机累计值，不能归因到某次训练。

#### 可选低负载短测

1. 重启后先执行 `nvidia-smi`。若仍然报错，先复核上节的两个版本。建议插电、保持进出风口畅通，在 Ubuntu 设置中选「平衡」，也可以用 `powerprofilesctl set balanced`。这是整机设置，脚本本身不会调整。原模式可用 `powerprofilesctl set performance` 恢复。
2. 从项目根目录执行 `bash scripts/quiet_probe.sh`。限定本次进程组每 20 ms 最多用 16 ms CPU 时间（合计 0.8 个逻辑核），nice 10，OMP/MKL/OpenBLAS 各 1 线程。没有直接限制 GPU 功耗，可能减慢训练。单跑 mw-door-open 种子 1，3000 步，关闭录像和权重保存，仅作响应及散热排查，不计入正式结果。
3. 记录卡顿时间，对照 `logs/mw-door-open/1/quiet_probe_*/` 中的 `power-profile.txt`、`train.log` 和 `resources.csv`。约每 2 秒采集一次 CPU 封装温度（毫摄氏度）、累计热限频时间（毫秒，比较首尾差值）、整卡温度、功耗、利用率和显存。若短测仍然卡，先分析记录再决定是否迁移。短测不能替代半小时持续负载验证。

已执行 `bash -n scripts/quiet_probe.sh`、`bash scripts/quiet_probe.sh --dry-run`，并用上游 `train.py --cfg job` 复核最终配置。用临时目录模拟 GPU 查询与训练程序，实测 CPU 配额、优先级、采样写入及非零退出码传递。真实执行 `bash scripts/quiet_probe.sh` 因 NVML 预检失败退出 1，未启动训练，未实测降温、耗时或桌面流畅度。未切换电源模式，未作 Windows 对比。

### 6.3 论文校订时复查

2026-12-30 13:18，`nvidia-smi` 已能返回驱动 595.112.13、CUDA 13.2，`cat /sys/module/nvidia/version` 同为 595.112.13。`lsb_release -a` 为 Ubuntu 24.04.5 LTS，`df -h /` 可用 82G，`python3 --version` 为 3.12.3，`.venv/bin/python --version` 为 3.11.18。未执行训练或负载测试。论文保留训练时驱动版本。

### 6.4 独立场景评测前检查

2026-12-30 13:35 CST。执行 `nvidia-smi`、`lsb_release -a`、`df -h /`、`python3 --version`、`.venv/bin/python --version`。Ubuntu 24.04.5 LTS，根分区可用 75G，GPU 驱动 595.112.13，显存 15 / 8151 MiB。系统 Python 3.12.3，项目 Python 3.11.18。项目 PyTorch 2.7.1+cu128 的 CUDA 可用，GPU 上长度 2 的全 1 张量加 1 得 [2.0, 2.0]。训练后驱动版本有更新，跨批次不直接比较微小耗时差别。

### 6.5 规划随机性复核前检查

2026-12-30 19:23（UTC+8），`lsb_release -a` 为 Ubuntu 24.04.5 LTS，`df -h` 根分区剩余 75G（74% 已用），`python3 --version` 为 3.12.3。使用项目 `.venv/bin/python` 3.11.18 和 PyTorch 2.7.1+cu128。`nvidia-smi` 显示驱动 595.112.13，显存 15/8151 MiB，48°C。PyTorch 识别 RTX 5060 Laptop GPU，`torch.cuda.is_available()` 为 True，`torch.arange(4, device="cuda").sum()` 返回 6。上游 332f19e 的 diff 与仓库补丁经 cmp 核对一致，三个 final.pt 的 sha256sum 与各自 run.json 匹配。沿用 compile=false。

### 6.6 恢复后的归档与版面复核

2026-12-30 23:30（UTC+8），`lsb_release -a` 仍为 Ubuntu 24.04.5 LTS，`df -h /` 显示根分区可用 151G（已用 47%）。`nvidia-smi` 查询 RTX 5060 Laptop GPU，驱动 595.112.13，47°C，显存 15/8151 MiB。`python3 --version` 为 3.12.3，复核使用 `.venv/bin/python` 3.11.18。此阶段使用已有记录和本机 Tectonic，无需重新训练。

### 6.7 开题报告整理

2026-12-30 23:38（UTC+8），`lsb_release -a` 显示 Ubuntu 24.04.5 LTS，`df -h /` 可用 151G，`nvidia-smi` 显示 RTX 5060 Laptop GPU、驱动 595.112.13、42°C。系统 Python 3.12.3，数据复核仍使用项目 Python 3.11.18。Word 排版使用独立文档运行时和 headless LibreOffice，无新训练。
