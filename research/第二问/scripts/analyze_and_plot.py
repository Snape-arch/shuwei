"""Chinese scientific report + vector figures + self-contained Plotly explorer."""
import platform
from q2_common import *
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import PercentFormatter
from matplotlib import font_manager
FIG=BASE/'figures';FIG.mkdir(exist_ok=True);DATA=FIG/'data';DATA.mkdir(exist_ok=True)
font=Path('C:/Windows/Fonts/msyh.ttc')
if font.exists():font_manager.fontManager.addfont(str(font))
mpl.rcParams.update({'font.family':'Microsoft YaHei','font.size':9,'axes.titlesize':10,'axes.labelsize':9,'xtick.labelsize':8,'ytick.labelsize':8,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.65,'grid.color':'#E5E9EE','grid.linewidth':.6,'axes.axisbelow':True,'savefig.facecolor':'white','figure.facecolor':'white','pdf.fonttype':42,'ps.fonttype':42,'svg.fonttype':'path','axes.unicode_minus':False,'legend.frameon':False,'legend.fontsize':8})
COL={'none':'#8D99A5','uniform':'#315572','raw_threshold':'#AEA69A','cal_threshold':'#B78354','greedy':'#9271B5','cov_dp':'#138D90','risk_dp':'#E78145','quality_dp':'#A9616B'}
NAME={'none':'无请求 P0','uniform':'定期请求','raw_threshold':'协方差阈值','cal_threshold':'经验区域阈值','greedy':'单次前瞻','cov_dp':'协方差规划','risk_dp':'经验风险规划','quality_dp':'质量增强规划'}
ROLE={'calibration':'校准环境','validation':'验证环境','test':'旧测试再评价'}
METHODS=list(NAME);SHOW=['uniform','greedy','cov_dp','risk_dp']
f=pd.read_parquet(OUT/'evaluation_windows.parquet');summary=pd.read_csv(OUT/'evaluation_summary.csv');recal=pd.read_csv(OUT/'recalibration_summary.csv');tr=pd.read_parquet(OUT/'primary_traces.parquet');cv=pd.read_csv(OUT/'training_cv_summary.csv');cfg=read(OUT/'frozen_policy_parameters.json')
primary=f[(f.scenario=='L1_B2_D0.1')&(f.cohort=='qualified')].copy();ps=summary[(summary.scenario=='L1_B2_D0.1')&(summary.cohort=='qualified')].copy()
manifest=[]
def output(fig,stem,title,source):
    fig.savefig(FIG/f'{stem}.png',dpi=240,bbox_inches='tight',pad_inches=.16)
    fig.savefig(FIG/f'{stem}.pdf',bbox_inches='tight',pad_inches=.12)
    fig.savefig(FIG/f'{stem}.svg',bbox_inches='tight',pad_inches=.12)
    manifest.append(dict(stem=stem,title=title,source=source,formats=['png','pdf','svg']))
    plt.close(fig)
def label(ax,letter,title):
    ax.set_title(title,loc='left',pad=12);ax.text(-.13,1.04,letter,transform=ax.transAxes,fontweight='bold',fontsize=13,color='#162E42')
def grid(ax):ax.grid(axis='y',zorder=0)
def mdtable(df,formats=None):
    formats=formats or {};cols=list(df.columns);out=['|'+'|'.join(cols)+'|','|'+'|'.join(['---']*len(cols))+'|']
    for _,r in df.iterrows():
        out.append('|'+'|'.join(format(r[c],formats[c]) if c in formats else str(r[c]) for c in cols)+'|')
    return '\n'.join(out)

# Environment-paired effects: do not pretend the thousands of frames are iid.
env=summarize(primary,['role','environment_id','method']);env.to_csv(DATA/'environment_metrics.csv',index=False,encoding='utf-8-sig');ps.to_csv(DATA/'main_metrics.csv',index=False,encoding='utf-8-sig')
paired=[];rng=np.random.default_rng(20261121)
for role in ['validation','test']:
    g=env[env.role==role].pivot(index='environment_id',columns='method',values='mse')
    for m in ['greedy','cov_dp','risk_dp','quality_dp']:
        ix=rng.integers(0,len(g),(20000,len(g)));a=g[m].to_numpy();b=g.uniform.to_numpy();boot=100*(1-a[ix].mean(axis=1)/b[ix].mean(axis=1))
        paired.append(dict(role=role,method=m,gain_percent=100*(1-a.mean()/b.mean()),environment_wins=int((a<b).sum()),environments=len(g),lo=float(np.quantile(boot,.025)),hi=float(np.quantile(boot,.975))))
paired=pd.DataFrame(paired);paired.to_csv(OUT/'paired_environment_effects.csv',index=False,encoding='utf-8-sig')
source=summarize(primary,['role','dataset','method']);source.to_csv(OUT/'source_summary.csv',index=False,encoding='utf-8-sig')
abl=pd.read_csv(OUT/'predictor_ablation_windows.csv');abls=summarize(abl,['role','method']);abls.to_csv(OUT/'predictor_ablation_summary.csv',index=False,encoding='utf-8-sig')

# Figure 1: outcomes, heterogeneity, cost, calibration.
fig,axs=plt.subplots(2,2,figsize=(11,7.2),layout='constrained')
ax=axs[0,0];y=np.arange(len(METHODS))
for role,offset,marker in [('validation',-.13,'o'),('test',.13,'D')]:
    g=ps[ps.role==role].set_index('method').loc[METHODS]
    ax.scatter(g.rmse,y+offset,c=[COL[m] for m in METHODS],marker=marker,s=33,zorder=3,label=ROLE[role])
