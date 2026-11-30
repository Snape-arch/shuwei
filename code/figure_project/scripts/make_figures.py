# AI-assisted: OpenAI Codex / GPT-6.1 Sol (gpt-6.1-sol), OpenAI.
# Model release date: 2026-09-29; source: https://deploymentsafety.openai.com/gpt-6-1-sol
# Documented use: 2026-11-20--2026-11-23.
"""Vector figures from frozen results. Run --collect once, then from packaged figure_data."""
from pathlib import Path
import json,hashlib,shutil,argparse
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch,Rectangle,FancyArrowPatch
from matplotlib.lines import Line2D

P=Path(__file__).resolve().parents[1];ROOT=P.parents[1];DATA=P/'figure_data';FIG=P/'figures';QA=P/'QA'
NAVY='#24486B';TEAL='#087F8C';GOLD='#C99845';RUST='#BA644C';GRAY='#8494A4';INK='#192C41';LIGHT='#F1F5F9';LINE='#C8D3DE';PURPLE='#8270A8'
plt.rcParams.update({'font.family':'Arial','font.size':9.2,'axes.titlesize':10,'axes.labelsize':9,'xtick.labelsize':8.3,'ytick.labelsize':8.3,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.7,'axes.edgecolor':'#697B8B','text.color':INK,'axes.labelcolor':INK,'xtick.color':INK,'ytick.color':INK,'xtick.major.width':.7,'ytick.major.width':.7,'pdf.fonttype':42,'ps.fonttype':42,'svg.fonttype':'none','figure.facecolor':'white','savefig.facecolor':'white','mathtext.fontset':'dejavusans'})
MAN=[]
def read(name):return pd.read_csv(DATA/name)
def save(fig,name,sources,meaning):
    for ext in ['pdf','svg','png']:fig.savefig(FIG/f'{name}.{ext}',dpi=240 if ext=='png' else 160,bbox_inches='tight',pad_inches=.06)
    plt.close(fig);MAN.append(dict(figure=name,sources=sources,meaning=meaning))
def panel(ax,letter,title):
    ax.set_title(title,loc='left',pad=9,fontsize=9.8,fontweight='bold');ax.text(-.14,1.08,letter,transform=ax.transAxes,fontweight='bold',fontsize=12,va='bottom')
def box(ax,x,y,w,h,title,body,accent=TEAL,fs=10):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.008,rounding_size=.018',fc='white',ec=LINE,lw=.9))
    ax.add_patch(Rectangle((x+.008,y+h-.052),w-.016,.045,color=accent,alpha=.12,lw=0))
    ax.text(x+.025,y+h-.034,title,va='center',weight='bold',fontsize=fs,color=INK)
    ax.text(x+.025,y+h-.076,body,va='top',fontsize=fs-1.0,linespacing=1.55,color=INK)
def arrow(ax,a,b,color=NAVY,dashed=False,rad=0):
    ax.add_patch(FancyArrowPatch(a,b,arrowstyle='-|>',mutation_scale=10,lw=1.1,color=color,linestyle='--' if dashed else '-',connectionstyle=f'arc3,rad={rad}'))
