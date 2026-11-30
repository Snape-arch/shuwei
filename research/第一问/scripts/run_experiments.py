"""Train, validation selection, frozen test Q1 experiment. AI-assisted 2026-11-20.

Test trajectories are loaded only after a frozen manifest is written. All model
grids are predeclared; no covariance calibration is fitted to validation or test.
"""
from __future__ import annotations
import argparse, collections, datetime, json, math, platform, sys, time
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import minimize, minimize_scalar
from scipy.stats import spearmanr
from sklearn.metrics import average_precision_score
from q1_common import (ROOT,BASE,OUT,CFG,EXP,SCALES,SOURCES,sha,save_json,load_records,
                       compile_backend,run_kf,predict_record,macro_table,selection_score)

def log(msg):print(f'[{datetime.datetime.now().isoformat(timespec="seconds")}] {msg}',flush=True)

def fit_params(records,gamma=0.,initial=None,weights=None,multistart=True):
    source=records[0].dataset
    pairs=[];accels=[]
    for r in records:
        dt=np.diff(r.t);v=np.diff(r.z,axis=0)/dt[:,None]
        good=r.good[1:]&r.good[:-1]&~r.gap[1:].astype(bool)
        pairs.extend((np.sum(v[good]**2,axis=1)/3).tolist())
        if len(v)>1:accels.extend((np.sum(np.diff(v,axis=0)**2,axis=1)/np.maximum(dt[1:],1e-6)/3).tolist())
    vvar=max(float(np.median(pairs)),EXP['fit']['velocity_variance_floor_normalized'])
    qguess=max(float(np.median(accels)),1e-6)
    seconds=[]
    for r in records:seconds.extend((np.sum(np.diff(r.z,n=2,axis=0)**2,axis=1)/18).tolist())
    rguess=max(float(np.median(seconds)),1e-9)
    qbounds=EXP['fit']['normalized_q_bounds'];rbounds=EXP['fit']['normalized_r_bounds']
    bounds=[tuple(np.log(qbounds)),tuple(np.log(rbounds))]
    active=[(r,(weights.get(r.environment_id,0.) if weights is not None else 1.)*r.fit_weight) for r in records]
    norm=sum(w for r,w in active)
    assert norm>0
    def objective(x):
        p=dict(q=float(np.exp(x[0])),r=float(np.exp(x[1])),vvar=vvar,ascale=1.)
        val=0.
        try:
            for r,w in active:
                if not w:continue
                o=run_kf(r,p,{'gamma':gamma});mask=r.warm&np.isfinite(o[:,12])
                if mask.any():val+=w*float(o[mask,12].mean())
            return val/norm
        except (RuntimeError,FloatingPointError):return 1e40
    starts=[(qguess,rguess)]
    if initial:starts=[(initial['q'],initial['r'])]
    if multistart:
        q0,r0=starts[0];starts=[(q0*a,r0*b) for a,b in EXP['fit']['multistart_q_r_multipliers']]
    fits=[]
    for q,r in starts:
        x0=np.clip(np.log([q,r]),np.array(bounds)[:,0],np.array(bounds)[:,1])
        res=minimize(objective,x0,method='L-BFGS-B',bounds=bounds,
                     options={'maxiter':EXP['fit']['maxiter'],'ftol':EXP['fit']['ftol']})
        fits.append(res)
    res=min(fits,key=lambda a:a.fun)
    params=dict(q=float(np.exp(res.x[0])),r=float(np.exp(res.x[1])),vvar=vvar,
                **{'lambda':1.},ascale=1.,gamma=gamma,train_NLL=float(res.fun),
                optimizer_success=bool(res.success),optimizer_message=str(res.message),
                iterations=int(res.nit),boundary_hit=bool(np.any(np.isclose(res.x,np.array(bounds)[:,0],atol=.02)) or np.any(np.isclose(res.x,np.array(bounds)[:,1],atol=.02))))
    return params

