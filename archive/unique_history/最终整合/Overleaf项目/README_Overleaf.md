# Overleaf 中文论文编辑包

## 导入

1. Overleaf首页选择 New Project → Upload Project，上传本ZIP，不用逐个上传文件。
2. 主文件选择 `main.tex`，编译器选择 **XeLaTeX**；TeX Live选择2025或较新可用版本。
3. 点击 Recompile。修改参考文献后若未立即更新，可使用 Recompile from scratch。

## 逐项修改的位置

| 内容 | 文件 |
|---|---|
| 题目、队号、摘要、关键词、字体及整体设置 | `main.tex` |
| 背景、三问重述、统一总体分析 | `sections/01_introduction.tex` |
| 模型假设 | `sections/02_assumptions.tex` |
| 三问统一符号 | `sections/03_notation.tex` |
| 第一问 | `sections/04_problem_one.tex` |
| 第二问 | `sections/05_problem_two.tex` |
| 第三问 | `sections/06_problem_three.tex` |
| 模型评价与总体结论 | `sections/07_discussion.tex` |
| 第一问证明 | `sections/09_q1_proofs.tex` |
| 第二问证明 | `sections/10_q2_proofs.tex` |
| 补充证明、第三问统计及软件说明 | `sections/11_additional_proofs.tex` |
| 搜索、时长误差与共同指标附录 | `sections/12_search_and_details.tex`、`13_common_evidence.tex` |
| 独立表格 | `tables/`；部分表格直接写在对应章节中 |
| 图件 | `figures/`中的PDF；同名SVG保留供外部编辑后重新导出 |
| 参考文献 | `references_core.bib`，正文用 `\cite{引用键}` |

官方模板文件为 `swmcmthesis.cls`、`swmcmthesis.cfg`。通常不用修改它们。目录、图表编号和引用编号自动生成。

## 字体与版本

原Windows稿的中文字体改为TeX Live自带Fandol，英文改为Times风格的TeX Gyre Termes，避免依赖Windows系统字体；正文数值、模型和文字不改。字体差异可能使分页与原Windows PDF略有不同。

这是便于Overleaf逐节编辑的中文工作版。正式英文提交前，按比赛要求统一英文和Times New Roman，核对参赛号码并再次检查主文页数。当前参赛号码为 `SWBMCM2635565`。

包内只放论文所需源码、文献、官方模板和实际使用的图表，不含实验代码、大数据或临时编译文件。

官方中文排版说明：https://www.overleaf.com/learn/latex/Chinese_