def collect():
    DATA.mkdir(exist_ok=True,parents=True);manifest=[]
    mapping={
      'q1_means.csv':'第一问/定稿包/表格/状态与均值模型_第二轮同预算.csv',
      'q1_probability.csv':'第一问/定稿包/表格/validation_逐时距.csv',
      'q1_memory.csv':'第一问/升级研究/results/diagnostics_velocity_memory_common_origins.csv',
      'q2_summary.csv':'第二问/完成研究/results/evaluation_summary.csv',
      'q2_environment.csv':'第二问/完成研究/results/environment_summary.csv',
      'q2_cv.csv':'第二问/完成研究/results/robust_cv_summary.csv',
      'q2_path.csv':'第二问/完成研究/results/path_recalibration_summary.csv',
      'q2_search.csv':'第二问/完成研究/results/parameter_search.csv',
      'q2_grid.csv':'第二问/收尾定稿/results/完整时域_强度门控网格.csv',
      'q2_policy.json':'第二问/完成研究/results/final_policy.json',
      'q3_precision.csv':'第三问/第三轮研究/results/summary_precision.csv',
      'q3_clean_effects.csv':'第三问/第三轮研究/results/effects_vs_clean.csv',
      'q3_timing.csv':'第三问/第三轮研究/results/matched_timing_summary.csv',
      'q3_trials.csv':'第三问/第三轮研究/results/trials_precision.csv',
      'tasks.csv':'C题数据处理/metadata/Restocking_Problem_and_Data_EN/Restocking_Tasks_and_Constraints/tasks.csv'}
    for name,rel in mapping.items():
        src=ROOT/rel;shutil.copy2(src,DATA/name);manifest.append(dict(output=name,original=rel,sha256=hashlib.sha256(src.read_bytes()).hexdigest()))
    original=ROOT/'第二问/完成研究/results/primary_traces.parquet'
    all_traces=pd.read_parquet(original)
    flips=all_traces[(all_traces.role=='validation')&(all_traces.method=='final')&(all_traces.request!=all_traces.base_action)&all_traces.legal&~all_traces.outside].sort_values(['window_id','k'])
    chosen=flips.iloc[0];example=dict(window_id=chosen.window_id,selection='lexicographically first validation window with a legal in-support action flip; not selected by error gain',first_flip_time=float(chosen.time_s),base_gap=float(chosen.DP_gap),corrected_gap=float(chosen.corrected_gap))
    d=all_traces[all_traces.window_id==example['window_id']];d.to_csv(DATA/'q2_example.csv',index=False);(DATA/'q2_example_selection.json').write_text(json.dumps(example,indent=2),encoding='utf-8')
    manifest.append(dict(output='q2_example.csv',original=str(original.relative_to(ROOT)),selection=example))
    for m in ['adaptive_clean','feedback_adaptive']:
        rel=f'第三问/第三轮研究/results/runs_confirmation/{m}/S3_a1_b0.5_events.parquet';d=pd.read_parquet(ROOT/rel);d=d[d.seed==2026112200]
        cols=['action_index','time_before','time_after','action','job_id','service_start','completion_time','equipment_available','censored','observed_service_s']
        if 'feedback_beliefs' in d:cols+=['feedback_beliefs']
        d[cols].to_csv(DATA/f'q3_trace_{m}.csv',index=False);manifest.append(dict(output=f'q3_trace_{m}.csv',original=rel,selection='S3, nominal mapping, first new seed 2026112200; not chosen by gain'))
    (QA/'figure_source_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')

def overview():
    fig,ax=plt.subplots(figsize=(7.2,4.9));ax.set(xlim=(0,1),ylim=(0,1));ax.axis('off')
    ax.add_patch(FancyBboxPatch((.01,.01),.98,.98,boxstyle='round,pad=.005,rounding_size=.025',fc='#F6F9FC',ec=LINE,lw=.8))
    ax.add_patch(FancyBboxPatch((.025,.905),.95,.07,boxstyle='round,pad=.005,rounding_size=.018',fc=NAVY,ec=NAVY))
    ax.text(.5,.941,'FROM INCOMPLETE OBSERVATIONS TO RESOURCE DECISIONS',ha='center',va='center',fontsize=11.1,weight='bold',color='white')
    ax.text(.045,.863,'01  DATA & ACCESS',fontsize=9.3,weight='bold')
    for x,title,body in [(.045,'Human operation records','EgoDemo / EgoPro / EgoStandard'),(.365,'Integrity & common split','69 records / 24 environments'),(.685,'Online access','Disclosed prefixes / returned data')]:
        box(ax,x,.718,.27,.113,title,body,NAVY,8.4)
    for x in [.18,.50,.82]:arrow(ax,(x,.711),(x,.635))
    ax.text(.025,.662,'02  MODELING',fontsize=9.3,weight='bold')
    box(ax,.045,.375,.27,.252,'Q1  Infer the motion state','Position + velocity (6D / hand)\nFinite-memory Kalman filter\nQuality-risk side branch\nStudent density + empirical sets',TEAL,9.4)
    box(ax,.365,.375,.27,.252,'Q2  Acquire information','Budget + return-delay planning\nPaired action-gap correction\nResource switch + support gate\nUpdate only after arrival',NAVY,9.4)
    box(ax,.685,.375,.27,.252,'Q3  Learn and schedule','Prefix-conditioned duration\nReturned service feedback\nFamily posterior update\nCommon-scenario rolling policy',GOLD,9.4)
    arrow(ax,(.315,.506),(.364,.506),TEAL);arrow(ax,(.636,.506),(.684,.506),NAVY,True)
    ax.text(.34,.341,'Posterior + capture time',fontsize=7.5,ha='center')
    ax.text(.66,.341,'Information-value principle',fontsize=7.5,ha='center')
    ax.text(.025,.292,'03  EVALUATION',fontsize=9.3,weight='bold')
    for x,title,body,col in [(.045,'State / distribution evidence','RW3 vs CV6 / CA9 / damping\nDistance, density and set coverage',TEAL),(.365,'Observation evidence','Common windows / budgets / delay\nError, requests and coverage--size',NAVY),(.685,'Scheduling evidence','Paired seeds / 5 duration mappings\nPunctuality, risk, cost and work',GOLD)]:
        box(ax,x,.112,.27,.145,title,body,col,8.3)
        arrow(ax,(x+.135,.37),(x+.135,.265),col)
    ax.text(.5,.047,'Independent trial resets  |  Frozen comparisons  |  Event-level compliance audit',ha='center',fontsize=8.6,color=INK)
    fig.subplots_adjust(left=.01,right=.99,top=.99,bottom=.01)
    save(fig,'01_overall_framework',[],'Original schematic; direct program dependency separated from conceptual progression')

