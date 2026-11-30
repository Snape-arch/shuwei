"""Read-only analysis of frozen predictions; fit no models. AI-assisted 2026-11-20."""
from pathlib import Path
import json, math, platform
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from q1_common import BASE,ROOT,OUT,CFG,EXP,SCALES,SOURCES,load_records,run_kf,predict_record,macro_table,selection_score,save_json,sha

FIG=BASE/'figures';FIG.mkdir(exist_ok=True)
LABELS={'B0':'Hold last','B1_CV':'Local CV','B2_quadratic':'Quadratic','M0_KF':'Fixed KF',
        'Mdrop':'Skip flagged','M1_R':'Quality R','M2_Q':'Adaptive Q (selected=off)',
        'M3_robust':'Robust (selected=off)','M4_RQ':'R+Q (Q selected=off)',
        'M5_RQrobust':'R+Q+robust (Q/robust off)','D0_damped_KF':'Damped KF'}
COLORS={'B0':'#666666','B1_CV':'#d58a24','M0_KF':'#377eb8','M1_R':'#b557a0','Mdrop':'#a65b36','D0_damped_KF':'#159779'}

def mdtable(df,decimals=4):
    def fmt(v):
        if pd.isna(v):return 'NA'
        if isinstance(v,(float,np.floating)):return f'{v:.{decimals}f}'
        return str(v)
    return '| '+' | '.join(map(str,df.columns))+' |\n| '+' | '.join(['---']*len(df.columns))+' |\n'+'\n'.join('| '+' | '.join(fmt(v) for v in row)+' |' for row in df.itertuples(index=False,name=None))

def check_outputs():
    verification={};counts=[]
    for split in ['train','validation','test']:
        d=pd.read_parquet(OUT/f'{split}_predictions.parquet')
        methods=sorted(d.method.unique());ref=None
        keys=['episode_uuid','hand','horizon_s','origin_row','target_row']
        for method,g in d.groupby('method'):
            key=g[keys].sort_values(keys).reset_index(drop=True)
            if ref is None:ref=key
            else:pd.testing.assert_frame_equal(key,ref)
            assert np.isfinite(g.distance_normalized).all()
            assert g.target_reference_candidate.all()
        for h,g in d[d.method=='B0'].groupby('horizon_s'):
            counts.append(dict(split=split,horizon_s=h,windows=len(g),records=g.episode_uuid.nunique(),environments=g.environment_id.nunique()))
        verification[split]=dict(methods=len(methods),same_windows_all_models=True,
            finite_point_errors=True,total_model_predictions=len(d),fallbacks=int(d.fallback.sum()))
    frozen=json.loads((OUT/'frozen_manifest.json').read_text(encoding='utf-8'))
    assert all(sha(ROOT/p)==h for p,h in frozen['files'].items())
    verification['frozen_inputs_unchanged']=True
    verification['independent_engine_verified']=json.loads((BASE/'audit/experiment_engine_verification.json').read_text())['passed']
    save_json(OUT/'result_verification.json',verification)
    pd.DataFrame(counts).to_csv(OUT/'evaluation_window_counts.csv',index=False,encoding='utf-8-sig')
    return verification

def validation_velocity_readout_diagnostic(params,damped,selected):
    # Explanatory ablation only: no hyperparameter choice, no test data, not a new
    # frozen competing model. Keep posterior position identical and omit v in mean.
    records=load_records('validation');rows=[];diagnostics=[]
    spec=selected['D0_damped_KF'];pp=damped[str(spec['gamma'])]
    for r in records:
        prediction,o=predict_record(r,spec,pp[r.dataset])
        i=prediction.origin_row.to_numpy(int);j=prediction.target_row.to_numpy(int)
        ponly=prediction.copy();err=np.linalg.norm(o[i,:3]-r.z[j],axis=1)
        ponly['distance_normalized']=err;ponly['distance_source']=err*r.scale
        ponly['squared_distance_normalized']=err**2;ponly['squared_distance_source']=(err*r.scale)**2
        ponly['method']='same_posterior_position_no_velocity_readout';prediction['method']='D0_damped_KF'
        rows.extend([prediction,ponly])
        for h,g in prediction.groupby('horizon_s'):
            ii=g.origin_row.to_numpy(int);jj=g.target_row.to_numpy(int)
            v=o[ii,3:6];disp=r.z[jj]-o[ii,:3]
            denom=float(np.sum(v*v))
            diagnostics.append(dict(dataset=r.dataset,episode_uuid=r.episode_uuid,environment_id=r.environment_id,
                hand=r.hand,horizon_s=h,velocity_displacement_coefficient_s=float(np.sum(v*disp)/denom) if denom>1e-12 else np.nan,
                note='validation_explanatory_only_not_applied_as_forecaster'))
    d=pd.concat(rows,ignore_index=True)
    overall,_=macro_table(d,['method','horizon_s'])
    overall.to_csv(OUT/'validation_velocity_readout_ablation.csv',index=False,encoding='utf-8-sig')
    pd.DataFrame(diagnostics).to_csv(OUT/'validation_velocity_direction_diagnostics.csv',index=False,encoding='utf-8-sig')
    return overall

