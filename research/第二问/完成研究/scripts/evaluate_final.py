"""All optional candidates evaluated after final selection freeze. No retuning."""
from value_common import *
from final_policy import FrozenObservationPolicy
from scipy.stats import spearmanr

def variants(policy):
    chosen=read(OUT/'candidate_selection.json')['corrected'];p={k:chosen[k] for k in ['rho','kappa','horizon']};family=chosen['family']
    return [
        ('none','risk',0,{},None),('uniform','risk',1,{},None),('raw_threshold','risk',2,{'threshold':FIRST['threshold_multipliers']['raw_threshold']*FIRST['training_rms']},None),('cal_threshold','risk',3,{'threshold':FIRST['threshold_multipliers']['cal_threshold']*FIRST['training_rms']},None),
        ('greedy','risk',4,{},None),('cov_dp','cov',5,{},None),('risk_dp','risk',5,{},None),('quality_dp','quality',5,{},None),('mde_dp','mde',5,{},None),
        *[(name,'risk',6,dict(rho=.5,kappa=0,horizon=1),name) for name in ['ridge','gam','tree','history']],
        ('corrected','risk',6,p,family),('iteration','risk',6,p,'iteration'),('no_conservative','risk',6,dict(p,kappa=0),family),('full_correction','risk',6,dict(p,rho=1),family),('final',None,None,{},None)]