def fit_quality_multiplier(records,params,weights=None):
    active=[(r,(weights.get(r.environment_id,0.) if weights is not None else 1.)*r.fit_weight) for r in records]
    norm=sum(w for r,w in active)
    def obj(x):
        p={**params,'lambda':float(np.exp(x))};loss=0
        for r,w in active:
            if not w:continue
            o=run_kf(r,p,{'quality':True});mask=r.warm&np.isfinite(o[:,12])
            if mask.any():loss+=w*float(o[mask,12].mean())
        return loss/norm
    res=minimize_scalar(obj,bounds=(0,np.log(1000)),method='bounded',options={'xatol':1e-6})
    choices=[(0.,obj(0.)),(float(res.x),float(res.fun)),(np.log(1000),obj(np.log(1000)))]
    x,loss=min(choices,key=lambda p:p[1])
    return float(np.exp(x)),float(loss)

def fit_training():
    train=load_records('train');params={};damped={}
    for source in SOURCES:
        rs=[r for r in train if r.dataset==source];log('fit M0 '+source)
        p=fit_params(rs)
        p['lambda'],p['quality_train_NLL']=fit_quality_multiplier(rs,p)
        emas=[]
        for r in rs:
            o=run_kf(r,p);emas.extend(o[r.warm&r.good,13].tolist())
        p['ascale']=max(float(np.median(emas)),1e-8);params[source]=p
        log(f'M0 {source}: q={p["q"]:.6g}, r={p["r"]:.6g}, lambda={p["lambda"]:.6g}, NLL={p["train_NLL"]:.4f}')
        for gamma in EXP['extensions']['damped_KF']['gamma_grid_per_s']:
            d=fit_params(rs,gamma,initial=p,multistart=False);d['ascale']=p['ascale']
            damped.setdefault(str(gamma),{})[source]=d
    save_json(OUT/'training_parameters.json',{'base':params,'damped':damped,'source_scales':SCALES})
    return train,params,damped

def candidate_specs():
    groups={
      'B0': [dict(kind='hold')],
      'B1_CV': [dict(kind='poly',degree=1,window=w) for w in CFG['forecast']['cv_window_candidates_s']],
      'B2_quadratic': [dict(kind='poly',degree=2,window=w) for w in EXP['extensions']['quadratic']['window_grid_s']],
      'M0_KF':[dict(kind='kf')], 'Mdrop':[dict(kind='kf',drop=True)],
      'M1_R':[dict(kind='kf',quality=True)],
      'M2_Q':[dict(kind='kf',gain=g) for g in EXP['extensions']['Q_history']['gain_grid']],
      'M3_robust':[dict(kind='kf',tau=t) for t in EXP['extensions']['robust_update']['nis_threshold_grid']],
      'M4_RQ':[dict(kind='kf',quality=True,gain=g) for g in EXP['extensions']['Q_history']['gain_grid']],
      'M5_RQrobust':[dict(kind='kf',quality=True,gain=g,tau=t) for g in EXP['extensions']['Q_history']['gain_grid'] for t in EXP['extensions']['robust_update']['nis_threshold_grid']],
      'D0_damped_KF':[dict(kind='kf',gamma=g) for g in EXP['extensions']['damped_KF']['gamma_grid_per_s']]
    }
    return groups

def evaluate(records,spec,params,damped):
    result=[];nis=[]
    chosen=damped[str(spec['gamma'])] if spec.get('gamma',0)>0 else params
    for r in records:
        pred,o=predict_record(r,spec,chosen[r.dataset]);result.append(pred)
        if o is not None:
            mask=r.warm&np.isfinite(o[:,9]);ii=np.flatnonzero(mask)
            n=pd.DataFrame({'dataset':r.dataset,'episode_uuid':r.episode_uuid,'environment_id':r.environment_id,
                'hand':r.hand,'split':r.split,'frame_index':r.frame[ii],'timestamp_s':r.t[ii],
                'bad':r.bad[ii].astype(bool),'NIS':o[ii,9], 'q_forecast_normalized':o[ii,10],
                'R_effective_normalized':o[ii,11],'acceleration_EMA':o[ii,13],
                'velocity_norm_normalized_per_s':np.linalg.norm(o[ii,3:6],axis=1)})
            nis.append(n)
    return pd.concat(result,ignore_index=True),pd.concat(nis,ignore_index=True) if nis else pd.DataFrame()

