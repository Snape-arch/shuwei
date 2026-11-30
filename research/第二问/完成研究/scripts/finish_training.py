"""One registered policy iteration, diagnostics, robustness, then freeze."""
from value_common import *
from run_completion import banks,cv_evaluate,FAMILIES
from datetime import datetime,timezone

selection=read(OUT/'candidate_selection.json');chosen=selection['corrected'];name=chosen['family'];params={k:chosen[k] for k in ['rho','kappa','horizon']}
def iteration():
    start=time.time();records=old.load_records('train');fitset=set(ROLES['fit_environments']);records=[r for r in records if r.environment_id in fitset];oof=[]
    family,enhanced=FAMILIES[name]
    for k,held in enumerate(ROLES['inner_folds']):
        continuation=pack(read(OUT/f'model_{k}_{name}.json'));trset=fitset-set(held);parts=[]
        for j in range(3):
            mean=bundle(f'outer{k}_inner{j}_mean');innerheld=trset-set(mean['trained_environments']);rr=[r for r in records if r.environment_id in innerheld];parts.append(generate_labels(rr,mean,k,continuation,params))
        f=pd.concat(parts,ignore_index=True);f.to_parquet(OUT/f'outer{k}_iteration_pairs.parquet',index=False)
        model=fit_value(f,family,enhanced,FIRST['outer_configs'][str(k)]['training_rms']**2);save(OUT/f'model_{k}_iteration.json',model)
        rr=[r for r in records if r.environment_id in held];f=generate_labels(rr,bundle(f'outer{k}_mean'),k,continuation,params);f['fold']=k;oof.append(f)
        print(f'iteration fold{k} complete, elapsed {time.time()-start:.1f}s',flush=True)
    f=pd.concat(oof,ignore_index=True);f['f7']=f.dp_gap/(FIRST['training_rms']**2);f.to_parquet(OUT/'final_iteration_pairs_oof.parquet',index=False)
    save(OUT/'model_final_iteration.json',fit_value(f,family,enhanced,FIRST['training_rms']**2))
    save(OUT/'iteration_generation.json',dict(seconds=time.time()-start,rows=len(f),continuation='fixed selected first correction policy; no repeated test fitting',iterations=1))

def metrics():
    from scipy.stats import spearmanr
    f=pd.read_parquet(OUT/'final_training_pairs_oof.parquet');rows=[]
    variants=[(family,.5,0.) for family in FAMILIES]+[(name,chosen['rho'],chosen['kappa']),('iteration',chosen['rho'],chosen['kappa'])]
    for family,rho,kappa in variants:
        labels=pd.read_parquet(OUT/'final_iteration_pairs_oof.parquet') if family=='iteration' else f
        for k,g0 in labels.groupby('fold'):
            g=g0.copy();ys=FIRST['outer_configs'][str(k)]['training_rms']**2;g['f7']=g.dp_gap/ys;model=read(OUT/f'model_{int(k)}_{family}.json');pred,sd,ood=predict_value(g,model);true=g.paired_gap.to_numpy();base=g.dp_gap.to_numpy();corrected=base+rho*pred
            action=base>1e-12;proposed=corrected>1e-12;eligible=(~ood)&(np.abs(corrected)>kappa*rho*sd+1e-12);action[eligible]=proposed[eligible];w=label_weights(g);high=np.abs(true)>.01*ys
            for typ,est,act in [('base',base,base>1e-12),('corrected',corrected,action)]:
                corr=spearmanr(est,true).statistic
                rows.append(dict(model=family,rho=rho,kappa=kappa,fold=int(k),estimate=typ,continuation='selected_first_correction' if family=='iteration' else 'risk_DP',weighted_MAE=float(w@np.abs(est-true)),weighted_RMSE=float(np.sqrt(w@(est-true)**2)),sign_accuracy=float(w@(act==(true>1e-12))),high_impact_sign=float(np.sum(w[high]*(act[high]==(true[high]>0)))/np.sum(w[high])) if high.any() else 0.,paired_regret=float(w@(np.abs(true)*(act!=(true>1e-12)))),spearman=float(corr) if np.isfinite(corr) else 0.,ood_fraction=float(w@ood),rows=len(g),high_impact_rows=int(high.sum())))
    pd.DataFrame(rows).to_csv(OUT/'action_value_diagnostics.csv',index=False,encoding='utf-8-sig')

