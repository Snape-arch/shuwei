"""Staged state ablation, persistence heads and isolated calibration experiments.

AI-assisted OpenAI Codex, 2026-11-20. V1 files are never modified. Reused
official test outcomes are expressly exploratory, never fresh confirmation.
"""
from __future__ import annotations
import argparse,copy,datetime,json,time
import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar
from v2_data import (ROOT,UP,OUT,CFG,old,SOURCES,METRIC_SCALES,save_json,sha,subset,rescale,fit_scales,window_weights,weighted_quantile,score,baseline_audit)
from v2_models import (Forecast,state_forecast,concatenate,linear_filter,feature_sequence,evaluate,density,moments,
    fit_gamma_head,apply_gamma_head,fit_mixture_head,apply_mixture,stop_variance,return_head)
from v2_ar import forecast_ar
from v2_diagnostics import fit_bundle,log

def make_core(records,bundle):
    forecasts={}
    for label,ps in bundle['linear'].items():
        forecasts[label]=concatenate([state_forecast(r,ps[r.dataset],ps[r.dataset]['model'],ps[r.dataset]['gamma'],
            speed_threshold=bundle['speed_thresholds'][r.dataset]) for r in records])
    forecasts['CV_R']=concatenate([state_forecast(r,bundle['linear']['CV6'][r.dataset],1,0,quality=True,
        speed_threshold=bundle['speed_thresholds'][r.dataset]) for r in records])
    return forecasts

def point_controls(records,bundle):
    results={k:[] for k in ['Hold','AR1','AR2']}
    for r in records:
        for order in [1,2]:results[f'AR{order}'].append(forecast_ar(r,bundle[f'AR{order}'][r.dataset]))
        d=results['AR1'][-1].copy();i=d.origin_row.to_numpy(int);pred=r.z[i]*r.scale/METRIC_SCALES[r.dataset]
        target=d[['target_x','target_y','target_z']].to_numpy();err=np.linalg.norm(pred-target,axis=1)
        d['distance_normalized']=err;d['distance_source']=err*METRIC_SCALES[r.dataset];d['squared_distance_normalized']=err**2;d['fallback']=False
        for k,a in enumerate('xyz'):d['prediction_'+a]=pred[:,k]
        results['Hold'].append(d)
    return {k:pd.concat(v,ignore_index=True) for k,v in results.items()}

def candidate_heads(train,held,bundle):
    """Fit every head only on this fold's fitting environments."""
    trained={};forecasts={};base_train=train['Damped6'];base_held=held['Damped6'];params=bundle['linear']['Damped6']
    head=fit_gamma_head(base_train,0,active=False);trained['Intercept']=dict(kind='gamma',head=head)
    forecasts['Intercept']=apply_gamma_head(base_held,head,params)
    for ridge in CFG['models']['conditional_head']['ridge_grid']:
        key=f'Conditional_r{ridge}';head=fit_gamma_head(base_train,ridge,active=True)
        trained[key]=dict(kind='gamma',head=head);forecasts[key]=apply_gamma_head(base_held,head,params)
    for active in [False,True]:
        for ridge in (CFG['models']['mixture']['ridge_grid'] if active else [0.]):
            key=f'Mix_history_r{ridge}' if active else 'Mix_constant'
            head=fit_mixture_head(train['CV6'],base_train,ridge,active)
            trained[key]=dict(kind='mixture',head=head);forecasts[key]=apply_mixture(held['CV6'],base_held,head)
    for slow in CFG['models']['return_head']['slow_rate_grid']:
        for fast in CFG['models']['return_head']['fast_rate_grid']:
            if fast<=slow:continue
            key=f'Return_s{slow}_f{fast}';trained[key]=dict(kind='return',slow=slow,fast=fast)
            forecasts[key]=return_head(base_held,params,slow,fast)
    trained['StopVariance']=dict(kind='stop');forecasts['StopVariance']=stop_variance(base_held)
    return forecasts,trained