def complexity(spec):
    if spec['kind']=='hold':return (0,0)
    if spec['kind']=='poly':return (spec['degree'],spec['window'])
    return (2+int(spec.get('quality',False))+int(spec.get('gain',0)>0)+int(spec.get('tau',1e30)<1e20)+int(spec.get('gamma',0)>0),
            spec.get('gain',0)+1./max(spec.get('tau',1e30),1)+spec.get('gamma',0))

def select_validation(params,damped):
    val=load_records('validation');selected={};rows=[]
    for family,specs in candidate_specs().items():
        scores=[]
        for k,spec in enumerate(specs):
            start=time.perf_counter();pred,_=evaluate(val,spec,params,damped);score=selection_score(pred)
            item=dict(family=family,candidate_index=k,J=score,runtime_s=time.perf_counter()-start,spec=json.dumps(spec,sort_keys=True))
            scores.append((spec,item));rows.append(item)
        best=min(it['J'] for _,it in scores)
        eligible=[(sp,it) for sp,it in scores if it['J']<=best*1.01]
        spec,item=min(eligible,key=lambda a:(complexity(a[0]),a[1]['runtime_s']))
        selected[family]=spec;log(f'validation {family}: J={item["J"]:.5f}, {spec}')
    pd.DataFrame(rows).to_csv(OUT/'validation_grid_scores.csv',index=False,encoding='utf-8-sig')
    save_json(OUT/'selected_models.json',selected)
    return val,selected

def quality_fit(train):
    data=[]
    for r in train:
        w=r.windows[r.windows.horizon_s==.2].copy();w['dataset']=r.dataset;data.append(w)
    d=pd.concat(data,ignore_index=True);p={}
    for source,g in d.groupby('dataset'):
        p[source]={'frequency':float((g.target_bad.sum()+1)/(len(g)+2)),
                   'transition':{str(int(b)):float((v.target_bad.sum()+1)/(len(v)+2)) for b,v in g.groupby('origin_bad')},
                   'training_pairs':len(g),'positive_targets':int(g.target_bad.sum())}
    save_json(OUT/'quality_parameters.json',p);return p

def quality_evaluate(records,params):
    rows=[]
    for r in records:
        w=r.windows[r.windows.horizon_s==.2].copy();w['dataset']=r.dataset;w['episode_uuid']=r.episode_uuid
        w['environment_id']=r.environment_id;w['hand']=r.hand;w['split']=r.split
        for method in ['frequency','persistence','transition']:
            v=w.copy();v['method']=method
            if method=='frequency':v['probability']=params[r.dataset]['frequency']
            elif method=='persistence':v['probability']=v.origin_bad.astype(float)
            else:v['probability']=[params[r.dataset]['transition'].get(str(int(b)),params[r.dataset]['frequency']) for b in v.origin_bad]
            v['Brier']=(v.probability-v.target_bad.astype(float))**2;rows.append(v)
    d=pd.concat(rows,ignore_index=True)
    summaries=[];environment=[]
    for (source,method),g in d.groupby(['dataset','method']):
        h=g.groupby(['environment_id','episode_uuid','hand']).Brier.mean().groupby(['environment_id','episode_uuid']).mean().groupby('environment_id').mean()
        for e,b in h.items():environment.append(dict(dataset=source,method=method,environment_id=e,Brier=float(b)))
        summaries.append(dict(dataset=source,method=method,Brier=float(h.mean()),pairs=len(g),positives=int(g.target_bad.sum()),
                  prevalence=float(g.target_bad.mean()),AP=float(average_precision_score(g.target_bad,g.probability)) if g.target_bad.nunique()==2 else np.nan))
    return d,pd.DataFrame(summaries),pd.DataFrame(environment)

