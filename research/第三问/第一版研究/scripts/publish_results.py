"""Data-derived vector figures. No simulated illustration replaces measurements."""
from summarize_results import *
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
font_manager.fontManager.addfont('C:/Windows/Fonts/msyh.ttc')
mpl.rcParams.update({'font.family':'Microsoft YaHei','font.size':8,'axes.titlesize':9,'axes.labelsize':8,'xtick.labelsize':7,'ytick.labelsize':7,'legend.fontsize':7,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.65,'axes.axisbelow':True,'grid.color':'#E6EBEF','grid.linewidth':.55,'figure.facecolor':'white','savefig.facecolor':'white','pdf.fonttype':42,'svg.fonttype':'path','axes.unicode_minus':False,'legend.frameon':False})
FIG=BASE/'figures';FIG.mkdir(exist_ok=True);DATA=FIG/'data';DATA.mkdir(exist_ok=True)
NAME={'EDD':'EDD','SPT':'SPT','weighted_rule':'权重概率规则','CP_mean_rolling':'均值CP-SAT','SAA_static':'静态SAA','SAA_rolling':'滚动SAA（32）','SAA_rolling_M16':'滚动SAA（16）','SAA_rolling_M64':'滚动SAA（64）','VOI_all':'全候选VOI（32）','VOI_all_M64':'全候选VOI（64）','VOI_screen':'筛查VOI（32）','VOI_screen_M64':'筛查VOI（64）','VOI_no_boundary':'去边界','VOI_no_critical':'去关键性','VOI_one_level':'只复核一级','VOI_no_gate':'全候选无门槛','prior_rolling':'族先验滚动','reserve_mean':'均值预留','reserve_q90':'90%分位预留','no_state_rolling':'不加衰减状态','with_state_rolling':'加入衰减状态','random_review':'随机复核','fixed_review':'固定复核','variance_review':'方差优先','criticality_review':'关键性优先'}
C={'validation':'#D88055','test':'#21888B','base':'#607D91','VOI_screen_M64':'#D88055','VOI_all_M64':'#8F80AB','SAA_rolling_M64':'#21888B'}
def output(fig,stem,sources):
    for ext in ['pdf','svg','png']:fig.savefig(FIG/f'{stem}.{ext}',dpi=300,bbox_inches='tight',pad_inches=.08)
    plt.close(fig);manifest.append(dict(stem=stem,sources=sources))
