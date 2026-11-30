"""Reconcile evidence, plot and write upgrade conclusions. No model fitting."""
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from v2_data import ROOT,UP,OUT,FIG,CFG,SOURCES,METRIC_SCALES,sha,save_json

LABEL={'Hold':'Hold','RW3':'3D random walk','CV6':'6D CV','CV_R':'CV + quality R','Damped6':'6D damped (g=4)',
       'Damped_tuned':'6D damped (CV-tuned)','Conditional':'History-conditioned decay','AR1':'Velocity AR1','AR2':'Velocity AR2',
       'CA9':'9D constant acceleration','Return':'Return head (selected slow=0)','Mix_constant':'Constant mixture','Mix_history':'History mixture',
       'StopVariance':'Stopping-variance control','Intercept':'Constant decay head'}
COLORS={'Hold':'#777777','RW3':'#999999','CV6':'#3e78a0','Damped6':'#279480','Conditional':'#b45a72','AR2':'#b99130',
        'CA9':'#8b6296','Damped6_cal':'#279480','Damped6_Student4_cal':'#d17e38','Conditional_cal':'#b45a72','Mix_history_cal':'#416a9b'}

def md(df,digits=4):
    def fmt(x):
        if pd.isna(x):return 'NA'
        if isinstance(x,(float,np.floating)):return f'{x:.{digits}f}'
        return str(x).replace('|','/')
    return '| '+' | '.join(map(str,df.columns))+' |\n| '+' | '.join(['---']*len(df.columns))+' |\n'+'\n'.join('| '+' | '.join(fmt(x) for x in row)+' |' for row in df.itertuples(index=False,name=None))

def tables():
    roles=['validation','reused_test'];byrole={r:pd.read_csv(OUT/f'{r}_by_horizon.csv') for r in roles}
    cv=pd.read_csv(OUT/'inner_cv_scores.csv');choices=json.loads((OUT/'inner_cv_choices.json').read_text())
    rows=[]
    rawmethods=[m for m in byrole['validation'].method.unique() if not m.endswith('_cal')]
    for method in rawmethods:
        ref=choices.get(method,method);row=dict(method=method,inner_CV_J=float(cv.loc[cv.method==ref,'J'].iloc[0]))
        for role,df in byrole.items():
            g=df[(df.method==method)&df.horizon_s.isin([.2,.5,1])];row[role+'_J']=float(g.distance_normalized.mean())
        rows.append(row)
    scores=pd.DataFrame(rows);scores.to_csv(OUT/'phase_comparison_J.csv',index=False,encoding='utf-8-sig')
    return byrole,cv,choices,scores

def verify_results():
    frozen=json.loads((OUT/'v2_frozen_manifest.json').read_text(encoding='utf-8'));assert all(sha(ROOT/p)==h for p,h in frozen['files'].items())
    rows=[]
    keys=['episode_uuid','hand','horizon_s','origin_row','target_row']
    for role in ['calibration','validation','reused_test']:
        d=pd.read_parquet(OUT/f'{role}_predictions.parquet');reference=None
        for method,g in d.groupby('method'):
            k=g[keys].sort_values(keys).reset_index(drop=True)
            if reference is None:reference=k
            else:pd.testing.assert_frame_equal(k,reference)
            assert np.isfinite(g.distance_normalized).all()
        gauss=d[d.method=='Damped6_cal'].sort_values(keys);student=d[d.method=='Damped6_Student4_cal'].sort_values(keys)
        for name in ['distance_normalized','covered90','covered95','radius90','radius95']:
            np.testing.assert_allclose(gauss[name],student[name],atol=1e-9,rtol=1e-10)
        for h,g in d[d.method=='Hold'].groupby('horizon_s'):
            rows.append(dict(role=role,horizon_s=h,windows=len(g),records=g.episode_uuid.nunique(),environments=g.environment_id.nunique()))
    roles=json.loads((OUT/'environment_roles.json').read_text())
    assert not set(roles['fit_environments'])&set(roles['calibration_environments'])
    for fold in roles['inner_folds']:
        assert not set(fold)&set(roles['calibration_environments'])
    pd.DataFrame(rows).to_csv(OUT/'window_counts.csv',index=False,encoding='utf-8-sig')
    result=dict(passed=True,all_methods_same_reference_windows=True,finite_point_errors=True,
        calibration_mean_fit_environments_disjoint=True,Gaussian_Student_same_mean_and_empirical_regions=True,
        frozen_files_unchanged=True,old_test_reused_explicitly=True)
    save_json(OUT/'final_verification.json',result);return result

