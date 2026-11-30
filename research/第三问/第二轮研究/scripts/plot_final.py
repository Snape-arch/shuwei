from analyze_round import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
FIG=ROUND/'figures';FIG.mkdir(exist_ok=True)
COL=['#183153','#168B89','#D65A44','#8C6BAA','#C99738']
LABEL={'rolling16':'Rolling, M=16','rolling32':'Rolling, M=32','rolling64':'Rolling, M=64','prior64':'Family prior','mean64':'Mean-duration rollout','static64':'Committed continuation','static_compute':'Committed + extra search','fixed_review64':'Fixed review','random_review64':'Random review','variance_review64':'Variance review','old_screen64':'Original screened VOI','all_voi64':'Original full VOI','boundary1':'Boundary + one review','option2':'Two-level option','direct2':'Direct value regression','residual2':'Residual calibration','conservative2':'Conservative calibration','adaptive_base':'Adaptive rolling','adaptive2':'Adaptive + option','CP_mean64':'Mean CP-SAT'}
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'semibold','axes.labelcolor':'#243447','text.color':'#243447','axes.edgecolor':'#B9C2CA','grid.color':'#E5E9EC','grid.linewidth':.6,'pdf.fonttype':42,'ps.fonttype':42,'savefig.facecolor':'white'})
def finish(fig,name):
    fig.savefig(FIG/(name+'.pdf'),bbox_inches='tight');fig.savefig(FIG/(name+'.svg'),bbox_inches='tight');fig.savefig(FIG/(name+'.png'),bbox_inches='tight',dpi=190);plt.close(fig)
