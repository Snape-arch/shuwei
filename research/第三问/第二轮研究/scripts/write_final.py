from analyze_round import *
import shutil,platform,importlib.metadata
NAMES={'rolling16':'滚动16','rolling32':'滚动32','rolling64':'滚动64','prior64':'族先验滚动','mean64':'条件均值续行','static64':'同首行动固定顺序','static_compute':'固定顺序增加初始计算','old_screen64':'原筛查VOI','all_voi64':'原全候选VOI','boundary1':'边界单步复核','option2':'两级信息期权','direct2':'直接价值回归','residual2':'价值残差校准','conservative2':'保守价值校准','adaptive_base':'自适应无复核滚动','adaptive2':'自适应复核组合','random_review64':'随机复核','variance_review64':'最大方差复核','fixed_review64':'固定复核','CP_mean64':'均值CP-SAT'}
def number(x):return f'{x:.3f}'
def main():
    f=load();summary=f.groupby(['role','method'])[METRICS].mean();con=read(RESULT/'conclusion_summary.json');pick=con['selected'];audit=read(RESULT/'final_integrity_audit_v2.json');cf=read(RESULT/'counterfactual_summary.json');fit=read(RESULT/'calibration_fit.json');V=summary.loc['validation'];T=summary.loc['new_seed_audit'];effects=pd.read_csv(RESULT/'paired_seed_block_effects_v2.csv');P=read(ROUND/'实验协议_v2.json')
    def effect(method,base,role='new_seed_audit'):
        return effects[(effects.role==role)&(effects.method==method)&(effects.base==base)&(effects.case_id=='all')&(effects.metric=='weighted_on_time_rate')].iloc[0]
    ed=effect(pick,'rolling64');cp=effect(pick,'CP_mean64');r=con['results']['new_seed_audit'];cv=con['results']['validation']
    table=['|方案|验证按时率/%|补充评价按时率/%|验证费用|验证复核次数|','|---|---:|---:|---:|---:|']
    order=['CP_mean64','static64','static_compute','mean64','prior64','rolling16','rolling32','rolling64','old_screen64','all_voi64','boundary1','option2','direct2','residual2','conservative2','adaptive_base','adaptive2','fixed_review64','random_review64','variance_review64']
    for k in order:table.append(f'|{NAMES[k]}|{100*V.loc[k,"weighted_on_time_rate"]:.3f}|'+(f'{100*T.loc[k,"weighted_on_time_rate"]:.3f}' if k in T.index else '验证否决，未追加')+f'|{V.loc[k,"cost"]:.3f}|{V.loc[k,"observations"]:.3f}|')
    report=f'''# 第三问第二轮结论与最终取舍

## 最终方案

采用**{NAMES[pick]}**：三级前缀收缩联合时长模型、最小预留0.2秒、合法信息下的事件驱动随机滚动调度、16/32/64共同情景自适应分配。最终策略不主动购买额外前缀。固定64粒子保留为可替换的简单强基线。

验证按时率{100*cv['selected_rate']:.3f}%；预先登记的新任务分配评价为{100*r['selected_rate']:.3f}%。相对固定64粒子的补充评价差为{100*ed.difference:+.3f}个百分点，30种子整组重抽样区间[{100*ed.lo:+.3f}, {100*ed.hi:+.3f}]个百分点。相对均值CP-SAT为{100*cp.difference:+.3f}个百分点，区间[{100*cp.lo:+.3f}, {100*cp.hi:+.3f}]。

验证和补充评价分别减少{100*cv['work_reduction_fraction']:.1f}%与{100*r['work_reduction_fraction']:.1f}%的动作-情景评价。补充评价的总策略时间变化为{100*r['runtime_reduction_fraction']:+.1f}%（正数为缩短）；评价次数下降与运行时间变化分别报告，不推定等比例加速。

## 全部比较

验证为20方案各450条，补充评价为冻结前确定的12方案各450条，正式新增比较共{audit['trials']}条、{audit['events']}个动作。每方案每角色都是三场景、五官方映射、30配对种子。另有668条训练校准标签、531条验证反事实分支和450条被归档的工程比较，不并入正式策略总数。

{chr(10).join(table)}

## 如何理解这些结果

1. **随机时长传播有实证价值。** 同一候选和续行基座下，64粒子方案的验证按时率为{100*V.loc['rolling64','weighted_on_time_rate']:.3f}%，条件均值对照为{100*V.loc['mean64','weighted_on_time_rate']:.3f}%。不能把这一差异全部归因于某个尾部分布参数，但它支持保留概率情景而非只用一个时长点值。
2. **执行后的重规划比一次性增加初始搜索更有效。** 相同首行动评价后固定后续顺序，验证按时率为{100*V.loc['static64','weighted_on_time_rate']:.3f}%；增加初始计算后为{100*V.loc['static_compute','weighted_on_time_rate']:.3f}%，仍低于滚动方案。两条策略后续访问的状态不同，实际计算数也不同，因此不把它写成完全同计算量的单因素因果估计。
3. **更多前缀不是无价值，而是增量收益难以稳定迁移。** 训练环境交叉预测中较长前缀能改善概率损失；验证环境的MAE和CRPS没有同时单调改善。L族只有2个环境、10个区间，参数化未来摘要与真实摘要也可能失配。不能将这些现象改写为理论上额外信息无用。
4. **边界筛查减少候选，但并不安全。** 90个预定验证状态的531条全候选分支中，实际按时收益为正的比例{100*cf['actual_positive_fraction']:.1f}%；{cf['screen_miss_positive_states']}个状态漏掉了实际收益更高的候选。此处是固定64粒子合法续行的离线诊断，不是对所有可能状态的总体概率估计。
5. **两级期权修正了单步近似的结构，却未改善最终任务表现。** 验证按时率由边界单步的{100*V.loc['boundary1','weighted_on_time_rate']:.3f}%变为两级的{100*V.loc['option2','weighted_on_time_rate']:.3f}%，两者仍低于无复核基座。两级树的分支预测MSE为{cf['raw_two_mse']:.6f}，单步为{cf['raw_one_mse']:.6f}，降低幅度很小。有限外层分支、时长模型误差与复核机会成本共同限制了效果；没有分别识别各因素的因果贡献。
6. **价值校准改善原始估计，但还不值得购买信息。** 残差校准折外MSE为{fit['models'][1]['mse']:.6f}，原始为{fit['models'][1]['raw_mse']:.6f}，而恒零收益预测为{fit['models'][1]['zero_mse']:.6f}。校准并未超过恒零对照；保守策略的验证按时率{100*V.loc['conservative2','weighted_on_time_rate']:.3f}%，复核{V.loc['conservative2','observations']:.3f}次且计算开销增加。因此直接、残差及保守校准均不进入最终主模型。
7. **自适应分配的贡献是减少无须继续精算的动作。** 它与固定64粒子使用同一组根情景，逐级追加仍难区分的候选。所用标准误门槛是经验准则，未建立安全淘汰或全局最优性定理。

## 最终创新表述

- 针对官方预留机制证明条件弱支配，约简连续预留变量，并保留超预留风险作为单独指标。
- 将合法披露、随机时长与真实完成反馈嵌入事件驱动首行动规划；在共同情景下自适应分配计算，量化近优表现与计算工作量的取舍。
- 用全候选合法反事实和训练环境折外价值校准，说明“预测信息、行动改变、付费净收益”之间的断点；不再把未通过验收的复核模型包装成主贡献。

这些是面向赛题的机制分析、组合建模与实验贡献，不声称首次发明滚动调度、SAA、信息价值或自适应采样。

## 数据角色与统计限制

模型与策略于补充评价前冻结，选择只使用训练和验证。新种子2026112100-2026112129仍从第一轮已查看的4个测试环境抽取，因此仅检验新任务分配，不是新环境盲测，也不是官方最终测评。较差的验证候选未追加补充评价，表中明确留空，未伪造分数。

所有比较复用343个真实源区间，不能将{audit['trials']}条仿真看成同样数量的独立真实操作。种子块区间对应固定源池的抽样不确定性，不覆盖未知环境分布。

## 正确性与追溯

全部共同指标由独立审计从任务表、官方源池顺序、Python抽样序列和事件日志重建。每个决策时刻的摘要还按实际合法等级与对应模型的前缀缓存逐项核对。违规数为{audit['invalid_actions']}。第一轮冻结文件保持原哈希；原始64粒子、筛查VOI及全候选VOI的450条验证结果逐条一致性检查通过。

原审计草稿已冻结保存；最终独立核算使用`audit_final.py`，将完成时刻数组明确声明为浮点型，避免整数截断。此修正只涉及审计器，未改动策略或回放结果。
'''
    (ROUND/'报告/第二轮_最终实验结论与模型取舍.md').write_text(report,encoding='utf-8')
    env=dict(python=platform.python_version(),platform=platform.platform(),packages={n:importlib.metadata.version(n) for n in ['numpy','pandas','scipy','scikit-learn','pyarrow','matplotlib']},ortools='9.15.6755',base_source='第一版研究/scripts',native_backend='第一版研究/build/q3_native.dll',policy_workers=4,cp_benchmark_workers=2)
    save(ROUND/'environment.json',env);shutil.copy2(FIRST/'requirements.txt',ROUND/'requirements.txt')
    (ROUND/'README.md').write_text(f'''# 第三问最终研究交付：第二轮

最终建议：**{NAMES[pick]}**，固定64粒子为替代强基线。验证{100*cv['selected_rate']:.3f}%，新增任务分配评价{100*r['selected_rate']:.3f}%；最终选择在新增评价前冻结。

- [最终结论与完整对照](报告/第二轮_最终实验结论与模型取舍.md)
- [建模完善与评价口径](报告/第二轮_建模完善与实验口径.md)
- [数学论证及边界](报告/第三问_最终数学论证.md)
- [第六章中文终稿](报告/第六章_中文终稿.md)
- [LaTeX章节与预览](论文/第三问_中文章节预览.pdf)
- [最终模型与冻结文件](results/final_policy_v2.json)、[冻结清单](results/policy_freeze_v2.json)
- [全部指标与种子块区间](results/overall_summary.csv)、[配对区间](results/paired_seed_block_effects_v2.csv)
- [独立核算](results/final_integrity_audit_v2.json)
- [七组矢量图](figures/)

20方案完成验证，12个预先指定方案完成新增种子评价，共{audit['trials']}条正式比较、{audit['events']}个动作，违规为零。未追加测试的验证失败候选已明确标出。全部逐次结果和逐事件日志保存在`results/runs_validation/`和`results/runs_new_seed_audit/`。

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
''',encoding='utf-8')
    print('FINAL REPORTS WRITTEN',flush=True)
if __name__=='__main__':main()
