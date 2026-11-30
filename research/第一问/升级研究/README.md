# 第一问升级研究入口

本轮已完成复盘审查、旧结果独立复算、训练内环境交叉验证、状态维度／预测头对照、独立校准与原测试再评价。原v1.1代码、参数与结果保留。

- **结果与创新证据**：[第一问_升级实验结果与创新点.md](第一问_升级实验结果与创新点.md)。
- **复盘取舍**：[复盘整理与执行决策.md](复盘整理与执行决策.md)。
- **原文副本**：`资料/实验复盘_收到版.md`，没有修改Downloads原文件。
- **协议**：`实验协议_v2.json`，当前v2.1；阶段A原协议另存，回返候选是在拟合部分诊断之后、内折比较之前增加的。
- **结果表**：`results/phase_comparison_J.csv`、`validation_by_horizon.csv`、`reused_test_by_horizon.csv`。
- **证据与校准**：`environment_roles.json`、`diagnostics_*.csv`、`posthoc_feature_ablation_scores.csv`、`calibration_parameters.json`。
- **核验**：`baseline_audit.json`、`v1_metrics_recomputed.json`、`engine_verification.json`、`additional_verification.json`、`final_verification.json`。
- **旧测试使用记录**：`v2_frozen_manifest.json`与`reused_test_manifest.json`。本轮没有新的独立确认集。
- **第二问研究接口**：`scripts/predict_interface.py`。默认预测未来记录参考，不承诺真实物理95%覆盖；观测查询策略尚未实现。

当前判断：六维物理状态保留；短时速度和有限记忆仍有价值。条件衰减的平均CV收益没有在官方验证稳定复现。多时距经验校准＋重尾密度是较有证据的概率改进，但跨环境欠覆盖尚存。完整IMM、HSMM和Singer没有进入主线的必要性证据。

## 代码与复现

以下命令均在项目根目录运行，依赖沿用第一问requirements.txt。数值核心需要本机LLVM clang与MinGW库；代码中的路径对应当前Windows环境。

```powershell
python 第一问/升级研究/scripts/v2_data.py
python 第一问/升级研究/scripts/verify_v2_engine.py
python 第一问/升级研究/scripts/v2_diagnostics.py
python 第一问/升级研究/scripts/v2_experiments.py --stage develop
python 第一问/升级研究/scripts/v2_experiments.py --stage test
python 第一问/升级研究/scripts/v2_followup_checks.py
python 第一问/升级研究/scripts/predict_interface.py
python 第一问/升级研究/scripts/region_sensitivity.py
python 第一问/升级研究/scripts/verify_archive_and_interface.py
python 第一问/升级研究/scripts/v2_report.py
```

已存在再评价结果时，develop命令拒绝覆盖。若需完整重跑，复制scripts、资料和协议到第一问下的新实验文件夹，使用空results／build，再按顺序运行；保留原实验。仅重新生成图表报告可运行最后一条，不会拟合参数。

保守区域与特征消融是冻结后的解释性补充，记录在独立文件中，没有替换原冻结模型或默认概率候选。Student密度的散布矩阵与协方差、经验预测集与密度概率质量有明确区分。