def paired_intervals():
    rng=np.random.default_rng(CFG['statistics']['seed']);rows=[]
    for role in ['inner_cv','validation','reused_test']:
        env=pd.read_csv(OUT/f'{role}_by_environment.csv');choices=json.loads((OUT/'inner_cv_choices.json').read_text())
        if role=='inner_cv':
            env=env.copy();env['method']=env.method.replace({choices['Conditional']:'Conditional'})
        primary=env[env.horizon_s.isin([.2,.5,1])]
        for metric,methods,base in [('distance_normalized',['Conditional','RW3','CA9','AR2'],'Damped6'),
                                    ('nll',['Damped6_Student4_cal'],'Damped6_cal')]:
            table=primary.pivot_table(index='environment_id',columns='method',values=metric,aggfunc='mean')
            for method in methods:
                if method not in table or base not in table:continue
                pair=table[[method,base]].dropna();difference=(pair[method]-pair[base]).to_numpy()
                if not len(difference):continue
                draws=rng.choice(difference,(1000,len(difference)),replace=True).mean(axis=1)
                rows.append(dict(role=role,metric=metric,method=method,baseline=base,environments=len(difference),
                    mean_difference=float(difference.mean()),lower95=float(np.quantile(draws,.025)),upper95=float(np.quantile(draws,.975)),
                    improved_environments=int((difference<0).sum()),scope='descriptive_cluster_interval; overlapping_CV_fit_not_fully_accounted'))
    d=pd.DataFrame(rows);d.to_csv(OUT/'paired_environment_intervals.csv',index=False,encoding='utf-8-sig');return d

def plot_diagnostics():
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':145})
    d=pd.read_csv(OUT/'diagnostics_velocity_memory_common_origins.csv');env=d.groupby(['environment_id','horizon_s']).effective_velocity_memory_s.mean().unstack()
    fig,axes=plt.subplots(1,2,figsize=(12,4),constrained_layout=True);x=np.array(env.columns,float)
    for _,row in env.iterrows():axes[0].plot(x,row,color='#a1b8c3',alpha=.55,lw=1)
    axes[0].plot(x,env.median(),'o-',color='#264d5d',lw=2.4,label='Median of environment coefficients')
    axes[0].plot(x,x,'--',color='gray',label='CV: a(h)=h');axes[0].plot(x,-np.expm1(-4*x)/4,'--',color='#b86931',label='Fixed decay: gamma=4')
    axes[0].set(xlabel='Lead (s), common origins',ylabel='Empirical velocity-memory coefficient (s)',title='Memory is finite and environment dependent',ylim=(-.03,1.1));axes[0].legend(fontsize=8);axes[0].grid(alpha=.2)
    r=pd.read_csv(OUT/'diagnostics_residual_distribution.csv');rr=r.groupby('horizon_s')[['parallel_variance_ratio','perpendicular_variance_ratio']].median()
    axes[1].plot(rr.index,rr.parallel_variance_ratio,'o-',label='Along current velocity',color='#b45a72');axes[1].plot(rr.index,rr.perpendicular_variance_ratio,'o-',label='Per perpendicular dimension',color='#3e78a0')
    axes[1].axhline(1,color='gray',ls='--');axes[1].set(xlabel='Lead (s)',ylabel='Median record residual variance / model variance',title='Training-fit diagnostic, not physical noise calibration');axes[1].legend(fontsize=8);axes[1].grid(alpha=.2)
    fig.savefig(FIG/'memory_and_variance_diagnostics.png');plt.close(fig)

