"""Publication-sized Chinese vector figures, actual data, and HTML explorer."""
from value_common import *
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.lines import Line2D
from matplotlib.ticker import PercentFormatter
font_manager.fontManager.addfont('C:/Windows/Fonts/msyh.ttc')
mpl.rcParams.update({'font.family':'Microsoft YaHei','font.size':8.2,'axes.labelsize':8,'axes.titlesize':9,'xtick.labelsize':7.2,'ytick.labelsize':7.2,'legend.fontsize':7,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.65,'axes.axisbelow':True,'grid.color':'#E6EBEF','grid.linewidth':.55,'figure.facecolor':'white','savefig.facecolor':'white','pdf.fonttype':42,'svg.fonttype':'path','axes.unicode_minus':False,'legend.frameon':False})
DATA=FIG/'data';DATA.mkdir(exist_ok=True);sm=pd.read_csv(OUT/'evaluation_summary.csv');cv=pd.read_csv(OUT/'robust_cv_summary.csv');spec=read(OUT/'final_policy.json');chosen=read(OUT/'candidate_selection.json')['corrected'];f=pd.read_parquet(OUT/'evaluation_windows.parquet');primary=f[(f.scenario=='L1_B2_D0.1')&(f.cohort=='qualified')];tr=pd.read_parquet(OUT/'primary_traces.parquet');manifest=[]
ROLE={'training_cv':'训练 CV','calibration':'校准环境','validation':'验证环境','test':'旧测试再评价'}
NAME={'none':'无请求','uniform':'定期请求','cov_dp':'协方差 DP','risk_dp':'经验风险 DP','mde_dp':'距离损失 DP','corrected':'行动价值校正','iteration':'一次策略迭代','final':'最终保守策略','ridge':'Ridge','gam':'加性样条','tree':'小树','history':'历史特征','no_conservative':'去保守门控','full_correction':'全强度校正'}
C={'uniform':'#3C5870','cov_dp':'#138E91','risk_dp':'#DDA254','corrected':'#DB704D','final':'#A14A54','iteration':'#9A83B6','ridge':'#8196AA','gam':'#138E91','tree':'#B58E60','history':'#9175AD','mde_dp':'#627EAC'}
def panel(ax,l,title):ax.set_title(title,loc='left',pad=9);ax.text(-.15,1.06,l,transform=ax.transAxes,fontweight='bold',fontsize=12,color='#17384D')
def grid(ax):ax.grid(axis='y')
def output(fig,stem,title,sources):
    for ext in ['png','pdf','svg']:fig.savefig(FIG/f'{stem}.{ext}',dpi=280,bbox_inches='tight',pad_inches=.09)
    manifest.append(dict(stem=stem,title=title,sources=sources));plt.close(fig)
ps=sm[(sm.scenario=='L1_B2_D0.1')&(sm.cohort=='qualified')];ps.to_csv(DATA/'main_metrics.csv',index=False,encoding='utf-8-sig')
paired=pd.read_csv(OUT/'paired_effects.csv');env=pd.read_csv(OUT/'environment_summary.csv');front=pd.read_csv(OUT/'cost_summary.csv')
fig,axs=plt.subplots(2,2,figsize=(7.5,5.8),layout='constrained')
ax=axs[0,0];methods=['cov_dp','risk_dp','corrected']
for role,offset,marker,color in [('training_cv',-.18,'o','#8A9EAD'),('validation',0,'D','#E18153'),('test',.18,'s','#168A90')]:
    if role=='training_cv':g=cv[cv.scenario=='L1_B2_D0.1'].set_index('method');base=pd.read_parquet(OUT/'cv_uniform.parquet');base=float(weights(base)@base.mse)
    else:g=ps[ps.role==role].set_index('method');base=float(g.loc['uniform','mse'])
    ax.scatter(np.arange(3)+offset,[100*(1-g.loc[m,'mse']/base) for m in methods],s=27,marker=marker,color=color,label=ROLE[role],zorder=3)