def active_adaptation_diagnostics(params):
    records=load_records('validation');rows=[]
    # Already predeclared candidate values; explanatory rerun, no test/model change.
    candidates=[('Q_gain2',dict(gain=2.)),('robust_tau7p8',dict(tau=7.814727903251179)),
                ('R_Qgain1_robust7p8',dict(quality=True,gain=1.,tau=7.814727903251179))]
    for label,spec in candidates:
        for r in records:
            p=params[r.dataset];o=run_kf(r,p,spec);mask=r.warm
            nis=o[mask,9];bad=r.bad[mask].astype(bool)
            tau=spec.get('tau',1e30);gated=nis>tau
            rows.append(dict(candidate=label,dataset=r.dataset,episode_uuid=r.episode_uuid,environment_id=r.environment_id,hand=r.hand,
                frames=int(mask.sum()),flagged_frames=int(bad.sum()),gated_frames=int(gated.sum()),
                gated_unflagged_frames=int((gated&~bad).sum()),q_multiplier_median=float(np.median(o[mask,10]/p['q'])),
                q_multiplier_P90=float(np.quantile(o[mask,10]/p['q'],.9)),
                NIS_P90=float(np.quantile(nis,.9))))
    d=pd.DataFrame(rows);d.to_csv(OUT/'validation_active_adaptation_diagnostics.csv',index=False,encoding='utf-8-sig');return d

def quality_calibration():
    rows=[]
    for split in ['train','validation','test']:
        d=pd.read_parquet(OUT/f'{split}_quality_predictions.parquet')
        # Fixed bins, not selected from test observations.
        d['bin']=pd.cut(d.probability,[-1e-12,.01,.05,.2,.5,1.0000001],include_lowest=True)
        for (source,method,b),g in d.groupby(['dataset','method','bin'],observed=True):
            rows.append(dict(split=split,dataset=source,method=method,probability_bin=str(b),pairs=len(g),
                mean_probability=float(g.probability.mean()),observed_frequency=float(g.target_bad.mean()),positive_count=int(g.target_bad.sum())))
    pd.DataFrame(rows).to_csv(OUT/'quality_calibration_bins.csv',index=False,encoding='utf-8-sig')

def descriptive_tasks_and_runtime():
    """Offline labels describe differences only; never enter model selection/input."""
    index=pd.read_csv(ROOT/'C题数据处理/processed/record_index_generated.csv')
    segments=pd.read_csv(ROOT/'C题数据处理/processed/offline_labels/semantic_segments_from_raw.csv')
    runtimes=[]
    for split in ['train','validation','test']:
        d=pd.read_parquet(OUT/f'{split}_predictions.parquet')
        for method,g in d.groupby('method'):
            unique=g[['episode_uuid','hand','record_runtime_s']].drop_duplicates(['episode_uuid','hand'])
            total=float(unique.record_runtime_s.sum())
            runtimes.append(dict(split=split,method=method,record_hand_runs=len(unique),scored_windows=len(g),
                end_to_end_prediction_s=total,us_per_scored_window=total/max(len(g),1)*1e6,
                note='includes_stream_filter_and_Python_evaluation_table_overhead_not_hardware_neutral'))
        d=d.merge(index[['episode_uuid','task_name']],on='episode_uuid',how='left',validate='many_to_one')
        table,_=macro_table(d,['task_name','method','horizon_s'])
        table.to_csv(OUT/f'{split}_by_original_task.csv',index=False,encoding='utf-8-sig')
        # Interval assignment uses the target only for posthoc reporting.
        records=load_records(split,allow_test=(split=='test'));lookup={r.episode_uuid:r.t for r in records}
        unique=d[d.method=='B0'][['episode_uuid','hand','origin_row','target_row','horizon_s']].copy()
        labels=[]
        segmap={uid:g for uid,g in segments.groupby('episode_uuid')}
        for uid,group in unique.groupby('episode_uuid'):
            sg=segmap[uid];starts=sg.start_s.to_numpy();ends=sg.end_s.to_numpy();desc=sg.description.astype(str).to_numpy()
            for row in group.itertuples(index=False):
                tau=lookup[uid][row.target_row];match=np.flatnonzero((starts<=tau)&(tau<ends))
                label=desc[match[0]] if len(match)==1 else ('__unlabeled__' if len(match)==0 else '__overlapping_labels__')
                labels.append(dict(episode_uuid=uid,hand=row.hand,origin_row=row.origin_row,target_row=row.target_row,
                    horizon_s=row.horizon_s,semantic_description=label))
        keys=['episode_uuid','hand','origin_row','target_row','horizon_s']
        d=d.merge(pd.DataFrame(labels),on=keys,how='left',validate='many_to_one')
        sem,_=macro_table(d,['semantic_description','method','horizon_s'])
        sem.to_csv(OUT/f'{split}_by_raw_semantic_description.csv',index=False,encoding='utf-8-sig')
    pd.DataFrame(runtimes).to_csv(OUT/'runtime_summary.csv',index=False,encoding='utf-8-sig')