ax.set_yticks(y,[NAME[m] for m in METHODS]);ax.invert_yaxis();ax.set_xlabel('均方根距离误差（归一化单位）');ax.grid(axis='x');ax.legend(loc='lower right');label(ax,'a','共同预算下的误差：每窗至多 2 次请求')
ax=axs[0,1];offset=0;envplot=[]
for role in ['validation','test']:
    g=env[env.role==role].pivot(index='environment_id',columns='method',values='mse')
    for e,row in g.iterrows():
        for m,d in [('cov_dp',-.12),('risk_dp',.12)]:
            val=100*(1-row[m]/row.uniform);ax.scatter(val,offset+d,s=30,color=COL[m],zorder=3);envplot.append(dict(role=role,environment_id=e,method=m,gain_percent=val))
        offset+=1
ax.axvline(0,color='#778591',lw=.8);ax.axhline(3.5,color='#DCE2E8',lw=.8);ax.set_yticks(range(8),['验证 '+str(i+1) for i in range(4)]+['旧测 '+str(i+1) for i in range(4)]);ax.invert_yaxis();ax.set_xlabel('相对定期请求的均方误差降幅（%）');ax.grid(axis='x');ax.legend(handles=[Line2D([],[],marker='o',ls='',color=COL[m],label=NAME[m]) for m in ['cov_dp','risk_dp']],loc='lower left');label(ax,'b','环境间差异：负值表示定期请求更好')
ax=axs[1,0];front=pd.read_csv(OUT/'cost_frontier_summary.csv')
for role,style in [('validation','--'),('test','-')]:
    for m in ['cov_dp','risk_dp']:
        g=front[(front.role==role)&(front.method==m)].sort_values('requests');ax.plot(g.requests,g.rmse,style+'o',color=COL[m],ms=4,lw=1.4,label=f'{NAME[m]} · {ROLE[role]}')
ax.set_xlabel('每窗平均请求次数（硬上限 2）');ax.set_ylabel('均方根距离误差');grid(ax);ax.legend(fontsize=7);label(ax,'c','费用权重只改变权衡，不用测试集再调参')
ax=axs[1,1]
for role,marker in [('validation','o'),('test','D')]:
    for m in SHOW:
        a=ps[(ps.role==role)&(ps.method==m)].iloc[0];b=recal[(recal.role==role)&(recal.scenario=='L1_B2_D0.1')&(recal.cohort=='qualified')&(recal.method==m)].iloc[0]
        ax.scatter(100*a.path_covered,100*b.path_coverage,s=40,color=COL[m],marker=marker)
ax.plot([70,100],[70,100],color='#BAC4CE',lw=.8);ax.axhline(95,color='#9FAAB5',ls=':',lw=1);ax.set(xlim=(72,94),ylim=(72,101),xlabel='直接迁移 Q1 区域：路径覆盖率（%）',ylabel='策略回放再校准：路径覆盖率（%）');grid(ax);label(ax,'d','路径覆盖：10 个检查点同时覆盖，无保证')
fig.suptitle('问题二首轮证据｜预算、延迟与误差代理',fontsize=15,fontweight='bold',color='#17354A')
output(fig,'01_主要证据','策略主要证据',[str(OUT/'evaluation_summary.csv'),str(OUT/'cost_frontier_summary.csv'),str(OUT/'recalibration_summary.csv')]);pd.DataFrame(envplot).to_csv(DATA/'paired_effects_plot.csv',index=False,encoding='utf-8-sig')