ax.axhline(0,color='#8D9CA7',lw=.8);ax.set_xticks(range(3),[NAME[m] for m in methods],rotation=12);ax.set_ylabel('相对定期请求的 MSE 降幅（%）');grid(ax);ax.legend(fontsize=6.4);panel(ax,'a','同预算下的校正收益')
ax=axs[0,1];g=paired[(paired.method=='corrected')&(paired.base=='risk_dp')&paired.role.isin(['validation','test'])]
for i,(_,r) in enumerate(g.iterrows()):ax.errorbar(r.gain_percent,i,xerr=[[r.gain_percent-r.lo],[r.hi-r.gain_percent]],fmt='o',color=['#E18153','#168A90'][i],capsize=3,ms=5,lw=1.2)
ax.axvline(0,color='#8D9CA7',lw=.8);ax.set_yticks(range(len(g)),[ROLE[r] for r in g.role]);ax.invert_yaxis();ax.set_xlabel('相对经验风险 DP 的 MSE 降幅（%）');ax.grid(axis='x');panel(ax,'b','环境配对区间：每组仅四个环境')
ax=axs[1,0]
for role,sty,col in [('validation','--','#E18153'),('test','-','#168A90')]:
    g=front[front.role==role].sort_values('requests');ax.plot(g.requests,np.sqrt(g.mse),sty+'o',color=col,ms=3,lw=1.4,label=ROLE[role])
ax.set_xlabel('每窗平均请求次数');ax.set_ylabel('RMSE（归一化单位）');grid(ax);ax.legend();panel(ax,'c','冻结后的费用—误差权衡')
ax=axs[1,1];g=ps[ps.method.isin(['cov_dp','risk_dp','corrected'])&ps.role.isin(['validation','test'])]
for role,mk in [('validation','o'),('test','D')]:
    h=g[g.role==role].set_index('method');ax.plot([h.loc[m,'mse'] for m in methods],[h.loc[m,'mde'] for m in methods],ls='',marker=mk,color='#546F83',ms=4)
    for m in methods:ax.scatter(h.loc[m,'mse'],h.loc[m,'mde'],color=C[m],marker=mk,s=27)
ax.set_xlabel('均方误差 MSE');ax.set_ylabel('平均距离 MDE');grid(ax);panel(ax,'d','同时报告两类误差，避免指标择优')
ax.legend(handles=[Line2D([],[],marker='o',ls='',color=C[m],label=NAME[m]) for m in methods],fontsize=6.3,loc='upper left')
fig.suptitle('行动价值校正：主要证据与适用边界',fontsize=12,fontweight='bold',color='#17384D');output(fig,'01_最终策略主要证据','主要结果与配对效应',['evaluation_summary.csv','paired_effects.csv','cost_summary.csv'])

# Resource guard: training selection and held-out re-evaluation shown separately.
order=[tag(s) for s in PRO['scenarios']];labels=['主场景','短窗','长窗','预算1','预算4','零延迟','延迟0.2']
fig,axs=plt.subplots(3,1,figsize=(7.4,5.3),layout='constrained');heat=[]
for row,role in enumerate(['training_cv','validation','test']):
    ax=axs[row];a=np.empty((3,7))
    for j,s in enumerate(order):
        if role=='training_cv':g=cv[cv.scenario==s].set_index('method');base=g.loc['cov_dp','mse'];corr=g.loc['corrected','mse'];final=corr if spec['resource_guard'][s]['use_correction'] else g.loc[spec['resource_guard'][s]['base'],'mse'];vals=[g.loc['risk_dp','mse'],corr,final]
        else:g=sm[(sm.role==role)&(sm.scenario==s)&(sm.cohort=='qualified')].set_index('method');base=g.loc['cov_dp','mse'];vals=[g.loc[m,'mse'] for m in ['risk_dp','corrected','final']]
        for i,v in enumerate(vals):a[i,j]=100*(1-v/base);heat.append(dict(role=role,scenario=s,method=['risk_dp','corrected','final'][i],gain_percent=a[i,j]))
    limit=30;im=ax.imshow(a,cmap='BrBG',vmin=-limit,vmax=limit,aspect='auto')
    for i in range(3):
        for j in range(7):ax.text(j,i,f'{a[i,j]:+.1f}',ha='center',va='center',fontsize=7,color='white' if abs(a[i,j])>limit*.6 else '#16384D')
    ax.set_yticks(range(3),['经验风险','始终校正','保守切换']);ax.set_xticks(range(7),labels);panel(ax,'abc'[row],ROLE[role]+'：相对协方差 DP 的 MSE 降幅（%）')
fig.colorbar(im,ax=axs,shrink=.7,pad=.02,ticks=[-30,0,30],label='相对 MSE 降幅（%）')
fig.suptitle('由资源迁移失效引出的保守切换',fontsize=12,fontweight='bold',color='#17384D');output(fig,'02_资源迁移与保守切换','资源条件下的失效与回退',['robust_cv_summary.csv','final_policy.json','evaluation_summary.csv']);pd.DataFrame(heat).to_csv(DATA/'resource_effects.csv',index=False,encoding='utf-8-sig')

