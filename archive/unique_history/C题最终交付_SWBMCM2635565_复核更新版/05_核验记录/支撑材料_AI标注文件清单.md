# 最终支撑包：AI辅助标注文件清单

核对日期：2026-11-23。直接扫描最终支撑ZIP，并逐文件核对与解压目录内容一致。

- ZIP：`C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/01_正式提交/CSWBMCM2635565fj.zip`
- SHA-256：`6fd0b79227cda621dd3875dc4b17656c0ad93f4cabc6d813cbc54bfb6121f7ee`
- 158个代码／脚本文件带显式标注；10个说明／配置文件直接记载AI使用，共168项。
- 另列5个仅引用AI说明文件名或哈希的清单，以及6个没有显式标注的历史启动脚本／原始审计快照。
- 数量包含历史版本和归档副本；不等于168个独立算法，也不表示带标注文件的每一行均由AI生成。
- 所有“包内路径”均相对于ZIP根目录；本地路径指向交付目录03_源代码与运行。
- 历史协议中的旧型号待填文字按原记录保留；当前工具信息以AI_TOOL_USAGE.md和现行源文件头为准。

## 标注内容

现行源文件的注释记录 OpenAI Codex、GPT-6.1 Sol（gpt-6.1-sol）、OpenAI 和模型发布日期2026-09-29，另有辅助范围或工作日期。部分文件使用模块文档字符串或C/C++块注释，命令脚本使用REM注释。

## 代码标注目录分布

| 包内目录 | 文件数 |
| --- | ---: |
| `.` | 2 |
| `figure_project/scripts` | 1 |
| `research` | 2 |
| `research/C题数据处理/scripts` | 7 |
| `research/第一问/scripts` | 6 |
| `research/第一问/升级研究/scripts` | 12 |
| `research/第一问/第三轮/scripts` | 11 |
| `research/第三问/第一版研究/scripts` | 15 |
| `research/第三问/第三轮研究/scripts` | 25 |
| `research/第三问/第二轮研究/scripts` | 21 |
| `research/第二问/scripts` | 7 |
| `research/第二问/完成研究/scripts` | 14 |
| `research/第二问/收尾定稿/scripts` | 3 |
| `research/论文写作准备` | 2 |
| `research/论文写作准备/LaTeX中文工作稿` | 1 |
| `research/论文写作准备/参考文献核验_20261121/scripts` | 4 |
| `research/论文写作准备/归档/结构重写前_中文稿_v1` | 2 |
| `research/论文写作准备/第一二问_中文完成稿_v1` | 1 |
| `research/论文写作准备/第一二问_中文定稿_v3` | 1 |
| `research/论文写作准备/第一二问_中文重构稿_v2` | 1 |
| `research/论文写作准备/第二问写作重构_v2/scripts` | 3 |
| `research/项目交接/第一问_封存_20261121/scripts` | 2 |
| `research/项目交接/第二问_完成交付_20261121/第二问/完成研究/scripts` | 14 |
| `research/项目交接/第二问_完成交付_20261121/论文写作准备/第一二问_中文完成稿_v1` | 1 |

## 代码与脚本（158项）

