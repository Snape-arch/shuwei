"""Write the first-version conclusions from audited tables, not hand-entered scores."""
from summarize_results import *
from publish_results import NAME
import json
REPORT=BASE/'报告';REPORT.mkdir(exist_ok=True)
def table(headers,rows):return '\n'.join(['|'+'|'.join(headers)+'|','|'+'|'.join(['---']*len(headers))+'|']+['|'+'|'.join(map(str,r))+'|' for r in rows])
def main():
    audit=read(OUT/'final_integrity_audit.json');assert audit['passed'];f=load();o=f.groupby(['role','method']).mean(numeric_only=True);final=read(OUT/'final_policy.json')['selected'];rec=read(OUT/'budget_aligned_recommendation.json')['recommended'];ds=pd.read_csv(OUT/'duration_summary_all.csv');selected=read(OUT/'duration_selection.json')['selected'];pairs=pd.read_csv(OUT/'paired_seed_block_effects.csv');cf=pd.read_csv(OUT/'actual_review_counterfactuals.csv');coupling=pd.concat([pd.read_csv(OUT/f'reservation_coupling_{r}.csv') for r in ['validation','test']]);support=pd.read_csv(OUT/'training_family_support.csv');nom=pd.read_csv(OUT/'nominal_case_summary.csv')
    methods=['EDD','SPT','weighted_rule','CP_mean_rolling','SAA_static','SAA_rolling','SAA_rolling_M64','VOI_all_M64',final,'prior_rolling','reserve_mean','reserve_q90'];rows=[]
    for n in methods:
        a=o.loc[('validation',n)];b=o.loc[('test',n)];rows.append([NAME.get(n,n),f'{100*a.weighted_on_time_rate:.3f}',f'{100*b.weighted_on_time_rate:.3f}',f'{a.observations:.3f}',f'{b.observations:.3f}',f'{b.cost:.3f}'])
    primary=table(['策略','验证按时率%','自定义测试按时率%','验证复核次数','测试复核次数','测试成本'],rows)
    def effect(method,base,role):return pairs[(pairs.method==method)&(pairs.base==base)&(pairs.role==role)&(pairs.case_id=='all')].iloc[0]
    e=effect('SAA_rolling_M64','CP_mean_rolling','test');v=effect(final,'SAA_rolling_M64','validation');t=effect(final,'SAA_rolling_M64','test')
    screen_reduction={role:100*(1-o.loc[(role,final),'review_evaluated']/o.loc[(role,'VOI_all_M64'),'review_evaluated']) for role in ['validation','test']}
    drows=[]
    for role in ['validation','test']:
        for _,r in ds[(ds.role==role)&(ds.model==selected)].sort_values('prefix_s').iterrows():drows.append([role,f'{r.prefix_s:g}',f'{r.ae:.3f}',f'{r.rmse:.3f}',f'{r.crps:.3f}',f'{100*r.covered:.2f}',f'{r.width:.3f}'])
    duration=table(['划分','前缀s','MAE s','RMSE s','CRPS s','90%区间覆盖%','宽度s'],drows)
    nominalrows=[]
    for role in ['validation','test']:
        for case in ['S1','S2','S3']:
            r=nom[(nom.role==role)&(nom.method==rec)&(nom.case_id==case)].iloc[0];nominalrows.append([role,case,f'{100*r.weighted_on_time_rate:.2f}',f'{100*r.weighted_completion_rate:.2f}',f'{r.cost:.3f}',f'{r.observed_overrun_s:.3f}',f'{r.reserved_idle_s:.3f}'])
    nominaltable=table(['划分','场景','按时%','完成%','成本','超预留s','闲置s'],nominalrows)
    risks=nom[(nom.method=='reserve_q90')&~nom.nominal_service_threshold_0p50.astype(bool)]
    risktext='；'.join(f'{r.role}/{r.case_id}={100*r.weighted_on_time_rate:.2f}%' for _,r in risks.iterrows()) or '所有名义场景均达到0.50'
    cps=pd.read_csv(OUT/'solver_budget_diagnostics.csv');cpstat=f[f.method=='CP_mean_rolling'][['cp_calls','cp_optimal','cp_unknown']].sum();cfs=cf.groupby('role').agg(n=('seed','size'),predicted=('predicted_net_rate','mean'),actual=('actual_rate_difference','mean'),cost=('actual_cost_difference','mean'))
    blocks=['# 第三问第一版：实验结论与模型取舍\n',
    '## 1. 结论与模型建议\n',
    '第一版支持以**条件时长模型、最小预留和事件驱动的随机滚动调度**作为主基座。对齐64粒子后，无复核滚动在验证和自定义留出测试上的按时率分别为'+f"{100*o.loc[('validation',rec),'weighted_on_time_rate']:.3f}%和{100*o.loc[('test',rec),'weighted_on_time_rate']:.3f}%。筛查VOI对应{100*o.loc[('validation',final),'weighted_on_time_rate']:.3f}%和{100*o.loc[('test',final),'weighted_on_time_rate']:.3f}%，复核没有增加总体按时完成收益。\n",
    '首轮27组设置在测试前冻结的候选为`'+final+'`；哈希和测试成绩保留原样。随后补齐固定16/64粒子的无复核及64粒子的全候选VOI对照。预算对齐后的简约建议为`'+rec+'`，依据补充验证结果及原0.005近优规则产生，不根据测试集上的赢家回选。补充对照与首轮冻结记录分开保存。\n',
    '## 2. 实施前对原方案作出的修正\n',
    '- 找到完整的官方`Problem_3_Requirements.pdf`，据其实现接收、返回、等待、删失及全部计分规则。\n- 取消前缀近邻匹配查表，改为参数化的三级摘要—时长联合分布；策略不取得源ID、区间终点或公共试验种子。\n- 把CP-SAT定位为给定均值下的确定性强对照；随机滚动方法采用共享情景和同一合法续行，不让每条情景分别读取真时长求先知排程。\n- 主目标优先按时完成，因此先利用预留弱支配关系采用0.2秒；均值和高分位预留另做风险对照。\n- 原包没有额外官方测试种子。经用户授权，在读取测试前缀前固定2026111800—2026111829，称为自定义留出测试。\n',
    '## 3. 时长模型与分级信息\n',
    '训练、验证、测试片段为246/35/62个，环境为16/4/4个。所有343个合格片段保留，较差观测也进入前缀特征。12个候选经过四折环境交叉验证，并按验证CRPS选择联合模型。当前为每级6维摘要的收缩联合模型，不额外加入衰减状态拟合特征；后者在相同维度下的收益处于1%近优范围内。\n',duration+'\n',
    'Ridge在1秒前缀上的验证MAE较低，但它是单级条件回归对照，没有被配上相互独立的未来前缀来虚构联合复核世界。联合模型的更长前缀没有带来单调的实测误差下降；90%区间较宽，说明短前缀对完整语义区间时长的识别仍有限。\n',
    '## 4. 全部主比较\n',
    '下表对三场景和五映射等权平均，每个策略每个划分450次。完整30组设置和全部公共指标见`results/overall_method_summary.csv`及逐次表。其中`no_state_rolling`与主32粒子滚动相同，因为时长选型本身已去掉衰减状态特征；该标签用于配置核对，不视作新的独立算法。\n',primary+'\n',
    f"64粒子无复核滚动相对均值CP-SAT的留出测试差为{100*e.mean_difference:.3f}个百分点，30种子成组重采样区间为[{100*e.lo:.3f}, {100*e.hi:.3f}]。相对静态SAA的留出差为{100*(o.loc[('test',rec),'weighted_on_time_rate']-o.loc[('test','SAA_static'),'weighted_on_time_rate']):.3f}个百分点。改善主要来自基于已返回信息的事件驱动重排及不确定性下的首动作比较。\n",
    '## 5. 信息价值、筛查与公平预算\n',
    f"筛查VOI减无复核64粒子的差，在验证为{100*v.mean_difference:.3f}个百分点，区间[{100*v.lo:.3f},{100*v.hi:.3f}]；留出测试为{100*t.mean_difference:.3f}个百分点，区间[{100*t.lo:.3f},{100*t.hi:.3f}]。两区间均含零。\n",
    f"筛查相对全候选64粒子减少精算复核候选{screen_reduction['validation']:.1f}%（验证）和{screen_reduction['test']:.1f}%（测试），平均按时表现接近。这个贡献是减少重复计算，不能把相对32粒子的改善全部归因于信息价值。\n",
    '去门槛会增加复核次数；只复核一级、去掉关键性和去掉边界并未改变主结论。M从16增加到64改善了行动评价；k从1增加到5没有形成相应的总体收益。完整设置见结构消融图及逐次数据。\n',
    '实际分支对照按固定案例和种子顺序取每个划分的前12个复核状态，首动作分别为立即复核和最佳非复核替代，之后均运行原冻结策略。\n',
    table(['划分','状态数','模型净收益均值pp','实际配对差均值pp','额外成本均值'],[[role,int(r.n),f'{100*r.predicted:.3f}',f'{100*r.actual:.3f}',f'{r.cost:.3f}'] for role,r in cfs.iterrows()])+'\n',
    '这些状态中既有改善也有退化，且多数复核不改变最终按时权重。它们解释模型估值与记录回放的偏差，不能替代完整450次策略评分。\n',
    '## 6. 预留、风险和名义服务门槛\n',nominaltable+'\n',
    f"在{len(coupling)}条均值/高分位预留轨迹中，将预留改为0.2秒并用等待复现原时刻，按时权重均保持相同；节省费用均值为{coupling.saved_cost.mean():.3f}，逐条等于0.1乘预留缩短总量。额外等待后的最大动作数为{int(coupling.total_actions.max())}，低于200。\n",
    '直接运行均值/90%预留时，策略会因费用、占用和接收条件改变而选择不同任务，因此不能把它们逐试验都视为同一顺序的支配核验。高分位预留降低超预留，却增加闲置并减少服务。\n',
    '90%预留的名义0.50门槛未达条件：'+risktext+'。这是该策略在共同条件下的结果，不是原数学问题不可行的证明。\n',
    '## 7. 迁移与模型边界\n',
    f"族先验滚动的留出按时率为{100*o.loc[('test','prior_rolling'),'weighted_on_time_rate']:.3f}%，高于条件模型64粒子滚动{100*(o.loc[('test','prior_rolling'),'weighted_on_time_rate']-o.loc[('test',rec),'weighted_on_time_rate']):.3f}个百分点；验证上则相反。因此，加入前缀特征的预测收益没有完整迁移到另一组环境。主结论应强调滚动规划和资源约束，而非宣称时长回归或复核全面占优。\n",
    '第一版将未来复核压缩为一次付费动作，之后依靠真实事件重规划；它没有提前计算连续两级购买的完整期权价值。有限源池、族样本不平衡、摘要高斯近似及固定启发式续行共同限制信息价值的准确性。\n',
    '官方划分按环境分组，操作者可能跨环境。27000次比较重复使用343个源区间的抽样池，因此统计单位是共同机制下的种子块，不是27000个相互独立的真实机器人任务。\n',
    '## 8. 数值与可复现检查\n',
    f"全部{audit['trials']}次试验、{audit['events']}个动作已按独立公式重新核算，违规数为0。核算覆盖释放、前置、预算、移动、预留、延迟、删失、未完成计分及来源分配。三个等级上的12组隐藏未来替换检查均通过。\n",
    f"另完成{len(cps)}个公开状态求解预算对照、40000次条件后验抽样核验，以及1800条预留轨迹的耦合复现。CP-SAT主对照共调用{int(cpstat.cp_calls)}次，其中{int(cpstat.cp_optimal)}次返回OPTIMAL，{int(cpstat.cp_unknown)}次UNKNOWN；其余为有限预算下的可行解。\n",
    '运行时间计当前摘要到动作输出，不包含原始前缀抽取、离线训练及图表生成；试验以多个独立数值进程运行，不将本机耗时解释为机器人端到端时延。第一、二问的冻结模型和结果哈希均保持不变。\n',
    '## 9. 后续最有价值的独立升级方向\n',
    '优先改进“模拟复核价值到真实记录分支收益”的校准，而不是继续堆叠搜索器。可在训练环境中生成合法状态的配对执行分支，学习净价值残差，并按环境留出验证；其次研究能保留时长相关信号的监督摘要，以及首级复核对第二级购买机会的影响。新路线须另立实验，不写入本版已实现贡献。\n',
    '## 10. 文件与图件\n',
    '数学依据见`第三问_数学推导.md`，初版设计见`第一版_建模逻辑与实验设计.md`。七组静态图均提供PDF/SVG/PNG及源数据，逐种子数据、过程日志、冻结文件和程序保留在各子目录。官方依据为本地`Problem_3_Requirements.pdf`；CP-SAT实现参考[官方单机设置/释放/截止示例](https://github.com/google/or-tools/blob/stable/examples/python/single_machine_scheduling_with_setup_release_due_dates_sat.py)。\n']
    (REPORT/'第一版_实验结论与模型取舍.md').write_text('\n'.join(blocks),encoding='utf-8')
    # A concise, editable initial chapter; project-status language stays above.
    chapter=r'''# 第六章 问题三：分级信息下的作业时长与滚动调度

## 6.1 问题分析与求解思路

任务顺序依赖服务时长，而系统在释放时只获得原始片段的0.2秒前缀。付费复核可以扩展可见信息，却同时占用执行设备、时间和成本。因此，调度和信息购买需要在同一资源账本下比较。本文先建立前缀条件时长分布，再在事件发生后重新评价执行、复核、等待与停止动作。

## 6.2 分级前缀的条件时长模型

从每级合法前缀提取双手运动、姿态、头部与质量摘要。以训练得到的变换形成三级潜在摘要，联合建模$(Z_0,Z_1,Z_2,\log D)$，并限制$D\ge1.2$。高斯条件公式与截断矩给出时长分布；服务时长按$p=\alpha D+\beta$传播。训练、验证、测试环境严格分组，不使用源标识或前缀匹配检索时长。

## 6.3 资源约束与预留约简

执行从当前区域移动后开始，$s_i=t+D_{zi}+0.5$，接收要求释放和前置满足、成本不超限及$s_i+b_i\le H$。接收时只使用预留，实际$p_i$在执行后反馈。完成时刻为$s_i+p_i$，设备释放为$s_i+\max(p_i,b_i)$。

在按时完成与费用偏好下，减小预留同时降低占用、费用并放宽接收条件。借助合法等待可复现较长预留的后续安排，因此主线取$b_i=0.2$；超预留和预留闲置仍独立评价。较高分位预留作为容量风险对照。

## 6.4 情景评价与事件驱动重排

在当前合法信息下抽取一组共同情景，对所有候选首动作比较后续收益。模拟策略只在执行或复核返回后更新相应信息，不读取模拟世界尚未披露的时长。每次仅落实首动作，随后依据新前缀、完成反馈和剩余资源重排。

主目标是期望加权按时完成率，相同时依次比较完成权重、拖期和成本：

$$R_{\rm on}=\frac{\sum_iw_i\mathbf1\{i\text{完成且}~C_i\le d_i\}}{\sum_iw_i}.$$

未完成任务保留在分母；拖期计算以H作为其完成时刻。均值CP-SAT和静态SAA分别隔离约束优化与滚动反馈的作用。

## 6.5 复核的净调度价值

对当前复核候选i，与最佳非复核首动作共享情景，估计最终按时权重之差。复核分支先支付1秒和1单位成本，再获得下一级摘要；后续摘要与时长由同一条件联合分布生成。以配对差的标准误设置选择门槛，减少有限情景下的偶然复核。

筛查量综合时长波动、截止敏感性、前置后继权重和当前领先动作的间隔，只对少量候选精算。全候选、去边界、去关键性及不同k的对照分别检验这种约简。

## 6.6 实验设计

采用三个官方场景、五个规定映射及30个公共验证种子。原27组设置在留出测试前固定模型与规则；另补充同为16/64粒子的固定对照，区分模拟数量与复核的作用。额外30个种子按预先固定的独立编号用于自定义留出测试。30组设置共27000次试验，全部公共指标保留到逐次记录。

## 6.7 结果与模型取舍

'''+primary+'\n\n'+f"对齐64粒子后，无复核滚动相对均值CP-SAT的留出平均按时率提高{100*e.mean_difference:.2f}个百分点；筛查VOI相对同预算无复核方案的验证与测试差分别为{100*v.mean_difference:.3f}和{100*t.mean_difference:.3f}个百分点。筛查减少了复核候选计算，但总体收益主要来自滚动规划。\n\n"+r'''## 6.8 敏感性与本问结论

α增大会同时放大服务时长和波动，β增加则消耗每项任务的固定服务时间，五映射结果呈现截止与任务链引起的非线性变化。高分位预留降低超预留，却增加闲置和费用；本文以主目标和风险指标分别呈现这些取舍。

因此，第三问以条件时长和随机滚动调度为主基座，最小预留由规则结构约简得到；有价信息获取保留为单独检验的扩展。区间较宽、部分环境中的族先验优势及实际复核分支的正负差异，说明短前缀与完整语义时长之间仍存在明显建模误差。
'''
    (REPORT/'第六章_中文初稿.md').write_text(chapter,encoding='utf-8')
    readme=f'''# 第三问第一版研究交付

已完成30组策略设置、12个时长候选、三场景、五个官方映射、30个验证种子及30个自定义留出种子，共27000次正式比较和{audit['events']}个动作的独立核算。

先读[实验结论与模型取舍](报告/第一版_实验结论与模型取舍.md)，再看[第一版建模逻辑](第一版_建模逻辑与实验设计.md)和[数学推导](第三问_数学推导.md)。[第六章中文初稿](报告/第六章_中文初稿.md)为后续写作材料，尚未合入前两问的冻结论文。

模型主线建议为64粒子无复核滚动调度，最小预留0.2秒。原首轮冻结候选`{final}`的模型、规则和测试结果保留，预算对齐后的建议单列于`results/budget_aligned_recommendation.json`。源时长分布为三级前缀摘要的收缩联合模型，不进行片段查表。

验证与留出按时率：建议方案{100*o.loc[('validation',rec),'weighted_on_time_rate']:.2f}% / {100*o.loc[('test',rec),'weighted_on_time_rate']:.2f}%；均值CP-SAT {100*o.loc[('validation','CP_mean_rolling'),'weighted_on_time_rate']:.2f}% / {100*o.loc[('test','CP_mean_rolling'),'weighted_on_time_rate']:.2f}%。复核未显示额外总体改善，筛查的主要收益是降低候选精算量。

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
'''
    (BASE/'README.md').write_text(readme,encoding='utf-8')
    print('report and initial Chinese chapter written',flush=True)
if __name__=='__main__':main()
