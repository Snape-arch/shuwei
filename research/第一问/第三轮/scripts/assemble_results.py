"""Curate verified results without deleting previous experiments.

AI-assisted OpenAI Codex 2026-11-20. Numerical tables are generated from results.
"""
from pathlib import Path
import json,shutil
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from v3_common import ROOT,BASE,OUT,UP,FIG,save_json,sha

PACK=BASE.parent/'定稿包';TABLE=PACK/'表格';PFIG=PACK/'图件'
for p in [PACK,TABLE,PFIG]:p.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'savefig.dpi':180,'pdf.fonttype':42,'ps.fonttype':42})
COLORS=['#235789','#D67930','#258B75','#8D588E']


def md(d):
    ff=d.copy()
    for c in ff.select_dtypes(include='number').columns:ff[c]=ff[c].map(lambda x:f'{x:.4f}')
    return '| '+' | '.join(ff.columns)+' |\n| '+' | '.join(['---']*len(ff.columns))+' |\n'+'\n'.join('| '+' | '.join(map(str,row))+' |' for row in ff.to_numpy())


def figure(name):
    plt.savefig(FIG/f'{name}.png',bbox_inches='tight');plt.savefig(FIG/f'{name}.pdf',bbox_inches='tight');plt.close()
    for ext in ['png','pdf']:shutil.copy2(FIG/f'{name}.{ext}',PFIG/f'{name}.{ext}')