| 文件名 | ZIP内相对路径 | 首处标注行 | 本地文件 |
| --- | --- | ---: | --- |
| `INSTALL_AND_RUN.cmd` | `INSTALL_AND_RUN.cmd` | 2 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/INSTALL_AND_RUN.cmd:2) |
| `make_figures.py` | `figure_project/scripts/make_figures.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/figure_project/scripts/make_figures.py:1) |
| `audit_archives.py` | `research/C题数据处理/scripts/audit_archives.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/C题数据处理/scripts/audit_archives.py:1) |
| `extract_raw.py` | `research/C题数据处理/scripts/extract_raw.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/C题数据处理/scripts/extract_raw.py:1) |
| `inspect_package.py` | `research/C题数据处理/scripts/inspect_package.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/C题数据处理/scripts/inspect_package.py:1) |
| `observe_and_report.py` | `research/C题数据处理/scripts/observe_and_report.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/C题数据处理/scripts/observe_and_report.py:1) |
| `prepare_data.py` | `research/C题数据处理/scripts/prepare_data.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/C题数据处理/scripts/prepare_data.py:1) |
| `run_pipeline.py` | `research/C题数据处理/scripts/run_pipeline.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/C题数据处理/scripts/run_pipeline.py:1) |
| `verify_data.py` | `research/C题数据处理/scripts/verify_data.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/C题数据处理/scripts/verify_data.py:1) |
| `delivery_native.py` | `research/delivery_native.py` | 3 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/delivery_native.py:3) |
| `smoke_interfaces.py` | `research/smoke_interfaces.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/smoke_interfaces.py:1) |
| `analyze_results.py` | `research/第一问/scripts/analyze_results.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第一问/scripts/analyze_results.py:1) |
| `check_protocol_support.py` | `research/第一问/scripts/check_protocol_support.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第一问/scripts/check_protocol_support.py:1) |
| `kf_core.cpp` | `research/第一问/scripts/kf_core.cpp` | 2 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第一问/scripts/kf_core.cpp:2) |
| `q1_common.py` | `research/第一问/scripts/q1_common.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第一问/scripts/q1_common.py:1) |
| `run_experiments.py` | `research/第一问/scripts/run_experiments.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第一问/scripts/run_experiments.py:1) |
| `verify_experiment_engine.py` | `research/第一问/scripts/verify_experiment_engine.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第一问/scripts/verify_experiment_engine.py:1) |
| `predict_interface.py` | `research/第一问/升级研究/scripts/predict_interface.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第一问/升级研究/scripts/predict_interface.py:1) |
| `region_sensitivity.py` | `research/第一问/升级研究/scripts/region_sensitivity.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第一问/升级研究/scripts/region_sensitivity.py:1) |
| `v2_ar.py` | `research/第一问/升级研究/scripts/v2_ar.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第一问/升级研究/scripts/v2_ar.py:1) |
| `v2_data.py` | `research/第一问/升级研究/scripts/v2_data.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第一问/升级研究/scripts/v2_data.py:1) |
| `v2_diagnostics.py` | `research/第一问/升级研究/scripts/v2_diagnostics.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第一问/升级研究/scripts/v2_diagnostics.py:1) |
| `v2_experiments.py` | `research/第一问/升级研究/scripts/v2_experiments.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第一问/升级研究/scripts/v2_experiments.py:1) |
| `v2_followup_checks.py` | `research/第一问/升级研究/scripts/v2_followup_checks.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第一问/升级研究/scripts/v2_followup_checks.py:1) |
| `v2_models.py` | `research/第一问/升级研究/scripts/v2_models.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第一问/升级研究/scripts/v2_models.py:1) |
| `v2_native.c` | `research/第一问/升级研究/scripts/v2_native.c` | 2 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第一问/升级研究/scripts/v2_native.c:2) |
| `v2_report.py` | `research/第一问/升级研究/scripts/v2_report.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第一问/升级研究/scripts/v2_report.py:1) |
| `verify_archive_and_interface.py` | `research/第一问/升级研究/scripts/verify_archive_and_interface.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第一问/升级研究/scripts/verify_archive_and_interface.py:1) |
| `verify_v2_engine.py` | `research/第一问/升级研究/scripts/verify_v2_engine.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第一问/升级研究/scripts/verify_v2_engine.py:1) |
| `assemble_results.py` | `research/第一问/第三轮/scripts/assemble_results.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第一问/第三轮/scripts/assemble_results.py:1) |
| `descriptive_groups.py` | `research/第一问/第三轮/scripts/descriptive_groups.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第一问/第三轮/scripts/descriptive_groups.py:1) |
| `final_predictor.py` | `research/第一问/第三轮/scripts/final_predictor.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第一问/第三轮/scripts/final_predictor.py:1) |
| `path_risk.py` | `research/第一问/第三轮/scripts/path_risk.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第一问/第三轮/scripts/path_risk.py:1) |
| `run_v3.py` | `research/第一问/第三轮/scripts/run_v3.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第一问/第三轮/scripts/run_v3.py:1) |
| `sensitivity_final.py` | `research/第一问/第三轮/scripts/sensitivity_final.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第一问/第三轮/scripts/sensitivity_final.py:1) |
| `v3_common.py` | `research/第一问/第三轮/scripts/v3_common.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第一问/第三轮/scripts/v3_common.py:1) |
| `v3_diagnostics.py` | `research/第一问/第三轮/scripts/v3_diagnostics.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第一问/第三轮/scripts/v3_diagnostics.py:1) |
| `v3_heads.py` | `research/第一问/第三轮/scripts/v3_heads.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第一问/第三轮/scripts/v3_heads.py:1) |
| `verify_final.py` | `research/第一问/第三轮/scripts/verify_final.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第一问/第三轮/scripts/verify_final.py:1) |
| `verify_v3_heads.py` | `research/第一问/第三轮/scripts/verify_v3_heads.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第一问/第三轮/scripts/verify_v3_heads.py:1) |
| `audit_results.py` | `research/第三问/第一版研究/scripts/audit_results.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第一版研究/scripts/audit_results.py:1) |
| `matched_budget.py` | `research/第三问/第一版研究/scripts/matched_budget.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第一版研究/scripts/matched_budget.py:1) |
| `publish_results.py` | `research/第三问/第一版研究/scripts/publish_results.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第一版研究/scripts/publish_results.py:1) |
| `q3_data.py` | `research/第三问/第一版研究/scripts/q3_data.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第一版研究/scripts/q3_data.py:1) |
| `q3_diagnostics.py` | `research/第三问/第一版研究/scripts/q3_diagnostics.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第一版研究/scripts/q3_diagnostics.py:1) |
| `q3_models.py` | `research/第三问/第一版研究/scripts/q3_models.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第一版研究/scripts/q3_models.py:1) |
| `q3_native.c` | `research/第三问/第一版研究/scripts/q3_native.c` | 2 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第一版研究/scripts/q3_native.c:2) |
| `q3_planner.py` | `research/第三问/第一版研究/scripts/q3_planner.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第一版研究/scripts/q3_planner.py:1) |
| `q3_policy.py` | `research/第三问/第一版研究/scripts/q3_policy.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第一版研究/scripts/q3_policy.py:1) |
| `q3_world.py` | `research/第三问/第一版研究/scripts/q3_world.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第一版研究/scripts/q3_world.py:1) |
| `run_q3.py` | `research/第三问/第一版研究/scripts/run_q3.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第一版研究/scripts/run_q3.py:1) |
| `seal_delivery.py` | `research/第三问/第一版研究/scripts/seal_delivery.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第一版研究/scripts/seal_delivery.py:1) |
| `summarize_results.py` | `research/第三问/第一版研究/scripts/summarize_results.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第一版研究/scripts/summarize_results.py:1) |
| `verify_protocol.py` | `research/第三问/第一版研究/scripts/verify_protocol.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第一版研究/scripts/verify_protocol.py:1) |
| `write_report.py` | `research/第三问/第一版研究/scripts/write_report.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第一版研究/scripts/write_report.py:1) |
| `analyze_v3.py` | `research/第三问/第三轮研究/scripts/analyze_v3.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第三轮研究/scripts/analyze_v3.py:1) |
| `archive_precheck.py` | `research/第三问/第三轮研究/scripts/archive_precheck.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第三轮研究/scripts/archive_precheck.py:1) |
| `audit_v3.py` | `research/第三问/第三轮研究/scripts/audit_v3.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第三轮研究/scripts/audit_v3.py:1) |
| `check_pdf_v3.py` | `research/第三问/第三轮研究/scripts/check_pdf_v3.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第三轮研究/scripts/check_pdf_v3.py:1) |
| `clean_ablation.py` | `research/第三问/第三轮研究/scripts/clean_ablation.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第三轮研究/scripts/clean_ablation.py:1) |
| `environment_transfer.py` | `research/第三问/第三轮研究/scripts/environment_transfer.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第三轮研究/scripts/environment_transfer.py:1) |
| `feedback_transfer.py` | `research/第三问/第三轮研究/scripts/feedback_transfer.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第三轮研究/scripts/feedback_transfer.py:1) |
| `native_extension.inc` | `research/第三问/第三轮研究/scripts/native_extension.inc` | 2 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第三轮研究/scripts/native_extension.inc:2) |
| `native_v3.c` | `research/第三问/第三轮研究/scripts/native_v3.c` | 2 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第三轮研究/scripts/native_v3.c:2) |
| `plot_v3.py` | `research/第三问/第三轮研究/scripts/plot_v3.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第三轮研究/scripts/plot_v3.py:1) |
| `policy_v3.py` | `research/第三问/第三轮研究/scripts/policy_v3.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第三轮研究/scripts/policy_v3.py:1) |
| `probe_extra.py` | `research/第三问/第三轮研究/scripts/probe_extra.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第三轮研究/scripts/probe_extra.py:1) |
| `register_components.py` | `research/第三问/第三轮研究/scripts/register_components.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第三轮研究/scripts/register_components.py:1) |
| `register_deep.py` | `research/第三问/第三轮研究/scripts/register_deep.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第三轮研究/scripts/register_deep.py:1) |
| `register_family.py` | `research/第三问/第三轮研究/scripts/register_family.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第三轮研究/scripts/register_family.py:1) |
| `register_feedback.py` | `research/第三问/第三轮研究/scripts/register_feedback.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第三轮研究/scripts/register_feedback.py:1) |
| `register_shrink.py` | `research/第三问/第三轮研究/scripts/register_shrink.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第三轮研究/scripts/register_shrink.py:1) |
| `run_precision.py` | `research/第三问/第三轮研究/scripts/run_precision.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第三轮研究/scripts/run_precision.py:1) |
| `run_v3.py` | `research/第三问/第三轮研究/scripts/run_v3.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第三轮研究/scripts/run_v3.py:1) |
| `seal_v3.py` | `research/第三问/第三轮研究/scripts/seal_v3.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第三轮研究/scripts/seal_v3.py:1) |
| `setup_v3.py` | `research/第三问/第三轮研究/scripts/setup_v3.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第三轮研究/scripts/setup_v3.py:1) |
| `timing_v3.py` | `research/第三问/第三轮研究/scripts/timing_v3.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第三轮研究/scripts/timing_v3.py:1) |
| `train_components.py` | `research/第三问/第三轮研究/scripts/train_components.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第三轮研究/scripts/train_components.py:1) |
| `verify_feedback.py` | `research/第三问/第三轮研究/scripts/verify_feedback.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第三轮研究/scripts/verify_feedback.py:1) |
| `write_v3.py` | `research/第三问/第三轮研究/scripts/write_v3.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第三轮研究/scripts/write_v3.py:1) |
| `analyze_final.py` | `research/第三问/第二轮研究/scripts/analyze_final.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第二轮研究/scripts/analyze_final.py:1) |
| `analyze_round.py` | `research/第三问/第二轮研究/scripts/analyze_round.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第二轮研究/scripts/analyze_round.py:1) |
| `audit_final.py` | `research/第三问/第二轮研究/scripts/audit_final.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第二轮研究/scripts/audit_final.py:1) |
| `audit_v2.py` | `research/第三问/第二轮研究/scripts/audit_v2.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第二轮研究/scripts/audit_v2.py:1) |
| `calibration.py` | `research/第三问/第二轮研究/scripts/calibration.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第二轮研究/scripts/calibration.py:1) |
| `check_pdf.py` | `research/第三问/第二轮研究/scripts/check_pdf.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第二轮研究/scripts/check_pdf.py:1) |
| `cp_benchmark.py` | `research/第三问/第二轮研究/scripts/cp_benchmark.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第二轮研究/scripts/cp_benchmark.py:1) |
| `mechanisms.py` | `research/第三问/第二轮研究/scripts/mechanisms.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第二轮研究/scripts/mechanisms.py:1) |
| `plot_final.py` | `research/第三问/第二轮研究/scripts/plot_final.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第二轮研究/scripts/plot_final.py:1) |
| `plot_round.py` | `research/第三问/第二轮研究/scripts/plot_round.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第二轮研究/scripts/plot_round.py:1) |
| `policy_v2.py` | `research/第三问/第二轮研究/scripts/policy_v2.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第二轮研究/scripts/policy_v2.py:1) |
| `prepare_analysis_final.py` | `research/第三问/第二轮研究/scripts/prepare_analysis_final.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第二轮研究/scripts/prepare_analysis_final.py:1) |
| `prepare_freeze.py` | `research/第三问/第二轮研究/scripts/prepare_freeze.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第二轮研究/scripts/prepare_freeze.py:1) |
| `prepare_plot_final.py` | `research/第三问/第二轮研究/scripts/prepare_plot_final.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第二轮研究/scripts/prepare_plot_final.py:1) |
| `run_round.py` | `research/第三问/第二轮研究/scripts/run_round.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第二轮研究/scripts/run_round.py:1) |
| `seal_final.py` | `research/第三问/第二轮研究/scripts/seal_final.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第二轮研究/scripts/seal_final.py:1) |
| `setup_round.py` | `research/第三问/第二轮研究/scripts/setup_round.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第二轮研究/scripts/setup_round.py:1) |
| `timing_benchmark.py` | `research/第三问/第二轮研究/scripts/timing_benchmark.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第二轮研究/scripts/timing_benchmark.py:1) |
| `verify_round.py` | `research/第三问/第二轮研究/scripts/verify_round.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第二轮研究/scripts/verify_round.py:1) |
| `write_chapter.py` | `research/第三问/第二轮研究/scripts/write_chapter.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第二轮研究/scripts/write_chapter.py:1) |
| `write_final.py` | `research/第三问/第二轮研究/scripts/write_final.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第三问/第二轮研究/scripts/write_final.py:1) |
| `analyze_and_plot.py` | `research/第二问/scripts/analyze_and_plot.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第二问/scripts/analyze_and_plot.py:1) |
| `check_planner.py` | `research/第二问/scripts/check_planner.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第二问/scripts/check_planner.py:1) |
| `diagnostics.py` | `research/第二问/scripts/diagnostics.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第二问/scripts/diagnostics.py:1) |
| `final_audit.py` | `research/第二问/scripts/final_audit.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第二问/scripts/final_audit.py:1) |
| `q2_common.py` | `research/第二问/scripts/q2_common.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第二问/scripts/q2_common.py:1) |
| `q2_native.c` | `research/第二问/scripts/q2_native.c` | 2 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第二问/scripts/q2_native.c:2) |
| `run_experiments.py` | `research/第二问/scripts/run_experiments.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第二问/scripts/run_experiments.py:1) |
| `audit_and_package.py` | `research/第二问/完成研究/scripts/audit_and_package.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第二问/完成研究/scripts/audit_and_package.py:1) |
| `check_models.py` | `research/第二问/完成研究/scripts/check_models.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第二问/完成研究/scripts/check_models.py:1) |
| `clock_diagnostic.py` | `research/第二问/完成研究/scripts/clock_diagnostic.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第二问/完成研究/scripts/clock_diagnostic.py:1) |
| `condition_diagnostics.py` | `research/第二问/完成研究/scripts/condition_diagnostics.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第二问/完成研究/scripts/condition_diagnostics.py:1) |
| `evaluate_final.py` | `research/第二问/完成研究/scripts/evaluate_final.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第二问/完成研究/scripts/evaluate_final.py:1) |
| `final_policy.py` | `research/第二问/完成研究/scripts/final_policy.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第二问/完成研究/scripts/final_policy.py:1) |
| `finish_training.py` | `research/第二问/完成研究/scripts/finish_training.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第二问/完成研究/scripts/finish_training.py:1) |
| `postprocess.py` | `research/第二问/完成研究/scripts/postprocess.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第二问/完成研究/scripts/postprocess.py:1) |
| `publish_results.py` | `research/第二问/完成研究/scripts/publish_results.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第二问/完成研究/scripts/publish_results.py:1) |
| `render_manuscript.py` | `research/第二问/完成研究/scripts/render_manuscript.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第二问/完成研究/scripts/render_manuscript.py:1) |
| `run_completion.py` | `research/第二问/完成研究/scripts/run_completion.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第二问/完成研究/scripts/run_completion.py:1) |
| `value_common.py` | `research/第二问/完成研究/scripts/value_common.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第二问/完成研究/scripts/value_common.py:1) |
| `value_native.c` | `research/第二问/完成研究/scripts/value_native.c` | 2 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第二问/完成研究/scripts/value_native.c:2) |
| `write_deliverables.py` | `research/第二问/完成研究/scripts/write_deliverables.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第二问/完成研究/scripts/write_deliverables.py:1) |
| `close_search.py` | `research/第二问/收尾定稿/scripts/close_search.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第二问/收尾定稿/scripts/close_search.py:1) |
| `deliver_final.py` | `research/第二问/收尾定稿/scripts/deliver_final.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第二问/收尾定稿/scripts/deliver_final.py:1) |
| `finalize_writing.py` | `research/第二问/收尾定稿/scripts/finalize_writing.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第二问/收尾定稿/scripts/finalize_writing.py:1) |
| `build.py` | `research/论文写作准备/LaTeX中文工作稿/build.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/论文写作准备/LaTeX中文工作稿/build.py:1) |
| `prepare_tables.py` | `research/论文写作准备/prepare_tables.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/论文写作准备/prepare_tables.py:1) |
| `verify_manuscript_math.py` | `research/论文写作准备/verify_manuscript_math.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/论文写作准备/verify_manuscript_math.py:1) |
| `build_reference_pack.py` | `research/论文写作准备/参考文献核验_20261121/scripts/build_reference_pack.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/论文写作准备/参考文献核验_20261121/scripts/build_reference_pack.py:1) |
| `fetch_crossref.py` | `research/论文写作准备/参考文献核验_20261121/scripts/fetch_crossref.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/论文写作准备/参考文献核验_20261121/scripts/fetch_crossref.py:1) |
| `fetch_primary_sources.py` | `research/论文写作准备/参考文献核验_20261121/scripts/fetch_primary_sources.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/论文写作准备/参考文献核验_20261121/scripts/fetch_primary_sources.py:1) |
| `validate_pack.py` | `research/论文写作准备/参考文献核验_20261121/scripts/validate_pack.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/论文写作准备/参考文献核验_20261121/scripts/validate_pack.py:1) |
| `build.py` | `research/论文写作准备/归档/结构重写前_中文稿_v1/build.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/论文写作准备/归档/结构重写前_中文稿_v1/build.py:1) |
| `prepare_tables.py` | `research/论文写作准备/归档/结构重写前_中文稿_v1/prepare_tables.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/论文写作准备/归档/结构重写前_中文稿_v1/prepare_tables.py:1) |
| `build.py` | `research/论文写作准备/第一二问_中文完成稿_v1/build.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/论文写作准备/第一二问_中文完成稿_v1/build.py:1) |
| `build.py` | `research/论文写作准备/第一二问_中文定稿_v3/build.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/论文写作准备/第一二问_中文定稿_v3/build.py:1) |
| `build.py` | `research/论文写作准备/第一二问_中文重构稿_v2/build.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/论文写作准备/第一二问_中文重构稿_v2/build.py:1) |
| `check_official_updates.py` | `research/论文写作准备/第二问写作重构_v2/scripts/check_official_updates.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/论文写作准备/第二问写作重构_v2/scripts/check_official_updates.py:1) |
| `review_delivery.py` | `research/论文写作准备/第二问写作重构_v2/scripts/review_delivery.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/论文写作准备/第二问写作重构_v2/scripts/review_delivery.py:1) |
| `rewrite_chapter.py` | `research/论文写作准备/第二问写作重构_v2/scripts/rewrite_chapter.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/论文写作准备/第二问写作重构_v2/scripts/rewrite_chapter.py:1) |
| `build_snapshot.py` | `research/项目交接/第一问_封存_20261121/scripts/build_snapshot.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/项目交接/第一问_封存_20261121/scripts/build_snapshot.py:1) |
| `verify_handoff.py` | `research/项目交接/第一问_封存_20261121/scripts/verify_handoff.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/项目交接/第一问_封存_20261121/scripts/verify_handoff.py:1) |
| `audit_and_package.py` | `research/项目交接/第二问_完成交付_20261121/第二问/完成研究/scripts/audit_and_package.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/项目交接/第二问_完成交付_20261121/第二问/完成研究/scripts/audit_and_package.py:1) |
| `check_models.py` | `research/项目交接/第二问_完成交付_20261121/第二问/完成研究/scripts/check_models.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/项目交接/第二问_完成交付_20261121/第二问/完成研究/scripts/check_models.py:1) |
| `clock_diagnostic.py` | `research/项目交接/第二问_完成交付_20261121/第二问/完成研究/scripts/clock_diagnostic.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/项目交接/第二问_完成交付_20261121/第二问/完成研究/scripts/clock_diagnostic.py:1) |
| `condition_diagnostics.py` | `research/项目交接/第二问_完成交付_20261121/第二问/完成研究/scripts/condition_diagnostics.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/项目交接/第二问_完成交付_20261121/第二问/完成研究/scripts/condition_diagnostics.py:1) |
| `evaluate_final.py` | `research/项目交接/第二问_完成交付_20261121/第二问/完成研究/scripts/evaluate_final.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/项目交接/第二问_完成交付_20261121/第二问/完成研究/scripts/evaluate_final.py:1) |
| `final_policy.py` | `research/项目交接/第二问_完成交付_20261121/第二问/完成研究/scripts/final_policy.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/项目交接/第二问_完成交付_20261121/第二问/完成研究/scripts/final_policy.py:1) |
| `finish_training.py` | `research/项目交接/第二问_完成交付_20261121/第二问/完成研究/scripts/finish_training.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/项目交接/第二问_完成交付_20261121/第二问/完成研究/scripts/finish_training.py:1) |
| `postprocess.py` | `research/项目交接/第二问_完成交付_20261121/第二问/完成研究/scripts/postprocess.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/项目交接/第二问_完成交付_20261121/第二问/完成研究/scripts/postprocess.py:1) |
| `publish_results.py` | `research/项目交接/第二问_完成交付_20261121/第二问/完成研究/scripts/publish_results.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/项目交接/第二问_完成交付_20261121/第二问/完成研究/scripts/publish_results.py:1) |
| `render_manuscript.py` | `research/项目交接/第二问_完成交付_20261121/第二问/完成研究/scripts/render_manuscript.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/项目交接/第二问_完成交付_20261121/第二问/完成研究/scripts/render_manuscript.py:1) |
| `run_completion.py` | `research/项目交接/第二问_完成交付_20261121/第二问/完成研究/scripts/run_completion.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/项目交接/第二问_完成交付_20261121/第二问/完成研究/scripts/run_completion.py:1) |
| `value_common.py` | `research/项目交接/第二问_完成交付_20261121/第二问/完成研究/scripts/value_common.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/项目交接/第二问_完成交付_20261121/第二问/完成研究/scripts/value_common.py:1) |
| `value_native.c` | `research/项目交接/第二问_完成交付_20261121/第二问/完成研究/scripts/value_native.c` | 2 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/项目交接/第二问_完成交付_20261121/第二问/完成研究/scripts/value_native.c:2) |
| `write_deliverables.py` | `research/项目交接/第二问_完成交付_20261121/第二问/完成研究/scripts/write_deliverables.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/项目交接/第二问_完成交付_20261121/第二问/完成研究/scripts/write_deliverables.py:1) |
| `build.py` | `research/项目交接/第二问_完成交付_20261121/论文写作准备/第一二问_中文完成稿_v1/build.py` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/项目交接/第二问_完成交付_20261121/论文写作准备/第一二问_中文完成稿_v1/build.py:1) |
| `run_delivery.py` | `run_delivery.py` | 3 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/run_delivery.py:3) |

