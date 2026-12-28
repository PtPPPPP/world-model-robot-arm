# AGENTS.md — Codex 工作指令

本仓库用于**本科毕业设计**课题：**「世界模型在机械臂操作中的应用」**，后续主要在 **Ubuntu** 环境中进行仿真复现、改进实验与论文材料整理。

## 每次开始工作前
1. 先阅读根目录的 `HANDOFF.md`，确认当前阶段、已知约束、待定项与下一步任务。
2. 如需了解领域脉络或选题定位，按需查阅 `docs/01-literature-survey.md`、`docs/02-thesis-directions-and-plan.md` 与 `papers/reading-list.md`。

## 目录约定
- `docs/`：文献综述、选题方案、开题报告大纲与论文相关文档
- `papers/`：论文精读清单与阅读笔记
- `src/`：开源基线代码、改进模块与评测脚本
- `experiments/`：实测环境信息（如 `env-info.md`）、实验配置、种子、原始日志摘要与指标对比表
- `assets/`：架构图、实验曲线与 rollout 可视化素材

## 工作原则
- **Ubuntu 环境先实测**：不要默认沿用 Windows 侧硬件记录；在 Ubuntu 接手时先运行 `nvidia-smi`、`lsb_release -a`、`df -h`、`python3 --version` 等自检并记录到 `experiments/env-info.md`。
- **隔离 Python 环境**：优先使用 `uv` 或 Miniconda 创建 Python 3.10 / 3.11 环境，不要直接使用过新的系统 Python；安装 PyTorch 时注意核对 GPU 架构与 CUDA 兼容性，并验证 `torch.cuda.is_available()` 与简单张量计算。
- **本科毕设体量控制**：默认按纯仿真保底推进（除非用户后续确认提供真机），聚焦「一个可复现强基线（优先 `DINO-WM` 或 `TD-MPC2`）+ 1–2 个可消融验证的改进点 + 直观可视化」，避免无谓的过度设计。
- **事实与学术红线**：严禁编造论文编号、未运行命令或实验结果；严格区分「已实现 / 已验证 / 未验证」以及「仿真验证 / 真机验证」；保留并如实分析失败案例。
- **持续同步交接**：每完成一个重要阶段（环境搭通、基线跑通、实验完成、方案变更），同步更新 `HANDOFF.md` 中的状态清单。
- **默认沟通语言**：使用简体中文交流；代码、变量、API、命令与常用技术术语保留英文惯例。
