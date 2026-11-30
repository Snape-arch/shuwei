from pathlib import Path
import json,hashlib
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'最终整合';FIG=OUT/'论文/figures';DATA=OUT/'图件源数据';DATA.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#A9B8C5','text.color':'#243C52','axes.labelcolor':'#243C52','xtick.color':'#4A6274','ytick.color':'#4A6274','pdf.fonttype':42,'svg.fonttype':'none','figure.facecolor':'white','savefig.facecolor':'white'})
TEAL='#008C87';NAVY='#536B87';ORANGE='#C7774F';PALE='#DCEAE9'
MAN=[]
def save(fig,name,sources,meaning):
    for ext in ['pdf','svg','png']:fig.savefig(FIG/f'{name}.{ext}',bbox_inches='tight',dpi=210 if ext=='png' else 160)
    plt.close(fig);MAN.append(dict(figure=name,sources=sources,meaning=meaning,formats=['pdf','svg','png']))
def panel(ax,title):ax.set_title(title,loc='left',fontsize=12,weight='bold');ax.grid(alpha=.12)
def flow():
    fig,ax=plt.subplots(figsize=(11.5,4.6));ax.axis('off')
    def box(x,y,w,h,title,sub,color=TEAL):
        ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.012',transform=ax.transAxes,facecolor='#F0F6F5',edgecolor=color,lw=1.2));ax.text(x+w/2,y+h*.72,title,ha='center',va='center',transform=ax.transAxes,weight='bold',fontsize=11);ax.text(x+w/2,y+h*.35,sub,ha='center',va='center',transform=ax.transAxes,fontsize=9,linespacing=1.6)
    box(.02,.72,.96,.22,'A shared information boundary','Raw records  |  Environment split  |  Returned history only',NAVY)
    box(.02,.29,.28,.28,'Q1  Recognize state','Position-velocity posterior\nQuality events and forecast regions')
    box(.36,.29,.28,.28,'Q2  Acquire information','Budget / latency DP\nPaired action-value correction')
    box(.70,.29,.28,.28,'Q3  Schedule work','Prefix duration distribution\nNatural-feedback learning')
    for x in [.16,.50,.84]:ax.annotate('',xy=(x,.58),xytext=(x,.71),xycoords='axes fraction',arrowprops=dict(arrowstyle='->',lw=1.3,color=NAVY))
    ax.annotate('',xy=(.35,.43),xytext=(.31,.43),xycoords='axes fraction',arrowprops=dict(arrowstyle='->',lw=1.7,color=TEAL));ax.text(.33,.61,'Direct posterior interface',ha='center',transform=ax.transAxes,fontsize=8)
    ax.annotate('',xy=(.69,.43),xytext=(.65,.43),xycoords='axes fraction',arrowprops=dict(arrowstyle='->',lw=1.3,color=NAVY,linestyle='--'));ax.text(.67,.17,'Information-value principle\nSeparate scenario protocol',ha='center',transform=ax.transAxes,fontsize=8)
    ax.text(.16,.12,'Record-based inference',ha='center',transform=ax.transAxes,fontsize=9);ax.text(.49,.12,'Artificial masking and replay',ha='center',transform=ax.transAxes,fontsize=9);ax.text(.84,.12,'Execution feedback updates beliefs',ha='center',transform=ax.transAxes,fontsize=9)
    save(fig,'overall_framework',['official Problem C','final interfaces and configurations'],'Conceptual progression distinguished from direct program dependency')
    fig,ax=plt.subplots(figsize=(11.5,3.8));ax.axis('off');nodes=[(.02,.57,'Returned history','Capture-time KF update'),(.365,.57,'Risk and action values','Remaining budget + return delay'),(.71,.57,'Gated decision','Request / wait; replan after return'),(.365,.10,'Offline paired replay','Fit residual on training environments')]
    for x,y,title,sub in nodes:box2=FancyBboxPatch((x,y),.27,.26,boxstyle='round,pad=.012',transform=ax.transAxes,facecolor='#F0F6F5' if y>.2 else '#FAF2E9',edgecolor=TEAL if y>.2 else ORANGE,lw=1.2);ax.add_patch(box2);ax.text(x+.135,y+.18,title,ha='center',transform=ax.transAxes,weight='bold',fontsize=10);ax.text(x+.135,y+.07,sub,ha='center',transform=ax.transAxes,fontsize=8)
    for x in [.30,.645]:ax.annotate('',xy=(x+.055,.70),xytext=(x,.70),xycoords='axes fraction',arrowprops=dict(arrowstyle='->',lw=1.4,color=TEAL))
    ax.annotate('',xy=(.60,.55),xytext=(.60,.38),xycoords='axes fraction',arrowprops=dict(arrowstyle='->',lw=1.3,color=ORANGE,linestyle='--'));ax.text(.67,.43,'Calibrated action gap',transform=ax.transAxes,fontsize=8)
    ax.text(.15,.23,'Out-of-resource conditions:\ncovariance DP fallback',ha='center',transform=ax.transAxes,fontsize=8);ax.text(.86,.23,'In-support action flips only\nOtherwise retain risk-DP action',ha='center',transform=ax.transAxes,fontsize=8)
    save(fig,'q2_decision_logic',['第二问/完成研究/results/final_policy.json'],'Actual finite-horizon surrogate and the two distinct fallback mechanisms')