## 说明与配置（10项）

| 文件名 | ZIP内相对路径 | 首处标注行 | 本地文件 |
| --- | --- | ---: | --- |
| `AI_TOOL_USAGE.md` | `AI_TOOL_USAGE.md` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/AI_TOOL_USAGE.md:1) |
| `README_RUN.md` | `README_RUN.md` | 66 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/README_RUN.md:66) |
| `阶段记录与AI辅助说明.md` | `audit_evidence/evaluation_history/第一问/升级研究/阶段记录与AI辅助说明.md` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/audit_evidence/evaluation_history/第一问/升级研究/阶段记录与AI辅助说明.md:1) |
| `MODEL_METADATA_VERIFIED.json` | `provenance/MODEL_METADATA_VERIFIED.json` | 2 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/provenance/MODEL_METADATA_VERIFIED.json:2) |
| `AI_TOOL_USAGE.md` | `research/AI_TOOL_USAGE.md` | 1 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/AI_TOOL_USAGE.md:1) |
| `preprocessing_config.json` | `research/C题数据处理/audit/preprocessing_config.json` | 20 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/C题数据处理/audit/preprocessing_config.json:20) |
| `实验协议_v2.json` | `research/第一问/升级研究/实验协议_v2.json` | 195 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第一问/升级研究/实验协议_v2.json:195) |
| `实验协议_v2_阶段A版.json` | `research/第一问/升级研究/资料/实验协议_v2_阶段A版.json` | 97 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第一问/升级研究/资料/实验协议_v2_阶段A版.json:97) |
| `实验协议_v3.json` | `research/第一问/第三轮/实验协议_v3.json` | 81 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第一问/第三轮/实验协议_v3.json:81) |
| `实验实现_v1_1.json` | `research/第一问/配置/实验实现_v1_1.json` | 48 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第一问/配置/实验实现_v1_1.json:48) |