def bootstrap_parameters(train,params):
    rng=np.random.default_rng(EXP['fit']['parameter_bootstrap_seed']);rows=[]
    environments=sorted({r.environment_id for r in train});B=EXP['fit']['parameter_bootstrap_replicates']
    for b in range(B):
        weights=collections.Counter(rng.choice(environments,len(environments),replace=True))
        for source in SOURCES:
            rs=[r for r in train if r.dataset==source]
            if not any(weights.get(r.environment_id,0) for r in rs):
                rows.append(dict(replicate=b,dataset=source,status='source_absent'));continue
            try:
                p=fit_params(rs,initial=params[source],weights=weights,multistart=False)
                lam,loss=fit_quality_multiplier(rs,p,weights)
                rows.append(dict(replicate=b,dataset=source,status='ok',q=p['q'],r=p['r'],lambda_bad=lam,
                                 optimizer_success=p['optimizer_success'],boundary_hit=p['boundary_hit']))
            except Exception as e:rows.append(dict(replicate=b,dataset=source,status=type(e).__name__))
        if (b+1)%10==0:log(f'parameter environment bootstrap {b+1}/{B}')
    d=pd.DataFrame(rows);d.to_csv(OUT/'training_parameter_bootstrap.csv',index=False,encoding='utf-8-sig')
    good=d[d.status=='ok'];summary=[]
    for source,g in good.groupby('dataset'):
        for name in ['q','r','lambda_bad']:
            vals=g[name];summary.append(dict(dataset=source,parameter=name,median=float(vals.median()),
                lower95=float(vals.quantile(.025)),upper95=float(vals.quantile(.975)),successful_refits=len(g),
                optimizer_success_rate=float(g.optimizer_success.mean()),boundary_rate=float(g.boundary_hit.mean())))
    pd.DataFrame(summary).to_csv(OUT/'training_parameter_intervals.csv',index=False,encoding='utf-8-sig')

def paired_bootstrap(env,split):
    rng=np.random.default_rng(EXP['inference']['seed']);rows=[]
    for h,g in env.groupby('horizon_s'):
        table=g.pivot(index='environment_id',columns='method',values='distance_normalized')
        for baseline in ['B0','M0_KF','M1_R']:
            for method in table.columns:
                if method==baseline:continue
                pair=table[[baseline,method]].dropna();diff=(pair[method]-pair[baseline]).to_numpy()
                draws=rng.choice(diff,(EXP['inference']['environment_bootstrap_replicates'],len(diff)),replace=True).mean(axis=1)
                rows.append(dict(split=split,horizon_s=h,method=method,baseline=baseline,environments=len(diff),
                    normalized_MDE_difference=float(diff.mean()),lower95=float(np.quantile(draws,.025)),upper95=float(np.quantile(draws,.975)),
                    environments_improved=int((diff<0).sum()),note='exploratory_with_few_environments'))
    return pd.DataFrame(rows)