def memory():
    d=read('q1_memory.csv');g=d.groupby(['environment_id','horizon_s']).effective_velocity_memory_s.mean().unstack();g=g.dropna(subset=[.5,2.]);assert len(g)==12
    fig,axs=plt.subplots(1,2,figsize=(7.2,2.65),gridspec_kw={'width_ratios':[1.35,1]})
    ax=axs[0]
    for _,r in g.iterrows():ax.plot(g.columns,r,color=GRAY,lw=.8,alpha=.3,zorder=1)
    ax.plot(g.columns,g.median(),'-o',color=TEAL,lw=2.1,ms=4,label='Environment median',zorder=3)
    ax.plot([0,2],[0,2],ls='--',color=NAVY,lw=1.1,label='Constant-velocity reference')
    ax.set(xlabel='Forecast lead (s)',ylabel='Displacement projection (s)',xlim=(0,2.05));ax.legend(frameon=False,fontsize=7.6,loc='upper left');panel(ax,'a','Finite predictive memory')
    ax=axs[1];n=0
    for _,r in g.iterrows():
        falling=r[2.]<r[.5];n+=falling;ax.plot([0,1],[r[.5],r[2]],'-o',color=TEAL if falling else GOLD,lw=1.1,ms=3,alpha=.75)
    assert n==8
    ax.set(xticks=[0,1],xticklabels=['0.5 s','2.0 s'],ylabel='Displacement projection (s)',xlim=(-.23,1.23));ax.text(.02,.98,'8 of 12 decline',transform=ax.transAxes,ha='left',va='top',fontsize=8.4,fontweight='bold');panel(ax,'b','Paired environment diagnosis')
    fig.tight_layout(w_pad=2);save(fig,'02_motion_memory',['q1_memory.csv'],'Full environment curves and paired .5s/2s values; no clipped constant-velocity curve')

