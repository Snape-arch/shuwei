# 第三问最终研究交付：第二轮

最终建议：**自适应无复核滚动**，固定64粒子为替代强基线。验证87.759%，新增任务分配评价87.394%；最终选择在新增评价前冻结。

- [最终结论与完整对照](报告/第二轮_最终实验结论与模型取舍.md)
- [建模完善与评价口径](报告/第二轮_建模完善与实验口径.md)
- [数学论证及边界](报告/第三问_最终数学论证.md)
- [第六章中文终稿](报告/第六章_中文终稿.md)
- [LaTeX章节与预览](论文/第三问_中文章节预览.pdf)
- [最终模型与冻结文件](results/final_policy_v2.json)、[冻结清单](results/policy_freeze_v2.json)
- [全部指标与种子块区间](results/overall_summary.csv)、[配对区间](results/paired_seed_block_effects_v2.csv)
- [独立核算](results/final_integrity_audit_v2.json)
- [七组矢量图](figures/)

20方案完成验证，12个预先指定方案完成新增种子评价，共14400条正式比较、183708个动作，违规为零。未追加测试的验证失败候选已明确标出。全部逐次结果和逐事件日志保存在`results/runs_validation/`和`results/runs_new_seed_audit/`。

668条训练校准标签与531条验证反事实独立保存，前者用于拟合，后者只作诊断。旧top-k误配的450条结果位于`results/exploration/`，不进入正式汇总。

新增种子使用已经看过的同4个测试环境，不是新的独立环境或官方测评。第一轮27000条比较及全部代码保留在`../第一版研究/`，不覆盖历史版本。

## 复现

保留解压后的相对目录；先按`requirements.txt`安装依赖。原始大数据不纳入交付，重放可使用第一轮已有343个派生前缀缓存。Windows x64原生DLL沿用第一轮；跨平台需编译相同C源并修改动态库加载。

从项目根目录运行：

```powershell
python 第三问/第二轮研究/scripts/verify_round.py
python 第三问/第二轮研究/scripts/run_round.py validation
python 第三问/第二轮研究/scripts/run_round.py new_seed_audit
python 第三问/第二轮研究/scripts/audit_final.py
python 第三问/第二轮研究/scripts/analyze_round.py
python 第三问/第二轮研究/scripts/plot_final.py
```

已有结果会被读取，只有缺失批次才补跑。模型训练和冻结历史见`calibration.py`、`prepare_freeze.py`及日志；不要在正式重放后重新调用`setup_round.py`或`freeze`来覆盖历史登记。分析、审计和排版的最终修正脚本另存；研究策略、条件时长模型与原冻结文件保持不变。
