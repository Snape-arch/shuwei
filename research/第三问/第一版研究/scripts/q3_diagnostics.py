"""Additional, separately labelled first-version mechanism diagnostics."""
from run_q3 import *
import run_q3 as runner
from dataclasses import replace
def posterior():
    model=pickle.load((OUT/'duration_selected.pkl').open('rb'));f=units('validation');r=f.iloc[0];obs=model.observe(r,0);loc,sd=model.predict_log(r.family_id,0,obs);rng=np.random.default_rng(80321);Z=model.draw_job(r.family_id,0,obs,40000,rng);D=np.exp(Z[:,-1]);mean,_=stats(loc,sd);err=abs(float(D.mean()-mean));se=float(D.std(ddof=1)/np.sqrt(len(D)));assert np.all(Z[:,:model.rank]==obs) and np.min(D)>=1.2-1e-9;assert err<6*se
    qvalues=quantile(np.full(3,loc),np.full(3,sd),np.array([.05,.5,.95]));assert np.allclose(cdf(qvalues,np.full(3,loc),np.full(3,sd)),[.05,.5,.95],atol=1e-9)
    save(OUT/'posterior_simulation_audit.json',dict(passed=True,conditional_draws=40000,visible_latent_coordinates_unchanged=True,minimum_duration=float(D.min()),analytical_mean=float(mean),sample_mean=float(D.mean()),mean_error_in_MC_standard_errors=err/se,quantile_cdf_inversion=True,simulation_is_parametric_no_source_lookup=True))
    print('joint posterior audit passed',flush=True)
def solver():
    init_worker('validation');rows=[];model=runner._MODELS['selected']
    for case in ['S1','S2','S3']:
        for seed in PRO['official_validation_seeds'][:5]:
            w=Trial(case,'validation',seed,model=model,bank=runner._BANK);p=Policy(w.J,w.jobs.family_id,w.case,model,'weighted_rule');views=[w.view()]
            for k in range(2):
                if not w.terminal:a,d=p.act(w.view());w.step(a,d)
            if not w.terminal:views.append(w.view())
            for vi,v in enumerate(views):
                c=p.beliefs(v,1.,.5)
                for limit in [.005,.02,.05,.15]:
                    order,times,info=plan_cp(w.J,v,c[:,0],c[:,3],w.H,w.B,limit)
                    on=sum(w.J[i,2] for i in order if times[i]+c[i,0]<=w.J[i,1]+1e-9)
                    rows.append(dict(case_id=case,seed=seed,state=vi,time=v.time,limit=limit,selected_jobs=len(order),predicted_on_time_weight=on,**info))
    pd.DataFrame(rows).to_csv(OUT/'solver_budget_diagnostics.csv',index=False,encoding='utf-8-sig');print('solver budgets:',len(rows),'public-state solves',flush=True)