def summary(frame,groups=['method','horizon_s']):
    groups=list(groups);metrics=['distance_normalized','distance_source','squared_distance_normalized','nll','covered90','covered95','radius90','radius95']
    metrics=[m for m in metrics if m in frame]
    hand=frame.groupby(groups+['environment_id','episode_uuid','hand'],dropna=False)[metrics].mean().reset_index()
    rec=hand.groupby(groups+['environment_id','episode_uuid'],dropna=False)[metrics].mean().reset_index()
    env=rec.groupby(groups+['environment_id'],dropna=False)[metrics].mean().reset_index()
    overall=env.groupby(groups,dropna=False)[metrics].mean().reset_index()
    count=frame.groupby(groups,dropna=False).agg(windows=('distance_normalized','size'),environments=('environment_id','nunique'),records=('episode_uuid','nunique')).reset_index()
    overall=overall.merge(count,on=groups);overall['RMSE_normalized']=np.sqrt(overall.squared_distance_normalized)
    return overall,env

def run_inner_cv(raw,roles):
    all_frames=[];fold_params={};prediction_count=0
    singer=json.loads((OUT/'diagnostic_gates.json').read_text())['Singer_supported']
    for k,held_env in enumerate(roles['inner_folds']):
        train_env=set(roles['fit_environments'])-set(held_env);raw_train=subset(raw,train_env);scales=fit_scales(raw_train)
        train=rescale(raw_train,scales);held=rescale(subset(raw,held_env),scales)
        cache=OUT/f'fold{k}_bundle.json'
        if cache.exists():bundle=json.loads(cache.read_text(encoding='utf-8'))
        else:bundle=fit_bundle(train,scales,singer=singer);save_json(cache,bundle)
        log(f'inner fold {k+1}/3: {len(train_env)} fit environments, {len(held_env)} held environments')
        core_train=make_core(train,bundle);core_held=make_core(held,bundle)
        heads,headparams=candidate_heads(core_train,core_held,bundle);fold_params[str(k)]=headparams
        items={**core_held,**heads}
        for method,fc in items.items():
            d=evaluate(fc);d['method']=method;d['fold']=k;all_frames.append(d);prediction_count+=len(d)
        for method,d in point_controls(held,bundle).items():d['method']=method;d['fold']=k;all_frames.append(d)
        log(f'fold {k+1} finished {len(items)+3} candidates')
    data=pd.concat(all_frames,ignore_index=True)
    data.to_parquet(OUT/'inner_cv_predictions.parquet',index=False,compression='zstd')
    overall,env=summary(data);overall.to_csv(OUT/'inner_cv_by_horizon.csv',index=False,encoding='utf-8-sig');env.to_csv(OUT/'inner_cv_by_environment.csv',index=False,encoding='utf-8-sig')
    primary=overall[overall.horizon_s.isin([.2,.5,1])]
    scores=primary.groupby('method')[['distance_normalized','nll']].mean().rename(columns={'distance_normalized':'J'}).reset_index()
    scores.to_csv(OUT/'inner_cv_scores.csv',index=False,encoding='utf-8-sig');save_json(OUT/'inner_fold_heads.json',fold_params)
    return data,scores

def choose(scores,prefix,criterion='J'):
    s=scores[scores.method.str.startswith(prefix)].dropna(subset=[criterion]).copy();best=s[criterion].min()
    # NLL can be negative; additive relative tolerance uses its absolute scale.
    tolerance=.01*max(abs(float(best)),1e-8);s=s[s[criterion]<=best+tolerance]
    if prefix=='Conditional':
        s['complexity']=-s.method.str.extract(r'_r(.+)')[0].astype(float)
    elif prefix=='Mix_history':s['complexity']=-s.method.str.extract(r'_r(.+)')[0].astype(float)
    elif prefix=='Return':
        def key(name):
            a,b=name.replace('Return_s','').split('_f');slow,fast=float(a),float(b)
            return (slow>0)*100+slow+abs(fast-4)/10
        s['complexity']=s.method.map(key)
    elif prefix=='Gamma':s['complexity']=s.method.str.replace('Gamma','').astype(float)
    else:s['complexity']=0
    return str(s.sort_values(['complexity',criterion]).method.iloc[0])