def state_results():
    means=read('q1_means.csv').set_index('method');prob=read('q1_probability.csv');fig,axs=plt.subplots(1,3,figsize=(7.2,2.75),gridspec_kw={'width_ratios':[1.15,1,1]})
    names=['RW3','CV6','CA9','Damped6'];ax=axs[0];y=np.arange(4)
    for col,dx,color,label,mk in [('inner_CV_J',-.11,NAVY,'Training CV','o'),('validation_J',.11,TEAL,'Validation','s')]:ax.scatter(means.loc[names,col],y+dx,c=color,s=23,marker=mk,label=label)
    for yy,n in zip(y,names):ax.plot([means.loc[n,'inner_CV_J'],means.loc[n,'validation_J']],[yy-.11,yy+.11],color=LINE,lw=1,zorder=0)
    ax.set(xscale='log',yticks=y,yticklabels=['RW (3D)','CV (6D)','CA (9D)','Damped (6D)'],xlabel='Distance score J (log scale)',xlim=(2.2,20.5));ax.set_xticks([3,5,10,20],['3','5','10','20']);ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter());ax.invert_yaxis();ax.legend(frameon=False,fontsize=7.1,loc='lower right');panel(ax,'a','State and dynamics')
    ax=axs[1]
    for method,label,c,m in [('Gaussian_raw','Raw Gaussian',GRAY,'^'),('Gaussian_cal','Calibrated Gaussian',NAVY,'o'),('P0','Student t4',TEAL,'s')]:
        f=prob[(prob.method==method)&prob.horizon_s.isin([.2,.5,1.])].sort_values('horizon_s');ax.plot(f.horizon_s,f.nll,marker=m,color=c,ms=3.5,lw=1.3,label=label)
    ax.set(xlabel='Forecast lead (s)',ylabel='NLL (nats / target)',xticks=[.2,.5,1.]);ax.legend(frameon=False,fontsize=6.9,loc='lower right');panel(ax,'b','Density at a fixed mean')
    ax=axs[2];f=prob[(prob.method=='P0')&prob.horizon_s.isin([.2,.5,1.])].sort_values('horizon_s');ax.axhline(95,color=NAVY,ls='--',lw=1);ax.plot(f.horizon_s,100*f.covered95,'s-',color=TEAL,lw=1.5,ms=4)
    for r in f.itertuples():ax.annotate(f'{100*r.covered95:.2f}',(r.horizon_s,100*r.covered95),xytext=(0,-14),textcoords='offset points',ha='center',fontsize=7.4)
    ax.text(.98,.94,'Nominal 95%',transform=ax.transAxes,ha='right',fontsize=7.5);ax.set(xlabel='Forecast lead (s)',ylabel='Empirical coverage (%)',ylim=(89.5,96.5),xticks=[.2,.5,1.]);panel(ax,'c','P0 empirical regions')
    fig.tight_layout(w_pad=1.9);save(fig,'03_state_density_results',['q1_means.csv','q1_probability.csv'],'Separate point, density and coverage evidence with unchanged frozen values')

def observation_mechanism():
    fig,ax=plt.subplots(figsize=(7.2,3.5));ax.set(xlim=(0,1),ylim=(0,1));ax.axis('off')
    ax.text(.01,.98,'a',fontweight='bold',fontsize=12);ax.text(.055,.98,'Capture time is different from information availability',weight='bold',fontsize=10.3)
    y=.79;ax.plot([.06,.94],[y,y],color=NAVY,lw=1.2)
    pts=[(.08,r'$\ell$','Last returned posterior'),(.38,r'$c$','Request + capture'),(.66,r'$a=c+\delta$','Payload arrives'),(.91,r'$t$','Current checkpoint')]
    ax.plot([.38,.66],[y,y],color=GOLD,lw=4,solid_capstyle='butt')
    for x,v,t in pts:ax.plot(x,y,'o',ms=4,color=NAVY);ax.text(x,y+.055,v,ha='center',fontsize=10);ax.text(x,y-.06,t,ha='center',fontsize=7.5)
    ax.text(.52,.67,'Hidden payload',ha='center',fontsize=8,color=INK)
    arrow(ax,(.08,.575),(.38,.575),TEAL);arrow(ax,(.38,.575),(.91,.575),TEAL)
    ax.text(.23,.61,'Propagate, then update at c',ha='center',fontsize=8.2);ax.text(.64,.61,'Propagate updated state to t',ha='center',fontsize=8.2)
    ax.text(.01,.455,'b',fontweight='bold',fontsize=12);ax.text(.055,.455,'Two safeguards operate at different levels',weight='bold',fontsize=10.3)
    box(ax,.05,.105,.26,.267,'1  Resource condition','CV gain >= 1%\nAt least 2 / 3 fold wins\nOtherwise: covariance DP',NAVY,9.2)
    box(ax,.37,.105,.26,.267,'2  Action-level gate','Inside training support\nGap exceeds disagreement\nOtherwise: risk-DP action',TEAL,9.2)
    box(ax,.69,.105,.26,.267,'Request or wait','Fixed request budget\nAt most one pending packet\nReplan when data return',GOLD,9.2)
    arrow(ax,(.315,.235),(.365,.235));arrow(ax,(.635,.235),(.685,.235))
    ax.text(.50,.025,'Offline paired replay estimates the action-gap residual; future targets never enter online features.',ha='center',fontsize=7.6)
    fig.subplots_adjust(left=.01,right=.99,top=.98,bottom=.01);save(fig,'04_observation_mechanism',['q2_policy.json'],'Original delay schematic and two-level gate; no simulated data drawn as observations')