def panel(ax,l,t):ax.set_title(l+'  '+t,loc='left',pad=8)
def main():
    global manifest
    manifest=[];f=load();ds=pd.read_csv(OUT/'duration_summary_all.csv');nom=f[(f.alpha==1)&(f.beta==.5)];overall=f.groupby(['role','method']).mean(numeric_only=True);final=read(OUT/'final_policy.json')['selected']
    # A budget-aligned recommendation is kept separate from the original
    # pre-test freeze, and is computed exclusively from validation outcomes.
    val=f[f.role=='validation'].groupby('method').weighted_on_time_rate.mean();best=val.max();eligible=val[val>=best-.005].index.tolist();preference=['EDD','SPT','weighted_rule','SAA_rolling_M16','SAA_rolling','SAA_rolling_M64','prior_rolling','CP_mean_rolling','SAA_static','VOI_screen','VOI_screen_M64','VOI_all','VOI_all_M64'];recommended=min(eligible,key=lambda n:preference.index(n) if n in preference else 100)
    save(OUT/'budget_aligned_recommendation.json',dict(recommended=recommended,based_on='validation only, original 0.005 near-tie simplicity rule after fixed particle-budget audit',validation_scores=val.to_dict(),original_frozen_policy=final,original_freeze_preserved=True,changes_to_frozen_policy=False,matched_comparators_fixed_before_their_test=True))
    fig,axs=plt.subplots(2,2,figsize=(7.5,5.6),layout='constrained')
    chosen=read(OUT/'duration_selection.json')['selected'];models=['family','ridge_log',chosen,'joint6_s65'];cols=['#9CAEBB','#C19352','#21888B','#D88055']
    for name,col in zip(models,cols):
        g=ds[(ds.role=='validation')&(ds.model==name)].sort_values('prefix_s');axs[0,0].plot(g.prefix_s,g.ae,'o-',ms=3,lw=1.3,color=col,label=name);axs[0,1].plot(g.prefix_s,g.crps,'o-',ms=3,lw=1.3,color=col,label=name)
    axs[0,0].set(xlabel='累计前缀（源秒）',ylabel='环境宏平均MAE（秒）');axs[0,1].set(xlabel='累计前缀（源秒）',ylabel='CRPS（秒）');axs[0,0].legend(fontsize=6.5);panel(axs[0,0],'a','验证时长点预测');panel(axs[0,1],'b','验证分布评分')
    for role,mk in [('validation','o'),('test','D')]:
        g=ds[(ds.role==role)&(ds.model==chosen)].sort_values('prefix_s');axs[1,0].plot(g.width,100*g.covered,'-'+mk,color=C[role],lw=1.2,ms=4,label=role)
        for _,r in g.iterrows():axs[1,0].annotate(f'{r.prefix_s:g}s',(r.width,100*r.covered),fontsize=6,xytext=(3,3),textcoords='offset points')
    axs[1,0].axhline(90,color='#A0ADB6',ls=':',lw=.8);axs[1,0].set(xlabel='90%预测区间平均宽度（秒）',ylabel='经验覆盖率（%）');axs[1,0].legend();panel(axs[1,0],'c','区间宽度与覆盖')
    preds=pd.concat([pd.read_parquet(OUT/'duration_predictions_selection.parquet'),pd.read_parquet(OUT/'duration_predictions_test.parquet')]);g=preds[(preds.model==chosen)&(preds.prefix_s==.2)&preds.role.isin(['validation','test'])]
    for role in ['validation','test']:axs[1,1].hist(g[g.role==role].pit,bins=np.linspace(0,1,9),alpha=.45,color=C[role],label=role,density=True)
    axs[1,1].axhline(1,color='#A0ADB6',ls=':',lw=.8);axs[1,1].set(xlabel='免费前缀的PIT',ylabel='密度');axs[1,1].legend();panel(axs[1,1],'d','条件分布诊断')
    for ax in axs.ravel():ax.grid(axis='y')
    output(fig,'01_前缀时长预测与分布诊断',['duration_summary_all.csv','duration_predictions_test.parquet'])
    # Case-wise nominal results, with descriptive standard errors over seeds.
    show=['EDD','weighted_rule','CP_mean_rolling','SAA_static','SAA_rolling_M64','VOI_all_M64',final]
    fig,axs=plt.subplots(1,3,figsize=(8.3,3.4),layout='constrained')
    for ax,case in zip(axs,['S1','S2','S3']):
        for role,offset in [('validation',-.12),('test',.12)]:
            g=nom[(nom.role==role)&(nom.case_id==case)].groupby('method').weighted_on_time_rate.agg(['mean','std','count']).reindex(show);ax.errorbar(np.arange(len(show))+offset,g['mean']*100,yerr=g['std']/np.sqrt(g['count'])*100,fmt='o',ms=3,color=C[role],capsize=2,lw=.8,label=role)
        ax.set_xticks(range(len(show)),[NAME[n] for n in show],rotation=50,ha='right');ax.set_ylim(0,104);ax.set_ylabel('名义加权按时完成率（%）');ax.set_title(case,loc='left');ax.grid(axis='y')
    axs[0].legend();output(fig,'02_三场景同条件完成表现',['nominal_case_summary.csv'])
    # Information value at a common 64-particle budget.
    fig,axs=plt.subplots(1,3,figsize=(8,2.9),layout='constrained');methods=['SAA_rolling_M64','VOI_all_M64',final]
    for role,mk in [('validation','o'),('test','D')]:
        for method in methods:
            r=overall.loc[(role,method)];axs[0].scatter(r.observations,100*r.weighted_on_time_rate,marker=mk,s=33,color=C[method]);axs[0].annotate(NAME[method].split('（')[0],(r.observations,100*r.weighted_on_time_rate),fontsize=6,xytext=(3,3),textcoords='offset points')
    axs[0].set(xlabel='平均付费复核次数',ylabel='五映射平均按时率（%）');panel(axs[0],'a','同粒子预算下的信息收益')
    for j,method in enumerate(methods):
        x=[overall.loc[(role,method),'review_evaluated'] for role in ['validation','test']];axs[1].bar(np.array([0,1])+(j-1)*.22,x,width=.2,color=C[method],label=NAME[method])
    axs[1].set_xticks([0,1],['验证','自定义测试']);axs[1].set_ylabel('每试验精算的复核候选总数');panel(axs[1],'b','筛查减少重复回放')
    cf=pd.read_csv(OUT/'actual_review_counterfactuals.csv')
    for role,mk in [('validation','o'),('test','D')]:
        a=cf[cf.role==role];axs[2].scatter(a.predicted_net_rate*100,a.actual_rate_difference*100,color=C[role],marker=mk,s=25,label=role)
    axs[2].axhline(0,color='#9CABAF',lw=.7);axs[2].set(xlabel='模型估计净收益（百分点）',ylabel='实际配对分支差（百分点）');axs[2].legend(fontsize=6);panel(axs[2],'c','前12个复核状态的实际分支')
    output(fig,'03_净信息价值与同预算反事实',['overall_method_summary.csv','actual_review_counterfactuals.csv'])
    # Structural and numerical controls.
    fig,axs=plt.subplots(2,2,figsize=(7.5,5.6),layout='constrained')
    ab=['VOI_screen','VOI_no_boundary','VOI_no_critical','VOI_one_level','VOI_no_gate']
    for role,offset in [('validation',-.12),('test',.12)]:axs[0,0].plot(np.arange(len(ab))+offset,[100*overall.loc[(role,n),'weighted_on_time_rate'] for n in ab],'o-',ms=3,lw=1,color=C[role],label=role)
    axs[0,0].set_xticks(range(len(ab)),[NAME[n] for n in ab],rotation=25,ha='right');axs[0,0].set_ylabel('五映射平均按时率（%）');axs[0,0].legend();panel(axs[0,0],'a','复核机制消融（32粒子）')
    sets=[(['SAA_rolling_M16','SAA_rolling','SAA_rolling_M64'],[16,32,64],'粒子数'),(['VOI_screen_k1','VOI_screen','VOI_screen_k5'],[1,3,5],'筛查保留数 k'),(['VOI_screen_m0','VOI_screen','VOI_screen_m1'],[0,.5,1],'配对门槛系数')]
    for ax,(names,xx,title),letter in zip([axs[0,1],axs[1,0],axs[1,1]],sets,['b','c','d']):
        for role in ['validation','test']:ax.plot(xx,[100*overall.loc[(role,n),'weighted_on_time_rate'] for n in names],'o-',ms=3,lw=1.2,color=C[role],label=role)
        ax.set(xlabel=title,ylabel='五映射平均按时率（%）');ax.grid(axis='y');panel(ax,letter,title)
    output(fig,'04_结构消融与数值敏感性',['overall_method_summary.csv'])
    # Full official five-mapping matrix; both test roles shown.
    maps=[(1,.5),(.75,.5),(1.5,.5),(1,0),(1,1)];labels=['名义','α=.75','α=1.5','β=0','β=1'];fig,axs=plt.subplots(1,2,figsize=(7.5,2.9),layout='constrained')
    for ax,role in zip(axs,['validation','test']):
        mat=np.array([[100*f[(f.role==role)&(f.method==final)&(f.case_id==case)&(f.alpha==a)&(f.beta==b)].weighted_on_time_rate.mean() for a,b in maps] for case in ['S1','S2','S3']]);im=ax.imshow(mat,cmap='YlGnBu',vmin=40,vmax=100,aspect='auto')
        for i in range(3):
            for j in range(5):ax.text(j,i,f'{mat[i,j]:.1f}',ha='center',va='center',fontsize=8,color='white' if mat[i,j]>78 else '#1F3C50')
        ax.set_xticks(range(5),labels,rotation=20);ax.set_yticks(range(3),['S1','S2','S3']);ax.set_title('验证' if role=='validation' else '自定义留出测试',loc='left')
    fig.colorbar(im,ax=axs,shrink=.85,label='冻结候选按时完成率（%）');output(fig,'05_五映射与任务规模敏感性',['all_mapping_summary.csv'])
    # Reservations: explicit cost/capacity tradeoff, no hidden overrun fees.
    fig,axs=plt.subplots(1,3,figsize=(8,2.8),layout='constrained');rr=['SAA_rolling','reserve_mean','reserve_q90'];cc=['#21888B','#D88055','#907CAA']
    for role,mk in [('validation','o'),('test','D')]:
        for name,col in zip(rr,cc):
            r=overall.loc[(role,name)];axs[0].scatter(r.cost,100*r.weighted_on_time_rate,color=col,marker=mk,s=35);axs[1].scatter(r.observed_overrun_s,r.reserved_idle_s,color=col,marker=mk,s=35,label=NAME.get(name,name) if role=='validation' else None)
    axs[0].set(xlabel='平均成本',ylabel='五映射平均按时率（%）');axs[1].set(xlabel='观测超预留量（秒）',ylabel='预留闲置（秒）');axs[1].legend(fontsize=6.5);panel(axs[0],'a','完成与费用');panel(axs[1],'b','超预留与闲置')
    coupling=pd.concat([pd.read_csv(OUT/f'reservation_coupling_{r}.csv') for r in ['validation','test']]);vals=[g.saved_cost.to_numpy() for _,g in coupling.groupby('method')];axs[2].boxplot(vals,tick_labels=['均值→最小','90%分位→最小'],patch_artist=True,boxprops=dict(facecolor='#C9DFDD'),medianprops=dict(color='#D88055'));axs[2].set_ylabel('复现同一排程节省的费用');panel(axs[2],'c','预留弱支配的轨迹核验')
    output(fig,'06_预留成本风险与支配核验',['overall_method_summary.csv','reservation_coupling_test.csv'])
    # Predeclared first test seed, not a best-case trajectory.
    seed=read(BASE/'实验协议_v1.json')['self_defined_test_seeds'][0];fig,axs=plt.subplots(3,1,figsize=(8,6.5),layout='constrained');families=['P','A','L'];colors={'P':'#21888B','A':'#D88055','L':'#7F85AF'};task=pd.read_csv(META/'tasks.csv')
    for ax,case in zip(axs,['S1','S2','S3']):
        g=pd.read_parquet(OUT/f'runs_test/{final}/{case}_a1_b0.5_events.parquet');g=g[g.seed==seed].sort_values('action_index');jobs=task[task.case_id==case].sort_values('job_id');ymap={n:i for i,n in enumerate(jobs.job_id)}
        for _,r in g.iterrows():
            if r.action=='execute':
                y=ymap[r.job_id];fam=jobs[jobs.job_id==r.job_id].family_id.iloc[0];ax.barh(y,r.service_start-r.time_before,left=r.time_before,height=.55,color='#CDD4D9');end=min(r.completion_time,r.time_after);ax.barh(y,end-r.service_start,left=r.service_start,height=.55,color=colors[fam]);
                if r.reserved_idle>0:ax.barh(y,r.reserved_idle,left=end,height=.55,color='#E5DFD4',hatch='///')
                if r.censored:ax.plot(r.time_after,y,'x',color='#B24B4B',ms=6)
            elif r.action=='review':ax.axvspan(r.time_before,r.time_after,color='#BDA4CA',alpha=.35)
            elif r.action=='wait':ax.axvspan(r.time_before,r.time_after,color='#E4E9EC',alpha=.45)
        ax.scatter(jobs.due_s,list(ymap.values()),marker='|',s=35,color='#3D4E5A');ax.set_yticks(list(ymap.values()),[n.split('_')[1] for n in ymap]);ax.invert_yaxis();ax.set_xlim(0,100 if case!='S3' else 125);ax.set_title(f'{case} · 固定测试种子 {seed}',loc='left');ax.set_xlabel('场景时间（秒）');ax.grid(axis='x')
    axs[0].legend(handles=[Line2D([],[],lw=5,color=colors[k],label=k) for k in families]+[Line2D([],[],lw=5,color='#CDD4D9',label='移动/切换'),Line2D([],[],lw=5,color='#BDA4CA',label='复核')],ncol=5,fontsize=6.5)
    output(fig,'07_冻结策略的三场景甘特图',['runs_test/*/*_events.parquet'])
    save(FIG/'figure_manifest.json',manifest)
    # Source data tables beside the figures.
    for name in ['overall_method_summary.csv','nominal_case_summary.csv','paired_seed_block_effects.csv','duration_summary_all.csv','all_mapping_summary.csv','actual_review_counterfactuals.csv']:shutil.copy2(OUT/name,DATA/name)
    print('publication figure groups:',len(manifest),'; budget-aligned recommendation:',recommended,flush=True)
if __name__=='__main__':main()
