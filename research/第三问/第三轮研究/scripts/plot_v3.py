from policy_v3 import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':'#23384B','axes.edgecolor':'#AFBAC5','text.color':'#23384B','xtick.color':'#526576','ytick.color':'#526576','figure.facecolor':'white','axes.facecolor':'white','savefig.facecolor':'white','pdf.fonttype':42,'ps.fonttype':42})
C={'old':'#536B87','new':'#008C87','bad':'#CA6C42','muted':'#B6C3CF'}
NAMES={'v2_adaptive':'Previous adaptive','adaptive_clean':'No-feedback ablation','base64':'Fixed M64','base128':'Fixed M128','certified64':'Certified comparison','affine_calibrated':'Affine duration shift','V_L3_s0.5':'Learned frontier value','deep64':'Nested second action','cvar10':'CVaR blend 0.10','feedback_adaptive':'Feedback + adaptive','feedback_point_s1':'Feedback + fixed M64','feedback_point_s0.5':'Feedback: narrow prior','feedback_point_s2':'Feedback: wide prior','feedback_naive':'Unshrunk feedback','feedback_moments':'Variance-inflated feedback','family_shrink64':'Family information shrink'}
def finish(fig,name):
    fig.savefig(R/f'figures/{name}.pdf',bbox_inches='tight');fig.savefig(R/f'figures/{name}.svg',bbox_inches='tight');fig.savefig(R/f'figures/{name}.png',dpi=190,bbox_inches='tight');plt.close(fig)