def q2_results():
    summary=read('q2_summary.csv');env=read('q2_environment.csv');cv=read('q2_cv.csv');path=read('q2_path.csv');f=summary[(summary.scenario=='L1_B2_D0.1')&(summary.cohort=='qualified')]
    fig,axs=plt.subplots(2,2,figsize=(7.2,5.0));ax=axs[0,0];names=['uniform','cov_dp','risk_dp','final'];labels=['Periodic','Covariance','Risk DP','Correction'];x=np.arange(4)
    for role,dx,c,label in [('validation',-.12,NAVY,'Validation'),('test',.12,TEAL,'Reused test')]:
        z=f[f.role==role].set_index('method').loc[names];ax.plot(x+dx,z.mse,'o',color=c,ms=4,label=label)
    ax.set(xticks=x,xticklabels=labels,ylabel='Reference MSE',ylim=(0,6.4));ax.tick_params(axis='x',labelsize=7.5);ax.legend(frameon=False,fontsize=7.5);panel(ax,'a','Identical budget: two requests')
    ax=axs[0,1]
    for role,c,off,prefix in [('validation',NAVY,0,'V'),('test',TEAL,5,'T')]:
        z=env[env.role==role].pivot(index='environment_id',columns='method',values='mse');g=100*(1-z.final/z.risk_dp);yy=np.arange(len(g))+off;ax.hlines(yy,0,g,color=c,alpha=.6,lw=1.3);ax.scatter(g,yy,c=c,s=17)
    ax.axvline(0,color=GRAY,lw=.7);ax.set(yticks=list(range(4))+list(range(5,9)),yticklabels=['V1','V2','V3','V4','T1','T2','T3','T4'],xlabel='MSE gain vs risk DP (%)');ax.invert_yaxis();panel(ax,'b','Gains vary by environment')
    ax=axs[1,0];z=cv.pivot(index='scenario',columns='method',values='mse');z['gain']=100*(1-z.corrected/z.cov_dp);z=z.sort_index();colors=[TEAL if n=='L1_B2_D0.1' else GRAY for n in z.index]
    ax.barh(range(len(z)),z.gain,color=colors,height=.58);ax.axvline(0,color=INK,lw=.6)
    labels={'L0.5_B2_D0.1':'Window 0.5 s','L1_B1_D0.1':'Budget 1','L1_B2_D0':'Zero delay','L1_B2_D0.1':'Main setting','L1_B2_D0.2':'Delay 0.2 s','L1_B4_D0.1':'Budget 4','L2_B2_D0.1':'Window 2 s'}
    ax.set(yticks=range(len(z)),yticklabels=[labels.get(k,k) for k in z.index],xlabel='Always-corrected gain vs covariance DP (%)');ax.tick_params(axis='y',labelsize=7.8);panel(ax,'c','Training-CV resource transfer')
    ax=axs[1,1];p=path[(path.scenario=='L1_B2_D0.1')&(path.cohort=='qualified')&(path.method=='final')]
    for role,c,label in [('validation',NAVY,'Validation'),('test',TEAL,'Reused test')]:
        a=f[(f.role==role)&(f.method=='final')].iloc[0];b=p[p.role==role].iloc[0];ax.plot([a.mean_radius,b.mean_radius],[100*a.path_covered,100*b.path_coverage],'-',c=c,lw=1.2);ax.scatter(a.mean_radius,100*a.path_covered,facecolor='white',edgecolor=c,s=30);ax.scatter(b.mean_radius,100*b.path_coverage,c=c,s=30,label=label)
    ax.axhline(95,color=GRAY,ls='--',lw=.9);ax.set(xlabel='Mean region radius (normalized)',ylabel='Path coverage (%)',ylim=(70,100));ax.legend(frameon=False,fontsize=7.5,loc='lower right');panel(ax,'d','Coverage costs region size')
    fig.tight_layout(w_pad=2.6,h_pad=2.5);save(fig,'05_observation_results',['q2_summary.csv','q2_environment.csv','q2_cv.csv','q2_path.csv'],'Matched errors, observed heterogeneity, CV transfer, and empirical region tradeoff')