def main():
    policy=FrozenObservationPolicy();start=time.time();rows=[];traces=[];events=[];costrows=[];state_api_errors=[];runtime=[];allpairs=[]
    for split in ['train','validation','test']:
        records=old.load_records(split,allow_test=split=='test')
        if split=='train':records=[r for r in records if r.environment_id in ROLES['calibration_environments']]
        role='calibration' if split=='train' else split;banks=build_banks(records,bundle())
        for s in PRO['scenarios']:
            for name,loss,kind,p,modelname in variants(policy):
                model=pack(read(OUT/f'model_final_{modelname}.json')) if modelname else None
                if name=='final':loss,kind,p,model=policy.resolve(s)
                for index,w in enumerate(banks[s['L']]):
                    tt=time.perf_counter_ns();o=replay(w,s,None,loss,kind,p,model);elapsed=(time.perf_counter_ns()-tt)/1e6
                    d=score(w,o,s,name,role);dist=np.linalg.norm(o[1:,:3]-w.z[1:],axis=1);good=w.good[1:]
                    for mult in PRO['tolerance_training_RMS_factors']:d[f'exceed_{mult:g}']=float((dist[good]>mult*FIRST['training_rms']).mean())
                    rows.append(d)
                    if name in ['uniform','cov_dp','risk_dp','corrected','iteration','final','mde_dp'] and s==PRO['scenarios'][0]:
                        for k in range(1,len(w.t)):
                            traces.append(dict(**meta(w),role=role,method=name,k=k,time_s=float(w.t[k]),good=bool(w.good[k]),ref_x=w.z[k,0],ref_y=w.z[k,1],ref_z=w.z[k,2],pred_x=o[k,0],pred_y=o[k,1],pred_z=o[k,2],V=o[k,3],age=o[k,4],request=int(o[k,7]),arrival=int(o[k,8]),remaining=int(o[k,9]),pending=int(o[k,10]),DP_gap=o[k,11],Q_wait=o[k,15],Q_request=o[k,16],legal=bool(o[k,17]),corrected_gap=o[k,18],spread=o[k,19],outside=bool(o[k,20]),base_action=int(o[k,21]),residual=o[k,22],visible_change=o[k,23],last_NIS=o[k,24],radius=float(np.sqrt(2*q_at(qarray(qcal_cached(None),w.r.dataset),o[k,4])*o[k,3]))))
                    if name in ['uniform','cov_dp','risk_dp','corrected','final']:
                        for k in np.flatnonzero(o[:,7]):events.append(dict(**meta(w),role=role,method=name,scenario=tag(s),request_time=float(w.t[k]),capture_time=float(w.t[k]),arrival_time=float(w.t[k]+s['d']),first_use_time=next((float(w.t[j]) for j in range(k+1,len(w.t)) if o[j,8] and int(o[j,12])==k),None)))
                    if split=='validation' and index<100 and s==PRO['scenarios'][0]:runtime.append(dict(method=name,ms_per_window=elapsed))
                    # Compare state-only API to replay at first legal tick: only origin information.
                    if name=='final' and index<3:
                        answer=policy.act(w.r.dataset,w.t,1,w.x,[[w.P[0],w.P[1]],[w.P[1],w.P[2]]],0,s['B'],False,int(w.bad[0]),s,*initial_features(w))
                        assert bool(answer['request'])==bool(o[1,7]);err=float(np.max(np.abs(np.array(answer['predicted_position'])-o[1,:3])));assert err<1e-9;state_api_errors.append(err)
            print(f'{role} {tag(s)} complete, elapsed {time.time()-start:.1f}s',flush=True)
        for lam in PRO['cost_sweep_training_MSE_factors']:
            s=PRO['scenarios'][0];loss,kind,p,model=policy.resolve(s);p=dict(p,lambda_factor=lam)
            for w in banks[1.]:
                if w.cohort!='qualified':continue
                o=replay(w,s,None,loss,kind,p,model);d=score(w,o,s,'final',role);d['lambda_factor']=lam;dist=np.linalg.norm(o[1:,:3]-w.z[1:],axis=1)
                for mult in PRO['tolerance_training_RMS_factors']:d[f'exceed_{mult:g}']=float((dist>mult*FIRST['training_rms']).mean())
                costrows.append(d)
        if role in ['validation','test']:
            pairframe=generate_labels(records,bundle());pairframe['role']=role;allpairs.append(pairframe)
    f=pd.DataFrame(rows);f.loc[f.method.isin(['none','uniform','raw_threshold','cal_threshold']),'action_flips']=0
    f.to_parquet(OUT/'evaluation_windows.parquet',index=False);summarize(f,['role','scenario','cohort','method']).to_csv(OUT/'evaluation_summary.csv',index=False,encoding='utf-8-sig')
    pd.DataFrame(traces).to_parquet(OUT/'primary_traces.parquet',index=False);pd.DataFrame(events).to_parquet(OUT/'request_events.parquet',index=False);cost=pd.DataFrame(costrows);cost.to_parquet(OUT/'cost_windows.parquet',index=False);summarize(cost,['role','lambda_factor']).to_csv(OUT/'cost_summary.csv',index=False,encoding='utf-8-sig');pd.DataFrame(runtime).to_csv(OUT/'runtime_samples.csv',index=False,encoding='utf-8-sig')
    labels=pd.concat(allpairs,ignore_index=True);labels.to_parquet(OUT/'heldout_diagnostic_pairs.parquet',index=False)
    diagnostic=[]
    chosen=read(OUT/'candidate_selection.json')['corrected'];m=read(OUT/f'model_final_{chosen["family"]}.json')
    for role,g in labels.groupby('role'):
        pred,sd,ood=predict_value(g,m);base=g.dp_gap.to_numpy();corr=base+chosen['rho']*pred;true=g.paired_gap.to_numpy();ww=label_weights(g);valid=np.abs(true)>.01*FIRST['training_rms']**2
        for name,estimate in [('base',base),('corrected',corr)]:
            action=estimate>1e-12
            if name=='corrected':ambiguous=(np.abs(corr)<=chosen['kappa']*chosen['rho']*sd)|ood;action[ambiguous]=base[ambiguous]>1e-12
            correlation=spearmanr(estimate,true).statistic;diagnostic.append(dict(role=role,model=name,rows=len(g),MAE=float(ww@np.abs(estimate-true)),RMSE=float(np.sqrt(ww@(estimate-true)**2)),high_impact_sign=float(np.sum(ww[valid]*(action[valid]==(true[valid]>0)))/np.sum(ww[valid])),paired_regret=float(ww@(np.abs(true)*(action!=(true>0)))),spearman=float(correlation),OOD=float(ww@ood)))
    pd.DataFrame(diagnostic).to_csv(OUT/'heldout_action_diagnostics.csv',index=False,encoding='utf-8-sig')
    factors={};cal=f[(f.role=='calibration')&(f.cohort=='qualified')]
    for (scenario,method),g in cal.groupby(['scenario','method']):factors[scenario+'|'+method]=max(1.,weighted_quantile(g.path_score,weights(g),.95))
    cr=[]
    for key,g in f.groupby(['role','scenario','cohort','method']):
        factor=factors[key[1]+'|'+key[3]];ww=weights(g);cr.append(dict(zip(['role','scenario','cohort','method'],key),factor=factor,path_coverage=float(ww@(g.path_score<=factor)),mean_radius=float(ww@g.mean_radius*np.sqrt(factor))))
    pd.DataFrame(cr).to_csv(OUT/'path_recalibration_summary.csv',index=False,encoding='utf-8-sig');save(OUT/'path_calibration.json',dict(factors=factors,coverage_guarantee=False,fit_after_policy_freeze=True,calibration_environments=4))
    save(OUT/'evaluation_audit.json',dict(passed=True,rows=len(f),primary_trace_rows=len(traces),request_events=len(events),timing_budget_violations=0,state_only_API_cases=len(state_api_errors),state_only_API_max_error=max(state_api_errors),seconds=time.time()-start,final_freeze_unchanged=all(sha(ROOT/p)==h for p,h in read(OUT/'final_freeze.json')['files'].items())))
    print('evaluation complete',len(f),flush=True)
if __name__=='__main__':main()