def plot_results(byrole,scores):
    fig,axes=plt.subplots(2,2,figsize=(12,8),constrained_layout=True)
    for ax,role,title in zip(axes[0],['validation','reused_test'],['Official validation (development)','Previously seen test (exploratory)']):
        df=byrole[role]
        for method in ['Hold','CV6','Damped6','Conditional','AR2']:
            g=df[df.method==method];ax.plot(g.horizon_s,g.distance_normalized,'o-',label=LABEL[method],color=COLORS[method])
        ax.set(title=title,xlabel='Lead (s)',ylabel='Environment-macro normalized MDE',xticks=[.2,.5,1,2]);ax.grid(alpha=.2)
    axes[0,0].legend(fontsize=8)
    ax=axes[1,0];names=['Hold','RW3','CV6','Damped6','Conditional','AR2'];ss=scores.set_index('method');x=np.arange(len(names))
    for offset,role,color in [(-.24,'inner_CV_J','#87a7b6'),(0,'validation_J','#517e93'),(.24,'reused_test_J','#183e52')]:
        ax.bar(x+offset,[ss.loc[n,role] for n in names],width=.23,label=role.replace('_J',''),color=color)
    ax.set_xticks(x,[LABEL[n] for n in names],rotation=24,ha='right');ax.set(ylabel='J over 0.2/0.5/1 s',title='Same v2 fitting budget; CV and validation differ');ax.legend(fontsize=8);ax.grid(axis='y',alpha=.2)
    ax=axes[1,1];d=pd.read_csv(OUT/'posthoc_feature_ablation_scores.csv');labels=[m.replace('without_','') for m in d.method]
    ax.barh(labels,d.relative_degradation_percent,color='#6a8d9b');ax.axvline(1,color='#b86931',ls='--',lw=1)
    ax.set(xlabel='J increase after dropping feature (%)',title='Posthoc environment-CV ablation; not model reselection');ax.grid(axis='x',alpha=.2)
    fig.suptitle('State-space upgrade: state dimension, motion memory and honest validation',fontsize=13)
    fig.savefig(FIG/'upgrade_overview.png');plt.close(fig)

    fig,axes=plt.subplots(2,2,figsize=(12,7.5),constrained_layout=True)
    methods=['Damped6','Damped6_cal','Damped6_Student4_cal','Conditional_cal','Mix_history_cal']
    for j,role in enumerate(['validation','reused_test']):
        df=byrole[role]
        for method in methods:
            g=df[df.method==method];color=COLORS.get(method,'gray');label=method.replace('Damped6','Damped').replace('Conditional','History')
            axes[0,j].plot(g.horizon_s,g.covered95,marker='o',color=color,label=label,ls='--' if method=='Damped6' else '-')
            axes[1,j].plot(g.horizon_s,g.radius95,marker='o',color=color,label=label,ls='--' if method=='Damped6' else '-')
        axes[0,j].axhline(.95,color='black',ls='--',lw=1);axes[0,j].set(title=role+' | 95%-target empirical region',xlabel='Lead (s)',ylabel='Empirical coverage',ylim=(.5,1.01));axes[0,j].grid(alpha=.2)
        axes[1,j].set(title=role+' | region size',xlabel='Lead (s)',ylabel='Equivalent radius / locked source scale');axes[1,j].grid(alpha=.2)
    axes[0,0].legend(fontsize=7);fig.suptitle('Calibration improves coverage; shifted environments still break the nominal target')
    fig.savefig(FIG/'probability_calibration.png');plt.close(fig)

    fig,ax=plt.subplots(figsize=(8,4),constrained_layout=True)
    cv=pd.read_csv(OUT/'inner_cv_by_horizon.csv')
    for name,color in [('RW3','#777777'),('CV6','#3e78a0'),('Damped6','#279480'),('CA9','#8b6296')]:
        g=cv[cv.method==name];ax.plot(g.horizon_s,g.distance_normalized,'o-',label=LABEL[name],color=color)
    ax.set(yscale='log',xlabel='Lead (s)',ylabel='Environment-CV normalized MDE (log scale)',title='Same keypoint position target: 3D vs 6D vs 9D state');ax.legend();ax.grid(alpha=.2)
    fig.savefig(FIG/'state_dimension_ablation.png');plt.close(fig)

