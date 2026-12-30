# 本科毕业论文 LaTeX 工程（`thesis/`）

本目录存放《世界模型在机械臂操作中的应用》初稿。参考文献复用 [65 条文献库](../papers/references.bib)。正文区分开门三种子基线和三个固定模型的配对评估，实物应用仍待确认设备和验收方式。

## 目录结构

| 路径 | 用途 |
| --- | --- |
| `main.tex` | 论文主文档（封面、声明、摘要、目录、正文、结束语及 GB/T 7714 参考文献） |
| `preamble.tex` | 字体配置、页面版面、数学/图表/算法/TikZ 宏包与自定义宏 |
| `chapters/00-abstract.tex` | 中英文摘要与关键词 |
| `chapters/01-introduction.tex` | 第 1 章 绪论 |
| `chapters/02-related-work.tex` | 第 2 章 相关工作与理论基础（含多模态感知、VLA、世界模型和仿真评测） |
| `chapters/03-method.tex` | 第 3 章 基于潜在动力学的机械臂控制方法（模型学习、规划流程与对照设计） |
| `chapters/04-experiments.tex` | 第 4 章 仿真实验与结果分析 |
| `chapters/05-conclusion.tex` | 第 5 章 结论与展望 |
| `chapters/declarations.tex` | 原创性与版权授权声明，作者和导师签字及日期留空 |
| `chapters/closing.tex` | 结束语与项目致谢 |
| `chapters/99-acknowledgements.tex` | 备用稿，未编入主册 |
| `build.sh` | 一键编译脚本（优先 `tectonic`，支持回退 `xelatex + bibtex`） |

## 学校版式与本机字体

2026-12-30 的[初稿](draft-thesis.pdf)为 36 页 A4。按[学校清单](../docs/06-graduation-requirements-2027.md)采用左右 3/2 cm、上下 2.25 cm 页边距，正文五号，基线间距 18 磅，题目和页码居中。摘要和目录为 I–III，正文从 1 开始。目录列章、节，书签保留小节。

导言区优先选择 SimSun、Times New Roman 和 KaiTi。本机使用 Noto Serif CJK SC、Liberation Serif 和 AR PL UKai CN，数学公式使用 Latin Modern。可用 `pdffonts thesis/draft-thesis.pdf` 查看嵌入字体名。本机 Noto TTC 使用索引 2，简体与日文字体共享带 jp 的 CFF 内部名称。已对照 PDF 的字形编号与 SC 字符映射，详见[交接记录](../HANDOFF.md)。终稿请在具备学校指定字体的环境重编，并重新核对分页。封面个人字段、签字及日期待核对。纸质主册须在封面后插入正式任务书，系统已有任务书时无需重复插入。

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

## 核对论文数据

在根目录执行 `.venv/bin/python scripts/audit_thesis.py` 核对探索与位移干预的 600 回合，再用 `.venv/bin/python scripts/analyze_validation.py` 复核[验证批次的 180 回合](../experiments/door-validation/README.md)，无需显卡或重新训练。训练种子为 1、2、3。探索批次用评测种子 101–130，位移干预仅用第一个模型和 201–230，验证批次用 301–330。统计口径见第 4 章，持续达标不能从末步标志单独推断。

[第 4.6–4.7 节的报告](../experiments/door-resampling/README.md)区分原验证的连续达标分析与模型 1 的 150 次重复。运行 `.venv/bin/python scripts/analyze_resampling.py` 比对四份派生表。原始 CSV 不需要训练环境。模型 3 场景 301 的双路仿真视频生成命令见该报告。

编译后在根目录执行 `.venv/bin/python scripts/count_thesis.py`。脚本剔除标题、注释、表格、插图、算法及公式，仅统计五章的汉字。英文摘要按空白分词，参考文献按当前 main.bbl 和 main.aux 核对首次引用顺序。此方法仅用于项目自查。

## 学术红线与核查清单

定稿前逐项核对[学校提交清单及当前版式差异](../docs/06-graduation-requirements-2027.md)。本目录的 PDF 为阶段性初稿，正文净字数、声明页、字体、页边距及页眉仍需按学院细则复核。

- 编译后请确认 `0 errors`、无未定义引用（`??` / `undefined citation`）。
- 仅引用 `papers/references.bib` 中经 arXiv 原文页、API、PMLR 或 IEEE DOI 核验的条目。
- 严禁将未实测的预期收益写入结果表或摘要；纯仿真验证不得表述为真机部署。
