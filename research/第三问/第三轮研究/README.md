# 第三问第三轮：当前交付入口

最终采用**自然反馈贝叶斯校正＋自适应随机滚动**。120个冻结后新增种子中，加权准时率83.565% → 83.984%，提升0.419个百分点，配对95%区间[0.040, 0.742]。

- [最终结论、全部55方案及取舍](报告/第三轮_最终模型与验证结果.md)
- [建模逻辑、数学论证及边界](报告/建模逻辑与数学论证.md)
- [中文LaTeX章节预览](论文/第三问_第三轮中文章节预览.pdf)、[可合稿章节](论文/chapter6.tex)
- [最终模型与选择](results/final_policy_v3.json)、[新增评价前冻结清单](results/freeze_v3.json)
- [全部配对统计](results/paired_effects_all.csv)、[独立核算](results/integrity_audit_v3.json)、[120种子追加核算](results/integrity_audit_precision.json)
- [七组矢量图](figures/)、[新增文献逐条核验](资料/新增参考文献逐条核验.md)
- [120种子固定精度登记](results/precision_registration.json)

39690次正式比较，含24750次验证、3240次环境隔离、4500次首批冻结确认及7200次固定精度追加。此前工程预检和筛查单列，不进入正式分母。第一、二轮代码与冻结文件原样保留。

新增任务分配继续使用此前看过的4个测试环境，不能称作新环境盲测。末尾20%收益未改善，端到端耗时较上一版增加。所推荐方案是按跨环境门槛、验证主指标和计算量规则选择的均衡解；仿射校正在部分源池分数更高，但跨环境下降，完整保留。

## 目录

`scripts/`保存模型、训练、搜索、逐次核算、统计、绘图与写作脚本；`build/`保存Windows x64原生库；`results/runs_validation/`、`runs_confirmation/`、`runs_precision/`保存逐次和逐事件Parquet；`environment_transfer/`为两组完整隔离评价；`cv_fits/`含各折拟合参数及环境名单；`资料/工程预检/`保存未验收工程输出。

## 复现

解压完整包时保留目录关系，在项目根目录运行。继承前两轮已提取的343个前缀缓存与官方元数据，调度重放无需5.8GB原始包；重新提取特征才需原始数据。主模型副本为`results/duration_base_frozen.pkl`，运行仍按冻结路径加载第一轮同一模型，哈希可交叉核对。

```powershell
python 第三问/第三轮研究/scripts/run_v3.py verify
python 第三问/第三轮研究/scripts/verify_feedback.py
python 第三问/第三轮研究/scripts/run_v3.py validation
python 第三问/第三轮研究/scripts/run_v3.py confirmation
python 第三问/第三轮研究/scripts/run_precision.py
python 第三问/第三轮研究/scripts/audit_v3.py
python 第三问/第三轮研究/scripts/audit_v3.py --precision
python 第三问/第三轮研究/scripts/analyze_v3.py
python 第三问/第三轮研究/scripts/plot_v3.py
```

缺失批次补跑，已有批次复用。新数据版本复现实验时先建立独立输出目录，不覆盖本轮冻结；不要重跑setup、register、freeze或环境训练脚本改写历史登记。软件版本见runtime_environment.json，原生库针对Windows x64；跨平台需用同一C源重新编译并调整库加载。LaTeX使用XeLaTeX、BibTeX，再运行两遍XeLaTeX。

论文正文按“合法信息与时长分布—预留化简—自然反馈族后验—自适应动作比较—环境隔离与冻结设计—消融和灵敏度”展开。后续三问合稿时压缩附录和重复符号，再统一英译；原第二轮章节保留为历史稿。