def make_figures(overall,grid):
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':140})
    methods=['B0','B1_CV','M0_KF','M1_R','D0_damped_KF']
    fig,axes=plt.subplots(2,2,figsize=(12,8.3),constrained_layout=True)
    for ax,split in zip(axes[0],['validation','test']):
        d=overall[split]
        for method in methods:
            g=d[d.method==method].sort_values('horizon_s')
            ax.plot(g.horizon_s,g.distance_normalized,'o-',label=LABELS[method],color=COLORS[method])
        ax.set(title=split.title()+' | point prediction',xlabel='Requested lead (s)',ylabel='Environment-macro normalized MDE',xticks=[.2,.5,1,2]);ax.grid(alpha=.2)
    axes[0,0].legend(fontsize=9)
    ax=axes[1,0]
    for method in ['M0_KF','M1_R','D0_damped_KF']:
        g=overall['test'][overall['test'].method==method].sort_values('horizon_s')
        ax.plot(g.horizon_s,g.covered95,'o-',label=LABELS[method],color=COLORS[method])
    ax.axhline(.95,color='black',ls='--',lw=1,label='Nominal 95%')
    ax.set(title='Test | 95% reference-region coverage',xlabel='Requested lead (s)',ylabel='Empirical coverage',ylim=(.45,1.02),xticks=[.2,.5,1,2]);ax.legend(fontsize=8);ax.grid(alpha=.2)
    ax=axes[1,1];chosen=['B0','M0_KF','Mdrop','M1_R','D0_damped_KF'];x=np.arange(len(chosen))
    for offset,split,color in [(-.18,'validation','#8ba9c3'),(.18,'test','#28566e')]:
        score=overall[split][overall[split].horizon_s.isin([.2,.5,1])].groupby('method').distance_normalized.mean()
        ax.bar(x+offset,[score[m] for m in chosen],width=.35,label=split,color=color)
    ax.set_xticks(x,[LABELS[m] for m in chosen],rotation=20,ha='right');ax.set(ylabel='Selection metric J (lower is better)',title='Three primary leads, equal weight');ax.legend();ax.grid(axis='y',alpha=.2)
    fig.suptitle('Q1 frozen experiment | 6D keypoint state | 4 test environments',fontsize=14)
    fig.savefig(FIG/'comparison_overview.png');plt.close(fig)

    fig,axes=plt.subplots(1,3,figsize=(13,3.7),constrained_layout=True)
    for ax,source in zip(axes,SOURCES):
        d=pd.read_csv(OUT/'test_by_source.csv');d=d[d.dataset==source]
        for method in ['B0','M0_KF','M1_R','D0_damped_KF']:
            g=d[d.method==method].sort_values('horizon_s');ax.plot(g.horizon_s,g.distance_source,'o-',color=COLORS[method],label=LABELS[method])
        ax.set(title=source,xlabel='Lead (s)',ylabel='MDE in source-native length units',xticks=[.2,.5,1,2]);ax.grid(alpha=.2)
    axes[0].legend(fontsize=8);fig.suptitle('Test by source | units are not independently verified');fig.savefig(FIG/'source_comparison.png');plt.close(fig)

    fig,axes=plt.subplots(1,3,figsize=(13,3.6),constrained_layout=True)
    base=float(grid[grid.family=='M0_KF'].J.iloc[0])
    for ax,fam,title in zip(axes,['M2_Q','M3_robust','M4_RQ'],['History-adaptive Q','Innovation soft weighting','Quality R + adaptive Q']):
        g=grid[grid.family==fam].copy();specs=[json.loads(s) for s in g.spec]
        if fam=='M3_robust':xx=np.arange(len(g));labels=['7.8','11.3','16.3','30','off']
        else:xx=np.arange(len(g));labels=[str(s['gain']) for s in specs]
        ax.bar(xx,100*(base-g.J.to_numpy())/base,color='#658da6');ax.axhline(0,color='gray',lw=1)
        ax.axhline(1,color='#bc6c25',ls='--',lw=1,label='1% simplicity tolerance')
        ax.set_xticks(xx,labels)
        ax.set_title(title);ax.set_ylabel('Validation J improvement vs fixed KF (%)');ax.set_xlabel('NIS threshold' if fam=='M3_robust' else 'Q gain')
    fig.suptitle('Predeclared grids | candidate gains do not establish universal benefit');fig.savefig(FIG/'adaptation_validation.png');plt.close(fig)

