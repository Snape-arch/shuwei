from pathlib import Path
import json,csv,hashlib
import pandas as pd
import numpy as np
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'最终整合';PAPER=OUT/'论文'
def main():
    val=pd.read_csv(ROOT/'第一问/定稿包/表格/validation_逐时距.csv');main=val[val.horizon_s.isin([.2,.5,1.])].groupby('method').nll.mean();delta=main.Gaussian_cal-main.P0;assert abs(delta-.7694)<.0001
    q2=pd.read_csv(ROOT/'第二问/完成研究/results/evaluation_summary.csv');z=q2[(q2.scenario=='L1_B2_D0.1')&(q2.cohort=='qualified')].set_index(['role','method']);gain={r:1-z.loc[(r,'final'),'mse']/z.loc[(r,'risk_dp'),'mse'] for r in ['validation','test']};assert abs(gain['validation']-.149)<.0001 and abs(gain['test']-.0675)<.0001
    q3=pd.read_parquet(ROOT/'第三问/第三轮研究/results/trials_validation.parquet');chosen=q3[(q3.method=='feedback_adaptive')&(q3.alpha==1)&(q3.beta==.5)];fields=['weighted_completion_rate','weighted_on_time_rate','weighted_tardiness_s','cost','observations','elapsed_s','observed_overrun_s','reserved_idle_s','censored_units','invalid_actions'];common=chosen.groupby('case_id')[fields].mean();common.to_csv(OUT/'图件源数据/第三问_名义条件全部共同指标.csv');assert (common.invalid_actions==0).all();assert (common.weighted_on_time_rate>=.5).all();maxactions=int(q3.actions.max());assert maxactions+16<=200
    intervals=pd.read_csv(ROOT/'C题数据处理/processed/quality_intervals.csv');bad=intervals[intervals.quality_class=='flagged_low_quality'];summary=bad.groupby(['dataset','split']).agg(episodes=('frames','size'),bad_frames=('frames','sum'),median_span_s=('observed_span_s','median'),p95_span_s=('observed_span_s',lambda x:x.quantile(.95))).reset_index();summary.to_csv(OUT/'图件源数据/低质量连续段跨度.csv',index=False);assert bad.frames.sum()==1000
    duration=pd.read_csv(ROOT/'第三问/第一版研究/results/duration_summary_test.csv');dt=duration[duration.model.isin(['family','joint6_no_state'])][['model','prefix_s','ae','rmse','crps','covered','width']];dt.to_csv(OUT/'图件源数据/第三问_独立时长误差.csv',index=False);assert len(dt)==6
    rows=[]
    for r in dt.itertuples(index=False):rows.append(('任务族先验' if r.model=='family' else '前缀联合模型')+f' & {r.prefix_s:.1f} & {r.ae:.3f} & {r.rmse:.3f} & {r.crps:.3f} & {100*r.covered:.2f} & {r.width:.3f} '+r'\\')
    table=r'''\FloatBarrier\section{时长误差、自然降质及共同场景核对}\label{app:common}
第三问的时长误差单独在4个既有测试环境的62个区间上评价，未使用调度完成率替代。表中为源时长秒数，
与映射后的场景服务时长分开；覆盖为90\%预测区间的经验覆盖，宽度为区间长度。
\begin{table}[htbp]\centering\small\caption{既有持出记录的独立源时长误差。}\begin{tabular}{lrrrrrr}\toprule 模型 & 前缀/s & MAE & RMSE & CRPS & 覆盖/\% & 宽度/s\\\midrule
'''+ '\n'.join(rows)+r'''\bottomrule\end{tabular}\end{table}
这些是冻结基础时长模型的已有持出评价，族反馈的调度增益另用新分配检验，不将二者混同为完全未见环境的结果。

低质量原始标记合计1000帧，按手分为连续段。连续段的“记录跨度”为最后与最初标记时刻之差，单帧段为零；
它不等于真实遮挡持续时间。详细来源、划分、段数及跨度分位数见支撑材料。
第二问自然降质窗口只在合格恢复点评分，未把遮挡期缺少独立参考的坐标当作真值。

名义调度条件下最终方案三任务集的共同指标见表；全部55方案和五映射的逐次共同指标置于支撑材料。
未完成任务保留在分母内，拖期使用$C_i=H_{\rm sc}$；超时只统计终止前可观察部分，复核、空闲、截断及违规均不省略。
\begin{table}[htbp]\centering\small\caption{官方30个验证种子下最终方案的名义条件均值。}\begin{tabular}{lrrrrrr}\toprule 任务集 & 完成/\% & 准时/\% & 拖期 & 费用 & 结束/s & 超时/s\\\midrule
'''
    for case,r in common.iterrows():table+=f'{case} & {100*r.weighted_completion_rate:.2f} & {100*r.weighted_on_time_rate:.2f} & {r.weighted_tardiness_s:.2f} & {r.cost:.2f} & {r.elapsed_s:.2f} & {r.observed_overrun_s:.2f} '+r'\\'+'\n'
    table+=r'''\bottomrule\end{tabular}\end{table}
这三组均值的付费复核次数与预留空闲均为零；截断执行次数、全部费用分项和设备占用在逐次表中保留。
本文主目标是准时收益，仍核对各任务集名义均值不低于0.50；不把该门槛当成新环境保证。
''';(PAPER/'sections/13_common_evidence.tex').write_text(table,encoding='utf-8')
    official_dir=ROOT/'C题数据处理/metadata/Restocking_Problem_and_Data_EN/Restocking_Tasks_and_Constraints';copies={}
    for name in ['record_split.csv','source_segment_index.csv']:
        original=ROOT/name;current=official_dir/name;copies[name]=hashlib.sha256(original.read_bytes()).hexdigest()==hashlib.sha256(current.read_bytes()).hexdigest();assert copies[name]
    index=pd.read_csv(official_dir/'source_segment_index.csv');assert len(index)==349 and int(index.eligible.sum())==343
    assert (common[['observations','reserved_idle_s']]==0).all().all()
    (OUT/'核验/官方更新索引一致性.json').write_text(json.dumps(dict(passed=True,copies=copies,source_intervals=349,eligible_intervals=343),ensure_ascii=False,indent=2),encoding='utf-8')
    sourcepdfs=list((OUT/'资料/官方原文核对').glob('*.txt'));official=[]
    for p in sourcepdfs:official.append(dict(extracted_text=p.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
    (OUT/'核验/论文关键数值与题面核对.json').write_text(json.dumps(dict(passed=True,q1_NLL_improvement=float(delta),q2_MSE_gains=gain,q3_nominal_cases=common.reset_index().to_dict('records'),max_q3_registered_actions=maxactions,action_budget_sufficient_for_coupling=True,bad_frames_total=int(bad.frames.sum()),duration_rows=len(dt),official_sources=official),ensure_ascii=False,indent=2),encoding='utf-8');print('EVIDENCE VERIFIED',delta,gain,'max-actions',maxactions)
if __name__=='__main__':main()
