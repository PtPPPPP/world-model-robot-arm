# 本科毕业论文 LaTeX 工程（`thesis/`）

本目录存放本科毕业设计《**面向 3D 机械臂操作的隐空间世界模型规划与动力学改进研究**》的 LaTeX 源码工程。所有参考文献统一复用仓库根目录下的 `papers/references.bib`（**59 篇已实时核验条目**），正文严格遵循纯仿真验证边界与学术红线（未运行指标一律使用 `\pending{}` / `[待实测]` 占位）。

## 目录结构

| 路径 | 用途 |
| --- | --- |
| `main.tex` | 论文主文档（封面、摘要、目录、章节引用、GB/T 7714 参考文献与致谢） |
| `preamble.tex` | 字体配置、页面版面、数学/图表/算法/TikZ 宏包与自定义宏 |
| `chapters/00-abstract.tex` | 中英文摘要与关键词 |
| `chapters/01-introduction.tex` | 第 1 章 绪论 |
| `chapters/02-related-work.tex` | 第 2 章 相关工作与理论基础（完整转换自 `docs/04-related-work-draft.md`，全量对齐 55 篇 `references.bib` 引用） |
| `chapters/03-method.tex` | 第 3 章 方法设计（含 TikZ 系统架构图、TD-MPC2 原理、Meta-World v3 适配与两项正交改进框架） |
| `chapters/04-experiments.tex` | 第 4 章 仿真实验与结果分析 |
| `chapters/05-conclusion.tex` | 第 5 章 总结与展望 |
| `chapters/99-acknowledgements.tex` | 致谢（占位初稿） |
| `build.sh` | 一键编译脚本（优先 `tectonic`，支持回退 `xelatex + bibtex`） |

## 字体配置说明

- **西文与数学字体**：采用正宗 LaTeX 经典字体 **Latin Modern**（`\usepackage{lmodern}` + `lmroman10-regular.otf` / `lmsans10-regular.otf` / `lmmono10-regular.otf` 及其 Bold/Italic 字重，由 TeX 发行版/Tectonic 内置提供）。
- **中文字体（本机 Ubuntu 24.04 已核验）**：
  - 正文宋体：`Noto Serif CJK SC`（Fontconfig 自动匹配 `Regular` 与 `Bold`）
  - 标题黑体：`Noto Sans CJK SC`（Fontconfig 自动匹配 `Regular` 与 `Bold`）
  - 楷体辅助：`AR PL UKai CN`
- **跨平台迁移提示**：
  - **Overleaf / 通用 Linux TeX Live**：将 `main.tex` 中 `fontset=none` 改为 `fontset=fandol`，并注释 `preamble.tex` 中的 `\setCJK*` / `\newCJKfontfamily` 行。
  - **Windows TeX Live / MiKTeX**：改用 `fontset=windows`（自动映射 `SimSun`/`SimHei`/`KaiTi`）。

## 编译命令

推荐使用本目录下的一键脚本：

```bash
cd thesis
./build.sh
```

或手动执行 `tectonic` / `xelatex + bibtex`（注意通过 `BIBINPUTS` 指向 `../papers`）：

```bash
cd thesis
BIBINPUTS="../papers:" tectonic -X compile main.tex
# 如需手动使用 xelatex:
# BIBINPUTS="../papers:" xelatex main.tex
# BIBINPUTS="../papers:" bibtex main
# BIBINPUTS="../papers:" xelatex main.tex
# BIBINPUTS="../papers:" xelatex main.tex
```

## 学术红线与核查清单

- 编译后请确认 `0 errors`、无未定义引用（`??` / `undefined citation`）。
- 仅引用 `papers/references.bib` 中经 `export.arxiv.org` API 或 IEEE DOI 核验的条目。
- 严禁将未实测的预期收益写入结果表或摘要；纯仿真验证不得表述为真机部署。