def main():
    overall={r:pd.read_csv(OUT/f'{r}_by_horizon.csv') for r in ['nested_CV','validation','reused_test']}
    rows=[]
    for role,d in overall.items():
        a=d[d.horizon_s.isin([.2,.5,1])].groupby('method')[['distance_normalized','nll','covered95','radius95']].mean().reset_index()
        a.insert(0,'role',role);rows.append(a)
    combined=pd.concat(rows,ignore_index=True);combined.to_csv(TABLE/'第三轮_主时距汇总.csv',index=False,encoding='utf-8-sig')
    selection=pd.read_csv(OUT/'CV_candidate_acceptance.csv');decision=json.loads((OUT/'final_decision.json').read_text(encoding='utf-8'))
    phase=pd.read_csv(UP/'results/phase_comparison_J.csv');phase.to_csv(TABLE/'状态与均值模型_第二轮同预算.csv',index=False,encoding='utf-8-sig')
    # Paired, descriptive environment bootstrap: do not call it a selection-adjusted test.
    rng=np.random.default_rng(20261126);intervals=[]
    for role in overall:
        e=pd.read_csv(OUT/f'{role}_by_environment.csv');e=e[e.horizon_s.isin([.2,.5,1])]
        for metric in ['nll','distance_normalized']:
            g=e.groupby(['environment_id','method'])[metric].mean().unstack()
            for method in ['P1','P2_r0.1','P2_r1.0','P3_r0.1','P3_r1.0','M1_mean']:
                diff=(g.P0-g[method]).to_numpy();bs=diff[rng.integers(0,len(diff),(1000,len(diff)))].mean(axis=1)
                lo,hi=np.quantile(bs,[.025,.975]);intervals.append(dict(role=role,method=method,metric=metric,
                    paired_gain=float(diff.mean()),lower95=float(lo),upper95=float(hi),improved_environments=int((diff>0).sum()),environments=len(diff)))
    intervals=pd.DataFrame(intervals);intervals.to_csv(TABLE/'环境配对差值_描述性区间.csv',index=False,encoding='utf-8-sig')
    for f in ['CV_candidate_acceptance.csv','final_decision.json','path_summary.csv','path_by_source.csv','path_by_environment.csv',
        'sensitivity_parameters_summary.csv','sensitivity_parameters_by_horizon.csv','sensitivity_region_levels.csv',
        'sensitivity_leave_one_environment.csv','final_parameter_intervals.csv','OOF_direction_by_environment.csv',
        'OOF_conditional_mean_and_scale.csv','final_verification.json','head_verification.json','path_qualification_counts.csv']:
        shutil.copy2(OUT/f,TABLE/f)
    shutil.copy2(UP/'results/quality_revalidation.csv',TABLE/'观测可靠性_质量转移.csv')
    for role,d in overall.items():d.to_csv(TABLE/f'{role}_逐时距.csv',index=False,encoding='utf-8-sig')
    # State and mean model evidence.
    fig,ax=plt.subplots(figsize=(8,3.8));names=['RW3','CV6','CA9','Damped6','Conditional','AR2'];p=phase.set_index('method').loc[names]
    x=np.arange(len(names));w=.24
    for j,(field,label) in enumerate([('inner_CV_J','Environment CV'),('validation_J','Validation'),('reused_test_J','Reused test (exploratory)')]):
        ax.bar(x+(j-1)*w,p[field],w,color=COLORS[j],label=label)
    ax.set_xticks(x,names);ax.set_ylabel('Normalized MDE, mean of 0.2 / 0.5 / 1 s');ax.legend(frameon=False,fontsize=9);ax.grid(axis='y',alpha=.15)
    figure('01_state_mean_comparison')
    # Probability improvements are separate from unchanged MDE.
    names=['P_time','P1','P2_r0.1','P2_r1.0','P3_r0.1','P3_r1.0'];fig,axs=plt.subplots(1,2,figsize=(10,3.7));x=np.arange(len(names))
    for j,role in enumerate(['nested_CV','validation']):
        d=combined[combined.role==role].set_index('method');gain=d.loc['P0','nll']-d.loc[names,'nll']
        axs[0].bar(x+(j-.5)*.36,gain,.36,label='Nested CV' if j==0 else 'Validation',color=COLORS[j])
        axs[1].plot(x,d.loc[names,'radius95']/d.loc['P0','radius95'],'o-',label='Nested CV' if j==0 else 'Validation',color=COLORS[j])
    for ax in axs:ax.set_xticks(x,['Time','Dir','Hist 0.1','Hist 1','Both 0.1','Both 1'],rotation=25);ax.grid(axis='y',alpha=.15)
    axs[0].set_ylabel('NLL gain over P0 (nats)');axs[0].axhline(0,color='black',lw=.6);axs[0].legend(frameon=False)
    axs[1].set_ylabel('Mean 95% equivalent radius / P0');axs[1].axhline(1.1,ls='--',color='firebrick',label='Acceptance limit');axs[1].legend(frameon=False)
    figure('02_probability_tradeoff')
    # Local sensitivity, with no retuning of q/r or replacement selection.
    d=pd.read_csv(OUT/'sensitivity_parameters_summary.csv');fig,ax=plt.subplots(figsize=(8,3.8));names=['gamma3','gamma5','q_half','q_double','r_half','r_double'];x=np.arange(len(names))
    for j,role in enumerate(['OOF','validation']):
        g=d[d.role==role].set_index('method').loc[names];ax.barh(x+(j-.5)*.35,g.relative_J_change_percent,.35,color=COLORS[j],label=role)
    ax.set_yticks(x,['gamma = 3','gamma = 5','q x 0.5','q x 2','r x 0.5','r x 2']);ax.set_xlabel('Change in normalized MDE (%)');ax.axvline(0,color='black',lw=.7);ax.legend(frameon=False);ax.grid(axis='x',alpha=.15)
    figure('03_parameter_sensitivity')
    path=pd.read_csv(OUT/'path_summary.csv');p=path[path.method=='P0'].set_index('role').loc[['calibration','validation','reused_test']]
    fig,axs=plt.subplots(1,2,figsize=(9,3.6));x=np.arange(3)
    axs[0].bar(x-.18,p.joint_point95*100,.36,label='Point-calibrated regions',color=COLORS[0]);axs[0].bar(x+.18,p.joint_path95*100,.36,label='Path-expanded regions',color=COLORS[1]);axs[0].axhline(95,ls='--',color='gray');axs[0].set_ylim(70,100);axs[0].set_ylabel('All 10 checkpoints covered (%)');axs[0].legend(frameon=False,fontsize=8)
    axs[1].bar(x-.18,p.point_radius_mean,.36,color=COLORS[0]);axs[1].bar(x+.18,p.path_radius_mean,.36,color=COLORS[1]);axs[1].set_ylabel('Mean radius (locked normalized units)')
    for ax in axs:ax.set_xticks(x,['Calibration','Validation','Reused test*']);ax.grid(axis='y',alpha=.15)
    figure('04_path_risk')
    # Worst normalized checkpoint score is a failure illustration, not prevalence.
    d=pd.read_parquet(OUT/'path_checkpoints.parquet');d=d[(d.role=='validation')&(d.method=='P0')]
    worst=d.loc[d.relative_score95.idxmax()];example=d[(d.episode_uuid==worst.episode_uuid)&(d.hand==worst.hand)&(d.origin_row==worst.origin_row)].sort_values('actual_lead_s')
    fig,axs=plt.subplots(1,2,figsize=(9,3.5));axs[0].plot(example.target_x,example.target_y,'o-',color='black',label='Recorded reference');axs[0].plot(example.prediction_x,example.prediction_y,'s--',color=COLORS[0],label='Frozen-origin forecast');axs[0].set_xlabel('x (normalized)');axs[0].set_ylabel('y (normalized)');axs[0].legend(frameon=False,fontsize=8)
    axs[1].plot(example.actual_lead_s,example.relative_score95,'o-',color=COLORS[1]);axs[1].axhline(1,ls='--',color='gray');axs[1].set_xlabel('Actual lead (s)');axs[1].set_ylabel('Squared Mahalanobis / calibrated q95');axs[1].grid(alpha=.15)
    figure('05_failure_example');example.to_csv(TABLE/'验证失败窗口_逐检查点.csv',index=False,encoding='utf-8-sig')
    save_json(OUT/'failure_example.json',{k:(int(worst[k]) if k=='origin_row' else str(worst[k])) for k in ['dataset','environment_id','episode_uuid','hand','origin_row']})
    report=f'''# 第三轮实验：结果、验收与最后取舍

版本 q1-final-round-v3.0；本轮后停止大规模模型搜索。原始建议保存在 `资料/第三轮建议_收到版.md`，其设计建议与本报告实测结论分开。

## 1. 最终采用什么

继续采用每手六维位置—速度状态、编号0位置目标、固定 gamma=4 的衰减KF。来源噪声参数固定，质量R／在线Q／鲁棒附加更新关闭。未来记录参考使用Student4密度与按时距校准的经验区域，即P0。不是Student-t观测滤波，也不把六维称为全局最优或充分状态。

交叉验证选出的新候选为 **{decision['CV_chosen']}**。验证NLL改善 {decision['validation_NLL_gain']:.4f} nats，但半径比为 {decision['validation_radius95_ratio']:.4f}，超过预设1.10；最不利时距覆盖下降 {decision['validation_max_coverage_drop']*100:.4f} 个百分点，亦略超过2个百分点。按冻结前验收规则退回P0。没有改阈值、没有再从验证集挑另一个赢家，更没有用旧测试选型。

## 2. 实验公平性与残差诊断

沿用12拟合环境、4校准环境。三折外层环境CV内，再做三折残差交叉拟合；头部训练残差对应的均值模型没有见过外层留出环境。少数内折缺来源时，仅用其余内层训练来源归一化后的池化参数回退，细节见 `nested_source_fallbacks.csv`。来源环境稀疏仍是局限。

训练OOF诊断中，纵向／每轴横向中心方差比偏离1的环境数在0.2/0.5/1秒为12/12、12/12、11/12。速度与运动变化分组存在误差尺度差异，部分分组有一致的非零有符号残差。因此方向、历史协方差以及单独均值控制均有诊断动机；诊断成立不等于新模型已通过泛化验收。

## 3. 候选对照

P_time只学时距尺度，是与原校准重复的控制；P1只学方向尺度；P2只学速度和运动变化两个历史特征；P3联合二者。所有P模型均值逐窗口完全一致，不能宣传MDE提升。M1_mean是门控后单独增加的低维偏差控制，不进入固定均值概率模型排名。

{md(selection)}

P3弱正则的CV NLL下降0.4842 nats，12/12环境改善，平均半径缩小约8.16%；验证则出现半径扩张，说明训练环境中的条件方差关系没有完全稳定迁移。P_time几乎无收益，符合“自由时距尺度被后续校准吸收”的预期。P1和其他P2/P3结果完整保留；未对验证结果进行二次候选选型。

## 4. 三个数据角色的主时距汇总

以下均为先窗口→手→记录→环境，再对0.2/0.5/1秒等权平均。radius95是等体积球半径，不能冒充椭球最长半轴或物理安全距离。

{md(combined)}

M1_mean的J改善为CV 0.342%、验证0.174%、旧测试再评价0.589%；虽然存在微小一致信号，效果不足以支持主线再增加一层均值参数。普通环境bootstrap区间保存在定稿包，未校正模型选择、CV训练重叠或反复开发，不能当严格显著性证明。

## 5. 整段窗口：单点覆盖不能代替联合覆盖

在完整合格参考窗口内，以同一起点冻结后验与所有历史特征，检查未来0.1到1秒共10个点。没有读取未来更新状态。P0路径放大系数的平方为1.56569，半径乘约1.2513。

{md(path)}

P0点校准区域的整段覆盖：验证85.33%、旧测试81.12%；路径放大后93.67%、90.39%，半径增大约25.13%。P3路径放大后验证仅91.71%，旧测试93.55%，再次体现环境差异，不能仅看最后一列改主方案。

同四个环境同时承担点与路径校准，校准集约95%为在样本结果；评估只覆盖十个离散检查点和含噪合格参考，不保证连续时间、自然遮挡真值或物理安全。当前未实现第二问请求／等待策略。

## 6. 灵敏性分析与参数不确定性

参见 `results/sensitivity_parameters_summary.csv`、`final_parameter_intervals.csv` 与定稿包《灵敏性与局限》。衰减率3/4/5、Q或R单因子0.5/2倍仅做冻结后稳健性诊断，所有扰动重新使用相同四校准环境校准概率，均不触发模型重选。分位数90/95/97.5与删除单环境分析补足覆盖—大小和环境依赖性。它们不是Sobol全局敏感度。最终来源噪声参数另做100次来源内整环境重采样，尺度与gamma固定，区间只能作条件描述。

## 7. 数学与实现核验

学习矩阵是实际协方差；Student4散布矩阵为其一半。方向矩阵采用平滑 vv^T/(v^Tv+v0^2)，零速退化为各向同性。正缩放的合同变换加正epsilon保证正定，这只保证数值合法，不保证预测正确。梯度与独立数值差分最大差8.6e-11；10万次Student样本的名义95%区域覆盖0.94923。

最终核查：30组方法同窗口比较通过，所有P预测均值逐值一致；三来源共12项未来后缀／延迟／回放核查通过；原冻结文件哈希保持一致。`final_predictor.py`提供最终P0接口，区别密度协方差、Student散布与经验区域。任意时距插值仍需第二问回放检验。

## 8. 可写贡献与停止边界

可写：从速度记忆诊断选择有限记忆动力学；在相同均值与经验区域下证明重尾密度的评分收益；分开检验点预测、概率密度与区域；揭示点覆盖与整段风险差异；以嵌套环境交叉拟合避免残差头训练泄漏。以上是问题适配和实证贡献，不称发明KF或Student分布。

方向历史协方差是有动机且内部有收益、但未通过最终验收的拓展。质量转移是必要的可靠性分析，收益依来源变化，不能删掉；也不能将质量预测概率等同坐标误差概率。所有旧测试为探索性再评价，验证亦已参与多轮开发，没有新的独立确认集。
'''
    (BASE/'第三轮实验_结果与最终取舍.md').write_text(report,encoding='utf-8')
    save_json(OUT/'assembly_manifest.json',dict(results_curated=True,archives_preserved=True,final_model='P0',
        final_decision_sha256=sha(OUT/'final_decision.json'),verification_sha256=sha(OUT/'final_verification.json'),
        report_sha256=sha(BASE/'第三轮实验_结果与最终取舍.md')))
    print('Curated tables, figures and third-round report ready.')


if __name__=='__main__':main()
