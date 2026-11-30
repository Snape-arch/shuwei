# 第三轮入口

本轮已完成，选型冻结，停止大规模搜索。最终保留P0：固定Damped6均值+Student4密度+经验区域；条件协方差P3虽在CV有益，但验证未满足覆盖—半径联合门槛。

- 全部结论：[第三轮结果与最终取舍](第三轮实验_结果与最终取舍.md)。
- 全第一问整合：[定稿包](../定稿包/00_阅读入口与最终结论.md)。
- 收到的建议原文：`资料/第三轮建议_收到版.md`，不是已实现结论。
- 协议：`实验协议_v3.json`；冻结与再评价记录：`results/frozen_manifest.json`、`reused_test_manifest.json`。
- 代码：`scripts/v3_common.py`嵌套残差；`v3_heads.py`概率头；`run_v3.py`开发与冻结再评价；`path_risk.py`离散路径风险；`sensitivity_final.py`局部敏感性与100次环境参数重采样；`descriptive_groups.py`离线任务分组。
- 最终接口：`scripts/final_predictor.py`；核验：`scripts/verify_v3_heads.py`、`verify_final.py`；汇总：`assemble_results.py`。

从项目根目录运行时加`python -X utf8`。已有旧测试输出时，开发脚本拒绝悄悄覆盖。完整重跑应另建版本与输出目录，保留本轮冻结与已见数据说明。

冻结清单只固定开发当时已有代码与模型；路径、灵敏性、描述分组和最终接口是冻结后的已记录补充，不改变选型。完整交付清单另记全部当前文件哈希，不能把补充脚本回填到历史冻结时间。

所有原测试结果均为探索性再评价，验证亦非首次查看。概率覆盖基于含噪记录参考，无跨环境95%或物理安全保证。第二问策略尚未实现。
