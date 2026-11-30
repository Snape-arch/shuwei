# 第二问完成交付入口

日期：2026-11-21。**第二问的模型、全部登记可选实验、中文第五章和结果材料已经完成。** 第三问与全篇压缩、英文统一另续。原第一问及第二问第一轮保留不动。

## 最终采用什么

**第一问冻结六维衰减 KF → 预算/时延约束近似信念状态 DP → 低维行动价值校正 → 保守门控与资源条件回退 → 返回后更新和重规划。**

在训练通过的主场景启用加性样条行动价值校正；其余六组资源条件及未知组合退回基础协方差 DP。BO、一次策略迭代、直接距离损失、质量项、历史增强均实际完成比较，未达到验收门槛的模块不进入最终核心。

主场景 1 秒窗口、2 次预算、100 ms 延迟，校正相对未校正经验风险 DP 的 MSE 在验证/旧测试分别下降 **14.90% / 6.75%**。旧测试略逊协方差 DP，不能宣称普遍最优。两划分均在前期研究中使用过，本轮是冻结规则后的再评价。

## 建议阅读顺序

1. [完整结果与模型定稿](报告/第二问_最终实验与模型定稿.md)：方案评估、所有模块完成状态、正负结果及创新边界。
2. [第五章阅读版 PDF](报告/第二问第五章_阅读版.pdf)：单独抽取的正文，页码沿用全稿。
3. [第五章 Markdown](报告/第五章_问题二_中文论文稿.md)：含公式和附录图，便于逐段讨论。
4. [官方模板前两问中文稿](../../论文写作准备/第一二问_中文完成稿_v1/main.pdf)：独立 LaTeX 新版本，第三问仍为占位。
5. [交互式结果总览](figures/第二问_完成版交互总览.html)：可离线打开，悬停查看实际环境数据。
6. [最终纯状态策略接口](scripts/final_policy.py)：`FrozenObservationPolicy.act()` 不接受未来坐标或质量。

`act_from_q1()` 可直接接第一问 `FinalPredictor` 返回的最后采集时刻后验，并完成来源单位换算；使用的是后验状态协方差，不能拿 Student 散布或未来密度协方差代替。

## 可核对的实验

- 18 种策略/消融，7 组资源场景，全部使用共同窗口、预测器与访问规则。
- 45090 条环境外最终训练行动差标签，来自12个环境，含相关重复窗口，不是45090个独立样本。
- Ridge、加性分段线性样条、小树、因果历史增强；保守门控与强度消融。
- BO/网格/随机：各3种种子、每轮12次逻辑候选评价，共108个调用记录；前4点共享。BO不足预设增益，不列主创新。
- 一次策略迭代、MDE目标、质量旁支、七条件迁移、费用/容忍度、路径校准、自然降质、来源/环境、失效窗口及运行时。
- 无请求0.1—2秒误差增长和训练尺度示例预测持续时长，复用同一冻结预测器的第一轮结果。

主要结果在 `results/`：

|文件|内容|
|---|---|
|`final_policy.json`、`final_value_model.json`|最终规则、门槛、保守切换和修正器|
|`final_freeze.json`|本轮保留环境回放前的冻结哈希|
|`evaluation_windows.parquet`、`evaluation_summary.csv`|全部264366条窗口—策略—场景结果；不视为独立样本数|
|`primary_traces.parquet`、`request_events.parquet`|主场景逐检查点行动值，核心方法全场景请求/采集/到达/首次使用日志|
|`final_training_pairs_oof.parquet`|环境外配对训练标签|
|`action_value_diagnostics.csv`、`heldout_action_diagnostics.csv`|行动差的拟合、排序和符号诊断|
|`parameter_search.csv`|等评价预算的BO/随机/网格完整曲线|
|`robust_cv_summary.csv`、`paired_effects.csv`|训练资源迁移、环境配对差异|
|`source_summary.csv`、`paired_window_failures.csv`|来源分组与完整失效窗口排序|
|`cost_summary.csv`、`tolerance_policy_summary.csv`|费用曲线与容忍度约束的可行/失败结果|
|`path_calibration.json`、`path_recalibration_summary.csv`|策略冻结后的经验路径校准与区域大小|
|`arrival_use_diagnostics.csv`|真实返回延迟与首个评分使用滞后的差别|
|`final_audit.json`、`artifact_index.csv`|最终审计与成果哈希索引|