## 仅路径或哈希引用（5项）

这些文件出现AI相关文件名，仅用于哈希／路径追溯，不能据此认定其自身有AI辅助声明。

| 文件名 | ZIP内相对路径 | 首处标注行 | 本地文件 |
| --- | --- | ---: | --- |
| `FILE_MANIFEST.json` | `FILE_MANIFEST.json` | 13 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/FILE_MANIFEST.json:13) |
| `REVIEW_CHECKS.json` | `audit_evidence/evaluation_history/REVIEW_CHECKS.json` | 135 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/audit_evidence/evaluation_history/REVIEW_CHECKS.json:135) |
| `final_delivery_manifest.json` | `provenance/model_metadata_update/第一问/第三轮/results/final_delivery_manifest.json` | 196 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/provenance/model_metadata_update/第一问/第三轮/results/final_delivery_manifest.json:196) |
| `final_delivery_manifest.json` | `provenance/original_hash_manifests/第一问/第三轮/results/final_delivery_manifest.json` | 196 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/provenance/original_hash_manifests/第一问/第三轮/results/final_delivery_manifest.json:196) |
| `final_delivery_manifest.json` | `research/第一问/第三轮/results/final_delivery_manifest.json` | 196 | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/第一问/第三轮/results/final_delivery_manifest.json:196) |

