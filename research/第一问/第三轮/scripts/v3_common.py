"""Third-round cohort and nested residual construction. AI-assisted 2026-11-20."""
from pathlib import Path
import sys,json,copy,time
import numpy as np
import pandas as pd
BASE=Path(__file__).resolve().parents[1];Q1=BASE.parent;ROOT=Q1.parent
UP=Q1/'升级研究';sys.path.insert(0,str(UP/'scripts'))
from v2_data import old,SOURCES,METRIC_SCALES,save_json,sha,subset,rescale,window_weights,weighted_quantile
from v2_models import Forecast,fit_linear,linear_filter,state_forecast,concatenate,moments,density
CFG=json.loads((BASE/'实验协议_v3.json').read_text(encoding='utf-8'))
OUT=BASE/'results';FIG=BASE/'figures';OUT.mkdir(exist_ok=True);FIG.mkdir(exist_ok=True)

def log(s):print(time.strftime('[%H:%M:%S] ')+s,flush=True)
def load_roles():return json.loads((UP/'results/environment_roles.json').read_text(encoding='utf-8'))

def add_auxiliary_windows(record):
    r=copy.copy(record);w=r.windows;origins=np.unique(w.origin_row.to_numpy(int));t=r.t;dt=np.median(np.diff(t));block=np.cumsum(r.gap)
    pref=np.r_[0,np.cumsum(~r.good)];bp=np.r_[0,np.cumsum(r.bad)];rows=[]
    for i in origins:
        j=int(np.searchsorted(t,t[i]+.1-1e-6))
        if j>=len(t) or t[j]-t[i]>.1+1.5*dt or block[i]!=block[j]:continue
        left=int(np.searchsorted(t,t[i]-.5-1e-6))
        rows.append(dict(origin_row=i,target_row=j,horizon_s=.1,actual_lead_s=t[j]-t[i],target_reference_candidate=bool(r.good[j]),
            origin_bad=bool(r.bad[i]),target_bad=bool(r.bad[j]),history_bad_within_0p5s=bool(bp[i+1]-bp[left]),all_good_path=bool(pref[j+1]-pref[i]==0)))
    r.windows=pd.concat([w,pd.DataFrame(rows)],ignore_index=True);return r

def load_raw(split,allow_test=False):return [add_auxiliary_windows(r) for r in old.load_records(split,allow_test=allow_test)]

def loose_scales(records):
    vals={s:[] for s in SOURCES}
    for r in records:
        w=r.windows[(r.windows.horizon_s==.2)&r.windows.target_reference_candidate]
        i=w.origin_row.to_numpy(int);j=w.target_row.to_numpy(int);mask=r.good[i]
        if mask.any():vals[r.dataset].append(float(np.median(np.linalg.norm(r.z[j[mask]]-r.z[i[mask]],axis=1)*r.scale)))
    return {s:float(np.median(v)) if len(v) else METRIC_SCALES[s] for s,v in vals.items()}

def fit_inner_mean(raw_records):
    scales=loose_scales(raw_records);records=rescale(raw_records,scales);params={};fallback=[]
    for source in SOURCES:
        rs=[r for r in records if r.dataset==source]
        if rs:params[source]=fit_linear(rs,2,4,multistart=False)
        else:
            if 'pooled' not in params:params['pooled']=fit_linear(records,2,4,multistart=False)
            params[source]=params['pooled'];fallback.append(source)
    return dict(scales=scales,parameters={s:params[s] for s in SOURCES},fallback_sources=fallback,
                trained_environments=sorted({r.environment_id for r in records}))

def bundle_from_v2(path):
    b=json.loads(Path(path).read_text(encoding='utf-8'))
    return dict(scales=b['scales'],parameters=b['linear']['Damped6'],fallback_sources=[],trained_environments=None)