## 图件

六组均提供 PDF、SVG、高清 PNG、绘图代码和数据来源：

1. [主要证据](figures/01_最终策略主要证据.pdf)
2. [资源迁移与保守切换](figures/02_资源迁移与保守切换.pdf)
3. [行动价值与因果实例](figures/03_行动价值与因果实例.pdf)
4. [搜索效率与全部可选模块](figures/04_搜索效率与可选模块.pdf)
5. [可靠性、容忍度与运行时](figures/05_可靠性容忍度与开销.pdf)
6. [缺失时长与示例容忍度](figures/06_缺失时长与容忍度.pdf)

最终静态图及论文新增页面经过视觉检查；HTML核对了离线脚本和JavaScript语法，未声称完成浏览器运行测试。图04/05位于论文附录F，主体按研究逻辑组织，不把全部探索日志搬入正文。

## 运行与复现

项目根目录执行：

```powershell
python 第二问/完成研究/scripts/run_completion.py --stage verify
python 第二问/完成研究/scripts/run_completion.py --stage data
python 第二问/完成研究/scripts/run_completion.py --stage fit
python 第二问/完成研究/scripts/check_models.py
python 第二问/完成研究/scripts/run_completion.py --stage search
python 第二问/完成研究/scripts/finish_training.py --stage iteration
python 第二问/完成研究/scripts/finish_training.py --stage metrics
python 第二问/完成研究/scripts/finish_training.py --stage freeze
python 第二问/完成研究/scripts/evaluate_final.py
python 第二问/完成研究/scripts/postprocess.py
python 第二问/完成研究/scripts/condition_diagnostics.py
python 第二问/完成研究/scripts/publish_results.py
python 第二问/完成研究/scripts/write_deliverables.py
python 论文写作准备/第一二问_中文完成稿_v1/build.py
python 第二问/完成研究/scripts/audit_and_package.py --stage audit
```

PDF渲染检查脚本 `render_manuscript.py` 使用本机随附的含 pypdf/Pillow 的 Python 及 Poppler；数值实验依赖见 `requirements.txt`。中文图使用微软雅黑，论文使用 XeLaTeX 和官方类。原生 C 编译路径在 `value_common.py`，当前机器 LLVM/MinGW 已验证；其他机器需调整路径。现有工作区内已保留 Windows x64 DLL。

复现依赖原项目的第一问、第二问第一轮及处理后数据，路径不移动。训练银行 `.pkl` 为可再生缓存，不放入交付包。重跑会更新本轮结果，需复现历史交付时先留存 ZIP。

## 已通过的关键检查与边界

新版18组独立行动枚举、9组第一问接口配对核对、36组未来替换、1280组跨语言模型输出均通过。保留环境63组纯状态接口与回放一致，156990个已审计事件无预算或提前使用违规。部署前瞻改为完整窗口是已证明的行为等价简化，见 `资料/最终部署的等价简化.md`。

主比较只使用合格参考，坏坐标不计真值。等待时间汇总指在途物理返回时间，实际首次评分使用可晚于到达，详见事件日志。经验路径膨胀不是严格95%或连续时间/物理安全保证。示例容忍度不是业务容差，中等容忍度在验证超限约9.5%，不可隐去。

官方 `missing_observation_experiments.md` 仍未找到，数值条件标为本地共同场景。最终接口当前支持窗口≤2秒、预算≤4、延迟≤0.2秒、0.1秒名义检查点；未知组合在该实现范围内退回协方差DP。第一问仍描述手部记录，不是商品或机器人真值。

## 衔接第三问

本问的固定100 ms再观测不能替代第三问的前缀披露规则。第三问按0.2/0.6/1.0秒累计前缀、1秒场景复核时间和对应成本另建时长/调度模型。可复用的是因果信息、资源约束与行动价值的分析方法。当前交付完成第二问，不冒称全篇比赛论文已经可提交。
