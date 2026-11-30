# 第三问第一版研究交付

已完成30组策略设置、12个时长候选、三场景、五个官方映射、30个验证种子及30个自定义留出种子，共27000次正式比较和332976个动作的独立核算。

先读[实验结论与模型取舍](报告/第一版_实验结论与模型取舍.md)，再看[第一版建模逻辑](第一版_建模逻辑与实验设计.md)和[数学推导](第三问_数学推导.md)。[第六章中文初稿](报告/第六章_中文初稿.md)为后续写作材料，尚未合入前两问的冻结论文。

模型主线建议为64粒子无复核滚动调度，最小预留0.2秒。原首轮冻结候选`VOI_screen_M64`的模型、规则和测试结果保留，预算对齐后的建议单列于`results/budget_aligned_recommendation.json`。源时长分布为三级前缀摘要的收缩联合模型，不进行片段查表。

验证与留出按时率：建议方案87.69% / 81.67%；均值CP-SAT 81.76% / 77.35%。复核未显示额外总体改善，筛查的主要收益是降低候选精算量。

## 核心文件

- `results/scheduling_trials_validation.csv`、`scheduling_trials_test.csv`：原27设置，分别12150行。
- `results/matched_trials_validation.csv`、`matched_trials_test.csv`：补充3个固定预算对照，分别1350行。
- `results/runs_*`与`matched_*`：全部事件、可见信息、动作、费用和回溯来源。
- `results/duration_summary_all.csv`：全部时长误差、CRPS、覆盖和宽度。
- `results/paired_seed_block_effects.csv`：种子成组的配对差和区间。
- `results/final_policy.json`、`policy_freeze.json`：测试前冻结候选；`duration_frozen_portable.json`为参数导出。
- `results/final_integrity_audit.json`：全部27000试验核算、环境与前缀边界、第一二问不变检查。
- `results/actual_review_counterfactuals.csv`与对应轨迹：各划分前12个复核状态。
- `results/reservation_coupling_*.csv`：1800条同排程预留约简核验。
- `figures/`：七组PDF/SVG/PNG、绘图程序和源表。

## 口径

采用已取得的`Problem_3_Requirements.pdf`作为完整协议。额外测试种子由用户授权自行固定，不是官方另发种子。比较器补充登记与原首轮冻结分别保留。全部结果为记录驱动场景，不是机器人实测。

## 复现

保留原项目目录结构，在根目录运行各脚本。数值环境见`environment.json`；OR-Tools在本项目`vendor/`安装，交付以`requirements.txt`重装，二进制原生后端需LLVM/MinGW或使用已提供的Windows x64 DLL。

```powershell
python 第三问/第一版研究/scripts/q3_data.py --stage train
python 第三问/第一版研究/scripts/q3_data.py --stage validation
python 第三问/第一版研究/scripts/q3_models.py --stage train
python 第三问/第一版研究/scripts/verify_protocol.py
python 第三问/第一版研究/scripts/run_q3.py --stage validation
python 第三问/第一版研究/scripts/run_q3.py --stage freeze
python 第三问/第一版研究/scripts/q3_data.py --stage test
python 第三问/第一版研究/scripts/q3_models.py --stage test
python 第三问/第一版研究/scripts/run_q3.py --stage test
python 第三问/第一版研究/scripts/matched_budget.py --split validation
python 第三问/第一版研究/scripts/matched_budget.py --split test
python 第三问/第一版研究/scripts/q3_diagnostics.py --stage posterior
python 第三问/第一版研究/scripts/q3_diagnostics.py --stage solver
python 第三问/第一版研究/scripts/q3_diagnostics.py --stage coupling --split validation
python 第三问/第一版研究/scripts/q3_diagnostics.py --stage coupling --split test
python 第三问/第一版研究/scripts/q3_diagnostics.py --stage counterfactual
python 第三问/第一版研究/scripts/summarize_results.py
python 第三问/第一版研究/scripts/audit_results.py
python 第三问/第一版研究/scripts/publish_results.py
python 第三问/第一版研究/scripts/write_report.py
```

已提供343个片段的派生前缀缓存，重放调度可从模型或调度阶段开始；重新提取前缀需原始处理后的joints/poses与split文件。正式重跑会覆盖本版结果，历史成绩以交付ZIP保存。

第一、二问模型和结果保持原位不改。本目录的“第一版”范围已经完成，进一步价值校准、监督摘要或多级期权作为独立研究另启。