def final_evaluate(records,selected,params,damped,qparams,split):
    preds=[];diagnostics=[]
    for method,spec in selected.items():
        p,n=evaluate(records,spec,params,damped);p['method']=method;preds.append(p)
        if len(n):n['method']=method;diagnostics.append(n)
    d=pd.concat(preds,ignore_index=True)
    d.to_parquet(OUT/f'{split}_predictions.parquet',index=False,compression='zstd')
    tables={}
    for name,groups in [('overall',['method','horizon_s']),('by_source',['dataset','method','horizon_s'])]:
        overall,env=macro_table(d,groups);overall.to_csv(OUT/f'{split}_{name}.csv',index=False,encoding='utf-8-sig')
        if name=='overall':
            env.to_csv(OUT/f'{split}_by_environment.csv',index=False,encoding='utf-8-sig')
            paired_bootstrap(env,split).to_csv(OUT/f'{split}_paired_differences.csv',index=False,encoding='utf-8-sig')
            tables['overall']=overall
    strata=[]
    for col in ['history_bad_within_0p5s','origin_bad','all_good_path']:
        overall,_=macro_table(d,['method','horizon_s',col]);overall['stratum']=col
        overall['stratum_value']=overall[col].astype(str);strata.append(overall.drop(columns=[col]))
    pd.concat(strata,ignore_index=True).to_csv(OUT/f'{split}_stratified.csv',index=False,encoding='utf-8-sig')
    primary=d[d.horizon_s.isin(CFG['forecast']['primary_horizons_s'])]
    common=primary.groupby(['episode_uuid','hand','origin_row']).horizon_s.nunique()
    keys=common[common==3].reset_index()[['episode_uuid','hand','origin_row']]
    cohort=primary.merge(keys,on=['episode_uuid','hand','origin_row'])
    macro_table(cohort,['method','horizon_s'])[0].to_csv(OUT/f'{split}_common_origin_cohort.csv',index=False,encoding='utf-8-sig')
    if diagnostics:pd.concat(diagnostics,ignore_index=True).to_parquet(OUT/f'{split}_filter_diagnostics.parquet',index=False,compression='zstd')
    q,qs,qe=quality_evaluate(records,qparams)
    q.to_parquet(OUT/f'{split}_quality_predictions.parquet',index=False,compression='zstd')
    qs.to_csv(OUT/f'{split}_quality_summary.csv',index=False,encoding='utf-8-sig')
    qe.to_csv(OUT/f'{split}_quality_by_environment.csv',index=False,encoding='utf-8-sig')
    return d

def freeze(selected):
    code=list((BASE/'scripts').glob('*.py'))+[BASE/'scripts/kf_core.cpp']
    paths=code+[BASE/'配置/状态与评价协议_v1.json',BASE/'配置/实验实现_v1_1.json',OUT/'training_parameters.json',OUT/'selected_models.json',OUT/'quality_parameters.json']
    paths += [ROOT/CFG['data']['processed_split_directory']/f'{s}_hand_observations.parquet' for s in ['train','validation']]
    manifest=dict(frozen_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),experiment=EXP['experiment_version'],
                  selected=selected,files={str(p.relative_to(ROOT)):sha(p) for p in paths},
                  test_predictions_previously_evaluated=False,python=sys.version,platform=platform.platform())
    save_json(OUT/'frozen_manifest.json',manifest);return manifest

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--stage',choices=['develop','test','all'],default='develop');args=ap.parse_args()
    start=time.perf_counter();compile_backend()
    if args.stage in ['develop','all']:
        if (OUT/'test_overall.csv').exists():raise RuntimeError('Existing test results: preserve this experiment and start a new explicitly labeled version before redevelopment.')
        train,params,damped=fit_training();val,selected=select_validation(params,damped);qparams=quality_fit(train)
        bootstrap_parameters(train,params)
        final_evaluate(train,selected,params,damped,qparams,'train')
        final_evaluate(val,selected,params,damped,qparams,'validation')
        freeze(selected);log('Development complete and frozen; no test trajectory loaded.')
    if args.stage in ['test','all']:
        manifest=json.loads((OUT/'frozen_manifest.json').read_text(encoding='utf-8'))
        for path,h in manifest['files'].items():
            if sha(ROOT/path)!=h:raise RuntimeError('Frozen file changed: '+path)
        p=json.loads((OUT/'training_parameters.json').read_text(encoding='utf-8'))
        selected=json.loads((OUT/'selected_models.json').read_text(encoding='utf-8'))
        qparams=json.loads((OUT/'quality_parameters.json').read_text(encoding='utf-8'))
        test=load_records('test',allow_test=True)
        final_evaluate(test,selected,p['base'],p['damped'],qparams,'test')
        save_json(OUT/'test_evaluation_manifest.json',dict(evaluated_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                  frozen_manifest_sha256=sha(OUT/'frozen_manifest.json'),
                  test_data_sha256=sha(ROOT/CFG['data']['processed_split_directory']/'test_hand_observations.parquet'),
                  model_changes_after_freeze=False,validation_covariance_calibration=False))
        log('Frozen test evaluation complete.')
    log(f'Elapsed {time.perf_counter()-start:.1f}s')

if __name__=='__main__':main()