def finalize(raw,roles,scores):
    bundle=json.loads((OUT/'fit_bundle.json').read_text(encoding='utf-8'));records=rescale(subset(raw,roles['fit_environments']),bundle['scales'])
    core=make_core(records,bundle);all_heads,trained=candidate_heads(core,core,bundle)
    specs={name:dict(kind='linear',reference=name) for name in ['CV6','CV_R','Damped6','RW3','CA9']}
    for name in ['Hold','AR1','AR2']:specs[name]=dict(kind='point',reference=name)
    choices={'Damped_tuned':choose(scores,'Gamma'),'Conditional':choose(scores,'Conditional'),
             'Mix_history':choose(scores,'Mix_history','nll'),'Return':choose(scores,'Return')}
    for name,ref in choices.items():specs[name]=(dict(kind='linear',reference=ref) if ref.startswith('Gamma') else {**trained[ref],'candidate_id':ref})
    for name in ['Intercept','Mix_constant','StopVariance']:specs[name]=trained[name]
    for name in bundle['linear']:
        if name.startswith('Singer'):specs[name]=dict(kind='linear',reference=name)
    save_json(OUT/'final_model_specs.json',specs)
    save_json(OUT/'inner_cv_choices.json',choices)
    return bundle,specs

def apply_models(records,bundle,specs):
    core=make_core(records,bundle);points=point_controls(records,bundle);prob={};pt={}
    for name,spec in specs.items():
        kind=spec['kind']
        if kind=='linear':prob[name]=core[spec['reference']]
        elif kind=='point':pt[name]=points[spec['reference']]
        elif kind=='gamma':prob[name]=apply_gamma_head(core['Damped6'],spec['head'],bundle['linear']['Damped6'])
        elif kind=='mixture':prob[name]=apply_mixture(core['CV6'],core['Damped6'],spec['head'])
        elif kind=='stop':prob[name]=stop_variance(core['Damped6'])
        elif kind=='return':prob[name]=return_head(core['Damped6'],bundle['linear']['Damped6'],spec['slow'],spec['fast'])
        else:raise ValueError(kind)
    return prob,pt

def slice_forecast(f,mask):
    ii=np.flatnonzero(mask)
    return Forecast(f.frame.iloc[ii].reset_index(drop=True),f.means[ii],f.covariances[ii],f.weights[ii],
       f.features[ii] if f.features is not None else None,f.posterior[ii] if f.posterior is not None else None,f.df)

def calibrate_model(fc):
    target=fc.frame[['target_x','target_y','target_z']].to_numpy();mu,cov=moments(fc)
    err=target-mu;mahal=np.einsum('ni,nij,nj->n',err,np.linalg.inv(cov),err)
    entries={}
    for h in [.2,.5,1.,2.]:
        globalmask=fc.frame.horizon_s.to_numpy()==h;g=slice_forecast(fc,globalmask);globalw=window_weights(g.frame)
        def temperature(ff,ww):
            fun=lambda logt:float(-ww@density(ff,temperature=np.exp(logt)))
            opt=minimize_scalar(fun,bounds=(np.log(.05),np.log(100.)),method='bounded',options={'xatol':1e-6})
            return float(np.exp(opt.x))
        pooled_temp=temperature(g,globalw);pooled_q={str(c):weighted_quantile(mahal[globalmask],globalw,c) for c in [.90,.95]}
        entries[str(h)]={'pooled':dict(temperature=pooled_temp,q90=pooled_q['0.9'],q95=pooled_q['0.95']), 'sources':{}}
        for source in SOURCES:
            mask=globalmask&(fc.frame.dataset.to_numpy()==source);ff=slice_forecast(fc,mask);ww=window_weights(ff.frame)
            localtemp=temperature(ff,ww);nenv=int(ff.frame.environment_id.nunique());rho=nenv/(nenv+3)
            params=dict(temperature=float(np.exp(rho*np.log(localtemp)+(1-rho)*np.log(pooled_temp))),
                        local_temperature=localtemp,environments=nenv,shrinkage_weight=rho,windows=len(ff.frame))
            for c,label in [(.9,'q90'),(.95,'q95')]:
                localq=max(weighted_quantile(mahal[mask],ww,c),1e-8);pooled=max(pooled_q[str(c)],1e-8)
                params[label]=float(np.exp(rho*np.log(localq)+(1-rho)*np.log(pooled)));params['local_'+label]=localq
            entries[str(h)]['sources'][source]=params
    return entries