def resource_policy():
    policy=json.loads((DATA/'q2_policy.json').read_text(encoding='utf-8'))['resource_guard'];trace=read('q2_example.csv');fig,axs=plt.subplots(1,2,figsize=(7.2,2.95),gridspec_kw={'width_ratios':[1,1.45]});ax=axs[0]
    for row,b in enumerate([1,2,4]):
        for j,d in enumerate([0,.1,.2]):
            key=f'L1_B{b}_D{d:g}';value=policy.get(key);x=j;y=row
            col='white' if value is None else ('#DAF0EF' if value['use_correction'] else '#EDF1F5');ax.add_patch(Rectangle((x-.48,y-.48),.96,.96,fc=col,ec=LINE,lw=.8))
            label='Not\nevaluated' if value is None else ('Corrected' if value['use_correction'] else 'Cov. DP')+'\n'+f'{value["training_gain_percent"]:+.1f}%'
            ax.text(x,y,label,ha='center',va='center',fontsize=7.5)
    ax.set(xlim=(-.5,2.5),ylim=(2.5,-.5),xticks=[0,1,2],xticklabels=['0','0.1','0.2'],yticks=[0,1,2],yticklabels=['1','2','4'],xlabel='Return delay (s)',ylabel='Request budget');ax.tick_params(length=0);[s.set_visible(False) for s in ax.spines.values()];panel(ax,'a','Observed resource switch')
    ax=axs[1];methods=[('uniform','Periodic',GRAY),('cov_dp','Covariance DP',NAVY),('risk_dp','Risk DP',GOLD),('final','Correction',TEAL)]
    for y,(m,label,c) in enumerate(methods):
        q=trace[trace.method==m].sort_values('k');ax.hlines(y,0,1,color=LINE,lw=1)
        req=q[q.request>0];arr=q[q.arrival>0];ax.scatter(req.time_s,np.full(len(req),y),marker='o',c=c,s=30,zorder=3);ax.scatter(arr.time_s,np.full(len(arr),y),marker='D',facecolor='white',edgecolor=c,s=27,zorder=3)
        for t in req.time_s:
            later=arr.time_s[arr.time_s>t+1e-9];end=float(later.iloc[0]) if len(later) else 1.;ax.plot([t,end],[y,y],c=c,lw=2.4)
    ax.set(yticks=range(4),yticklabels=[t[1] for t in methods],xlim=(-.02,1.04),ylim=(3.5,-.6),xlabel='Time since masking (s)',xticks=[0,.2,.4,.6,.8,1.]);ax.legend(handles=[Line2D([],[],marker='o',color='none',markerfacecolor=INK,label='Request'),Line2D([],[],marker='D',color='none',markeredgecolor=INK,markerfacecolor='white',label='First used')],frameon=False,fontsize=7.7,ncol=2,loc='lower left',bbox_to_anchor=(-.03,-.42));panel(ax,'b','Timing on one common trajectory')
    fig.tight_layout(w_pad=2.2);save(fig,'06_resource_policy',['q2_policy.json','q2_example.csv','q2_example_selection.json'],'Only observed condition cells; first lexicographic legal supported action-flip window, independent of outcome gains')