## 无显式标注的历史脚本（6项）

这是完整性核对的补充，不计入168项标注文件。五个build.ps1为历史论文启动脚本；timing_v3.py是保留原字节和哈希的审计快照。现行研究脚本中另有带标注版本。未标注本身不证明未使用AI。

| 文件名 | ZIP内相对路径 | 首处标注行 | 本地文件 |
| --- | --- | ---: | --- |
| `timing_v3.py` | `audit_evidence/evaluation_history/第三问/第三轮研究/scripts/timing_v3.py` | — | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/audit_evidence/evaluation_history/第三问/第三轮研究/scripts/timing_v3.py) |
| `build.ps1` | `research/论文写作准备/LaTeX中文工作稿/build.ps1` | — | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/论文写作准备/LaTeX中文工作稿/build.ps1) |
| `build.ps1` | `research/论文写作准备/归档/结构重写前_中文稿_v1/build.ps1` | — | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/论文写作准备/归档/结构重写前_中文稿_v1/build.ps1) |
| `build.ps1` | `research/论文写作准备/第一二问_中文完成稿_v1/build.ps1` | — | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/论文写作准备/第一二问_中文完成稿_v1/build.ps1) |
| `build.ps1` | `research/论文写作准备/第一二问_中文重构稿_v2/build.ps1` | — | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/论文写作准备/第一二问_中文重构稿_v2/build.ps1) |
| `build.ps1` | `research/项目交接/第二问_完成交付_20261121/论文写作准备/第一二问_中文完成稿_v1/build.ps1` | — | [打开文件](C:/Users/34712/Desktop/数维杯/C题最终交付_SWBMCM2635565_复核更新版/03_源代码与运行/research/项目交接/第二问_完成交付_20261121/论文写作准备/第一二问_中文完成稿_v1/build.ps1) |