# Example selection is outcome-neutral across policies: median uniform loss.
v=primary[(primary.role=='validation')&(primary.method=='uniform')].sort_values(['mse','window_id']);wid=v.iloc[len(v)//2].window_id
ex=tr[tr.window_id==wid].copy();ex.to_csv(DATA/'example_trace.csv',index=False,encoding='utf-8-sig')
save(OUT/'example_selection.json',dict(window_id=wid,rule='validation qualified window at median uniform MSE; no search for planner gains',coordinate='largest reference coordinate span for display only, never policy input'))
ref=ex[ex.method=='uniform'].sort_values('k');axis=int(np.argmax(np.ptp(ref[['ref_x','ref_y','ref_z']].to_numpy(),axis=0)));coord='xyz'[axis]
fig,axs=plt.subplots(3,1,figsize=(10,7.8),height_ratios=[2.4,2,1.5],sharex=True,layout='constrained')
ax=axs[0];ax.plot(ref.time_s,ref['ref_'+coord],'-o',color='#182F42',ms=3,lw=1.7,label='合格记录参考')
for m in ['uniform','cov_dp','risk_dp']:
    g=ex[ex.method==m].sort_values('k');ax.plot(g.time_s,g['pred_'+coord],color=COL[m],lw=1.5,label=NAME[m])
g=ex[ex.method=='risk_dp'].sort_values('k');ax.fill_between(g.time_s,g['pred_'+coord]-g.radius,g['pred_'+coord]+g.radius,color=COL['risk_dp'],alpha=.1,lw=0,label='Q1 经验球的轴投影')
ax.set_ylabel(f'{coord.upper()} 坐标（归一化）');ax.legend(ncol=3,fontsize=8,loc='upper left');grid(ax);label(ax,'a','验证集定期请求误差中位数对应窗口（未挑最佳案例）')
ax=axs[1]
for m in ['uniform','cov_dp','risk_dp']:
    g=ex[ex.method==m].sort_values('k');err=np.linalg.norm(g[['pred_x','pred_y','pred_z']].to_numpy()-g[['ref_x','ref_y','ref_z']].to_numpy(),axis=1);ax.plot(g.time_s,err,'o-',ms=3,lw=1.3,color=COL[m],label=NAME[m])
ax.plot(g.time_s,g.radius,'--',lw=1,color=COL['risk_dp'],label='风险规划的 Q1 区域半径');ax.set_ylabel('三维距离 / 区域半径');grid(ax);ax.legend(ncol=2,fontsize=8);label(ax,'b','误差与区域大小：新观测不会在请求时立刻生效')
ax=axs[2]
for row,m in enumerate(['uniform','cov_dp','risk_dp']):
    g=ex[ex.method==m].sort_values('k');ax.hlines(row,0,1,color='#E3E8ED',lw=1)
    for _,event in g[g.request==1].iterrows():
        ax.plot([event.time_s,event.time_s+.1],[row,row],color=COL[m],lw=4,alpha=.35);ax.scatter(event.time_s,row,marker='^',s=55,color=COL[m]);ax.scatter(event.time_s+.1,row,marker='o',s=35,color=COL[m],facecolor='white',lw=1.4)
ax.set_yticks(range(3),[NAME[m] for m in ['uniform','cov_dp','risk_dp']]);ax.set_ylim(-.5,2.7);ax.set_xlabel('缺失窗口内的时间（秒）');ax.set_xlim(0,1.04);label(ax,'c','三角形为请求/采集，空心圆为返回；色段为 100 ms 延迟')
fig.suptitle('因果回放示例｜同一参考、同一预测器、同一预算',fontsize=14,fontweight='bold',color='#17354A');output(fig,'02_因果回放实例','因果时序实例',[str(OUT/'primary_traces.parquet')])

# Sensitivity: one factor changes, never portray a full factorial experiment.
fig,axs=plt.subplots(2,3,figsize=(11,6.4),layout='constrained')
groups=[('budget',[1,2,4],['L1_B1_D0.1','L1_B2_D0.1','L1_B4_D0.1'],'每窗请求预算'),('delay',[0,.1,.2],['L1_B2_D0','L1_B2_D0.1','L1_B2_D0.2'],'返回延迟（秒）'),('window',[.5,1,2],['L0.5_B2_D0.1','L1_B2_D0.1','L2_B2_D0.1'],'缺失窗口（秒）')]
sens=[]
for row,role in enumerate(['validation','test']):
    for col,(_,xx,ss,xlabel) in enumerate(groups):
        ax=axs[row,col]
        for m in ['greedy','cov_dp','risk_dp']:
            yy=[]
            for x,s in zip(xx,ss):
                g=summary[(summary.role==role)&(summary.scenario==s)&(summary.cohort=='qualified')].set_index('method');gain=100*(1-g.loc[m,'mse']/g.loc['uniform','mse']);yy.append(gain);sens.append(dict(role=role,scenario=s,method=m,gain_percent=gain))
            ax.plot(xx,yy,'o-',color=COL[m],lw=1.4,ms=4,label=NAME[m])
        ax.axhline(0,color='#8B98A4',ls='--',lw=.8);ax.set_xlabel(xlabel);ax.set_xticks(xx);grid(ax);label(ax,'abcdef'[row*3+col],ROLE[role]);
        if col==0:ax.set_ylabel('相对定期请求的 MSE 降幅（%）')
        if row==0 and col==2:ax.legend(fontsize=8)
fig.suptitle('稳健性检验｜分别改变一个条件，其余沿用主场景',fontsize=14,fontweight='bold',color='#17354A');output(fig,'03_单因素敏感性','预算延迟窗口敏感性',[str(OUT/'evaluation_summary.csv')]);pd.DataFrame(sens).drop_duplicates().to_csv(DATA/'sensitivity.csv',index=False,encoding='utf-8-sig')

# Calibration and natural quality evidence.
quality=pd.read_csv(ROOT/'C题数据处理/processed/quality_intervals.csv');bad=quality[quality.quality_class=='flagged_low_quality'].copy();bad.to_csv(DATA/'low_quality_runs.csv',index=False,encoding='utf-8-sig')
fig,axs=plt.subplots(2,2,figsize=(10.5,7),layout='constrained')
ax=axs[0,0]
for role,marker in [('validation','o'),('test','D')]:
    for m in SHOW:
        a=ps[(ps.role==role)&(ps.method==m)].iloc[0];b=recal[(recal.role==role)&(recal.scenario=='L1_B2_D0.1')&(recal.cohort=='qualified')&(recal.method==m)].iloc[0]
        ax.plot([a.mean_radius,b.mean_radius],[100*a.path_covered,100*b.path_coverage],'-',color=COL[m],alpha=.7,lw=1.2);ax.scatter([a.mean_radius,b.mean_radius],[100*a.path_covered,100*b.path_coverage],marker=marker,s=[20,46],color=COL[m],facecolors=['white',COL[m]])
ax.axhline(95,color='#A9B4BE',ls=':',lw=1);ax.set(xlabel='平均经验区域半径（归一化）',ylabel='完整检查点路径覆盖（%）');grid(ax);label(ax,'a','校准的代价：实心点为回放再校准之后')
ax=axs[0,1]
for s,c in zip(old.SOURCES,['#315572','#138D90','#E78145']):
    x=np.sort(bad.loc[bad.dataset==s,'observed_span_s']);ax.step(x,np.arange(1,len(x)+1)/len(x),where='post',lw=1.6,color=c,label=f'{s} (n={len(x)})')
ax.set_xscale('symlog',linthresh=.04);ax.set_xlabel('质量差连续段的已观测跨度（秒）');ax.set_ylabel('连续段经验累积分布');ax.yaxis.set_major_formatter(PercentFormatter(1));ax.legend(fontsize=8);grid(ax);label(ax,'b','跨度 0 表示仅一帧；边界段可能被截断')
ax=axs[1,0];stress=summary[(summary.scenario=='L1_B2_D0.1')&(summary.cohort=='natural_stress')]
for role,offset,marker in [('validation',-.1,'o'),('test',.1,'D')]:
    g=stress[stress.role==role].set_index('method');ax.scatter([g.loc[m,'rmse'] for m in SHOW],np.arange(4)+offset,c=[COL[m] for m in SHOW],s=38,marker=marker,label=f'{ROLE[role]} n={int(g.windows.iloc[0])}')
ax.set_yticks(range(4),[NAME[m] for m in SHOW]);ax.invert_yaxis();ax.set_xlabel('自然降质窗口：合格检查点的 RMSE');ax.legend(fontsize=8);ax.grid(axis='x');label(ax,'c','坏坐标不计为真值，结果是恢复场景诊断')
ax=axs[1,1];qa=pd.read_csv(OUT/'quality_recovery_diagnostics.csv');qr=[]
for role in ['calibration','validation','test']:
    g=qa[qa.role==role];w=weights(g);qr.append(dict(role=role,brier_markov=float(w@g.brier_markov),brier_stationary=float(w@g.brier_stationary),bad_frames=int(g.bad_frames.sum()),frames=int(g.frames.sum())))
qrs=pd.DataFrame(qr);x=np.arange(3);ax.bar(x-.16,qrs.brier_stationary,width=.3,color='#BBC7D0',label='稳态概率');ax.bar(x+.16,qrs.brier_markov,width=.3,color='#138D90',label='时间转移模型');ax.set_xticks(x,[ROLE[r] for r in qrs.role]);ax.set_ylabel('0.2 秒后质量 Brier 分数（越小越好）');ax.legend();grid(ax);label(ax,'d','质量可预测性与策略增益是两个不同问题')
fig.suptitle('概率区域与自然降质｜分开检查可靠性和决策价值',fontsize=14,fontweight='bold',color='#17354A');output(fig,'04_校准与自然质量','区域可靠性和自然质量',[str(OUT/'recalibration_summary.csv'),str(ROOT/'C题数据处理/processed/quality_intervals.csv')]);qrs.to_csv(OUT/'quality_summary.csv',index=False,encoding='utf-8-sig')

# Growth, risk calibration, and runtime.
growth=pd.read_parquet(OUT/'missing_duration_growth.parquet');gg=[]
for (role,k),g in growth.groupby(['role','k']):
    w=weights(g);gg.append(dict(role=role,k=k,age=float(w@g.age),mde=float(w@g.distance),rmse=float(np.sqrt(w@g.squared_error))))
gg=pd.DataFrame(gg);gg.to_csv(DATA/'error_growth.csv',index=False,encoding='utf-8-sig')
fig,axs=plt.subplots(1,3,figsize=(11,3.8),layout='constrained');ax=axs[0]
for role,c in [('calibration','#95A6B4'),('validation','#E78145'),('test','#138D90')]:
    g=gg[gg.role==role].sort_values('k');ax.plot(g.age,g.mde,color=c,label=ROLE[role],lw=1.8)
ax.set_xlabel('无新观测时长（秒）');ax.set_ylabel('平均距离误差（归一化）');grid(ax);ax.legend(fontsize=7);label(ax,'a','连续合格 2 秒窗口中的误差增长')
ax=axs[1];bins=[]
for role,marker in [('validation','o'),('test','D')]:
    g=tr[(tr.role==role)&(tr.method=='none')&(tr.cohort=='qualified')].copy();g['y']=np.sum((g[['pred_x','pred_y','pred_z']].to_numpy()-g[['ref_x','ref_y','ref_z']].to_numpy())**2,axis=1)
    a=(1-np.exp(-4*g.age))/4;X=np.c_[np.ones(len(g)),3*g.V,a*a*g.speed2,3*g.V*g.last_bad]
    for m,pred in [('cov_dp',3*g.V.to_numpy()),('risk_dp',X@np.asarray(cfg['heads']['risk']['beta']))]:
        edges=np.unique(np.quantile(pred,np.linspace(0,1,7)));idx=np.clip(np.digitize(pred,edges[1:-1]),0,len(edges)-2)
        for b in np.unique(idx):
            use=idx==b;h=g.loc[use];w=weights(h);xx=float(w@pred[use]);yy=float(w@h.y);bins.append(dict(role=role,proxy=m,bin=int(b),predicted_mse=xx,observed_mse=yy));ax.scatter(xx,yy,color=COL[m],marker=marker,s=30)
ax.plot([.01,100],[.01,100],color='#ADB8C2',ls='--',lw=1);ax.set(xscale='log',yscale='log',xlabel='误差代理（分箱均值）',ylabel='实测平方误差（分箱均值）');ax.legend(handles=[Line2D([],[],marker='o',ls='',color=COL[m],label=NAME[m]) for m in ['cov_dp','risk_dp']],fontsize=7);grid(ax);label(ax,'b','误差代理改善不等于行动排序改善')
ax=axs[2];runtime=pd.read_csv(OUT/'runtime_samples.csv');rt=runtime.groupby('method').ms_per_window.agg(['median',lambda x:x.quantile(.95)]).reindex(SHOW);rt.columns=['median_ms','p95_ms'];rt.to_csv(OUT/'runtime_summary.csv',encoding='utf-8-sig');x=np.arange(4);ax.bar(x,rt.median_ms,color=[COL[m] for m in SHOW],width=.5);ax.vlines(x,rt.median_ms,rt.p95_ms,color='#263D50',lw=1.1);ax.scatter(x,rt.p95_ms,color='#263D50',marker='_',s=30);ax.set_xticks(x,[NAME[m] for m in SHOW],rotation=30,ha='right');ax.set_ylabel('每个 1 秒窗口回放耗时（毫秒）');grid(ax);label(ax,'c','本机中位数与 P95：不含加载及绘图')
fig.suptitle('机理诊断｜误差增长、风险失配与计算开销',fontsize=14,fontweight='bold',color='#17354A');output(fig,'05_机理与计算诊断','误差代理与计算诊断',[str(OUT/'missing_duration_growth.parquet'),str(OUT/'primary_traces.parquet'),str(OUT/'runtime_samples.csv')]);pd.DataFrame(bins).to_csv(DATA/'risk_proxy_bins.csv',index=False,encoding='utf-8-sig')

# Empirical tolerance scenarios, not business tolerances or safety certificates.
tol=[]
for role in ['calibration','validation','test']:
    for multiple in [.25,.5,1.]:
        delta=multiple*cfg['training_rms'];covers=[]
        for k in range(1,21):
            g=growth[(growth.role==role)&(growth.k==k)];covers.append(float(weights(g)@(g.distance<=delta)))
        first=next((i for i,c in enumerate(covers) if c<.95),len(covers));tol.append(dict(role=role,delta=delta,training_rms_multiple=multiple,empirical_prefix_s=round(first*.1,1),first_checkpoint_coverage=covers[0],scope='qualified-2s-cohort, marginal checkpoint coverage >=95% until first failure; not a safety guarantee'))
pd.DataFrame(tol).to_csv(OUT/'illustrative_tolerance_duration.csv',index=False,encoding='utf-8-sig')

# Self-contained interactive HTML: embedded JS, no external CDN at view time.
sys.path.insert(0,str(BASE/'.deps'));import plotly;import plotly.graph_objects as go
from plotly.subplots import make_subplots
interactive=make_subplots(rows=1,cols=2,subplot_titles=('每个环境的误差—请求权衡','不同预算/延迟/窗口的相对收益'))
for m in METHODS:
    g=env[env.role.isin(['validation','test'])& (env.method==m)]
    interactive.add_trace(go.Scatter(x=g.requests,y=g.rmse,mode='markers',name=NAME[m],marker=dict(size=10,color=COL[m],symbol=['circle' if r=='validation' else 'diamond' for r in g.role]),customdata=g[['role','environment_id','mde']].to_numpy(),hovertemplate='%{customdata[0]}<br>%{customdata[1]}<br>RMSE=%{y:.4f}<br>MDE=%{customdata[2]:.4f}<br>请求=%{x:.3f}<extra>%{fullData.name}</extra>'),row=1,col=1)
for m in ['greedy','cov_dp','risk_dp']:
    for role,dash in [('validation','dash'),('test','solid')]:
        g=pd.DataFrame(sens).drop_duplicates();g=g[(g.method==m)&(g.role==role)]
        interactive.add_trace(go.Scatter(x=g.scenario,y=g.gain_percent,mode='lines+markers',name=NAME[m]+' · '+ROLE[role],line=dict(color=COL[m],dash=dash),hovertemplate='%{x}<br>MSE 降幅=%{y:.2f}%<extra>%{fullData.name}</extra>'),row=1,col=2)
interactive.update_layout(template='plotly_white',height=550,font=dict(family='Microsoft YaHei, Arial',size=12),margin=dict(l=60,r=25,t=55,b=85),legend=dict(orientation='h',y=-.25));interactive.update_yaxes(title_text='RMSE（归一化）',row=1,col=1);interactive.update_xaxes(title_text='平均请求次数',row=1,col=1);interactive.update_yaxes(title_text='相对定期请求的 MSE 降幅（%）',row=1,col=2)
example=go.Figure()
for m in ['uniform','cov_dp','risk_dp']:
    g=ex[ex.method==m].sort_values('k');example.add_trace(go.Scatter(x=g.time_s,y=g['pred_'+coord],mode='lines+markers',name=NAME[m],line=dict(color=COL[m]),customdata=g[['request','arrival','remaining','age']].to_numpy(),hovertemplate='t=%{x:.3f}s<br>预测=%{y:.4f}<br>请求=%{customdata[0]} 返回=%{customdata[1]}<br>剩余预算=%{customdata[2]}<br>信息年龄=%{customdata[3]:.3f}s<extra>%{fullData.name}</extra>'))
example.add_trace(go.Scatter(x=ref.time_s,y=ref['ref_'+coord],name='合格记录参考',line=dict(color='#17354A',dash='dot')));example.update_layout(template='plotly_white',height=420,font=dict(family='Microsoft YaHei,Arial'),xaxis_title='窗口内时间（秒）',yaxis_title=f'{coord.upper()} 坐标（归一化）',legend=dict(orientation='h'))
html='<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>第二问科研图表</title><style>body{margin:36px auto;max-width:1400px;padding:0 28px;background:#f5f7fa;color:#18364a;font-family:"Microsoft YaHei",Arial}section{background:white;padding:24px;border-radius:12px;margin:22px 0;border:1px solid #e0e6ec}h1{font-size:30px}p{line-height:1.8;color:#526777}small{color:#6f7f8c}</style></head><body><h1>第二问 · 受约束再观测的首轮证据</h1><p>可缩放、悬停查看环境数据，并点击图例隐藏曲线。主场景：1 秒缺失窗口 / 最多 2 次请求 / 100 ms 返回延迟。误差采用记录参考的归一化坐标。</p><section><h2>共同条件下的比较</h2>'+interactive.to_html(full_html=False,include_plotlyjs=True,config={'responsive':True,'displaylogo':False})+'</section><section><h2>验证集中的中位数实例</h2>'+example.to_html(full_html=False,include_plotlyjs=False,config={'responsive':True,'displaylogo':False})+'</section><p>验证与旧测试均在第一问中用过；环境数量少。经验区域与回放校准均不构成物理安全或严格 95% 保证。自然降质只在合格检查点评分。交互页面未连接原始隐藏数据，也不参与策略。</p><small>数据与代码见第二问/results、第二问/scripts。Plotly '+plotly.__version__+'，页面内嵌所需 JavaScript，可离线打开。</small></body></html>'
(FIG/'交互式结果总览.html').write_text(html,encoding='utf-8');save(FIG/'figure_manifest.json',dict(figures=manifest,matplotlib=mpl.__version__,plotly=plotly.__version__,style='vector-first; restrained palette; no smoothing or generated data; paired environments',code_sha256=sha(Path(__file__)),data_files=[str(p.relative_to(ROOT)) for p in DATA.glob('*.csv')],html_self_contained=True))

# Chinese results report: generated metrics, hand-written logic and limitations.
tbl=ps[ps.role.isin(['validation','test'])][['role','method','mse','mde','requests','path_covered']].copy();tbl['role']=tbl.role.map(ROLE);tbl['method']=tbl.method.map(NAME);tbl.columns=['数据角色','方法','均方误差','平均距离误差','请求数','原区域路径覆盖']
bt=abls[abls.role.isin(['validation','test'])].copy();bt['role']=bt.role.map(ROLE)
qa_ab=pd.read_csv(OUT/'quality_term_ablation.csv');changed=int(qa_ab.schedule_changed.sum())
counts=primary[primary.method=='none'].groupby('role').size().to_dict();stresscounts=f[(f.scenario=='L1_B2_D0.1')&(f.cohort=='natural_stress')&(f.method=='none')].groupby('role').size().to_dict()
pairtable=paired.copy();pairtable['role']=pairtable.role.map(ROLE);pairtable['method']=pairtable.method.map(NAME)
factors=read(OUT/'replay_path_calibration.json')['factors'];ct=recal[(recal.scenario=='L1_B2_D0.1')&(recal.cohort=='qualified')&recal.role.isin(['validation','test'])&recal.method.isin(SHOW)].copy()
report=f'''# 问题二第一轮实验：方案完善、证据与下一步

日期：2026-11-21。当前完成因果回放、训练环境外风险拟合、共同条件比较、七组资源场景、经验路径再校准及自然质量诊断。本轮不是问题二最终最优确认，也没有改动第一问冻结模型与原论文。

## 1. 本轮能支持什么

收到方案的逻辑成立：请求价值必须通过“返回后减少多少未来误差”评价，并受预算、返回延迟和剩余窗口共同限制。有限预算/延迟规划值得保留；经验风险项只有局部收益，质量项尚未带来行动收益。因此，**保留近似信念状态决策框架，先把风险代理与决策收益的关系打磨好，不急于再加 BO 或强化学习。**

按预先声明的主损失均方误差，验证集单次前瞻最低；经验风险规划的平均距离误差最低。协方差规划在旧测试更好，但不能根据这一点反向宣布它是验证集选出的最优方法。当前没有足够证据确认唯一最终策略。不同指标排序的差异本身应解释：均方误差更受少数大偏差窗口影响。

## 2. 共同协议及数据支持

主场景为每窗 1 秒、最多 2 次请求、100 毫秒延迟；每 100 毫秒检查一次，采集时刻均为原始记录实际存在的时间戳。先处理已返回包并预测评分，再决定本时刻是否请求。因此即使零延迟，本次动作也不倒改已经产生的本时刻预测。一个请求在途时不能重复发起请求，发出即计费。

窗口起点间隔 1 秒，至少 0.5 秒可见历史。主要结果要求整个底层窗口均为合格参考；校准/验证/旧测试分别有 {counts.get('calibration')} / {counts.get('validation')} / {counts.get('test')} 个单手窗口。自然降质窗口分别 {stresscounts.get('calibration')} / {stresscounts.get('validation')} / {stresscounts.get('test')} 个，只在其中合格检查点评分。后者在旧测试只涉及两个环境，不据此概括普遍遮挡性能。环境—记录—手—窗口逐级等权，不能把帧当作独立样本。

12 个第一问拟合环境按三折进行环境外回放。每个外层风险头使用嵌套内层基模型生成的训练误差，避免留出环境间接进入它的基模型。最终头用三折环境外误差拟合，阈值仅用训练环境外结果选定。策略参数和协议在问题二测试前存入 `policy_freeze.json`。验证和测试已在第一问反复使用，因此只称旧划分再评价。

**题面指定的回放附件仍未找到**，这些数值属于本地声明的条件，不代替官方规则。归一化尺度沿用第一问；不把单位写成米。

## 3. 为什么这样递进

无请求 P0 说明纯外推误差；定期请求检验“只要定期刷新是否已经足够”。协方差阈值与经验区域阈值仅看当前风险，可能过早花尽预算；单次前瞻比较下一次请求的全窗口净收益，但没有同时安排多次请求。协方差规划在同一窗口比较受约束的完整行动序列。

协方差规划的困难是：相同来源、初始协方差和时间条件下，它几乎不知道人正在怎样运动。于是经验风险头增加最后可见速度与信息年龄的交互项。训练外误差拟合的非负系数为 `{cfg['heads']['risk']['beta']}`，分别对应常数、3V、A(age)^2‖v_last‖²、质量项。常数项对固定窗口的行动排序抵消；真正改变动作的是运动项相对协方差的权重。

对未来观测创新使用二阶矩近似，速度后验均值平方的期望增加 3 Kv² S。质量概率由训练二状态时间转移近似产生。离散行动树使用 Bellman 递归；连续均值、未来质量和经验损失仍是近似，所以“求解行动树”不等于“真实过程的全局最优策略”。未独立抽取各时距 Student 误差充当整条轨迹。

## 4. 主场景结果

{mdtable(tbl,{'均方误差':'.4f','平均距离误差':'.4f','请求数':'.2f','原区域路径覆盖':'.2%'})}

主场景各主动策略均基本用满两次预算；这里的精度差异主要来自请求安排，而非使用更多观测。请求费用每次为一个抽象单位，主损失没有附加主观费用权重；费用权重变化单列为误差—请求数曲线。定期请求使用接近窗口三分之一与三分之二的时刻。

无请求预测器消融（与主动策略比较分开解释）：

{mdtable(bt[['role','method','mse','mde']],{'mse':'.4f','mde':'.4f'})}

相对定期请求的环境配对均方误差降幅及描述性环境 bootstrap 区间：

{mdtable(pairtable[['role','method','gain_percent','environment_wins','environments','lo','hi']],{'gain_percent':'.2f','lo':'.2f','hi':'.2f'})}

每个划分仅四个环境，区间用于展示环境差异，不能理解成大量独立记录带来的高置信度结论。完整来源分组保存在 `source_summary.csv`。

## 5. 增强项为什么没有稳定胜出

**经验运动项有动机，但误差拟合不等于决策学习。** 风险头预测的是给定陈旧状态下的平均误差，策略需要比较“现在请求与稍后请求”的误差差值。动作改变状态分布，训练探索与最终策略分布也不同。非负平方速度项不能刻画后续反向运动或停止，且拟合目标容易受重尾大误差影响。本轮证据支持其在验证平均距离上的局部作用，不支持跨环境全面优越。下轮应检验行动收益排序，而非只继续提高风险回归拟合度。

**质量项当前没有有效决策增益。** 环境外探索中，收到坏观测后仍有合格参考可评分的行数为 {cfg['heads']['quality']['qualified_after_bad_rows']}，涉及 {cfg['heads']['quality']['after_bad_environments']} 个环境；这些行含同窗不同探索方案与相邻检查点，不是独立样本。固定正则化后质量系数约 {cfg['heads']['quality']['beta'][3]:.6f}。主场景把同一质量头的质量系数置零，{len(qa_ab)} 个窗口中 {changed} 个行动序列改变。这是直接消融，不能以质量时间预测有效替代策略有效。

本轮所有滤波器沿用固定 R，质量只进入经验损失，不把“读到坏数据”变成“观测自动失效”或改小 R。质量建模的下一步应先检验坏包何时损害后续合格参考，而不是直接堆叠隐状态。

## 6. 不确定性、容忍度与缺失时长

Q1 的边际经验区域迁移后，十个检查点同时覆盖明显低于名义单点水平。固定策略后，在四个校准环境用最大归一化窗口误差拟合路径膨胀因子。覆盖增加的同时区域变大，图 04 同时展示两者。

{mdtable(ct[['role','method','path_coverage','mean_radius','factor']],{'path_coverage':'.2%','mean_radius':'.4f','factor':'.4f'})}

这是经验回放校准：没有交换性、跨环境数量与策略迁移条件支撑严格 95% 保证。覆盖对象仅为检查点记录坐标，不包含检查点之间的连续轨迹或物理安全。

`illustrative_tolerance_duration.csv` 用训练无请求 RMS 的 0.25/0.5/1 倍作为**示例容忍度**，输出从首检查点开始连续满足经验边际 95% 覆盖的时长；不把数据分位数当作业务允许误差。若首检查点已不满足，报告 0 秒，而不虚构可安全预测时长。图 05 给出 0.1–2 秒的实测误差增长。

## 7. 稳健性、自然降质与计算

图 03 分别改变窗口 0.5/1/2 秒、预算 1/2/4、延迟 0/0.1/0.2 秒，参数不重调。它是单因素检验，不是完整笛卡尔积。定期请求也受相同在途限制，未返回前不再请求；在高预算、较长延迟条件下不一定花满额度，实际请求数均保留在表中。无请求方案不应随预算或延迟变化；分析脚本也会检查这一不变量。

敏感性暴露了比主场景排序更有价值的堵点：单次前瞻在预算增加到 4 时明显退化，旧测试的均方误差超过同条件定期请求两倍；它每次只优化一次未来请求，可能把后续可用请求的安排推得过晚。经验风险规划在该条件也未超过定期请求，而协方差完整规划仍有改善。另一方面，零延迟的验证场景下，协方差规划比定期请求差约 20%；所以完整规划也不是无条件优越，工作风险失配必须继续处理。不能只挑主场景的正向结果写结论。

源质量标记连续段共 {len(bad)} 段，累计 {int(bad.frames.sum())} 个手部帧。已观测跨度中位数为 {float(bad.observed_span_s.median()):.4f} 秒；一帧段跨度为零，边界段有删失。不能直接把所有标记都称为真实视觉遮挡，也不能据其坐标计算真实位置误差。

质量时间模型在保留环境上的 Brier 分数与稳态基线见 `quality_summary.csv`。自然降质窗口误差仅为恢复时的参考诊断，有选择性且样本少。人工遮蔽是在原本有合格记录的窗口隐藏信息，两者结论不互换。

本机完整 1 秒原生回放窗口的耗时中位数/P95 见 `runtime_summary.csv`，包括 Python 调用和输出数组分配，不含数据读取、模型训练与绘图；也不是机器人端到端延迟。原生内核降低了批量行动树回放的开销，不作为模型创新本身。

## 8. 审计结果与可复现性

第一问接口 60 个时点的均值对照最大差异约 1.6e-14；72 组预算/时延检查通过。24 组离散协方差行动树结果与独立枚举行动序列的最小目标值一致。12 组自适应策略隐藏未来替换检查通过。全量评价 {read(OUT/'evaluation_audit.json')['scored_windows']} 个“窗口—策略—场景”条目中没有预算或过早使用违规，不能把该条目数当独立窗口数。

主场景逐请求日志记录 request/capture/arrival/first-use 四个时刻；敏感性场景逐轨迹都做检查，保存窗口汇总而未保存所有逐帧事件。策略计算只接收信念状态与公共时钟，隐藏坐标只在返回时由回放器读取。

执行顺序：`run_experiments.py --stage verify` → `check_planner.py` → `run_experiments.py --stage train` → `run_experiments.py --stage evaluate` → `diagnostics.py` → `analyze_and_plot.py`。绘图用 Matplotlib 矢量 PDF/SVG 和高分辨率 PNG；交互总览用 Plotly 自包含 HTML，不依赖在线 CDN。所有图的源数据在 `figures/data`。

## 9. 下一轮优先工作与论文逻辑

1. 优先补齐/核对官方回放附件。若新规则不同，版本化重跑，保留本轮结果。
2. 在不看新测试结果的前提下声明最终主指标和策略选择准则。不能因旧测试中协方差规划较好就回选，再称测试独立确认。
3. 对最大损失窗口做机制核查：方向翻转、快速停止、长期运动、质量恢复，检验经验项在这些情况下是否错误提前请求。
4. 下一候选以行动价值差为学习对象：在训练环境用共同回放比较合法请求时刻，学习误差改善的排序或保守下界；使用嵌套环境外策略评估，防止把事后最优时刻暴露给在线策略。
5. 质量项仅在独立支持增多或失效模式明确时扩展。暂缓 BO、复杂强化学习及无依据的严格共形保证。

第五章写作顺序建议：5.1 将问题转成预算/时延决策 → 5.2 因果回放与可见信息 → 5.3 风险代理与误差增长 → 5.4 有限时域请求/等待模型与近似求解 → 5.5 参数、选择与实验 → 5.6 主要对照及增强项消融 → 5.7 覆盖/资源/自然质量稳健性 → 5.8 结论与第三问接口。先说明动机和转移机制，再用实验回答它们；不把实验日志逐条搬进论文。

## 10. 文献与方法边界

- [Sinopoli 等：Kalman Filtering with Intermittent Observations](https://www2.eecs.berkeley.edu/Pubs/TechRpts/2003/4079.html)：间歇观测滤波的基础参考；本文没有直接借其结论保证本数据或策略最优。
- [Zaffran 等，2022：Adaptive Conformal Predictions for Time Series](https://proceedings.mlr.press/v162/zaffran22a.html)：时序依赖要求专门处理，普通交换性结论不能直接套用。
- [Zhou 等，2024：Conformalized Adaptive Forecasting of Heterogeneous Trajectories](https://proceedings.mlr.press/v235/zhou24l.html)：完整轨迹预测集合的相关研究；本轮只做经验路径膨胀，没有声称实现其方法或满足其保证条件。
- [Plotly 官方 HTML 导出](https://plotly.com/python/interactive-html-export/)：交互图随 HTML 内嵌运行库，可以离线查看。
'''
(BASE/'报告/第一轮_建模评估与实验结论.md').write_text(report,encoding='utf-8')
print('saved five vector figure sets, interactive HTML, and Chinese report',flush=True)
