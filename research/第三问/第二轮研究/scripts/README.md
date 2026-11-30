# 当前脚本入口

研究与回放：`policy_v2.py`、`calibration.py`、`run_round.py`。

最终核算与交付：`audit_final.py`、`analyze_final.py`、`plot_final.py`、`write_final.py`、`write_chapter.py`、`seal_final.py`。

机制与正确性检查：`verify_round.py`、`mechanisms.py`、`timing_benchmark.py`。

`audit_v2.py`、`analyze_round.py`、`plot_round.py`属于预先冻结的工程快照。后续只修正了独立审计的浮点完成时刻、读取原始/补充对照的位置和图件排版，另存为`*_final.py`，没有改动已冻结的策略及其结果。复现时使用最终入口；准备脚本仅用于保留当时的工程迁移过程。

`setup_round.py`、`prepare_freeze.py`和`freeze`用于原实验登记与冻结，不要在已完成的正式研究上重新执行。缺失批次可用`run_round.py validation`或`new_seed_audit`补跑，但测试前的模型哈希检查始终生效。