def main():
    S={r:pd.read_csv(RES/f'summary_{r}.csv').set_index('method') for r in ['validation','transfer','confirmation']}
    fig,ax=plt.subplots(figsize=(11,3));ax.axis('off');boxes=[(.03,'Legal history','Released 0.2 s prefix\nPublic task attributes'),(.275,'Bayesian update','Completed service feedback\nFamily shift posterior'),(.52,'Decision simulation','Common scenarios\n16 / 32 / 64 allocation'),(.765,'Act and replan','Execute / wait / stop\nNo paid review')]
    for x,title,sub in boxes:
        ax.add_patch(FancyBboxPatch((x,.20),.20,.63,boxstyle='round,pad=.018',transform=ax.transAxes,facecolor='#ECF5F4',edgecolor=C['new'],linewidth=1.3));ax.text(x+.1,.65,title,ha='center',va='center',weight='bold',transform=ax.transAxes);ax.text(x+.1,.42,sub,ha='center',va='center',fontsize=9,linespacing=1.7,transform=ax.transAxes)
        if x<.7:ax.annotate('',xy=(x+.247,.52),xytext=(x+.212,.52),xycoords=ax.transAxes,arrowprops=dict(arrowstyle='->',color=C['old'],lw=1.8))
    ax.annotate('Returned feedback only; posterior reset at every trial',xy=(.36,.1),xytext=(.8,.025),xycoords=ax.transAxes,ha='center',fontsize=9,arrowprops=dict(arrowstyle='->',connectionstyle='arc3,rad=-.18',color=C['new']));finish(fig,'01_model_logic')
    methods=['feedback_adaptive','feedback_point_s1','feedback_moments','feedback_naive','base128','affine_calibrated','V_L3_s0.5','deep64','cvar10'];fig,axs=plt.subplots(1,3,figsize=(12,4.8),sharey=True)
    for ax,role,title in zip(axs,S,['Validation: 30 seeds','Environment transfer: 2 pools','Frozen confirmation: 30 seeds']):
        ax.axvline(0,color=C['muted'],lw=1);ax.set_title(title,loc='left',fontsize=11,weight='bold')
        for y,m in enumerate(methods):
            if m not in S[role].index:continue
            r=S[role].loc[m];color=C['new'] if 'feedback' in m else C['bad'];ax.errorbar(100*r.gain,y,xerr=[[100*(r.gain-r.ci_low)],[100*(r.ci_high-r.gain)]],fmt='o',color=color,capsize=2,ms=5,lw=1.5)
        ax.set_xlabel('Gain vs previous adaptive (pp)');ax.grid(axis='x',alpha=.15)
    axs[0].set_yticks(range(len(methods)),[NAMES[m] for m in methods]);axs[0].invert_yaxis();fig.tight_layout(w_pad=2);finish(fig,'02_paired_effects')
    fig,axs=plt.subplots(1,2,figsize=(11,3.8));labels=['a=1, b=0.5','a=.75, b=.5','a=1.5, b=.5','a=1, b=0','a=1, b=1'];maps=[(1.,.5),(.75,.5),(1.5,.5),(1.,0.),(1.,1.)]
    for ax,role in zip(axs,['validation','confirmation']):
        f=pd.read_csv(RES/f'contexts_{role}.csv');pivot=f.pivot(index=['case_id','alpha','beta'],columns='method',values='rate');z=np.array([[100*(pivot.loc[(case,a,b),'feedback_adaptive']-pivot.loc[(case,a,b),'v2_adaptive']) for a,b in maps] for case in ['S1','S2','S3']]);im=ax.imshow(z,cmap='BrBG',vmin=-3,vmax=3,aspect='auto')
        for (i,j),v in np.ndenumerate(z):ax.text(j,i,f'{v:+.2f}',ha='center',va='center',fontsize=9,color='white' if abs(v)>2.1 else '#23384B')
        ax.set_xticks(range(5),labels,rotation=30,ha='right',fontsize=9);ax.set_yticks(range(3),['S1: 8 jobs','S2: 12 jobs','S3: 16 jobs']);ax.set_title(role.capitalize(),loc='left',weight='bold')
    fig.subplots_adjust(bottom=.28,wspace=.40,right=.87);cax=fig.add_axes([.91,.28,.017,.62]);fig.colorbar(im,cax=cax,label='Weighted on-time gain (pp)');finish(fig,'03_mapping_sensitivity')
    fig,axs=plt.subplots(1,2,figsize=(10.8,4));v=S['validation'];axs[0].scatter(v.work,v.rate*100,c=C['muted'],s=23,alpha=.8)
    for name in ['feedback_adaptive','v2_adaptive','base64','base128','base256','affine_calibrated','deep64']:
        q=v.loc[name];color=C['new'] if name=='feedback_adaptive' else C['old'];axs[0].scatter(q.work,q.rate*100,c=color,s=50,zorder=3);axs[0].annotate(NAMES.get(name,name),(q.work,q.rate*100),xytext=(5,6 if name not in ['v2_adaptive','base64'] else -14),textcoords='offset points',fontsize=8)
    axs[0].set_xscale('log');axs[0].set_xlabel('Action-scenario evaluations per trial');axs[0].set_ylabel('Weighted on-time rate (%)');axs[0].set_title('All 55 validation candidates',loc='left',weight='bold');axs[0].grid(alpha=.15)
    names=['v2_adaptive','adaptive_clean','base64','feedback_adaptive','feedback_point_s1'];q=pd.read_csv(RES/'matched_timing_summary.csv').set_index('method').loc[names];y=np.arange(len(names));axs[1].barh(y,q.mean_ms,color=[C['new'] if n=='feedback_adaptive' else C['old'] for n in names],height=.6)
    for yy,tt in zip(y,q.mean_ms):axs[1].text(tt+2,yy,f'{tt:.1f}',va='center',fontsize=9)
    axs[1].set_yticks(y,[NAMES[n] for n in names]);axs[1].invert_yaxis();axs[1].set_xlabel('End-to-end policy time per trial (ms)');axs[1].set_title('Sequential matched timing',loc='left',weight='bold');axs[1].set_xlim(0,q.mean_ms.max()*1.18);fig.tight_layout(w_pad=2);finish(fig,'04_computation')
    fig,axs=plt.subplots(1,2,figsize=(10.5,4));names=['feedback_point_s0.5','feedback_point_s1','feedback_point_s2','feedback_naive','feedback_moments','feedback_adaptive'];y=np.arange(6)
    for ax,role in zip(axs,['validation','transfer']):
        q=S[role].loc[names];ax.barh(y,100*q.gain,color=[C['new'] if n=='feedback_adaptive' else C['old'] for n in names],height=.58);ax.axvline(0,color=C['muted']);ax.set_yticks(y,[NAMES[n] for n in names]);ax.invert_yaxis();ax.set_xlabel('Gain vs previous adaptive (pp)');ax.set_title(role.capitalize(),loc='left',weight='bold');ax.grid(axis='x',alpha=.15)
    fig.tight_layout(w_pad=2);finish(fig,'05_feedback_ablation')
    fig,axs=plt.subplots(3,1,figsize=(10.5,7.2),gridspec_kw={'height_ratios':[1.3,1,1]});chosen='S3_a1_b0.5';seed=2026112200;e=pd.read_parquet(RES/f'runs_confirmation/feedback_adaptive/{chosen}_events.parquet');e=e[e.seed==seed].sort_values('action_index');colors=['#008C87','#CA6C42','#6770A5']
    for fam,col in zip(FAMILY,colors):
        x=e.time_before.to_numpy();belief=[json.loads(t)[fam] for t in e.feedback_beliefs];mu=np.array([b['posterior_mean'] for b in belief]);sd=np.array([b['posterior_sd'] for b in belief]);axs[0].step(x,mu,where='post',color=col,label=f'Family {fam}');axs[0].fill_between(x,mu-sd,mu+sd,step='post',alpha=.1,color=col)
    axs[0].axhline(0,color=C['muted'],lw=.8);axs[0].set_ylabel('Log-duration shift');axs[0].legend(ncol=3,frameon=False,loc='upper right');axs[0].set_title('Fixed illustrative trace: S3, nominal mapping, first new seed',loc='left',weight='bold');axs[0].text(.01,.02,'Band = posterior mean +/- 1 SD; illustrative, not a confidence interval',transform=axs[0].transAxes,fontsize=8)
    for ax,method in zip(axs[1:],['v2_adaptive','feedback_adaptive']):
        q=pd.read_parquet(RES/f'runs_confirmation/{method}/{chosen}_events.parquet');q=q[(q.seed==seed)&(q.action=='execute')].sort_values('action_index')
        for row in q.itertuples():
            width=row.time_after-row.service_start;ax.barh(0,width,left=row.service_start,height=.5,color=C['new'] if method=='feedback_adaptive' else C['old'],edgecolor='white',lw=.7);ax.text(row.service_start+width/2,0,str(row.job_id).split('_')[-1],ha='center',va='center',fontsize=7,color='white',rotation=90 if width<4 else 0)
        ax.set_yticks([0],[NAMES[method]]);ax.set_xlim(0,125);ax.set_ylim(-.55,.55);ax.grid(axis='x',alpha=.12)
    axs[2].set_xlabel('Scenario time (s)');fig.tight_layout(h_pad=1.6);finish(fig,'06_predesignated_feedback_trace')
    if (RES/'summary_precision.csv').exists():
        q=pd.read_csv(RES/'summary_precision.csv').set_index('method');fig,axs=plt.subplots(1,2,figsize=(10.5,3.8));methods=['feedback_adaptive','feedback_point_s1','adaptive_clean']
        for y,m in enumerate(methods):
            z=q.loc[m];axs[0].errorbar(100*z.gain,y,xerr=[[100*(z.gain-z.ci_low)],[100*(z.ci_high-z.gain)]],fmt='o',color=C['new'] if m=='feedback_adaptive' else C['old'],capsize=4,ms=7)
        axs[0].axvline(0,color=C['muted']);axs[0].set_yticks(range(3),[NAMES[m] for m in methods]);axs[0].invert_yaxis();axs[0].set_xlabel('Gain vs previous adaptive (pp)');axs[0].set_title('Fixed 120-seed supplemental sample',loc='left',weight='bold');axs[0].grid(axis='x',alpha=.15)
        names=['v2_adaptive','feedback_adaptive','feedback_point_s1'];v=q.loc[names];axs[1].bar(range(3),v.work,color=[C['old'],C['new'],C['old']],width=.55)
        for i,z in enumerate(v.work):axs[1].text(i,z+50,f'{z:,.0f}',ha='center')
        axs[1].set_xticks(range(3),['Previous\nadaptive','Feedback +\nadaptive','Feedback +\nfixed M64']);axs[1].set_ylabel('Action-scenario evaluations / trial');axs[1].set_ylim(0,v.work.max()*1.18);axs[1].set_title('Computational ablation',loc='left',weight='bold');fig.tight_layout(w_pad=3);finish(fig,'07_fixed_precision_confirmation')
    save(R/'figures/figure_manifest.json',dict(groups=7,formats=['pdf','svg','png'],scientific_plotting='Matplotlib vector PDF/SVG; raster PNG preview',fixed_trace=dict(case='S3',alpha=1.,beta=.5,seed=2026112200,selection='fixed case, nominal mapping and first new seed; illustration, not a preregistered outcome'),uncertainty='Paired seed-block bootstrap; fixed pools'))
if __name__=='__main__':main()