def calibration_arrays(fc,params):
    temp=np.ones(len(fc.frame));q90=np.ones(len(fc.frame));q95=np.ones(len(fc.frame))
    for source in SOURCES:
        mask=fc.frame.dataset.to_numpy()==source;requested=fc.frame.horizon_s.to_numpy()[mask]
        knots=np.array([.2,.5,1.,2.])
        for field,arr in [('temperature',temp),('q90',q90),('q95',q95)]:
            vals=np.array([params[str(h)]['sources'][source][field] for h in knots])
            arr[mask]=np.exp(np.interp(np.log(requested),np.log(knots),np.log(vals)))
    return temp,q90,q95

def evaluate_stage(records,bundle,specs,calibration,role):
    prob,points=apply_models(records,bundle,specs);rows=[]
    for method,fc in prob.items():
        d=evaluate(fc);d['method']=method;d['calibrated']=False;rows.append(d)
        temperature,q90,q95=calibration_arrays(fc,calibration[method])
        dc=evaluate(fc,q90,q95,temperature);dc['method']=method+'_cal';dc['calibrated']=True;rows.append(dc)
    student=copy.copy(prob['Damped6']);student.df=4.
    temperature,q90,q95=calibration_arrays(student,calibration['Damped6_Student4'])
    ds=evaluate(student,q90,q95,temperature);ds['method']='Damped6_Student4_cal';ds['calibrated']=True;rows.append(ds)
    for method,d in points.items():d=d.copy();d['method']=method;d['calibrated']=False;rows.append(d)
    full=pd.concat(rows,ignore_index=True);full['v2_role']=role
    # Same means before/after calibration are an explicit invariant.
    keys=['episode_uuid','hand','horizon_s','origin_row','target_row']
    for method in prob:
        a=full[full.method==method].sort_values(keys);b=full[full.method==method+'_cal'].sort_values(keys)
        np.testing.assert_allclose(a.distance_normalized,b.distance_normalized,atol=1e-12)
    full.to_parquet(OUT/f'{role}_predictions.parquet',index=False,compression='zstd')
    overall,env=summary(full);overall.to_csv(OUT/f'{role}_by_horizon.csv',index=False,encoding='utf-8-sig');env.to_csv(OUT/f'{role}_by_environment.csv',index=False,encoding='utf-8-sig')
    summary(full,['dataset','method','horizon_s'])[0].to_csv(OUT/f'{role}_by_source.csv',index=False,encoding='utf-8-sig')
    strata=[]
    for column in ['history_bad_within_0p5s','origin_bad','all_good_path']:
        s,_=summary(full,['method','horizon_s',column]);s['stratum']=column;s['stratum_value']=s[column].astype(str);strata.append(s.drop(columns=column))
    pd.concat(strata,ignore_index=True).to_csv(OUT/f'{role}_stratified.csv',index=False,encoding='utf-8-sig')
    return full,overall,prob