def coupling(split):
    model=pickle.load((OUT/'duration_selected.pkl').open('rb'));bank=units(split);rows=[]
    for method in ['reserve_mean','reserve_q90']:
        for path in sorted((OUT/f'runs_{split}'/method).glob('*_events.parquet')):
            f=pd.read_parquet(path)
            for key,g in f.groupby(['case_id','seed','alpha','beta'],sort=False):
                case,seed,alpha,beta=key;w=Trial(case,split,seed,alpha,beta,model,bank);saved=0.;padding=0
                for _,r in g.sort_values('action_index').iterrows():
                    if w.t<r.time_before-1e-8:w.step(('wait',None,float(r.time_before-w.t)));padding+=1
                    if w.terminal:break
                    typ=r.action;i=int(w.jobs.index[w.jobs.job_id==r.job_id][0]) if r.job_id else None
                    if typ=='execute':saved+=.1*(r.reservation-.2);a=(typ,i,.2)
                    elif typ=='wait':a=(typ,None,float(r.wait_s))
                    else:a=(typ,i,0.)
                    w.step(a)
                target=float(g.iloc[-1].time_after)
                if w.t<target-1e-8 and not w.terminal:w.step(('wait',None,target-w.t));padding+=1
                actual=float(g.iloc[-1].cost_after)-w.cost;assert w.invalid==0 and abs(actual-saved)<1e-7
                complete_orig=g[(g.action=='execute')&~g.censored.fillna(False).astype(bool)]
                orig_weight=sum(w.J[int(w.jobs.index[w.jobs.job_id==r.job_id][0]),2] for _,r in complete_orig.iterrows() if r.completion_time<=w.J[int(w.jobs.index[w.jobs.job_id==r.job_id][0]),1]+1e-9)
                assert abs(w.metrics()['on_time_weight']-orig_weight)<1e-8
                rows.append(dict(method=method,split=split,case_id=case,seed=seed,alpha=alpha,beta=beta,saved_cost=actual,predicted_saving=saved,inserted_waits=padding,same_on_time_weight=True,invalid_actions=w.invalid,total_actions=w.actions))
    pd.DataFrame(rows).to_csv(OUT/f'reservation_coupling_{split}.csv',index=False,encoding='utf-8-sig');print('coupled reserve trajectories:',len(rows),flush=True)
def counterfactual():
    selected=read(OUT/'final_policy.json')['specification'];model=pickle.load((OUT/'duration_selected.pkl').open('rb'));rows=[];traces=[]
    for role in ['validation','test']:
        bank=units(role);seeds=PRO['official_validation_seeds'] if role=='validation' else PRO['self_defined_test_seeds'];found=0
        for case in ['S1','S2','S3']:
            for seed in seeds:
                w=Trial(case,role,seed,model=model,bank=bank);p=Policy(w.J,w.jobs.family_id,w.case,model,selected['method'],selected['M'],selected['topk'],selected['margin'])
                while not w.terminal:
                    before=copy.deepcopy(p);a,d=p.act(w.view())
                    if a[0]=='review':
                        before.method='SAA_rolling';alternate,dd=before.act(w.view());close=abs(d['base_value']-dd['base_value']);assert close<1e-9
                        outcomes={};branchlogs={}
                        for branch,first in [('review_now',a),('best_alternative',alternate)]:
                            ww=copy.deepcopy(w);pp=copy.deepcopy(p);ww.logs=[];ww.step(first)
                            while not ww.terminal:
                                aa,di=pp.act(ww.view());ww.step(aa,di)
                            assert ww.invalid==0;outcomes[branch]=ww.metrics();branchlogs[branch]=ww.logs
                        W=w.J[:,2].sum();row=dict(role=role,case_id=case,seed=seed,time=w.t,job_id=w.jobs.job_id.iloc[a[1]],level=w.levels[a[1]],predicted_net_rate=d['best_net_voi']/W,paired_se_rate=d['paired_se']/W,actual_rate_difference=outcomes['review_now']['weighted_on_time_rate']-outcomes['best_alternative']['weighted_on_time_rate'],actual_cost_difference=outcomes['review_now']['cost']-outcomes['best_alternative']['cost'],alternative=alternate[0],common_source_assignment=True)
                        rows.append(row)
                        for branch,ls in branchlogs.items():
                            for step,log in enumerate(ls):traces.append(dict(role=role,case_id=case,seed=seed,branch=branch,step=step,**log))
                        found+=1;break
                    w.step(a,d)
                if found>=12:break
            if found>=12:break
        print('actual review counterfactuals',role,found,flush=True)
    pd.DataFrame(rows).to_csv(OUT/'actual_review_counterfactuals.csv',index=False,encoding='utf-8-sig');pd.DataFrame(traces).to_parquet(OUT/'actual_review_counterfactual_traces.parquet',index=False,compression='zstd')
if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('--stage',choices=['posterior','solver','coupling','counterfactual'],required=True);ap.add_argument('--split',default='validation');a=ap.parse_args()
    if a.stage=='coupling':coupling(a.split)
    else:globals()[a.stage]()