def choose_examples(params,damped,selected):
    pred=pd.read_parquet(OUT/'validation_predictions.parquet')
    keys=['episode_uuid','hand','horizon_s','origin_row','target_row']
    tab=pred[pred.method.isin(['M0_KF','D0_damped_KF'])].pivot(index=keys,columns='method',values='distance_normalized').reset_index()
    tab=tab[tab.horizon_s==1.].copy();tab['damping_gain']=tab.M0_KF-tab.D0_damped_KF
    choices=[('damping_helps',tab.sort_values('damping_gain',ascending=False).iloc[0]),
             ('damping_fails',tab.sort_values('damping_gain').iloc[0])]
    records=load_records('validation');lookup={(r.episode_uuid,r.hand):r for r in records};example_rows=[]
    fig,axes=plt.subplots(2,2,figsize=(11,7.4),constrained_layout=True)
    for row,(label,item) in enumerate(choices):
        r=lookup[(item.episode_uuid,item.hand)];i,j=int(item.origin_row),int(item.target_row)
        t0=r.t[i];inds=np.flatnonzero((r.t>=t0-.5)&(r.t<=t0+1.05));future=inds[inds>=i]
        o=run_kf(r,params[r.dataset]);sp=selected['D0_damped_KF'];od=run_kf(r,damped[str(sp['gamma'])][r.dataset],sp)
        h=r.t[future]-t0;A=-np.expm1(-sp['gamma']*h)/sp['gamma']
        cv=o[i,:3]+h[:,None]*o[i,3:6];dp=od[i,:3]+A[:,None]*od[i,3:6]
        # Choose display axis by pre-origin movement only, never used by models.
        past=r.z[max(0,i-15):i+1];axis=int(np.argmax(np.ptp(past,axis=0)))
        ax=axes[row,0];ax.plot(r.t[inds]-t0,r.z[inds,axis]*r.scale,label='Recorded reference',color='#555555')
        bad=inds[r.bad[inds].astype(bool)];ax.scatter(r.t[bad]-t0,r.z[bad,axis]*r.scale,color='red',s=18,label='Flagged')
        ax.plot(h,cv[:,axis]*r.scale,'--',label='Fixed KF',color=COLORS['M0_KF']);ax.plot(h,dp[:,axis]*r.scale,label='Damped KF',color=COLORS['D0_damped_KF'])
        ax.axvline(0,color='black',lw=1);ax.set(title=f'{label} | {r.dataset}, {r.hand}, axis {"xyz"[axis]}',xlabel='Time from forecast origin (s)',ylabel='Position from first sample (native units)');ax.legend(fontsize=8);ax.grid(alpha=.2)
        ax=axes[row,1];truth=r.z[future]
        ax.plot(h,np.linalg.norm(cv-truth,axis=1),label='Fixed KF',color=COLORS['M0_KF'])
        ax.plot(h,np.linalg.norm(dp-truth,axis=1),label='Damped KF',color=COLORS['D0_damped_KF'])
        ax.plot(h,np.linalg.norm(r.z[i]-truth,axis=1),label='Hold last',color=COLORS['B0'])
        ax.set(xlabel='Lead (s)',ylabel='Normalized discrepancy',title='Recorded future shown for explanation only');ax.grid(alpha=.2);ax.legend(fontsize=8)
        example_rows.append(dict(case=label,dataset=r.dataset,episode_uuid=r.episode_uuid,hand=r.hand,
            origin_frame_index=int(r.frame[i]),target_frame_index=int(r.frame[j]),origin_time_s=float(t0),
            fixed_KF_distance_normalized=float(item.M0_KF),damped_KF_distance_normalized=float(item.D0_damped_KF),
            selection='posthoc_validation_illustration_not_independent_evidence'))
    fig.suptitle('Validation examples selected to show benefit AND failure');fig.savefig(FIG/'validation_examples.png');plt.close(fig)
    pd.DataFrame(example_rows).to_csv(OUT/'illustrative_failure_cases.csv',index=False,encoding='utf-8-sig')

