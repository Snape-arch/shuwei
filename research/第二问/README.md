# 第二问：当前定稿入口

当前论文和搜索收尾资料见[收尾定稿](收尾定稿/README.md)：第五章5页，数学推导4页，搜索与实验补充2页；108条搜索复算、55点完整时域参数诊断和11组前瞻诊断已完成。原冻结策略保留，后续进入第三问与全篇合稿。

第二问完成版已冻结，代码、全部可选实验、原中文第五章、六组矢量图和交付包见 [完成研究入口](完成研究/README.md)。模型继续使用该冻结版本，论文使用上述收尾定稿；下文保留第一轮历史状态与取舍。

---

# 第一轮历史记录

更新：2026-11-21。**第一轮实验已完成，最终策略尚未确认。** 第一问冻结模型、三轮实验与中文论文保持不变，原始提案与已有草案保留。

## 先读哪些文件

1. [第一轮评估与实验结论](报告/第一轮_建模评估与实验结论.md)：结果、失败点、增强项取舍、写作逻辑与下一轮路线。
2. [第一轮模型推导](建模说明_第一轮.md)：延迟更新、有限行动树、未来速度期望矩、质量项与经验区域的条件。
3. [方案评估与执行决策](方案评估与执行决策.md)：实验前对收到方案的取舍；[收到版](资料/整体建模方案_收到版.md)为原始研究提案。
4. [交互总览](figures/交互式结果总览.html)：离线打开，悬停查看环境、误差与请求数，通过图例切换曲线。
5. [执行协议](配置/回放实验协议_v1.json)：本地共同条件；[训练修订](配置/训练阶段实现修订说明.md)解释验证/测试前的稀疏质量列尺度修正。

## 本轮结论

完成 8 种策略、7 组预算/延迟/窗口条件。主场景 1 秒窗口、2 次预算、100 ms 延迟，合格单手窗口分别为校准 841、验证 413、旧测试 772；自然降质另列。另有保持最近状态、无请求 CV 的预测器消融。

有限预算/延迟规划值得保留；协方差规划旧测试主场景均方误差相对定期请求下降约 9.18%。验证集均方误差最低的是单次前瞻，平均距离误差最低的是经验风险规划，因此没有用旧测试回选“唯一最优”。单次前瞻在高预算敏感性中明显失效，质量项消融没有改变主场景行动，不能写成所有增强都成功。

Q1 区域须在主动策略回放下重新检查。经验路径校准提高覆盖时会扩大半径，不提供严格 95% 或物理安全保证。数值是记录参考归一化坐标，不能解释为米或商品定位精度。

## 图件与数据

|图|内容|
|---|---|
|[01 主要证据](figures/01_主要证据.png)|主场景误差、环境配对差异、费用曲线、路径覆盖|
|[02 因果实例](figures/02_因果回放实例.png)|中位数窗口的轨迹、误差及请求—返回时间线|
|[03 敏感性](figures/03_单因素敏感性.png)|分别改变预算、延迟和窗口|
|[04 校准与质量](figures/04_校准与自然质量.png)|覆盖与区域大小、质量差连续段、恢复诊断|
|[05 机理诊断](figures/05_机理与计算诊断.png)|误差增长、风险失配、计算开销|

每组均有同名 PDF/SVG/PNG，全部中文标注。`figures/data/`保存绘图数据，`figure_manifest.json`保存来源。静态图逐张检查过；交互 HTML 做了内嵌脚本与 JavaScript 语法检查，未声称完成浏览器运行测试。

主要结果均在 `results/`：

- `evaluation_windows.parquet`：窗口—策略—场景结果；117496 条不代表独立窗口数。
- `evaluation_summary.csv`、`training_cv_summary.csv`：主要汇总与训练环境外比较。
- `primary_traces.parquet`、`request_event_audit.csv`：主场景逐检查点及请求/采集/到达/首次使用日志。
- `paired_environment_effects.csv`、`source_summary.csv`：环境配对与来源差异。
- `replay_path_calibration.json`、`recalibration_summary.csv`：策略及场景的经验路径再校准。
- `quality_term_ablation.csv`、`quality_summary.csv`：质量直接消融与时序预测。
- `illustrative_tolerance_duration.csv`：训练尺度示例容忍度的经验预测持续时长，不是业务安全阈值。
- `final_integrity_audit.json`、`artifact_index.csv`：冻结文件、共同窗口、不变量与交付索引。

## 如何复现

在项目根目录运行（依赖见 `requirements.txt` 和 `results/dependency_versions.json`）：

```powershell
python 第二问/scripts/run_experiments.py --stage verify
python 第二问/scripts/check_planner.py
python 第二问/scripts/run_experiments.py --stage train
python 第二问/scripts/run_experiments.py --stage evaluate
python 第二问/scripts/diagnostics.py
python 第二问/scripts/analyze_and_plot.py
python 第二问/scripts/final_audit.py
```

本机已有核心科学计算库，Plotly 7.1.0 安装在 `第二问/.deps`。新机器可在虚拟环境安装 `requirements.txt`。中文图使用 Windows 微软雅黑。原生 C 编译依赖本机 LLVM/MinGW，路径在 `scripts/q2_common.py` 的 `backend()`；换机器需配置这些路径。Q2 还依赖未移动的 Q1 脚本、冻结参数及 `C题数据处理/processed`。

审计：第一问接口 60 点均值/方差等价、72 组时延预算、24 组规划独立枚举、12 组自适应隐藏未来替换均通过。`q2_native.c` 输出数组第 11 列是未使用的 VOI 占位列，不是实测信息价值；本轮未导出逐时 VOI 数值曲线。

`接口与实施待办.md`及`配置/回放实验协议_草案_v0_1.json`是本轮前的历史准备稿，以本入口和 v1 协议为准。`missing_observation_experiments.md`仍未找到，官方附件补齐后需先核对再版本化重跑。当前第一问封存包是历史快照，不包含这次新增的第二问成果。

## 后续优先级

核对官方回放附件 → 预先固定最终指标与策略选择规则 → 检查高预算、零延迟及大误差失效窗口 → 在训练环境研究“请求收益差/时刻排序”，做环境外策略验证 → 再决定质量扩展和论文第五章。先不引入 BO 或复杂强化学习。