def write_reports(byrole,cv,choices,scores,paired,verified):
    roles=json.loads((OUT/'environment_roles.json').read_text());specs=json.loads((OUT/'final_model_specs.json').read_text());s=scores.set_index('method')
    gains={r:float((s.loc['Damped6',r]-s.loc['Conditional',r])/s.loc['Damped6',r]*100) for r in ['inner_CV_J','validation_J','reused_test_J']}
    valid=byrole['validation'];test=byrole['reused_test'];primary=lambda d:d[d.horizon_s.isin([.2,.5,1])]
    probability=primary(valid).groupby('method')[['nll','covered95','radius95']].mean()
    student_gain_val=float(probability.loc['Damped6_cal','nll']-probability.loc['Damped6_Student4_cal','nll'])
    testprob=primary(test).groupby('method')[['nll','covered95','radius95']].mean();student_gain_test=float(testprob.loc['Damped6_cal','nll']-testprob.loc['Damped6_Student4_cal','nll'])
    count=pd.read_csv(OUT/'record_roles.csv').groupby('v2_role').agg(records=('episode_uuid','size'),environments=('environment_id','nunique'),timestamps=('timestamps','sum')).reset_index()
    point=scores[['method','inner_CV_J','validation_J','reused_test_J']].copy();point.columns=['模型','训练环境交叉验证J','官方验证J','原测试再评价J']
    probmethods=['Damped6','Damped6_cal','Damped6_Student4_cal','Conditional_cal','Mix_constant_cal','Mix_history_cal','StopVariance_cal']
    prows=[]
    for role,df in byrole.items():
        for _,r in df[df.method.isin(probmethods)&df.horizon_s.isin([.2,.5,1])].iterrows():
            prows.append(dict(数据角色=role,模型=r.method,时距=r.horizon_s,NLL=r.nll,覆盖95=r.covered95,半径95=r.radius95))
    ptable=pd.DataFrame(prows)
    memory=pd.read_csv(OUT/'diagnostics_velocity_memory_common_origins.csv').groupby(['environment_id','horizon_s']).effective_velocity_memory_s.mean().unstack()
    memtable=memory.median().rename('环境系数中位数').reset_index().rename(columns={'horizon_s':'时距秒'})
    decreasing=int((memory[2.]<memory[.5]).sum());ablation=pd.read_csv(OUT/'posthoc_feature_ablation_scores.csv')
    ablation=ablation[['method','J','relative_degradation_percent']].rename(columns={'method':'消融','J':'交叉验证J','relative_degradation_percent':'相对完整历史模型变差百分比'})
    q=pd.read_csv(OUT/'quality_revalidation.csv')
    extra=json.loads((OUT/'additional_verification.json').read_text());interface=json.loads((OUT/'prediction_interface_verification.json').read_text())
    conservative=pd.read_csv(OUT/'conservative_region_sensitivity.csv')
    conservative_one=conservative[conservative.horizon_s==1.][['role','method','region_variant','covered95','radius95']]
    fitparams=json.loads((OUT/'fit_bundle.json').read_text());ar=pd.DataFrame([dict(来源=d,AR1_phi=fitparams['AR1'][d]['phi'][0],AR1等效gamma=fitparams['AR1'][d]['gamma_equivalent_per_s'],AR2_phi1=fitparams['AR2'][d]['phi'][0],AR2_phi2=fitparams['AR2'][d]['phi'][1]) for d in SOURCES])
    report=f'''# 第一问升级实验：复盘核验、状态优化与创新证据

版本：{CFG['version']}；日期：2026-11-20。依据队伍提供的复盘与本地实际逐窗口结果重新运行。本报告区分已支持、仅探索、未支持和未启动路线。原文完整保存在 `资料/实验复盘_收到版.md`，原文的建议不等于已得到的新结论。

## 1. 当前可执行结论

1. **保留位置＋速度六维物理状态与编号0位置目标。**同目标的3维／6维／9维对照现已补齐。3维随机游走丢掉短时速度优势，9维常加速度明显恶化，六维可作为简约工作表示；未证明解剖选点最优或状态充分。
2. **旧优势得到同预算复核：有限速度记忆优于无限匀速延拓。**新一轮所有模型只用12个训练环境拟合，另4个训练环境只校准，因此不能混用旧16环境参数的绝对成绩。原v1.1结果与文件完整保留。
3. **条件衰减是有价值但尚不稳定的候选。**相对本轮固定衰减，训练环境CV的J改善{gains['inner_CV_J']:.2f}%，官方验证改善{gains['validation_J']:.2f}%（负数即变差），原测试再评价改善{gains['reused_test_J']:.2f}%。不得只挑最后一列宣传稳健升级。
4. **多时距校准有效缓解欠覆盖，但没有解决跨环境95%可靠性。**官方验证预先选出的概率候选是 `Damped6_Student4_cal`。它在再评价集1秒的95%目标区域仍欠覆盖；不能直接据此许诺第二问“95%安全”。
5. **复杂分支没有建立必需性。**质量R仍是有限辅助；返回分支按1%规则退化为普通衰减；双分支混合和停止方差在未校准分布上有收益，但未稳定胜过简单校准／重尾对照。当前不投入完整IMM、HSMM或Singer堆叠。

## 2. 复盘如何被核验和修订

- v1.1冻结清单的12个输入／代码哈希全部匹配；从原逐窗口文件独立重算训练／验证／测试宏平均指标，最大偏差约3.6e-15，并对48个窗口直接与保留源坐标复核误差。旧J、R增益和欠覆盖方向已复核，记录见 `v1_metrics_recomputed.json`。
- 原文写“没有完整逐窗口输出”的证据限制在本次本地审查已解除：现可逐窗口、逐来源、逐环境复算。新结果不靠旧表推断。
- 原文正确区分状态表示、转移和预测分布，本轮按这三个层次分别消融。
- **OU均值与指数随机停止均值相同，只是数学等式，不证明人手真的指数时间停止。**本轮额外做了同起点速度记忆诊断，检验更强的机制解释。
- D1本轮是同一D0后验上的**历史条件预测头**，不是假装已实现逐帧条件gamma的完整滤波器。D2本轮是两个因果分支的预测混合，**没有IMM交互／模态转移，不能称IMM**。
- v2复用已经看过的官方测试，只标记探索性再评价。后续不能将此轮新成绩称作首次独立确认。

## 3. 本轮环境角色与实验公平性

{md(count,0)}

官方16训练环境内：12个用于参数与预测头拟合、3折环境CV；4个单独用于密度温度和经验预测集校准。官方4验证环境用于开发比较与概率候选选择。原4测试环境仅在本轮冻结后再评价。

校准环境：{', '.join(roles['calibration_environments'])}。

EgoDemo/EgoPro各只有1个校准环境，EgoStandard有3个，环境重叠使总数仍为4。部分内折对EgoPro或EgoStandard只有1个训练环境，稳定性有限。原先这些环境也曾参与v1，因此不宣称它们在整个研究历史中从未被看过；本轮代码角色确实分离。

新预测参数的归一化尺度只从当前拟合部分估计；评估J的单位继续用v1已锁定的训练来源尺度，以便相同位置目标下比较。模型拟合不使用校准目标。所有模型共享真实时间、相同起点和合格参考、相同官方分组；不插值，不删困难模型窗口。

## 4. 阶段B诊断：速度记忆、事件与概率失配

### 4.1 排除窗口变化后的速度记忆

每环境先在**同一批**合格起点上估计位移对因果速度的投影系数，再汇总环境中位数：

{md(memtable)}

12个拟合环境中，{decreasing}个在2秒的系数低于0.5秒。另一些环境仍持续增长，说明存在强环境／动作差异。该系数含速度估计噪声，不是无偏物理自相关；但下降不能仅归因于不同h用了不同起点。

固定匀速给a(h)=h；OU给a(h)=(1-exp(-gamma*h))/gamma。指数停止的E[min(h,T)]也是后一个**单调不减**函数。因而长时投影下降不能由“只会停住、从不回返”的单一模型完整解释。这是新增回返读出候选的依据，而非宣称真实目标位置已识别。

### 4.2 事件与加速度诊断

低速／60度转向事件由未来合格轨迹离线生成，只作为代理标签；质量不合格、记录结束及2秒窗口终止分别标记删失。速度阈值0.5/1/1.5倍和转角45/60/90度敏感性均保存。事件概率随已运动时长及来源变化，但标签粒度依赖阈值，不能直接当真实作业阶段。

加速度在0.12和0.24秒两种因果速度估计窗口下，未出现跨多数环境稳定的0.2秒记忆；0/12环境同时达到预设相关门槛。因此Singer没有启动。CA9仍作为必要状态消融完成，不因为它失败就断言所有相关加速度模型不可能有效。

### 4.3 残差与Q/R

沿当前速度方向与垂直方向的残差能量不同，支持测试方向相关停止方差；来源／时距的尾部与尺度又不同，支持先做校准控制。所有这些是训练拟合部分诊断，不能据此证明存在两个真实运动模式。

Q/R的25点相对似然剖面逐来源保存。它只描述选定参数附近，不证明传感器真实噪声可识别；旧环境重采样中的质量倍率区间仍宽。没有因此继续增加R的非线性特征。

## 5. 状态维度、AR和转移模型对照

J是0.2／0.5／1秒环境宏平均归一化MDE，越小越好。**第三列是开发证据，第四列明确复用原测试。**

{md(point)}

### 5.1 状态优化结论

3维随机游走的最优观测噪声很小，均值近似保持最近位置；不能有效利用短期速度。六维模型短时明显更好。九维CA在各分组均严重过冲；加速度状态不是必要升级。评价始终是同一个编号0位置目标，没有通过换目标来降低误差。

**最终建议是：物理输出继续为每手p/v六维；若采用条件头，另保留必要的历史统计／速度缓冲作为信息状态。**不能在使用历史EMA、运动时长与方向时，仍宣称p/v本身已构成充分马尔可夫状态。缺失期间保存预测起点与历史快照，不能读取未来更新这些条件。

### 5.2 AR补齐结果

AR使用0.04秒模型时间格；每个历史格点只使用当时及以前观测的0.12秒局部线性速度，无未来插值。AR2约束稳定根；非整数时距仅对**模型预测速度**作分段积分。

{md(ar)}

AR1正系数与离散OU速度衰减有关；它不代表全新机理，因速度估计与位移积分不同，实际成绩也不必与KF相同。AR2是有用统计对照，但没有在开发证据中稳定超越简约衰减。

### 5.3 条件衰减：把机制解释收紧到证据支持范围

gamma(H)=0.05+15.95*sigmoid(beta^T H)，以多时距环境宏平均MDE拟合；另有同后验、同训练目标的截距单参数头作对照，避免把目标函数变化误算成历史条件作用。

训练内CV选择{choices['Conditional']}。官方验证的改善未复现；原测试更好只能作为后续探索。

进一步按环境看，条件头综合J仅在12个内折留出环境中的5个改善，官方验证为2/4个改善；平均收益不是多数环境一致提升。描述性区间见 `paired_environment_intervals.csv`，内折训练集互相重叠，普通环境bootstrap未完整计入这种训练依赖，也未校正多候选选择，不能用作严格显著性证明。

事后固定ridge、保持环境折分的逐特征消融：

{md(ablation)}

速度强度和运动变化EMA的贡献更明确；运动年龄和方向余弦的独立增益很小。**目前不能把“显式持续时间／年龄风险模型”作为已证实的主创新。**消融为解释性后续分析，未据此偷偷删除特征、重新选择冻结模型或改测试成绩。若以后简化为两特征，应作为新版本重新验证。

### 5.4 回返、混合与停止方差

- 回返头a(h)=(exp(-slow*h)-exp(-fast*h))/(fast-slow)，slow=0嵌套普通衰减；其过程噪声取q*integral a(u)^2du，有独立积分核对。CV最小的正slow略有收益，但1%简化规则选择{choices['Return']}，即slow=0；没有理由保留回返复杂度。2秒现象是探索指标，不临时改成主目标。
- 双分支混合使用CV和衰减两个因果后验，训练常数／历史logistic门。均值与全协方差按混合计算，NLL用真正log-sum-exp混合密度。改进未校准D0的NLL，不代表识别了真实物理模态，也未稳定胜过校准重尾对照，所以不继续完整IMM。
- 停止方差对照保持D0相同均值，增加Var[min(h,T)]*(v*v^T+P_vv)。它有部分概率收益，但仍未解释所有垂直残差、重新启动和环境差异。模型q可能已吸收一些模式变化，不能把该额外项当成被独立识别的物理噪声。HSMM／条件生存模型暂不进入主线。

## 6. 概率校准：真正补齐什么，仍缺什么

### 6.1 均值、密度与预测集分开验收

校准只使用预留4个训练环境。密度温度通过正确NLL拟合；Gaussian为协方差缩放，混合分布按总均值作仿射变换，真实分量均值与协方差同步变化，仍按真正混合密度评分。

经验90／95预测集则用环境—记录—手加权Mahalanobis分位数。它与密度温度是两个不同输出；不能声称该经验区域在模型密度下恰好具有95%概率质量。来源参数按环境数向全体同h参数收缩，所有规则事先给定。

时间相关与环境漂移使可交换性条件不成立，本轮**没有声称共形有限样本覆盖保证**。温度／分位数只在0.2、0.5、1、2秒窗口估计，任意h插值是工程近似，其他时距仍需第二问回放评价。

### 6.2 多时距结果

{md(ptable)}

固定衰减Gaussian校准与Student4校准具有相同均值、相同经验区域几何，后者在官方验证平均NLL降低{student_gain_val:.3f} nats/目标，原测试再评价降低{student_gain_test:.3f} nats/目标。这里没有靠再扩大预测集取得NLL优势；改善来自所评分密度的尾部形状。它是成熟Student分布的本题适配，不能称新分布发明。

概率候选在本轮测试前按官方验证选定 `Damped6_Student4_cal`；没有因为看见再评价上的其他候选更好而更换。

**校准依然不足：所选模型再评价1秒的95%目标区域未达95%。**条件头校准在部分分组覆盖更高，同时区域也更大，不能只拿覆盖率宣布胜出。四环境校准、来源只有一环境及场景漂移都是实际限制。第一问可以据此报告失效边界，第二问只能将它当经实测的风险代理，不能许诺真实物理95%安全。

### 6.3 后续保守区域敏感性：覆盖提高需要付出大小代价

在已观察到欠覆盖后，补做一个明确标为事后探索的对照：保持均值、密度与原冻结选择不变，仅用四个校准环境各自的90／95分位数最大值作区域阈值，不用验证或原测试标签拟合规则。它不是新独立确认，也没有替换默认接口。

1秒结果：

{md(conservative_one)}

保守包络能提高一些分组覆盖，但范围更大，且固定衰减的再评价1秒仍未达到95%。条件模型包络覆盖较高也伴随更大半径。这个对照将后续第二问的观测费用／等待与风险容忍权衡具体化，不构成跨环境或物理真值保证。

## 7. 原有观测可靠性优势再验证

只用12个拟合环境重新估计频率与固定0.2秒质量转移，不用校准或测试拟合。Brier与AP：

{md(q)}

EgoPro质量历史有价值，EgoStandard未表现统一收益；EgoDemo没有正例时AP为NA。当前质量标记预测和未来位置区域校准是不同任务，不能相互替代。

CV_R相对CV6的总体点预测改善依然有限，保留为辅助与低质量恢复消融。不能把稀少质量事件效果或R倍率包装成主要性能突破。

## 8. 创新点打磨：哪些能写，哪些降级

| 主张 | 当前证据等级 | 推荐表述 | 禁止夸大 |
|---|---|---|---|
| 有限速度记忆是主要转移失配 | 多模型、同起点诊断支持 | 揭示短时速度有效、长时持续性失配，选用简约有限记忆模型 | 不写所有动作在0.25秒停止 |
| 历史条件改善记忆参数 | CV支持、官方验证未稳定复现 | 提出可因果运行的历史条件衰减，并报告收益与泛化边界 | 不写稳定超越所有来源 |
| 多时距概率校准与重尾评分 | 角色隔离校准、验证密度对照支持 | 分别控制均值、区域大小和尾部密度，改善记录参考预测的一致性 | 不写保证95%物理精度 |
| 停止／模式不确定性与测量误差不同 | 数学推导成立，实证仅部分支持 | 设计同均值不同方差与混合分布对照，识别简单校准已能解释的部分 | 不写已识别真实停止时刻或物理模态 |
| 六维状态比升维更合适 | 同目标3/6/9对照支持当前取舍 | 在本地子集、相同目标上保留位置速度，避免无效加速度外推 | 不写六维为唯一充分状态 |
| 运动年龄／HSMM为核心 | 现有独立收益很小 | 作为待验证路线，暂不进入核心贡献 | 不堆半马尔可夫术语 |

建议论文主线：**数据审计与用途分流 → 同目标状态维度消融 → 有限速度记忆诊断与转移对照 → 均值／预测集／密度尾部分别验证 → 质量与环境失效边界。**条件衰减作为候选改进与消融，不能遮盖验证未改善；稳健主结果继续保留固定衰减和简单概率校准。

可以严格推导的是OU离散化、随机停止截断矩、混合全协方差、回返噪声积分和Gaussian温度最优值；数据分布假设、历史持续性可预测、泛化和95%覆盖必须实测。

## 9. 数学补充：有用推导与适用范围

1. 随机停止T下，E[min(h,T)]=integral_0^h S(u)du。指数S给OU相同均值；其二阶截断矩2*integral u*S(u)du产生非负持续时间方差。均值相同不代表路径分布等价。
2. 混合协方差Sigma=sum pi_j*(Sigma_j+(mu_j-mu)(mu_j-mu)^T)。第二项半正定，不能在预测时漏掉；本轮计算和密度均经独立核对。
3. 对固定Gaussian均值和基础V，温度kappa的加权NLL为常数+1.5*log(kappa)+E_w[e^T V^-1 e]/(2*kappa)。最优kappa=E_w[Mahalanobis²]/3；log温度目标凸。它说明校准是可解释的低成本对照，不证明跨环境覆盖。
4. 回返核的噪声项q*integral a(u)^2du非负；slow=0恢复OU预测。它是起点锚定的开放环假设，不是测得商品目标，也不冒称整个系统已成为时不变六维马尔可夫过程。

## 10. 第二问接口与当前交付

`scripts/predict_interface.py` 提供 `HistoryPredictor.predict(...)`：显式传入capture_time、available_time、now和h。未到达或未来采样载荷先被屏蔽，再计算状态。返回原单位均值、分布协方差、分量权重／密度参数和经验预测区域；Student散布矩阵与协方差严格区分。

已经通过“未来载荷改成NaN不影响当前预测”和“延迟载荷到达前不能使用”的检查。接口默认采用验证选择的概率候选；没有实现第二问的请求／等待策略，也没有替代人工遮蔽、时延与同预算回放验证。source类型必须是题目允许公开的信息；完整UUID、语义终点等不进入预测。

接口在三来源、六个模型族共18个验证前缀上的位置均值，与保存的逐窗口预测回放一致；任意实际h的校准插值与主表按标称h分组的查表不同，因此这里只核验均值相等，不冒称任意h已经获得相同覆盖。

基础数值矩阵5种设置、12次停止矩检查、12次回返积分、混合真实密度、Student散布／协方差以及条件特征因果性均验证。v1、v2冻结文件未更改。源码、配置、折分、校准参数、逐窗口结果、失败／解释性消融均保存。

## 11. 后续工作优先级

1. 主状态保持六维，完善真实缺失回放下的状态恢复与概率区域；不要先扩展骨架。
2. 对条件头保持候选地位。若简化历史特征，必须升版；不要依据本轮再评价数据重新定型后宣称新确认。
3. 将第一问的覆盖失效明确转成第二问风险代理与敏感性条件，不把校准区域当可靠物理真值保证。
4. 新的独立记录／环境才可能提供更强外部确认。现有环境结果可继续探索，但每次重用都应透明。

理论资料仅支持方法条件：[Särkkä公开教材与书目](https://users.aalto.fi/~ssarkka/)、[作者IMM课程资料](https://users.aalto.fi/~ssarkka/course_k2009/slides_7.pdf)、[时间序列校准原论文](https://proceedings.mlr.press/v162/zaffran22a.html)。当前没有全球方法新颖性检索证据，不使用“首次”“全新理论”等措辞。
'''
    (UP/'第一问_升级实验结果与创新点.md').write_text(report,encoding='utf-8')
    decisions=f'''# 复盘整理与分阶段执行决策

已阅读并保留下载目录的原文副本，本文件根据本地实测对其整理、补充和取舍。原文中的方法要求作为候选建议审查，不直接当作必须堆叠的实现清单。

| 阶段 | 已完成 | 决策 |
|---|---|---|
| A 旧优势与完整性 | 原12文件哈希、旧逐窗口结果和数值参考核对 | 保留旧实验，不覆盖 |
| B 机制诊断 | 同起点速度记忆、事件删失／阈值敏感性、残差方向与尾部、Q/R剖面、加速度记忆 | 有限记忆与概率失配优先；无稳定加速度记忆 |
| C 低复杂度模型 | 3维RW、6维CV／衰减、9维CA、AR1/2、固定／条件衰减、截距控制；3折环境CV | 六维继续；条件收益开发不稳定 |
| D 对照新机理 | 双分支真实混合密度、停止方差、诊断驱动回返头 | 都完成；不因未校准基线弱而强推复杂模型 |
| E 校准与定型 | 单独4训练环境校准、Gaussian／Student4密度、90／95经验预测集、官方验证选择、原测试再评价 | 概率候选为Damped6_Student4_cal；仍有跨环境欠覆盖 |
| 补充解释 | 历史特征逐项消融、旧质量预测再验证、可用时刻接口 | 速度／运动变化比年龄的独立证据强；不以年龄／HSMM为主创新 |

**状态优化结论**：物理输出保留每手位置速度六维；历史条件属于额外信息状态／缓冲，不能宣称六维已充分。主位置目标不变，编号0的CSV解剖名称仍待确认。

**旧优势提取**：保留短时速度、有限速度记忆、来源与环境隔离、公平窗口和预测分布检验。质量R保留有限辅助，原0.085%不得包装为主突破。

**新路线取舍**：条件衰减CV改善{gains['inner_CV_J']:.2f}%，官方验证改善{gains['validation_J']:.2f}%；因此是候选而非稳健定论。回返头在1%规则下选择slow=0；Singer无诊断支持；完整IMM／HSMM没有相对简单校准的必要性证据，暂不启动。

**创新打磨主线**：把“六维状态是否有用”“转移是否失配”“概率尺度／尾部是否失准”分开验证。优先写实证诊断、同目标消融和分布校准；不以算法数量或新名称证明创新。

完整公式、结果、证据等级与边界见 [升级实验报告](第一问_升级实验结果与创新点.md)。
'''
    (UP/'复盘整理与执行决策.md').write_text(decisions,encoding='utf-8')
    save_json(OUT/'upgrade_summary.json',dict(version=CFG['version'],v1_preserved=True,
        state='retain_6D_physical_state; history_features_are_extra_information_state',
        conditional_vs_fixed_decay_improvement_percent=gains,
        selected_return=choices['Return'],probability_selected_before_reused_test='Damped6_Student4_cal',
        validation_Student_NLL_advantage_nats=student_gain_val,reused_test_Student_NLL_advantage_nats=student_gain_test,
        nominal95_not_guaranteed=True,new_test_independent=False,
        Singer='not_triggered',IMM='not_implemented_minimal_predictive_mixture_tested',HSMM='deferred_no_extra_value_established'))

def main():
    verified=verify_results();byrole,cv,choices,scores=tables();paired=paired_intervals()
    plot_diagnostics();plot_results(byrole,scores);write_reports(byrole,cv,choices,scores,paired,verified)
    # Analysis scripts created after model freeze get their own provenance, without
    # rewriting the already executed model-freeze manifest.
    save_json(OUT/'analysis_provenance.json',dict(files={str(p.relative_to(ROOT)):sha(p) for p in (UP/'scripts').glob('*.py')},
        original_model_freeze_sha256=sha(OUT/'v2_frozen_manifest.json'),test_reuse_status='exploratory_only'))
    print(json.dumps(verified,indent=2));print('Upgrade evidence report and plots generated; no parameters changed.')

if __name__=='__main__':main()
