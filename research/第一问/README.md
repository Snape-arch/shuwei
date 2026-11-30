# 第一问工作入口

**最新：三轮实验及最终灵敏性补充已完成，研究阶段收束。请优先阅读 [定稿包入口](定稿包/00_阅读入口与最终结论.md)、[第三轮结果与最终取舍](第三轮/第三轮实验_结果与最终取舍.md)。采用六维编号0位置—速度、固定衰减KF、Student4密度和时距经验区域；新条件协方差未通过预设验证验收，保留作拓展。**

已整理中文写作顺序和基于官方模板的 [LaTeX中文工作稿](../论文写作准备/LaTeX中文工作稿/main.tex)，第二、三问仍待完成，最终再统一翻译。Word路线已停止。三轮逐窗口数据与原始文件全部保留，下述为历史入口。

升级研究已完成：[升级结果与创新证据](升级研究/第一问_升级实验结果与创新点.md)、[复盘整理与执行决策](升级研究/复盘整理与执行决策.md)。包含3/6/9维状态消融、AR、条件衰减、混合与停止方差、独立校准及旧测试再评价；旧实验保留，最新边界见升级报告。

已完成首轮训练、验证选型、冻结测试与结果分析。首轮结论和风险见 [多基线实验结果与分析](第一问_多基线实验结果与分析.md)。

- 代码入口：`scripts/run_experiments.py`；独立数值／因果检查：`scripts/verify_experiment_engine.py`；结果汇总：`scripts/analyze_results.py`。
- 主要图：`figures/comparison_overview.png`、`adaptation_validation.png`、`source_comparison.png`、`validation_examples.png`。
- 逐窗口结果、训练参数、全部验证网格、环境配对差值、参数区间和冻结记录均在 `results/`。
- 实际依赖见 `requirements.txt`；编译器路径与复现限制见结果报告。

- 主方案：`第一问_状态与评价方案_执行版.md`；项目根目录 `数维杯2026C题_第一问_建模论证与实验设计.md` 已改为整理入口与决策摘要。
- 修改说明：`方案修改说明.md`。
- 原始思路备份：`归档/原始建模论证与实验设计_收到版.md`，保留原文；其中候选方案不等于最终必做清单。
- 机器可读协议：`配置/状态与评价协议_v1.json`。
- 训练集支持性核查：`audit/protocol_support_summary.json`、`train_support_by_source.csv`、`train_support_by_record_hand.csv`。
- 固定训练窗口清单：`audit/train_forecast_window_manifest.parquet`，含未来评价标签，只能由评估器使用，不能整体传入在线模型。

复现支持性核查：在项目根目录运行 `python 第一问/scripts/check_protocol_support.py`。只读取训练轨迹，不拟合模型，不读取验证或测试轨迹。

五个必做对照及Q／鲁棒／衰减等扩展已实现。六维状态可继续作为工作表示，质量R收益很小，Q和鲁棒按预设规则关闭；衰减模型改善较长时距点预测，但预测区域欠覆盖，下一轮应在训练环境样本外残差上研究校准。

配置中 `protocol_defined_models_not_fitted` 是协议制定时的历史状态，作为冻结输入保留；当前执行状态以 `results/frozen_manifest.json`、`test_evaluation_manifest.json` 和结果报告为准。

在项目根目录运行 `python 第一问/scripts/analyze_results.py` 可只读重新生成报告。已有测试结果时开发命令拒绝覆盖；完整重跑须先归档旧实验并保留原冻结记录，不能看过测试后不留痕重调。