def feedback_results():
    q=read('q3_precision.csv').set_index('method');clean=read('q3_clean_effects.csv');c=clean[(clean.role=='precision')&(clean.method=='feedback_adaptive')].iloc[0];t=read('q3_timing.csv').set_index('method')
    fig,axs=plt.subplots(1,3,figsize=(7.2,2.75),gridspec_kw={'width_ratios':[1.3,1,1]});ax=axs[0]
    vals=[(q.loc['feedback_adaptive','gain'],q.loc['feedback_adaptive','ci_low'],q.loc['feedback_adaptive','ci_high'],'vs previous'),(c.gain,c.ci_low,c.ci_high,'vs clean ablation')]
    for y,(g,lo,hi,label) in enumerate(vals):ax.errorbar(100*g,y,xerr=[[100*(g-lo)],[100*(hi-g)]],fmt='o',ms=5,color=TEAL if y else NAVY,capsize=3,lw=1.4);ax.annotate(f'{100*g:.3f}',(100*g,y),xytext=(0,12),textcoords='offset points',ha='center',fontsize=8)
    ax.axvline(0,color=GRAY,ls='--',lw=.9);ax.set(yticks=[0,1],yticklabels=[v[3] for v in vals],ylim=(1.6,-.7),xlabel='Punctuality gain (percentage points)');ax.tick_params(axis='y',labelsize=7.7);panel(ax,'a','Paired gain, 120 new seeds')
    names=['v2_adaptive','feedback_adaptive','feedback_point_s1'];labels=['Previous','Feedback\nadaptive','Feedback\nfixed 64'];colors=[GRAY,TEAL,NAVY]
    ax=axs[1];v=q.loc[names,'work'];ax.bar(range(3),v,color=colors,width=.6)
    for i,z in enumerate(v):ax.text(i,z+80,f'{z:,.0f}',ha='center',fontsize=8)
    ax.set(xticks=range(3),xticklabels=labels,ylabel='Action-scenario evaluations / trial',ylim=(0,6000));ax.tick_params(axis='x',labelsize=7.3);ax.text(.5,.97,'51.5% fewer\nvs same-feedback M64',ha='center',va='top',transform=ax.transAxes,fontsize=7.2);panel(ax,'b','Scenario-work ablation')
    ax=axs[2];v=t.loc[names,'mean_ms'];ax.bar(range(3),v,color=colors,width=.6)
    for i,z in enumerate(v):ax.text(i,z+2,f'{z:.2f}',ha='center',fontsize=8)
    ax.set(xticks=range(3),xticklabels=labels,ylabel='Measured policy time (ms / trial)',ylim=(0,118));ax.tick_params(axis='x',labelsize=7.3);panel(ax,'c','Matched-order timing')
    fig.tight_layout(w_pad=1.7);save(fig,'07_feedback_results',['q3_precision.csv','q3_clean_effects.csv','q3_timing.csv'],'Different paired baselines shown explicitly; work and timing measured separately')

def feedback_trace():
    e=read('q3_trace_feedback_adaptive.csv').sort_values('action_index');tasks=read('tasks.csv').set_index('job_id');colors={'P':NAVY,'A':GOLD,'L':TEAL}
    fig=plt.figure(figsize=(7.2,3.65));gs=fig.add_gridspec(2,3,height_ratios=[1,1.05],hspace=.7,wspace=.3)
    for i,(fam,c) in enumerate(colors.items()):
        ax=fig.add_subplot(gs[0,i]);b=[json.loads(t)[fam] for t in e.feedback_beliefs];mu=np.array([t['posterior_mean'] for t in b]);sd=np.array([t['posterior_sd'] for t in b]);x=e.time_before.to_numpy();ax.step(x,mu,where='post',color=c,lw=1.6);ax.fill_between(x,mu-sd,mu+sd,step='post',color=c,alpha=.13,lw=0)
        assert np.min(mu-sd)>-1.05 and np.max(mu+sd)<1.05
        ax.axhline(0,color=LINE,lw=.7);ax.set(xlim=(0,125),ylim=(-1.05,1.05),xticks=[0,60,120]);panel(ax,'abc'[i],f'Family {fam} posterior')
        if i==0:ax.set_ylabel('Log-duration shift')
        else:ax.tick_params(labelleft=False)
    ax=fig.add_subplot(gs[1,:])
    for y,m in enumerate(['adaptive_clean','feedback_adaptive']):
        d=read(f'q3_trace_{m}.csv');d=d[d.action=='execute']
        for r in d.itertuples():
            family=tasks.loc[r.job_id,'family_id'];c=colors[family];ax.barh(y,r.service_start-r.time_before,left=r.time_before,height=.42,color='#E3E9EE',edgecolor='white',lw=.6);w=min(r.completion_time,125)-r.service_start;ax.barh(y,w,left=r.service_start,height=.42,color=c,edgecolor='white',lw=.6)
            label=r.job_id.split('_J')[-1]+('*' if r.censored else '');ax.text(r.service_start+w/2,y,label,ha='center',va='center',color='white',fontsize=7.1,weight='bold')
    ax.set(yticks=[0,1],yticklabels=['No feedback','Feedback'],xlim=(0,125),ylim=(1.55,-.6),xlabel='Scenario time (s)');ax.text(.995,.02,'90.625% on-time in both traces; * horizon-censored',transform=ax.transAxes,ha='right',fontsize=7.5);panel(ax,'d','Changed order on identical source assignments')
    fig.subplots_adjust(left=.11,right=.99,top=.9,bottom=.13);save(fig,'08_feedback_schedule',['q3_trace_feedback_adaptive.csv','q3_trace_adaptive_clean.csv','tasks.csv'],'Fixed first-new-seed example: equal final punctuality, changed order and family beliefs')