def q1():
    means=pd.read_csv(ROOT/'第一问/定稿包/表格/状态与均值模型_第二轮同预算.csv');prob=pd.read_csv(ROOT/'第一问/定稿包/表格/validation_逐时距.csv');mem=pd.read_csv(ROOT/'第一问/升级研究/results/diagnostics_velocity_memory_common_origins.csv');means.to_csv(DATA/'q1_mean_models.csv',index=False);prob.to_csv(DATA/'q1_probability.csv',index=False)
    g=mem.groupby(['environment_id','horizon_s']).effective_velocity_memory_s.mean().unstack('horizon_s');g.to_csv(DATA/'q1_environment_memory.csv');fig,axs=plt.subplots(2,2,figsize=(10.5,6.6));ax=axs[0,0]
    for _,r in g.iterrows():ax.plot(g.columns,r,color=NAVY,alpha=.16,lw=.8)
    ax.plot(g.columns,g.median(),color=TEAL,lw=2,label='Environment median');ax.plot([0,.5,1,2],[0,.5,1,2],'--',color=ORANGE,lw=1,label='Constant velocity');ax.set_ylim(-.05,.85);ax.set_xlabel('Forecast lead (s)');ax.set_ylabel('Displacement projection (s)');ax.legend(frameon=False,fontsize=8);panel(ax,'a  Finite velocity memory')
    ax=axs[0,1];names=['RW3','CV6','CA9','Damped6'];f=means.set_index('method').loc[names];x=np.arange(4);ax.bar(x-.16,f.inner_CV_J,.30,color=NAVY,label='Environment CV');ax.bar(x+.16,f.validation_J,.30,color=TEAL,label='Validation');ax.set_xticks(x,['RW3','CV6','CA9','Damped6']);ax.set_yscale('log');ax.set_ylabel('Macro-average distance J');ax.legend(frameon=False,fontsize=8);panel(ax,'b  State and dynamics comparison')
    for ax,metric,title in [(axs[1,0],'nll','c  Tail density at a fixed mean'),(axs[1,1],'covered95','d  Empirical region reliability')]:
        for m,label,col,mark in [('Gaussian_raw','Raw Gaussian',ORANGE,'^'),('Gaussian_cal','Calibrated Gaussian',NAVY,'o'),('P0','Calibrated Student4',TEAL,'s')]:
            f=prob[(prob.method==m)&prob.horizon_s.isin([.2,.5,1.])].sort_values('horizon_s');ax.plot(f.horizon_s,f[metric]*(100 if metric=='covered95' else 1),marker=mark,lw=1.6,label=label,color=col,ms=4)
        ax.set_xlabel('Forecast lead (s)');ax.set_ylabel('NLL (nats / target)' if metric=='nll' else 'Coverage (%)');panel(ax,title)
        if metric=='covered95':ax.axhline(95,color='#8799A8',ls='--',lw=1);ax.set_ylim(65,100)
        else:ax.legend(frameon=False,fontsize=7)
    fig.tight_layout(h_pad=2,w_pad=2);save(fig,'q1_evidence_integrated',['第一问/定稿包/表格/状态与均值模型_第二轮同预算.csv','第一问/定稿包/表格/validation_逐时距.csv','第一问/升级研究/results/diagnostics_velocity_memory_common_origins.csv'],'Fixed source results; environment memory is descriptive, not physical autocorrelation')
