from policy_v2 import *
from calibration import continuation
from concurrent.futures import ProcessPoolExecutor,as_completed
RESULT=ROUND/'results'
def duration():
    pred=pd.read_parquet(OUT/'duration_predictions_selection.parquet');rows=[];support=[];macro=[];increment_macro=[]
    for role,g in pred.groupby('role'):
        family=g[g.model=='family'];conditional=g[g.model=='joint6_no_state'];keys=['unit_id','environment_id','episode_uuid','family_id','prefix_s'];j=conditional.merge(family,on=keys,suffixes=('_conditional','_prior'))
        for q,gg in j.groupby('prefix_s'):
            ww=weights(gg);macro.append(dict(role=role,prefix_s=q,crps_difference=float(ww@(gg.crps_conditional-gg.crps_prior)),mae_difference=float(ww@(gg.ae_conditional-gg.ae_prior)),width_difference=float(ww@(gg.width_conditional-gg.width_prior))))
        for k,gg in j.groupby(['environment_id','family_id','prefix_s']):
            rows.append(dict(role=role,environment_id=k[0],family_id=k[1],prefix_s=k[2],units=len(gg),crps_difference=float((gg.crps_conditional-gg.crps_prior).mean()),mae_difference=float((gg.ae_conditional-gg.ae_prior).mean()),width_difference=float((gg.width_conditional-gg.width_prior).mean())))
        for q in [.6,1.]:
            base=conditional[conditional.prefix_s==.2];long=conditional[conditional.prefix_s==q];jj=long.merge(base,on=['unit_id','environment_id','episode_uuid','family_id'],suffixes=('_long','_short'))
            ww=weights(jj);increment_macro.append(dict(role=role,prefix_s=q,crps_increment=float(ww@(jj.crps_long-jj.crps_short)),mae_increment=float(ww@(jj.ae_long-jj.ae_short))))
            for e,gg in jj.groupby('environment_id'):
                support.append(dict(role=role,prefix_s=q,environment_id=e,units=len(gg),crps_increment=float((gg.crps_long-gg.crps_short).mean()),mae_increment=float((gg.ae_long-gg.ae_short).mean())))
    pd.DataFrame(rows).to_csv(RESULT/'prefix_conditional_vs_prior_by_environment.csv',index=False,encoding='utf-8-sig');pd.DataFrame(support).to_csv(RESULT/'prefix_increment_by_environment.csv',index=False,encoding='utf-8-sig')
    pd.DataFrame(macro).to_csv(RESULT/'prefix_conditional_vs_prior_macro.csv',index=False,encoding='utf-8-sig');pd.DataFrame(increment_macro).to_csv(RESULT/'prefix_increment_macro.csv',index=False,encoding='utf-8-sig')
    f=units('train');f.groupby('family_id').agg(units=('unit_id','size'),environments=('environment_id','nunique'),records=('episode_uuid','nunique'),duration_mean=('duration_s','mean')).to_csv(RESULT/'training_family_support.csv',encoding='utf-8-sig')
    print('prefix mechanisms complete',len(rows),len(support),flush=True)