def select_probability(overall):
    primary=overall[overall.horizon_s.isin([.2,.5,1])]
    rows=[]
    for method,g in primary.groupby('method'):
        if not method.endswith('_cal'):continue
        eligible=bool(g.covered95.ge(.9).all() and g.nll.notna().all())
        rows.append(dict(method=method,J=float(g.distance_normalized.mean()),NLL=float(g.nll.mean()),
                         minimum95coverage=float(g.covered95.min()),minimum90coverage=float(g.covered90.min()),eligible=eligible))
    table=pd.DataFrame(rows);table.to_csv(OUT/'validation_probability_selection.csv',index=False,encoding='utf-8-sig')
    choices=table[table.eligible];best=str(choices.sort_values('NLL').method.iloc[0]) if len(choices) else None
    return best

def freeze(specs,best):
    paths=list((UP/'scripts').glob('*.py'))+[UP/'scripts/v2_native.c',UP/'实验协议_v2.json',
        OUT/'environment_roles.json',OUT/'fit_bundle.json',OUT/'final_model_specs.json',OUT/'calibration_parameters.json']
    paths+= [ROOT/'C题数据处理/processed/splits'/f'{s}_hand_observations.parquet' for s in ['train','validation']]
    manifest=dict(version=CFG['version'],frozen_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        point_selected_by_inner_environment_CV=True,probability_selected_on_validation=best,
        calibration_environments_never_fit_mean=True,test_already_seen_in_v1=True,
        new_test_claim='exploratory_re_evaluation_only',files={str(p.relative_to(ROOT)):sha(p) for p in paths})
    save_json(OUT/'v2_frozen_manifest.json',manifest)

def develop():
    if (OUT/'reused_test_predictions.parquet').exists():raise RuntimeError('Preserve completed v2 before another development cycle.')
    baseline_audit();roles=json.loads((OUT/'environment_roles.json').read_text(encoding='utf-8'))
    raw=old.load_records('train');cv,scores=run_inner_cv(raw,roles);bundle,specs=finalize(raw,roles,scores)
    fit=rescale(subset(raw,roles['fit_environments']),bundle['scales']);cal=rescale(subset(raw,roles['calibration_environments']),bundle['scales'])
    log('Fitting calibration only on the four reserved training environments')
    cal_prob,_=apply_models(cal,bundle,specs);calibration={name:calibrate_model(f) for name,f in cal_prob.items()}
    student=copy.copy(cal_prob['Damped6']);student.df=4.;calibration['Damped6_Student4']=calibrate_model(student)
    save_json(OUT/'calibration_parameters.json',calibration)
    evaluate_stage(cal,bundle,specs,calibration,'calibration')
    val=rescale(old.load_records('validation'),bundle['scales'])
    full,overall,_=evaluate_stage(val,bundle,specs,calibration,'validation')
    best=select_probability(overall);freeze(specs,best)
    log('Development frozen. Probability finalist: '+str(best)+'. No v2 test trajectories used.')

def test():
    frozen=json.loads((OUT/'v2_frozen_manifest.json').read_text(encoding='utf-8'))
    for path,h in frozen['files'].items():
        if sha(ROOT/path)!=h:raise RuntimeError('Frozen file changed: '+path)
    bundle=json.loads((OUT/'fit_bundle.json').read_text(encoding='utf-8'));specs=json.loads((OUT/'final_model_specs.json').read_text(encoding='utf-8'))
    cal=json.loads((OUT/'calibration_parameters.json').read_text(encoding='utf-8'))
    records=rescale(old.load_records('test',allow_test=True),bundle['scales'])
    evaluate_stage(records,bundle,specs,cal,'reused_test')
    save_json(OUT/'reused_test_manifest.json',dict(evaluated_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        v2_freeze_sha256=sha(OUT/'v2_frozen_manifest.json'),new_independent_confirmation=False,
        test_was_seen_in_v1=True,calibration_refit_using_test=False,parameters_changed_using_test=False))
    log('Reused-test exploratory evaluation complete; no fresh-confirmation claim.')

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--stage',choices=['develop','test'],default='develop');args=ap.parse_args()
    develop() if args.stage=='develop' else test()