def q2():
    root=ROOT/'第二问/完成研究/results';summary=pd.read_csv(root/'evaluation_summary.csv');env=pd.read_csv(root/'environment_summary.csv');cv=pd.read_csv(root/'robust_cv_summary.csv');fig,axs=plt.subplots(2,2,figsize=(10.5,7.1));axs=axs.ravel();names=['uniform','cov_dp','risk_dp','final'];labels=['Periodic','Covariance DP','Risk DP','Action correction'];f=summary.query('scenario=="L1_B2_D0.1" and cohort=="qualified"');x=np.arange(4)
    for role,dx,col in [('validation',-.16,NAVY),('test',.16,TEAL)]:
        z=f[f.role==role].set_index('method').loc[names];axs[0].bar(x+dx,z.mse,.30,color=col,label='Validation' if role=='validation' else 'Reused test')
    axs[0].set_xticks(x,labels,rotation=25,ha='right',fontsize=10);axs[0].set_ylabel('Recorded-reference MSE');axs[0].legend(frameon=False,fontsize=9);panel(axs[0],'a  Same budget and delay')
    gains=[]
    for role,col in [('validation',NAVY),('test',TEAL)]:
        e=env[env.role==role].pivot(index='environment_id',columns='method',values='mse');v=100*(1-e.final/e.risk_dp);gains.extend(dict(role=role,environment_id=i,gain_percent=g) for i,g in v.items());yy=np.arange(len(v))+(0 if role=='validation' else 5);axs[1].scatter(v,yy,color=col,s=32);axs[1].hlines(yy,0,v,color=col,alpha=.5,lw=1.5)
    axs[1].axvline(0,color='#97A8B5',lw=1);axs[1].set_yticks([1.5,6.5],['Validation\n4 environments','Reused test\n4 environments'],fontsize=8);axs[1].set_xlabel('MSE gain vs risk DP (%)');panel(axs[1],'b  Environment heterogeneity');pd.DataFrame(gains).to_csv(DATA/'q2_environment_effects.csv',index=False)
    e=cv.pivot(index='scenario',columns='method',values='mse');e['gain']=100*(1-e.corrected/e.cov_dp);e=e.sort_index();axs[2].barh(range(len(e)),e.gain,color=[TEAL if s=='L1_B2_D0.1' else NAVY for s in e.index],height=.6);axs[2].axvline(0,color='#97A8B5',lw=1);axs[2].set_yticks(range(len(e)),e.index,fontsize=9);axs[2].set_xlabel('Always-corrected vs covariance DP (%)');panel(axs[2],'c  Training resource transfer');e.to_csv(DATA/'q2_resource_transfer.csv')
    calibrated=pd.read_csv(root/'path_recalibration_summary.csv');calibrated=calibrated[(calibrated.scenario=='L1_B2_D0.1')&(calibrated.cohort=='qualified')&(calibrated.method=='final')]
    for role,col,label in [('validation',NAVY,'Validation'),('test',TEAL,'Reused test')]:
        a=f[(f.role==role)&(f.method=='final')].iloc[0];b=calibrated[calibrated.role==role].iloc[0];axs[3].scatter([a.mean_radius,b.mean_radius],[100*a.path_covered,100*b.path_coverage],c=col,s=[35,55],marker='o');axs[3].annotate('',xy=(b.mean_radius,100*b.path_coverage),xytext=(a.mean_radius,100*a.path_covered),arrowprops=dict(arrowstyle='->',color=col,lw=1.8));axs[3].plot([],[],color=col,label=label)
    axs[3].axhline(95,color='#97A8B5',ls='--',lw=1);axs[3].set_xlabel('Mean region radius (normalized)');axs[3].set_ylabel('Path coverage (%)');axs[3].set_ylim(70,100);axs[3].legend(frameon=False,fontsize=9);panel(axs[3],'d  Coverage requires larger regions');fig.tight_layout(w_pad=2.5,h_pad=2);save(fig,'q2_results_integrated',['第二问/完成研究/results/evaluation_summary.csv','第二问/完成研究/results/environment_summary.csv','第二问/完成研究/results/robust_cv_summary.csv','第二问/完成研究/results/path_recalibration_summary.csv'],'Within-condition errors; training-CV resource gate; empirical path reliability and size tradeoff')
    history=pd.read_csv(root/'parameter_search.csv');grid=pd.read_csv(ROOT/'第二问/收尾定稿/results/完整时域_强度门控网格.csv');history.to_csv(DATA/'q2_search_history.csv',index=False);grid.to_csv(DATA/'q2_parameter_grid.csv',index=False);fig,axs=plt.subplots(1,2,figsize=(10.4,3.8))
    for name,label,col in [('grid','Grid',NAVY),('random','Random',ORANGE),('BO','GP-EI BO',TEAL)]:
        z=history[history.strategy==name].groupby('step').best_so_far.agg(['median','min','max']);axs[0].plot(z.index,z['median'],color=col,marker='o',ms=3,lw=1.6,label=label);axs[0].fill_between(z.index,z['min'],z['max'],color=col,alpha=.12)
    axs[0].set_xlabel('Logical candidate evaluations');axs[0].set_ylabel('Best training-CV MSE so far');axs[0].legend(frameon=False,fontsize=8);panel(axs[0],'a  Equal search budgets; three seeds')
    z=grid.pivot(index='kappa',columns='rho',values='mse');X,Y=np.meshgrid(z.columns,z.index);im=axs[1].pcolormesh(X,Y,z.to_numpy(),shading='nearest',cmap='viridis_r');axs[1].scatter([.6703606],[.5123823],marker='*',s=140,c='white',edgecolors='black',linewidths=.6,label='Frozen setting');axs[1].set_xlabel('Correction strength rho');axs[1].set_ylabel('Disagreement gate kappa');axs[1].legend(frameon=True,fontsize=7,loc='lower left');panel(axs[1],'b  Full-horizon grid: 55 evaluations');fig.colorbar(im,ax=axs[1],label='Training-CV MSE',pad=.03);fig.tight_layout(w_pad=2);save(fig,'q2_search_integrated',['第二问/完成研究/results/parameter_search.csv','第二问/收尾定稿/results/完整时域_强度门控网格.csv'],'Actual discrete parameter grid; no invented surrogate surface or global optimum claim')
def main():
    flow();q1();q2();(OUT/'核验/统一图件来源.json').write_text(json.dumps(MAN,ensure_ascii=False,indent=2),encoding='utf-8');print('PLOTS COMPLETE',len(MAN))
if __name__=='__main__':main()