def countertask(arg):
    case,seed,a,b=arg;model=pickle.load((OUT/'duration_selected.pkl').open('rb'));bank=units('validation');w=Trial(case,'validation',seed,a,b,model,bank);p=RoundPolicy(w.J,w.jobs.family_id,w.case,model,dict(label='diag_states',M=64));rows=[];step=0
    while not w.terminal:
        states=[]
        if step in [0,3]:
            states.append(('natural',copy.deepcopy(w)))
            if step==0:
                cur=p.beliefs(w.view(),a,b);_,revs=p.candidates(w.view(),cur)
                if revs:
                    ww=copy.deepcopy(w);ww.logs=[];ww.step(revs[0]);states.append(('paid_level1',ww))
        for statekind,ww in states:
            pp=RoundPolicy(ww.J,ww.jobs.family_id,ww.case,model,dict(label='diagnostic',M=64));v=ww.view();cur,actions,reviews,dd,pred,values,j,_=pp.base(v,a,b)
            if not reviews:continue
            selected=actions[j];kept,_=pp.boundary(v,reviews,cur,actions,values,a,b);kept={x[1] for x in kept};W=ww.J[:,2].sum();baseline=continuation(ww,selected,model,64)
            Z=pp.sample_latent(v,4);od,op=pp.scenario_from_latent(v,Z,a,b);base=pp.evaluate(v,[selected],od,op,a,b)[0]
            for _,i,_ in reviews:
                predictions=[]
                # Equal conditional random stream for one-step/two-step comparison where applicable.
                saved=copy.deepcopy(pp.rng.bit_generator.state)
                for depth in [1,2]:
                    pp.rng.bit_generator.state=copy.deepcopy(saved);rv,_=pp.tree_value(v,i,depth,a,b,Z,od,op);predictions.append(float((rv[:,0]-base[:,0]).mean()/W))
                result=continuation(ww,('review',i,0.),model,64);net=result['weighted_on_time_rate']-baseline['weighted_on_time_rate'];feat=pp.features(v,i,cur,actions,values,predictions[1]*W,0.)
                rows.append(dict(case_id=case,seed=seed,alpha=a,beta=b,stage=step,statekind=statekind,time=v.time,job=i,level=v.levels[i],family=ww.jobs.family_id.iloc[i],environment=ww.private[i].environment_id,retained=i in kept,predicted_one=predictions[0],predicted_two=predictions[1],actual_net=net,cost_difference=result['cost']-baseline['cost'],remaining_budget=ww.B-v.cost,remaining_time=ww.H-v.time,slack_fraction=feat[5],successor_fraction=feat[7]))
        act,di=p.act(w.view(),a,b);w.step(act,di);step+=1
    return rows
def counterfactual(workers=2):
    P=read(ROUND/'实验协议_v2.json');tasks=[(case,seed,m['alpha'],m['beta']) for case in ['S1','S2','S3'] for m in P['mappings'] for seed in [2026111700,2026111705]];rows=[]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for k,fut in enumerate(as_completed([pool.submit(countertask,t) for t in tasks]),1):
            rows.extend(fut.result());print('diagnostic',k,len(tasks),'pairs',len(rows),flush=True)
    f=pd.DataFrame(rows);f.to_csv(RESULT/'validation_review_counterfactuals.csv',index=False,encoding='utf-8-sig');f.to_parquet(RESULT/'validation_review_counterfactuals.parquet',index=False)
    groups=f.groupby(['case_id','seed','alpha','beta','stage','statekind']);screen=[]
    for key,g in groups:
        best=g.actual_net.max();retained=g[g.retained].actual_net.max();screen.append(dict(zip(['case_id','seed','alpha','beta','stage','statekind'],key),candidate_count=len(g),retained=int(g.retained.sum()),best_actual=float(best),best_retained_actual=float(retained),missed_positive=bool(best>1e-9 and retained<best-1e-9)))
    pd.DataFrame(screen).to_csv(RESULT/'boundary_screen_diagnostics.csv',index=False,encoding='utf-8-sig')
    save(RESULT/'counterfactual_summary.json',dict(pairs=len(f),states=len(screen),role='validation diagnostic only; never calibrator fitting',continuation_particles=64,raw_one_mse=float(np.mean((f.predicted_one-f.actual_net)**2)),raw_two_mse=float(np.mean((f.predicted_two-f.actual_net)**2)),actual_positive_fraction=float((f.actual_net>1e-9).mean()),optimistic_one_fraction=float(((f.predicted_one>0)&(f.actual_net<=0)).mean()),optimistic_two_fraction=float(((f.predicted_two>0)&(f.actual_net<=0)).mean()),screen_miss_positive_states=int(sum(r['missed_positive'] for r in screen)),not_a_safe_upper_bound=True))
    print('counterfactual complete',len(f),len(screen),flush=True)
if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['duration','counterfactual']);a=ap.parse_args();globals()[a.stage]()