def search():
    hist=read('q2_search.csv');grid=read('q2_grid.csv');fig,axs=plt.subplots(1,2,figsize=(7.2,2.8))
    for n,l,c,m in [('grid','Grid',NAVY,'o'),('random','Random',GOLD,'^'),('BO','GP-EI BO',TEAL,'s')]:
        z=hist[hist.strategy==n].groupby('step').best_so_far.agg(['median','min','max']);axs[0].plot(z.index,z['median'],marker=m,color=c,ms=3,lw=1.2,label=l);axs[0].fill_between(z.index,z['min'],z['max'],alpha=.09,color=c,lw=0)
    axs[0].set(xlabel='Candidate evaluations',ylabel='Best training-CV MSE');axs[0].legend(frameon=False,fontsize=7.8);panel(axs[0],'a','Equal search budgets, three seeds')
    z=grid.pivot(index='kappa',columns='rho',values='mse');im=axs[1].imshow(z.to_numpy(),origin='lower',aspect='auto',extent=[-.05,1.05,-.125,1.125],cmap='cividis_r',interpolation='nearest');axs[1].plot(.6703606,.5123823,'*',color='white',markeredgecolor=INK,ms=11,mew=.6);axs[1].set(xlabel='Correction strength',ylabel='Disagreement gate');fig.colorbar(im,ax=axs[1],label='Training-CV MSE',pad=.03);panel(axs[1],'b','Actual 55-point full-horizon grid')
    fig.tight_layout(w_pad=2.1);save(fig,'09_search_diagnostics',['q2_search.csv','q2_grid.csv'],'Actual discrete evaluations; no surrogate landscape or global optimum inferred')

def sensitivity():
    d=read('q3_trials.csv');z=d.pivot_table(index=['case_id','alpha','beta','seed'],columns='method',values='weighted_on_time_rate');g=100*(z.feedback_adaptive-z.v2_adaptive);g=g.groupby(['case_id','alpha','beta']).mean().unstack('case_id');order=[(1,.5),(.75,.5),(1.5,.5),(1,0),(1,1)];g=g.loc[order];lim=max(abs(g.to_numpy().min()),abs(g.to_numpy().max()))
    fig,ax=plt.subplots(figsize=(5.8,2.7));im=ax.imshow(g.to_numpy().T,cmap='BrBG',vmin=-lim,vmax=lim,aspect='auto');ax.set(xticks=range(5),xticklabels=['(1, 0.5)','(0.75, 0.5)','(1.5, 0.5)','(1, 0)','(1, 1)'],yticks=range(3),yticklabels=g.columns,xlabel='Duration mapping (alpha, beta)')
    for i in range(3):
        for j in range(5):ax.text(j,i,f'{g.iloc[j,i]:+.2f}',ha='center',va='center',fontsize=9,color='white' if abs(g.iloc[j,i])>.6*lim else INK)
    fig.colorbar(im,ax=ax,label='Gain vs previous (percentage points)',pad=.03);ax.tick_params(length=0);[s.set_visible(False) for s in ax.spines.values()];fig.tight_layout();save(fig,'10_mapping_sensitivity',['q3_trials.csv'],'Five official mappings by case, paired fixed-120-seed means')

def main():
    p=argparse.ArgumentParser();p.add_argument('--collect',action='store_true');args=p.parse_args();FIG.mkdir(parents=True,exist_ok=True);QA.mkdir(exist_ok=True)
    if args.collect:collect()
    overview();memory();state_results();observation_mechanism();q2_results();resource_policy();feedback_results();feedback_trace();search();sensitivity()
    (QA/'figure_manifest.json').write_text(json.dumps(MAN,indent=2),encoding='utf-8');print('FIGURES BUILT',len(MAN),flush=True)
if __name__=='__main__':main()