def main():
    f=load();effects=pd.read_csv(RESULT/'paired_seed_block_effects_v2.csv');selected=read(RESULT/'final_policy_v2.json')['selected'];summary=f.groupby(['role','method'])[METRICS].mean()
    fig,ax=plt.subplots(1,2,figsize=(9,3.2),layout='constrained')
    for a,col,title in zip(ax,['crps_difference','mae_difference'],['Conditional minus family-prior CRPS','Conditional minus family-prior MAE']):
        p=pd.read_csv(RESULT/'prefix_conditional_vs_prior_macro.csv')
        for role,c in [('training_cv',COL[0]),('validation',COL[1])]:
            g=p[p.role==role];a.plot(g.prefix_s,g[col],'-o',color=c,label='Training environment CV' if role=='training_cv' else 'Validation')
        a.axhline(0,color='#9BA7B0',ls='--',lw=.8);a.set(xlabel='Visible source prefix (s)',ylabel='Difference (s)',title=title,xticks=[.2,.6,1.]);a.grid(axis='y');a.legend(frameon=False,fontsize=8)
    finish(fig,'01_prefix_information')
    order=['CP_mean64','static64','static_compute','mean64','prior64','rolling16','rolling32','rolling64','old_screen64','all_voi64','boundary1','option2','direct2','residual2','conservative2','adaptive_base','adaptive2','fixed_review64','variance_review64','random_review64']
    fig,axes=plt.subplots(1,2,figsize=(10,7),sharey=True,layout='constrained')
    for a,role,title in zip(axes,['validation','new_seed_audit'],['Validation','New assignments / same test environments']):
        g=effects[(effects.role==role)&(effects.base=='rolling64')&(effects.case_id=='all')&(effects.metric=='weighted_on_time_rate')].set_index('method').reindex(order)
        y=np.arange(len(order));a.errorbar(100*g.difference,y,xerr=np.c_[100*(g.difference-g.lo),100*(g.hi-g.difference)].T,fmt='o',ms=4,color=COL[0],ecolor='#A8B9C8',capsize=2)
        k=order.index(selected);a.scatter(100*g.loc[selected,'difference'],k,color=COL[2],zorder=3,s=40);a.axvline(0,color=COL[1],lw=1);a.axvspan(-.5,.5,color=COL[1],alpha=.08);a.set(xlabel='Difference from rolling M=64 (percentage points)',title=title);a.grid(axis='x')
    axes[0].invert_yaxis();axes[0].set_yticks(np.arange(len(order)),[LABEL[k] for k in order]);finish(fig,'02_paired_policy_effects')
    fig,axes=plt.subplots(1,2,figsize=(9,3.7),layout='constrained')
    for a,role,title in zip(axes,['validation','new_seed_audit'],['Validation','New assignments']):
        g=summary.loc[role]
        for method in order:
            if method not in g.index:continue
            x=g.loc[method];c=COL[1] if x.observations==0 else COL[2];a.scatter(x.cost,100*x.weighted_on_time_rate,s=28+12*x.observations,color=c,alpha=.75,edgecolors='white',linewidth=.4)
            positions={selected:(24.6,89.0),'rolling64':(25.7,87.3),'CP_mean64':(22.0,80.5),'option2':(27.4,88.0),'variance_review64':(27.4,82.7),'mean64':(21.5,85.7)}
            if method in positions:a.annotate(LABEL[method],(x.cost,100*x.weighted_on_time_rate),xytext=positions[method],textcoords='data',fontsize=7,arrowprops=dict(arrowstyle='-',color='#A9B2BA',lw=.6))
        a.set(xlabel='Mean total cost',ylabel='Weighted on-time completion (%)',title=title,xlim=(19.5,31),ylim=(70.5,90));a.grid(alpha=.7)
        a.legend(handles=[Line2D([0],[0],marker='o',ls='',color=COL[1],label='No paid review'),Line2D([0],[0],marker='o',ls='',color=COL[2],label='Paid review')],loc='lower right',frameon=False,fontsize=7)
    finish(fig,'03_cost_performance')
    nested=['rolling64','old_screen64','boundary1','option2','direct2','residual2','conservative2','adaptive2'];fig,axes=plt.subplots(2,1,figsize=(9,5.6),sharex=True,layout='constrained')
    for role,c,marker in [('validation',COL[0],'o'),('new_seed_audit',COL[1],'s')]:
        g=summary.loc[role].reindex(nested);axes[0].plot(np.arange(len(nested)),100*g.weighted_on_time_rate,'-'+marker,color=c,label=role.replace('_',' '));axes[1].plot(np.arange(len(nested)),g.observations,'-'+marker,color=c)
    axes[0].set(ylabel='On-time completion (%)',title='Review mechanism ablations');axes[0].legend(frameon=False);axes[1].set(ylabel='Paid reviews per trial');axes[1].set_xticks(np.arange(len(nested)),[LABEL[k] for k in nested],rotation=23,ha='right')
    for a in axes:a.grid(axis='y')
    finish(fig,'04_review_ablation')
    cal=pd.read_parquet(RESULT/'calibration_training_crossfit.parquet');diag=pd.read_csv(RESULT/'validation_review_counterfactuals.csv');fig,axes=plt.subplots(1,3,figsize=(10,3.2),layout='constrained')
    mse=[np.mean(cal.actual_net**2),np.mean((cal.predicted_net-cal.actual_net)**2),np.mean((cal.crossfit_residual-cal.actual_net)**2)];axes[0].bar(['Zero','Raw option','Calibrated'],mse,color=[COL[1],COL[2],COL[0]]);axes[0].set(title='Training crossfit value error',ylabel='Mean squared error (rate squared)');axes[0].ticklabel_format(axis='y',style='sci',scilimits=(-2,2))
    axes[1].hexbin(100*diag.predicted_two,100*diag.actual_net,gridsize=17,mincnt=1,cmap='Blues');axes[1].axhline(0,color='#9BA7B0',lw=.7);axes[1].axvline(0,color='#9BA7B0',lw=.7);axes[1].set(title='531 legal validation branches',xlabel='Predicted review gain (pp)',ylabel='Replayed review gain (pp)')
    for k,c in [('predicted_one',COL[0]),('predicted_two',COL[2]),('actual_net',COL[1])]:
        g=diag.groupby('level')[k].mean();axes[2].plot(g.index,100*g.values,'-o',color=c,label=k.replace('_',' '))
    axes[2].set(title='Disclosure-level mismatch',xlabel='Level before review',ylabel='Mean gain (pp)',xticks=[0,1]);axes[2].legend(frameon=False,fontsize=7);finish(fig,'05_value_calibration')
    fig,axes=plt.subplots(1,3,figsize=(7.2,3.3),layout='constrained');methods=['rolling16','rolling32','rolling64','adaptive_base'];x=np.arange(len(methods));g=summary.loc['new_seed_audit'].loc[methods]
    axes[0].bar(x,g.action_scenarios/1000,color=[COL[0],COL[0],COL[0],COL[1]]);axes[0].set(ylabel='Action-scenario evaluations / trial (thousands)',title='Measured computational work')
    axes[1].bar(x,g.policy_ms,color=[COL[0],COL[0],COL[0],COL[1]]);axes[1].set(ylabel='Policy time per trial (ms)',title='Measured runtime')
    stages=pd.read_csv(RESULT/'adaptive_stage_counts.csv');ss=stages[(stages.role=='new_seed_audit')&(stages.method=='adaptive_base')].set_index('particles').decisions.reindex([16,32,64],fill_value=0);axes[2].bar(['16','32','64'],ss/ss.sum(),color=[COL[1],COL[0],COL[2]]);axes[2].set(xlabel='Final particle count',ylabel='Fraction of decision events',title='Adaptive allocation')
    for a in axes[:2]:a.set_xticks(x,[LABEL[k] for k in methods],rotation=30,ha='right',fontsize=7)
    finish(fig,'06_computation')
    # Predetermined first supplemental seed: no favorable-case selection.
    fig,axes=plt.subplots(3,1,figsize=(10,4.5),sharex=True,layout='constrained')
    for a,method in zip(axes,[selected,'rolling64','option2']):
        path=RESULT/'runs_new_seed_audit'/method/'S3_a1_b0.5_events.parquet';e=pd.read_parquet(path);e=e[e.seed==2026112100]
        for r in e.itertuples():
            if r.action=='execute':
                a.barh(0,r.service_start-r.time_before,left=r.time_before,color='#CBD5DF',height=.55)
                a.barh(0,r.time_after-r.service_start,left=r.service_start,color=COL[0] if not r.censored else COL[2],height=.55)
                a.text((r.service_start+r.time_after)/2,0,r.job_id,ha='center',va='center',fontsize=6,color='white')
            elif r.action=='review':a.barh(0,r.time_after-r.time_before,left=r.time_before,color=COL[2],height=.55)
            elif r.action=='wait':a.barh(0,r.time_after-r.time_before,left=r.time_before,color='#EAEFF3',height=.55)
        a.set(yticks=[],ylabel=LABEL[method],ylim=(-.65,.65));a.spines['left'].set_visible(False);a.set_xlim(0,125)
    axes[-1].set_xlabel('Scenario time (s)');axes[0].set_title('S3, nominal mapping, predesignated supplemental seed 2026112100');finish(fig,'07_predesignated_timeline')
    print('FIGURES COMPLETE: seven PDF/SVG/PNG sets',flush=True)
if __name__=='__main__':main()