def write_report(overall,grid,verification,velocity):
    selected=json.loads((OUT/'selected_models.json').read_text(encoding='utf-8'))
    parameters=json.loads((OUT/'training_parameters.json').read_text(encoding='utf-8'))
    rows=[]
    for split,d in overall.items():
        score=d[d.horizon_s.isin([.2,.5,1])].groupby('method').distance_normalized.mean()
        for method,j in score.items():rows.append(dict(split=split,method=method,J=float(j),improvement_vs_B0_percent=float((score['B0']-j)/score['B0']*100),improvement_vs_M0_percent=float((score['M0_KF']-j)/score['M0_KF']*100)))
    scores=pd.DataFrame(rows);scores.to_csv(OUT/'primary_J_scores.csv',index=False,encoding='utf-8-sig')
    main=['B0','B1_CV','B2_quadratic','M0_KF','Mdrop','M1_R','D0_damped_KF']
    test=overall['test'];v=overall['validation'];tt=test[test.method.isin(main)].pivot(index='method',columns='horizon_s',values='distance_normalized').reindex(main)
    tt=tt.rename(columns={.2:'0.2秒',.5:'0.5秒',1.:'1秒',2.:'2秒探索'}).reset_index()
    js=scores[scores.method.isin(main)].pivot(index='method',columns='split',values='J').reindex(main).reset_index()
    js=js.rename(columns={'train':'训练J','validation':'验证J','test':'测试J'})
    coverage=test[test.method.isin(['M0_KF','M1_R','D0_damped_KF'])][['method','horizon_s','covered95','radius95_normalized','nll_normalized']].copy()
    coverage.columns=['模型','时距秒','95%实际覆盖','95%等体积半径_归一化','NLL_归一化']
    qtest=pd.read_csv(OUT/'test_quality_summary.csv')
    qtest=qtest[['dataset','method','Brier','pairs','positives','prevalence','AP']]
    ints=pd.read_csv(OUT/'training_parameter_intervals.csv')
    pt=[]
    for source,p in parameters['base'].items():
        pt.append(dict(来源=source,q_归一化=p['q'],r_归一化=p['r'],低质量R倍率=p['lambda'],加权训练NLL=p['train_NLL']))
    pairs=pd.read_csv(OUT/'test_paired_differences.csv')
    paired=pairs[(pairs.method=='D0_damped_KF')&pairs.baseline.isin(['B0','M0_KF'])][['horizon_s','baseline','normalized_MDE_difference','lower95','upper95','environments_improved','environments']]
    strata=pd.read_csv(OUT/'test_stratified.csv');strata=strata[(strata.stratum=='history_bad_within_0p5s')&strata.stratum_value.astype(str).str.lower().eq('true')&strata.method.isin(['M0_KF','M1_R','Mdrop'])]
    support=pd.read_csv(OUT/'evaluation_window_counts.csv')
    best=grid.loc[grid.groupby('family').J.idxmin(),['family','J','spec']]
    cv=velocity.pivot(index='horizon_s',columns='method',values='distance_normalized').reset_index()
    scoretest=scores[scores.split=='test'].set_index('method');scoreval=scores[scores.split=='validation'].set_index('method')
    r_gain=float(scoretest.loc['M1_R','improvement_vs_M0_percent']);d_gain=float(scoretest.loc['D0_damped_KF','improvement_vs_B0_percent'])
    doc=f'''# 第一问多基线实验与结果分析

实验版本：{EXP['experiment_version']}。本报告由实际保存的逐窗口结果、环境汇总、冻结文件生成，日期2026-11-20。代码与分析含AI辅助，队伍需核验并记录实际使用；不是独立物理真值定位实验。

## 1. 结论先行

1. **编号0关键点的位置＋速度六维状态可以作为当前工作表示保留，但不能把“六维状态合理”写成“匀速模型在所有时距成立”。**短时速度信息有用，匀速长外推容易过冲；同一个六维状态改用速度衰减后，验证与测试总体更好。没有验证掌心中心、全部骨架或解剖语义最优性。
2. **质量R降权只有很小的总体收益。**冻结测试三个主时距综合J相对固定KF改善{r_gain:.3f}%；改善主要集中于少量受质量事件影响的历史，不能称显著或普遍有效。倍率是在训练预测似然上拟合，不能等同真实噪声比。
3. **历史Q与鲁棒更新未提供足以支持保留复杂度的验证收益。**按预先规定的1%近似并列简化规则，Q增益选0、鲁棒阈值选关闭。因此最终测试中的M2/M3与M0相同，M4/M5与M1相同；不是另外训练出了四个独立而同分的模型。
4. **最有价值的动力学对照是速度衰减KF。**验证选择gamma=4/s（时间常数0.25秒），冻结测试综合J比保持位置改善{d_gain:.2f}%。但它的概率区间明显偏窄，不能未经训练样本外校准就直接作为第二问再观测风险阈值。

## 2. 实施内容与可复现性

- 原协议不变：每手6维、原始编号0点、来源分别拟合、官方环境划分；原始单位不强行标米。
- 必做B0/B1/M0/Mdrop/M1全部实现；扩展Q、软鲁棒、R+Q、R+Q+软鲁棒、局部二次与速度衰减均实现并比较。
- 扩展公式、网格和1%选择规则在查看验证预测结果前保存在 `配置/实验实现_v1_1.json`；Q/R正值范围、多初值优化、初始化、数值后端已记录。
- 采用快速C数值核心，但模型仍是各轴共享2×2协方差的完整各向同性6维KF；独立Python 6×6矩阵参考7种设置最大绝对差约1.14e-13，7次未来后缀修改因果检查通过，速度衰减Q经16次数值积分核对。
- 训练窗口与原支持性核查60,006对完全一致；所有模型在同一分组使用相同合格目标窗口；数值失败／回退数详见 `results/result_verification.json`。
- 先训练、验证、环境重采样100次，再写入冻结清单；加载测试前验证冻结文件哈希。没有根据测试表现调整模型、参数或预测区间。

冻结清单：`results/frozen_manifest.json`；测试执行记录：`test_evaluation_manifest.json`。各来源训练尺度固定，跨来源综合J是归一化统计量，不是米，也不是官方总评分。训练／验证／测试窗口数量：

{mdtable(support)}

## 3. 主要多基线结果

下表为环境宏平均的来源尺度归一化MDE，越小越好；先按手、记录、环境汇总，避免长记录垄断。2秒为探索指标，不进入J。

{mdtable(tt)}

三个主时距等权的综合J：

{mdtable(js)}

**验证与测试不是相同分布。**例如固定KF相对保持位置，验证综合J更差，测试综合J更好；不能只挑测试写“全面胜出”。测试仅4环境，结果也受每个环境所含来源与动作分布影响。

逐来源原始单位表见 `results/test_by_source.csv`，不能把归一化MDE翻译成真实商品定位精度。共同起点敏感性队列见各split的 `*_common_origin_cohort.csv`，避免时距增长时样本改变被误当纯误差增长。

原始任务描述分组见 `*_by_original_task.csv`；目标所处原始语义区间分组见 `*_by_raw_semantic_description.csv`。这些是事后描述，没有把不同粒度的文本强行映射成统一动作阶段，也未进入在线模型。语义未覆盖／重叠分别保留标记；某些任务仅一个环境，应看样本数，不能据此识别任务的独立因果效应。运行开销见 `runtime_summary.csv`，按记录手去重累加，包含Python评估表开销，不能当硬件无关的核心滤波速度。

## 4. 状态定义是否合理

### 4.1 有依据保留的部分

位置是明确可评价的目标，速度提供因果短时外推信息。测试固定KF在0.2秒明显优于保持位置；在相同六维状态上换用衰减动力学，可以改善较长时距。后者说明第一版最主要的问题是**速度持续性的假设**，并不足以否定位置＋速度表示。

为避免把平滑收益与速度收益混为一谈，另做了验证集解释性消融：保留衰减KF完全相同的当前后验位置，仅在预测均值中省去速度项。该检查不拟合参数、不用测试选择，也不把它当一个新增独立确认模型。

{mdtable(cv)}

方向诊断详见 `validation_velocity_direction_diagnostics.csv`，只是事后解释，未将拟合系数用于预测。

### 4.2 尚不能证明的部分

- 编号0是可复现选点，CSV解剖映射仍未官方确认；不能称已证明“腕点优于掌心”。
- 没有独立速度真值，不能用同轨迹差分声称真实速度估计精度。
- 本轮没有对3维随机游走、21点骨架、旋转或其他状态逐一穷举，不能宣称六维是最优或充分状态。
- 来源分开拟合避免强制同尺度，不等于证实跨来源坐标或解剖语义完全一致。

建议第一问保留六维位置速度，第二问保留同一表示；动力学与不确定性需要分开处理。

## 5. KF各项改造是否有效、原因是什么

### 5.1 固定KF：短时有效，匀速长外推失配

CV均值外推为p+h*v；当未来存在停止、转向或阶段切换，误差随h放大。局部二次外推更明显放大曲率与微分噪声，本数据未显示其必要性。较高阶公式不能替代对未来动作持续时间的正确假设。

### 5.2 质量R：方向合理，整体收益有限

训练得到的倍率与参数：

{mdtable(pd.DataFrame(pt))}

训练环境聚类重采样结果（条件于已固定的来源尺度与初始化尺度）：

{mdtable(ints[['dataset','parameter','lower95','upper95','successful_refits']])}

EgoPro部分重采样没有抽到该来源环境，保留为缺失重采样而非填零；各来源倍率区间宽，且下界触及1，表示现有环境数不足以稳定识别统一质量效应。

为什么收益小：原始低质量标记总体稀少，训练591/94,092条单手观测；大多数预测起点附近没有降质，R改造自然几乎不改变这些预测。标签也不是独立测量误差标定，且训练目标是一步预测密度，未必优化长时距MDE。EgoDemo测试没有低质量事件，因此不能用它验证质量机制。

测试“过去0.5秒曾有降质”子组（环境分布与总体不同，不直接当独立因果效应）：

{mdtable(strata[['method','horizon_s','distance_normalized','windows','environments']])}

直接跳过低质量并不总好：仍然有限的降质坐标可能包含运动信息，完全丢弃会延迟状态响应。本轮测试Mdrop总体比M0差；这支持谨慎软降权，但不支持无条件把所有带标记观测删除。

### 5.3 历史自适应Q：微小验证收益，未改变核心外推假设

规则是q乘以历史后验速度变化的EMA倍率，只用过去；预测窗口中冻结起点倍率。它可能提高更新响应或扩大区域，但**不会改变未来均值仍沿当前速度外推的结构**。后验速度变化本身也可能含观测误差，无法保证等于真实动作加速度。

所有预先规定网格中的最小验证J如下；最终保留情况须结合1%简化规则：

{mdtable(best)}

Q单独最小验证J虽略低于M0，收益不到1%，保守选择gain=0。不能说“Q自适应从不有效”，本轮只说明所定义的这个简约Q规则没有足够稳定的实际增益。活动候选的Q倍率、NIS和门控数量见 `validation_active_adaptation_diagnostics.csv`。

### 5.4 创新软鲁棒：大残差不是已知离群真值

本轮对照以NIS计算软权重，并重新计算增益。单独鲁棒的最佳候选是关闭；R+Q+鲁棒最小验证J虽有小幅改善，也在1%简化容差内，最终退回R。

这是因为创新既包含观测异常，也包含真实运动失配；本数据位置数值完整，动作变化可能产生大创新。把这类观测降权可能造成滞后。活动门控中未标坏的帧只能称“没有原质量标记”，不能断定全部是真实运动或全部是隐藏异常。当前结果与“过度抑制有效运动信息”一致，但没有独立真值，原因归属仍是解释假设。

### 5.5 速度衰减：有效的结构调整，但不是可靠性问题全部解决

保持六维状态，采用dv=-gamma*v*dt+sqrt(q)*dW，精确离散化使位置外推系数从h变成 `(1-exp(-gamma*h))/gamma`。gamma=4/s意味着0.25秒的动量衰减时间尺度，长期位移不再随当前速度无限线性增长。其每个候选gamma的q/r均只在训练数据重拟合，gamma只由验证选择。

验证J与冻结测试J均较好，但某些短时或持续运动场景会衰减过强；测试0.2秒总体固定KF优于衰减KF，EgoStandard部分时距也是如此。图中的成功和失败例子均来自验证集事后挑选，不能作为独立性能证据。

## 6. 点预测变好，不代表概率区域已经可靠

{mdtable(coverage)}

衰减KF的95%区域测试0.2/0.5/1秒覆盖约86%/75%/65%，明显达不到名义95%；EgoStandard的1秒覆盖尤其低。它抑制了均值过冲，也压低了随机速度积分的不确定性，而训练的一步噪声不能充分解释未来新动作／意图变化。

固定CV KF的区域随时距快速扩大，长时覆盖高但半径也大，不能据此认为更准确。覆盖、大小、NLL必须共同看。v1没有验证／测试校准；不能看完这些测试覆盖率后直接乘一个系数并继续称冻结确认。下一轮若改概率模型，应在训练环境样本外交叉验证残差上校准，并另留确认数据／明确标注重复测试限制。

## 7. 观测质量预测的结果

三种模型预测0.2秒后的低质量事件；本任务没有删去低质量目标。测试结果：

{mdtable(qtest)}

固定时距条件转移在EgoPro的Brier优于频率和硬持续性，在EgoStandard未优于低事件率频率基线。转移与硬持续性只有两档分数且次序相同，因此AP可以相同而Brier不同：概率数值校准变了，排序未必变。EgoDemo测试无正例，AP为NA，不是0或1。

这说明质量持续性有一定来源依赖的预测价值，不能宣传成统一可靠性预测器，也不能把质量概率等同位置真误差概率。固定分箱校准表见 `quality_calibration_bins.csv`。

## 8. 统计边界与失败案例

衰减KF相对保持／固定KF的环境配对差值，负数表示衰减更好：

{mdtable(paired)}

测试只有4环境，区间为1,000次环境聚类bootstrap的探索结果，不是广泛泛化保证。多网格验证也会有选择乐观性；冻结测试是有限确认。3个人员跨训练／测试出现，不能称未见人员泛化。

失败案例索引见 `illustrative_failure_cases.csv`，图见 `figures/validation_examples.png`。原始视频未参与本轮共同数值输入；没有商品几何或真实机器人实验。

## 9. 对后续工作的建议

1. 保留每手位置＋速度状态和编号0操作定义；当前优先修正动力学与概率模型，先不扩展到高维骨架或堆算法。
2. 把衰减模型作为较长短时距的候选均值模型；固定KF保留为很短时距强基线。不要根据测试再临时拼接二者并宣称独立确认；任何切换规则须回到训练／验证。
3. 质量R作为小幅、可解释的机制与消融保留，诚实报告增益小；不把它写成主要突破。Q／鲁棒组合不必为了名称完整而保留。
4. 第二问的主要新增研究应是多时距不确定性与失效识别，用训练环境样本外残差设计，再观测决策须严格遵守返回时延和同预算。
5. 坐标单位、关键点映射及第二问缺失说明仍向官方确认。现有数据处理与实验不依赖猜测这些信息。

## 10. 复现与输出

当前Windows环境：Python3.14.2，numpy2.4.1，pandas3.0.0，scipy1.17.0，pyarrow25.0.0，matplotlib3.10.8，scikit-learn1.8.0。快速核心使用LLVM clang22.1.8与本机MinGW库；源码和完整Python矩阵参考均提供，其他机器需配置相应编译器路径。

项目根目录运行：

```powershell
python 第一问/scripts/verify_experiment_engine.py
python 第一问/scripts/run_experiments.py --stage develop
python 第一问/scripts/run_experiments.py --stage test
python 第一问/scripts/analyze_results.py
```

已有测试结果时开发命令会主动拒绝覆盖，避免不留痕重调。完整重跑应复制代码和输入到另一个实验目录或先归档整个results；旧冻结记录保留。单纯重新汇总可运行analyze_results，不会拟合或修改冻结参数。

主要文件：`*_predictions.parquet`逐窗口、`*_by_source.csv`来源原始单位、`*_by_environment.csv`环境宏平均、`*_paired_differences.csv`配对差值、`validation_grid_scores.csv`全部验证网格、`training_parameter_intervals.csv`参数区间、`quality_*`质量模型结果。

模型理论参考：[Särkkä与Svensson作者书目及公开教材](https://users.aalto.fi/~ssarkka/)；[AP官方定义](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.average_precision_score.html)；[Brier评分说明](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.brier_score_loss.html)。理论资料不能替代本轮实测，也没有提供真实商品定位依据。
'''
    (BASE/'第一问_多基线实验结果与分析.md').write_text(doc,encoding='utf-8')
    save_json(OUT/'analysis_summary.json',dict(test_R_improvement_vs_M0_percent=r_gain,
        test_damped_improvement_vs_B0_percent=d_gain,models=list(selected),
        state_verdict='retain_working_6D_state_not_proven_optimal',
        quality_R_verdict='tiny_overall_gain_not_universal',adaptive_Q_selected_gain=0,
        robust_selected='off',damped_gamma_per_s=4.,probability_verdict='damped_prediction_regions_undercover_no_test_calibration',
        frozen_inputs_unchanged=verification['frozen_inputs_unchanged']))

def main():
    verification=check_outputs()
    parameters=json.loads((OUT/'training_parameters.json').read_text(encoding='utf-8'))
    selected=json.loads((OUT/'selected_models.json').read_text(encoding='utf-8'))
    overall={s:pd.read_csv(OUT/f'{s}_overall.csv') for s in ['train','validation','test']}
    grid=pd.read_csv(OUT/'validation_grid_scores.csv')
    velocity=validation_velocity_readout_diagnostic(parameters['base'],parameters['damped'],selected)
    active_adaptation_diagnostics(parameters['base']);quality_calibration();descriptive_tasks_and_runtime()
    make_figures(overall,grid);choose_examples(parameters['base'],parameters['damped'],selected)
    write_report(overall,grid,verification,velocity)
    print(json.dumps(verification,indent=2));print('Report and figures written. No models fitted or test parameters changed.')

if __name__=='__main__':main()