def freeze():
    start=time.time();rows=[];specs=[('cov_dp','ridge','cov',5,{}),('risk_dp','ridge','risk',5,{}),('corrected',name,'risk',6,params),('iteration','iteration','risk',6,params),('mde_dp','ridge','mde',5,{})]
    vals={}
    for label,family,loss,kind,p in specs:
        v,folds,f=cv_evaluate(family,p,loss,kind,scenarios=PRO['scenarios'],save_windows=True);f['method']=label;f.to_parquet(OUT/f'robust_cv_{label}.parquet',index=False);rows.append(summarize(f,['method','scenario']));primary=summarize(f[f.scenario=='L1_B2_D0.1'],['fold']);vals[label]=dict(score=float(primary.mse.mean()),folds={str(int(r.fold)):float(r.mse) for _,r in primary.iterrows()})
    sm=pd.concat(rows,ignore_index=True);sm.to_csv(OUT/'robust_cv_summary.csv',index=False,encoding='utf-8-sig')
    base='risk_dp' if vals['risk_dp']['score']<vals['cov_dp']['score']*.99 and sum(vals['risk_dp']['folds'][str(k)]<vals['cov_dp']['folds'][str(k)] for k in range(3))>=2 else 'cov_dp'
    accepted=[]
    for variant in ['corrected','iteration']:
        wins=sum(vals[variant]['folds'][str(k)]<vals[base]['folds'][str(k)] for k in range(3));score0=vals[variant]['score'];accept=score0<vals[base]['score']*.99 and wins>=2
        if variant=='iteration':accept=accept and score0<vals['corrected']['score']*.99 and sum(vals[variant]['folds'][str(k)]<vals['corrected']['folds'][str(k)] for k in range(3))>=2
        accepted.append(dict(variant=variant,accepted=bool(accept),wins=wins,score=score0))
    final=next((a['variant'] for a in accepted[::-1] if a['accepted']),base)
    family='iteration' if final=='iteration' else name if final=='corrected' else None;loss='cov' if final=='cov_dp' else 'risk';kind=5 if family is None else 6
    finalparams=params if family is not None else dict(rho=0.,kappa=0.,horizon=1.)
    # Registered resource-conditional conservative combination, selected on CV only.
    candidate_variant='iteration' if accepted[1]['accepted'] else 'corrected';guard_family='iteration' if candidate_variant=='iteration' else name
    raw={v:pd.read_parquet(OUT/f'robust_cv_{v}.parquet') for v in ['cov_dp','risk_dp',candidate_variant]}
    per={v:summarize(g,['fold','scenario']) for v,g in raw.items()};guard={};ratios=[];globalratios=[]
    for s in PRO['scenarios']:
        key=tag(s);covrows=per['cov_dp'][per['cov_dp'].scenario==key].set_index('fold').mse;riskrows=per['risk_dp'][per['risk_dp'].scenario==key].set_index('fold').mse;cr=per[candidate_variant][per[candidate_variant].scenario==key].set_index('fold').mse
        basecase='risk_dp' if riskrows.mean()<covrows.mean()*.99 and int((riskrows<covrows).sum())>=2 else 'cov_dp';br=riskrows if basecase=='risk_dp' else covrows
        enabled=bool(cr.mean()<br.mean()*.99 and int((cr<br).sum())>=2);guard[key]=dict(use_correction=enabled,base=basecase,correction=candidate_variant,training_gain_percent=float(100*(1-cr.mean()/br.mean())),fold_wins=int((cr<br).sum()))
        ratios.append(float((cr.mean() if enabled else br.mean())/covrows.mean()))
        globalrows=per.get(final)
        if globalrows is None:globalrows=summarize(pd.read_parquet(OUT/f'robust_cv_{final}.parquet'),['fold','scenario'])
        globalratios.append(float(globalrows[globalrows.scenario==key].mse.mean()/covrows.mean()))
    guard_active=bool(np.mean(ratios)<np.mean(globalratios)*.99)
    cost=[]
    for lam in PRO['cost_sweep_training_MSE_factors']:
        for k in range(3):
            cfg=FIRST['outer_configs'][str(k)];delta=cfg['training_rms']*np.array(PRO['tolerance_training_RMS_factors'])
            for w in banks(k)[1.]:
                if w.cohort!='qualified':continue
                s=PRO['scenarios'][0];p=dict(finalparams,lambda_factor=lam);m=pack(read(OUT/f'model_{k}_{family}.json')) if family else None;o=replay(w,s,k,loss,kind,p,m);d=score(w,o,s,final,'training_cv');d.update(lambda_factor=lam,fold=k)
                dist=np.linalg.norm(o[1:,:3]-w.z[1:],axis=1)
                for j,multiple in enumerate(PRO['tolerance_training_RMS_factors']):d[f'exceed_{multiple:g}']=float((dist>delta[j]).mean())
                cost.append(d)
    cost=pd.DataFrame(cost);cost.to_parquet(OUT/'cost_cv_windows.parquet',index=False);ct=[]
    for lam,g in cost.groupby('lambda_factor'):
        ww=weights(g);d=dict(lambda_factor=float(lam),mse=float(ww@g.mse),requests=float(ww@g.requests))
        for mult in PRO['tolerance_training_RMS_factors']:d[f'exceed_{mult:g}']=float(ww@g[f'exceed_{mult:g}'])
        ct.append(d)
    ct=pd.DataFrame(ct);ct.to_csv(OUT/'cost_cv_summary.csv',index=False,encoding='utf-8-sig');tol={}
    for mult in PRO['tolerance_training_RMS_factors']:
        feasible=ct[ct[f'exceed_{mult:g}']<=.05];best=feasible.sort_values(['requests','mse']).iloc[0] if len(feasible) else ct.iloc[0]
        tol[str(mult)]=dict(lambda_factor=float(best.lambda_factor),training_constraint_feasible=bool(len(feasible)),training_exceedance=float(best[f'exceed_{mult:g}']),delta_final_normalized=mult*FIRST['training_rms'])
    search=pd.read_csv(OUT/'parameter_search.csv');terminal=search[search.step==12];med=terminal.groupby('strategy').best_so_far.median();BOgain=1-med['BO']/min(med['grid'],med['random']);BOaccepted=bool(BOgain>=.01 and sum(terminal[(terminal.strategy=='BO')].set_index('seed').best_so_far<terminal[terminal.strategy=='random'].set_index('seed').best_so_far)>=2)
    spec=dict(final_variant=final,deployed_policy='resource_guard' if guard_active else final,family=family,loss=loss,kind=kind,parameters=finalparams,guard_parameters=params,guard_family=guard_family,resource_guard=guard,guard_active=guard_active,guard_score_relative_cov=float(np.mean(ratios)),global_score_relative_cov=float(np.mean(globalratios)),base_selected=base,acceptance=accepted,candidates=vals,tolerance_policies=tol,BO_retained_as_core=BOaccepted,BO_median_improvement_vs_best_alternative=float(BOgain),BO_status='tested optional search; core retention requires >=1% median benefit',old_test_exploratory=True)
    if guard_active:save(OUT/'final_value_model.json',read(OUT/f'model_final_{guard_family}.json'))
    elif family:save(OUT/'final_value_model.json',read(OUT/f'model_final_{family}.json'))
    else:save(OUT/'final_value_model.json',{'family':'none'})
    save(OUT/'final_policy.json',spec)
    files=[BASE/'实验协议_v2.json',BASE/'资料/资源切换候选_预验证补充.md',BASE/'scripts/value_native.c',BASE/'scripts/value_common.py',OUT/'final_policy.json',OUT/'final_value_model.json',OUT/'mde_heads.json']
    frozen=dict(frozen_at=datetime.now(timezone.utc).isoformat(),before_this_round_evaluation=True,files={str(p.relative_to(ROOT)):sha(p) for p in files},training_seconds=time.time()-start)
    save(OUT/'final_freeze.json',frozen);print(json.dumps(spec,ensure_ascii=False,indent=2),flush=True)

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--stage',choices=['iteration','metrics','freeze'],required=True);a=p.parse_args();globals()[a.stage]()