# Action-value diagnostics and a neutral representative trace.
diag=pd.read_csv(OUT/'heldout_action_diagnostics.csv');val=primary[(primary.role=='validation')&(primary.method=='uniform')].sort_values(['mse','window_id']);wid=val.iloc[len(val)//2].window_id;ex=tr[tr.window_id==wid].copy();ex.to_csv(DATA/'representative_trace.csv',index=False,encoding='utf-8-sig');save(OUT/'figure_example.json',dict(window_id=wid,selection='median validation uniform MSE, no search for gains'))
fig,axs=plt.subplots(2,2,figsize=(7.5,5.6),layout='constrained');ax=axs[0,0]
for i,role in enumerate(['validation','test']):
    g=diag[diag.role==role].set_index('model');ax.bar(i-.15,100*g.loc['base','high_impact_sign'],width=.28,color='#BAC7D0',label='基础 DP' if i==0 else None);ax.bar(i+.15,100*g.loc['corrected','high_impact_sign'],width=.28,color=C['corrected'],label='价值校正' if i==0 else None)
ax.set_xticks([0,1],[ROLE[r] for r in ['validation','test']]);ax.set_ylim(0,100);ax.set_ylabel('高影响决策符号准确率（%）');grid(ax);ax.legend();panel(ax,'a','行动差标签诊断：固定续行规则')
ax=axs[0,1]
for i,role in enumerate(['validation','test']):
    g=diag[diag.role==role].set_index('model');ax.plot([0,1],[g.loc['base','paired_regret'],g.loc['corrected','paired_regret']],'o-',color=['#E18153','#168A90'][i],lw=1.4,label=ROLE[role])
ax.set_xticks([0,1],['基础 DP','价值校正']);ax.set_ylabel('单步配对行动损失');grid(ax);ax.legend();panel(ax,'b','标签更准与整窗收益仍需分别检验')
ax=axs[1,0];g=ex[ex.method=='corrected'].sort_values('k');legal=g.legal
ax.axhline(0,color='#9AA7B1',lw=.8);ax.plot(g.time_s[legal],g.DP_gap[legal],'o--',color=C['risk_dp'],ms=3,label='DP 行动差');ax.plot(g.time_s[legal],g.corrected_gap[legal],'o-',color=C['corrected'],ms=3,label='校正后行动差');ax.fill_between(g.time_s[legal],g.corrected_gap[legal]-chosen['kappa']*g.spread[legal],g.corrected_gap[legal]+chosen['kappa']*g.spread[legal],alpha=.15,color=C['corrected'],lw=0);ax.set_xlabel('窗口内时间（秒）');ax.set_ylabel('请求相对等待的代价收益');grid(ax);ax.legend(fontsize=6.4);panel(ax,'c','中位数实例：正值倾向请求')
ax=axs[1,1]
for i,m in enumerate(['uniform','risk_dp','corrected']):
    g=ex[ex.method==m];ax.hlines(i,0,1,color='#E1E7EC')
    for t in g.loc[g.request==1,'time_s']:
        ax.plot([t,t+.1],[i,i],lw=4,alpha=.3,color=C[m]);ax.scatter(t,i,color=C[m],marker='^',s=30);ax.scatter(t+.1,i,color=C[m],facecolor='white',s=24)
ax.set_yticks(range(3),[NAME[m] for m in ['uniform','risk_dp','corrected']]);ax.set(xlim=(0,1.03),ylim=(-.5,2.6),xlabel='窗口内时间（秒）');panel(ax,'d','三角：请求；空心圆：返回')
fig.suptitle('从误差代理转向请求收益差',fontsize=12,fontweight='bold',color='#17384D');output(fig,'03_行动价值与因果实例','行动价值诊断与时间线',['heldout_action_diagnostics.csv','primary_traces.parquet'])

# Search efficiency and registered negative / partial outcomes.
search=pd.read_csv(OUT/'parameter_search.csv');cands=read(OUT/'candidate_selection.json')['all_candidates'];fig,axs=plt.subplots(2,2,figsize=(7.5,5.5),layout='constrained');ax=axs[0,0]
for strategy,col in [('grid','#6E879A'),('random','#DEA053'),('BO','#148C90')]:
    g=search[search.strategy==strategy].pivot(index='step',columns='seed',values='best_so_far');ax.plot(g.index,g.median(axis=1),'-o',color=col,ms=2.5,lw=1.3,label=strategy);ax.fill_between(g.index,g.min(axis=1),g.max(axis=1),color=col,alpha=.13,lw=0)
ax.set_xlabel('候选评价次数（每轮同为 12 次）');ax.set_ylabel('训练 CV 最佳 MSE');grid(ax);ax.legend();panel(ax,'a','BO 优势未达到预设 1% 门槛')
ax=axs[0,1];base=next(c['score'] for c in cands if c['candidate']=='risk_dp');family=['ridge','gam','tree','history'];scores=[next(c['score'] for c in cands if c['candidate']==m+'_r0.5') for m in family];ax.bar(range(4),[100*(1-v/base) for v in scores],color=[C[m] for m in family],width=.55);ax.axhline(0,color='#9BA8B2',lw=.8);ax.set_xticks(range(4),[NAME[m] for m in family],rotation=15);ax.set_ylabel('相对经验风险 DP 的 MSE 降幅（%）');grid(ax);panel(ax,'b','低维修正器：同为 ρ=0.5')
ax=axs[1,0];vals=spec['candidates'];names=['risk_dp','corrected','iteration'];ax.bar(range(3),[vals[m]['score'] for m in names],color=[C[m] for m in names],width=.55);ax.set_xticks(range(3),['风险 DP','首次校正','一次迭代'],rotation=10);ax.set_ylabel('训练 CV MSE');grid(ax);panel(ax,'c','迭代增益不足 1%，不再叠加')
ax=axs[1,1]
for metric,sty in [('mse','o-'),('mde','s--')]:
    yy=[]
    for role in ['calibration','validation','test']:
        g=ps[ps.role==role].set_index('method');yy.append(100*(1-g.loc['mde_dp',metric]/g.loc['risk_dp',metric]))
    ax.plot(range(3),yy,sty,lw=1.3,ms=3,label=metric.upper())
ax.axhline(0,color='#9BA8B2',lw=.8);ax.set_xticks(range(3),['校准','验证','旧测试']);ax.set_ylabel('距离损失 DP 相对改进（%）');grid(ax);ax.legend();panel(ax,'d','目标对齐有效性存在环境差异')
fig.suptitle('可选模块全部比较，按证据取舍',fontsize=12,fontweight='bold',color='#17384D');output(fig,'04_搜索效率与可选模块','BO对照与可选模块消融',['parameter_search.csv','candidate_selection.json','final_policy.json'])

# Reliability, costs under tolerance, stress reference, computational overhead.
recal=pd.read_csv(OUT/'path_recalibration_summary.csv');tol=pd.read_csv(OUT/'tolerance_policy_summary.csv');rt=pd.read_csv(OUT/'runtime_summary.csv').set_index('method');fig,axs=plt.subplots(2,2,figsize=(7.5,5.7),layout='constrained');ax=axs[0,0]
for role,mk in [('validation','o'),('test','D')]:
    for m in ['cov_dp','corrected']:
        a=ps[(ps.role==role)&(ps.method==m)].iloc[0];b=recal[(recal.role==role)&(recal.scenario=='L1_B2_D0.1')&(recal.cohort=='qualified')&(recal.method==m)].iloc[0];ax.plot([a.mean_radius,b.mean_radius],[100*a.path_covered,100*b.path_coverage],'-',color=C[m],lw=1.2);ax.scatter([a.mean_radius,b.mean_radius],[100*a.path_covered,100*b.path_coverage],s=[16,32],color=C[m],marker=mk,facecolors=['white',C[m]])
ax.axhline(95,color='#A1ADB7',lw=.8,ls=':');ax.set_xlabel('平均经验区域半径');ax.set_ylabel('检查点路径覆盖（%）');grid(ax);panel(ax,'a','实心：回放再校准，区域随之扩大')
ax.set_ylim(74,101);ax.legend(handles=[Line2D([],[],marker='o',ls='-',color=C[m],label=NAME[m]) for m in ['cov_dp','corrected']]+[Line2D([],[],marker='o',ls='',color='#667F91',label='验证'),Line2D([],[],marker='D',ls='',color='#667F91',label='旧测试')],ncol=2,fontsize=6.0,loc='upper left')
ax=axs[0,1]
for role,col in [('validation','#E18153'),('test','#168A90')]:
    g=tol[tol.role==role].sort_values('delta');ax.plot(g.delta,100*g.exceedance,'o-',color=col,ms=3,lw=1.3,label=ROLE[role])
ax.axhline(5,color='#A1ADB7',ls=':',lw=.9);ax.set_xlabel('示例容忍度（归一化单位）');ax.set_ylabel('所选费用策略的经验超限率（%）');grid(ax);ax.legend();panel(ax,'b','严格容忍度可不可行，均如实报告')
ax=axs[1,0];stress=sm[(sm.scenario=='L1_B2_D0.1')&(sm.cohort=='natural_stress')]
for role,offset,mk in [('validation',-.1,'o'),('test',.1,'D')]:
    g=stress[stress.role==role].set_index('method');ax.scatter([g.loc[m,'rmse'] for m in ['uniform','cov_dp','risk_dp','final']],np.arange(4)+offset,color=[C[m] for m in ['uniform','cov_dp','risk_dp','final']],marker=mk,s=25,label=ROLE[role])
ax.set_yticks(range(4),['定期','协方差','经验风险','最终']);ax.invert_yaxis();ax.set_xlabel('自然降质窗口的合格点 RMSE');ax.legend(fontsize=6.5);ax.grid(axis='x');panel(ax,'c','坏坐标不计真值：仅恢复诊断')
ax=axs[1,1];show=['uniform','cov_dp','risk_dp','corrected','final'];xx=np.arange(len(show));ax.bar(xx,rt.loc[show,'median_ms'],color=[C[m] for m in show],width=.55);ax.vlines(xx,rt.loc[show,'median_ms'],rt.loc[show,'p95_ms'],color='#28485D',lw=.9);ax.scatter(xx,rt.loc[show,'p95_ms'],marker='_',s=22,color='#28485D');ax.set_xticks(xx,['定期','协方差','风险','校正','最终'],rotation=15);ax.set_ylabel('每个 1 秒窗口回放耗时（ms）');grid(ax);panel(ax,'d','本机中位数/P95，不含读盘绘图')
fig.suptitle('可靠性、容忍度与部署开销',fontsize=12,fontweight='bold',color='#17384D');output(fig,'05_可靠性容忍度与开销','校准、容忍度与自然质量',['path_recalibration_summary.csv','tolerance_policy_summary.csv','runtime_summary.csv'])

growth=pd.read_parquet(ROOT/'第二问/results/missing_duration_growth.parquet');growth_rows=[]
fig,axs=plt.subplots(1,2,figsize=(7.5,3.1),layout='constrained')
for role,col in [('calibration','#8A9EAD'),('validation','#E18153'),('test','#168A90')]:
    xx=[];yy=[]
    for k,g in growth[growth.role==role].groupby('k'):
        w=weights(g);xx.append(float(w@g.age));yy.append(float(w@g.distance));growth_rows.append(dict(role=role,k=int(k),age=xx[-1],MDE=yy[-1]))
    axs[0].plot(xx,yy,color=col,lw=1.5,label=ROLE[role])
axs[0].set(xlabel='没有新观测的时长（秒）',ylabel='MDE（归一化单位）');grid(axs[0]);axs[0].legend(fontsize=6.5);panel(axs[0],'a','连续合格 2 秒窗口的误差增长')
for mult,col in zip([.25,.5,1.],['#AD6A4D','#5D83A0','#178D8E']):
    delta=mult*FIRST['training_rms']
    for role,style in [('validation','--'),('test','-')]:
        xx=[];yy=[]
        for _,g in growth[growth.role==role].groupby('k'):
            w=weights(g);xx.append(float(w@g.age));yy.append(float(w@(g.distance<=delta)))
        axs[1].plot(xx,yy,style,color=col,lw=1.2,label=f'容忍度 {delta:.2f}' if role=='test' else None)
axs[1].axhline(.95,color='#A5B1BA',ls=':',lw=.8);axs[1].set(xlabel='没有新观测的时长（秒）',ylabel='参考误差不超过容忍度的比例');axs[1].yaxis.set_major_formatter(PercentFormatter(1));grid(axs[1]);axs[1].legend(fontsize=6.4);panel(axs[1],'b','实线旧测试、虚线验证：仅边际经验')
output(fig,'06_缺失时长与容忍度','缺失期间误差增长与示例时长',['../results/missing_duration_growth.parquet','../results/illustrative_tolerance_duration.csv']);pd.DataFrame(growth_rows).to_csv(DATA/'no_query_growth.csv',index=False,encoding='utf-8-sig')

# Online graph export with embedded Plotly, viewable offline.
sys.path.insert(0,str(ROOT/'第二问/.deps'));import plotly.graph_objects as go
from plotly.subplots import make_subplots
dash=make_subplots(rows=1,cols=2,subplot_titles=('共同预算下各环境结果','BO / 网格 / 随机：等候选次数'))
for m in ['uniform','cov_dp','risk_dp','corrected','final']:
    g=env[env.role.isin(['validation','test'])&(env.method==m)];dash.add_trace(go.Scatter(x=g.mse,y=g.mde,mode='markers',name=NAME[m],marker=dict(color=C[m],size=10,symbol=['circle' if r=='validation' else 'diamond' for r in g.role]),customdata=g[['role','environment_id','requests']].to_numpy(),hovertemplate='%{customdata[0]}<br>%{customdata[1]}<br>MSE=%{x:.4f}<br>MDE=%{y:.4f}<br>请求=%{customdata[2]:.2f}<extra>%{fullData.name}</extra>'),row=1,col=1)
for strategy,col in [('grid','#6E879A'),('random','#DEA053'),('BO','#148C90')]:
    g=search[search.strategy==strategy].groupby('step').best_so_far.median();dash.add_trace(go.Scatter(x=g.index,y=g,mode='lines+markers',name=strategy,line=dict(color=col)),row=1,col=2)
dash.update_layout(template='plotly_white',height=490,font=dict(family='Microsoft YaHei,Arial'),legend=dict(orientation='h',y=-.15),margin=dict(t=50,b=80));dash.update_xaxes(title_text='环境 MSE',row=1,col=1);dash.update_yaxes(title_text='环境 MDE',row=1,col=1);dash.update_xaxes(title_text='候选评价次数',row=1,col=2);dash.update_yaxes(title_text='训练 CV 最佳 MSE',row=1,col=2)
example=go.Figure()
for m in ['uniform','risk_dp','corrected']:
    g=ex[ex.method==m];err=np.linalg.norm(g[['pred_x','pred_y','pred_z']].to_numpy()-g[['ref_x','ref_y','ref_z']].to_numpy(),axis=1);example.add_trace(go.Scatter(x=g.time_s,y=err,mode='lines+markers',name=NAME[m],line=dict(color=C[m]),customdata=g[['request','arrival','remaining','DP_gap','corrected_gap']].to_numpy(),hovertemplate='t=%{x:.3f}s<br>距离误差=%{y:.4f}<br>请求=%{customdata[0]} 返回=%{customdata[1]}<br>预算=%{customdata[2]}<br>基础收益=%{customdata[3]:.4f}<br>校正收益=%{customdata[4]:.4f}<extra>%{fullData.name}</extra>'))
example.update_layout(template='plotly_white',height=360,font=dict(family='Microsoft YaHei,Arial'),xaxis_title='窗口内时间（秒）',yaxis_title='距离误差（归一化）',legend=dict(orientation='h'))
html='<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>第二问最终实验</title><style>body{font:15px "Microsoft YaHei",Arial;color:#18394e;background:#f5f7fa;max-width:1250px;margin:32px auto;padding:0 24px}section{background:white;border:1px solid #e1e7ed;border-radius:12px;padding:20px;margin:20px 0}p{line-height:1.8;color:#536c7e}</style><h1>第二问完成版：从风险到行动价值</h1><p>最终模型：预算/时延近似信念状态 DP + 低维行动价值残差 + 资源条件保守切换。BO 已比较，未达到核心保留门槛。训练 CV 用于选模；验证与旧测试均为再评价。</p><section>'+dash.to_html(full_html=False,include_plotlyjs=True,config={'responsive':True,'displaylogo':False})+'</section><section><h2>验证集定期请求误差中位数实例</h2>'+example.to_html(full_html=False,include_plotlyjs=False,config={'responsive':True,'displaylogo':False})+'</section><p>图例可切换，悬停显示真实数值。校准不提供严格 95% 或物理安全保证。自然低质量只在合格参考点评分。页面内嵌运行库，可离线打开。</p></html>'
(FIG/'第二问_完成版交互总览.html').write_text(html,encoding='utf-8');save(FIG/'figure_manifest.json',dict(figures=manifest,code_sha256=sha(Path(__file__)),vector_page_width_inches=7.5,font='Microsoft YaHei embedded in PDF/SVG',smoothing=False,HTML_self_contained=True))
print('published 5 vector figure groups and offline HTML',flush=True)