def forecast_records(raw_records,bundle):
    records=rescale(raw_records,bundle['scales']);forecasts=[]
    for r in records:
        p=bundle['parameters'][r.dataset];f=state_forecast(r,p,2,4,speed_threshold=0.)
        f.df=4.
        for k,a in enumerate('xyz'):
            f.frame['base_mean_'+a]=f.means[:,0,k]
            f.frame['velocity_'+a]=f.posterior[:,3+k]
        f.frame['base_scatter_var']=f.covariances[:,0,0,0]
        f.frame['log_speed']=f.features[:,0];f.frame['log_motion_change']=f.features[:,1]
        f.frame['speed']=np.linalg.norm(f.posterior[:,3:6],axis=1)
        forecasts.append(f.frame)
    return pd.concat(forecasts,ignore_index=True)

def nested_data():
    roles=load_roles();raw=load_raw('train');outer_held=[];fallback_log=[]
    for k,held in enumerate(roles['inner_folds']):
        train_env=sorted(set(roles['fit_environments'])-set(held));rng=np.random.default_rng(CFG['seed']+k)
        chunks=[sorted(x.tolist()) for x in np.array_split(np.array(train_env)[rng.permutation(len(train_env))],3)]
        headframes=[]
        for j,inner_held in enumerate(chunks):
            inner_train=set(train_env)-set(inner_held);cache=OUT/f'outer{k}_inner{j}_mean.json'
            if cache.exists():bundle=json.loads(cache.read_text(encoding='utf-8'))
            else:bundle=fit_inner_mean(subset(raw,inner_train));save_json(cache,bundle)
            d=forecast_records(subset(raw,inner_held),bundle);d['outer_fold']=k;d['inner_fold']=j;headframes.append(d)
            fallback_log.append(dict(outer_fold=k,inner_fold=j,fit_environments=len(inner_train),held_environments=len(inner_held),
                fallback_sources=','.join(bundle['fallback_sources']),source_parameter_fit_never_uses_outer_held=True))
        tr=pd.concat(headframes,ignore_index=True);tr.to_parquet(OUT/f'outer{k}_head_training_residuals.parquet',index=False,compression='zstd')
        outer_bundle=bundle_from_v2(UP/f'results/fold{k}_bundle.json');save_json(OUT/f'outer{k}_mean.json',outer_bundle)
        ho=forecast_records(subset(raw,held),outer_bundle);ho['outer_fold']=k
        ho.to_parquet(OUT/f'outer{k}_heldout_residuals.parquet',index=False,compression='zstd');outer_held.append(ho)
        # Calibration is predicted by this outer mean model, so no outer-held
        # trajectories indirectly enter a calibration model through mean fitting.
        cal=forecast_records(subset(raw,roles['calibration_environments']),outer_bundle)
        cal.to_parquet(OUT/f'outer{k}_calibration_base.parquet',index=False,compression='zstd')
        log(f'nested residual fold {k+1}/3 completed')
    full=pd.concat(outer_held,ignore_index=True);full.to_parquet(OUT/'final_head_training_OOF.parquet',index=False,compression='zstd')
    pd.DataFrame(fallback_log).to_csv(OUT/'nested_source_fallbacks.csv',index=False,encoding='utf-8-sig')
    bundle=bundle_from_v2(UP/'results/fit_bundle.json');save_json(OUT/'final_mean.json',bundle)
    finalcal=forecast_records(subset(raw,roles['calibration_environments']),bundle)
    finalcal.to_parquet(OUT/'final_calibration_base.parquet',index=False,compression='zstd')
    save_json(OUT/'nested_roles.json',dict(outer_folds=roles['inner_folds'],calibration_environments=roles['calibration_environments'],
        no_mean_or_head_fit_on_calibration=True,nested_crossfit=True,source_fallbacks_recorded=True))
    return full

if __name__=='__main__':
    log('Preparing nested environment-out-of-fit residuals');nested_data();log('Nested residuals ready; validation/test not loaded.')
