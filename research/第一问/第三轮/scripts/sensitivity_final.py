"""Post-freeze sensitivity, never used to select a replacement model.

One-factor perturbations and environment deletion are descriptive checks.
AI-assisted OpenAI Codex 2026-11-20.
"""
import copy,json
import numpy as np
import pandas as pd
from v3_common import OUT,load_raw,subset,load_roles,rescale,forecast_records,save_json,log,weighted_quantile,window_weights,fit_linear
from v2_models import state_forecast
from v2_experiments import summary
from v3_heads import apply_head,calibrate,evaluate

VARIANTS=[('baseline',4.,1.,1.),('gamma3',3.,1.,1.),('gamma5',5.,1.,1.),
    ('q_half',4.,.5,1.),('q_double',4.,2.,1.),('r_half',4.,1.,.5),('r_double',4.,1.,2.)]


def base_forecast(raw,bundle,gamma,qfactor,rfactor):
    records=rescale(raw,bundle['scales']);frames=[]
    for r in records:
        p=copy.deepcopy(bundle['parameters'][r.dataset]);p['q']*=qfactor;p['r']*=rfactor
        f=state_forecast(r,p,2,gamma,speed_threshold=0.)
        for k,a in enumerate('xyz'):
            f.frame['base_mean_'+a]=f.means[:,0,k];f.frame['velocity_'+a]=f.posterior[:,3+k]
        f.frame['base_scatter_var']=f.covariances[:,0,0,0]
        f.frame['log_speed']=f.features[:,0];f.frame['log_motion_change']=f.features[:,1]
        f.frame['speed']=np.linalg.norm(f.posterior[:,3:6],axis=1)
        frames.append(f.frame)
    return pd.concat(frames,ignore_index=True)


def local_parameters():
    raw=load_raw('train');roles=load_roles();calraw=subset(raw,roles['calibration_environments']);rows=[]
    val=load_raw('validation');bundles=[json.loads((OUT/f'outer{k}_mean.json').read_text(encoding='utf-8')) for k in range(3)]
    full=json.loads((OUT/'final_mean.json').read_text(encoding='utf-8'))
    for name,g,q,r in VARIANTS:
        preds=[]
        for k,b in enumerate(bundles):
            fc=apply_head(base_forecast(subset(raw,roles['inner_folds'][k]),b,g,q,r),{'family':'P0'})
            c=calibrate(apply_head(base_forecast(calraw,b,g,q,r),{'family':'P0'}));d=evaluate(fc,c);d['method']=name;preds.append(d)
        d=pd.concat(preds,ignore_index=True);o,e=summary(d);o['role']='OOF';rows.append(o)
        c=calibrate(apply_head(base_forecast(calraw,full,g,q,r),{'family':'P0'}))
        d=evaluate(apply_head(base_forecast(val,full,g,q,r),{'family':'P0'}),c);d['method']=name
        o,_=summary(d);o['role']='validation';rows.append(o);log('Sensitivity '+name+' completed')
    out=pd.concat(rows,ignore_index=True);out.to_csv(OUT/'sensitivity_parameters_by_horizon.csv',index=False,encoding='utf-8-sig')
    a=out[out.horizon_s.isin([.2,.5,1])].groupby(['role','method'])[['distance_normalized','nll','covered95','radius95']].mean().reset_index()
    a['relative_J_change_percent']=a.groupby('role').distance_normalized.transform(lambda s:100*(s/a.loc[s.index].set_index('method').loc['baseline','distance_normalized']-1))
    a.to_csv(OUT/'sensitivity_parameters_summary.csv',index=False,encoding='utf-8-sig')


def region_levels():
    base=pd.read_parquet(OUT/'final_calibration_base.parquet');fc=apply_head(base,{'family':'P0'})
    d=evaluate(fc);params={}
    for h,f in d.groupby('horizon_s'):
        w=window_weights(f);pooled={q:weighted_quantile(f.mahalanobis2_raw,w,q) for q in [.90,.95,.975]}
        for s,ff in f.groupby('dataset'):
            ww=window_weights(ff);n=ff.environment_id.nunique();rho=n/(n+3)
            params[(h,s)]={q:np.exp(rho*np.log(weighted_quantile(ff.mahalanobis2_raw,ww,q))+(1-rho)*np.log(pooled[q])) for q in pooled}
    rows=[]
    for role in ['validation','reused_test']:
        d=evaluate(apply_head(pd.read_parquet(OUT/f'{role}_base.parquet'),{'family':'P0'}))
        for q in [.90,.95,.975]:
            dd=d.copy();threshold=np.array([params[(h,s)][q] for h,s in zip(dd.horizon_s,dd.dataset)])
            dd['covered95']=(dd.mahalanobis2_raw<=threshold).astype(float)
            dd['radius95']*=np.sqrt(threshold/(1.5*__import__('scipy').stats.f.ppf(.95,3,4)))
            dd['method']='level_'+str(q);o,_=summary(dd);o['role']=role;o['nominal_level']=q
            o=o[['role','nominal_level','horizon_s','covered95','radius95','windows','environments']].rename(columns={'covered95':'empirical_coverage','radius95':'equivalent_radius'})
            rows.append(o)
    pd.concat(rows,ignore_index=True).to_csv(OUT/'sensitivity_region_levels.csv',index=False,encoding='utf-8-sig')


def deletion():
    rows=[]
    for role in ['nested_CV','validation','reused_test']:
        e=pd.read_csv(OUT/f'{role}_by_environment.csv');e=e[e.horizon_s.isin([.2,.5,1])]
        b=e.groupby(['environment_id','method'])[['nll','distance_normalized','radius95','covered95']].mean()
        envs=e.environment_id.unique()
        for deleted in [None,*envs]:
            a=b if deleted is None else b.drop(deleted,level='environment_id');a=a.groupby('method').mean()
            for name in ['P1','P2_r0.1','P2_r1.0','P3_r0.1','P3_r1.0','M1_mean']:
                rows.append(dict(role=role,deleted_environment='none' if deleted is None else deleted,method=name,
                    NLL_gain=a.loc['P0','nll']-a.loc[name,'nll'],
                    J_gain_percent=100*(1-a.loc[name,'distance_normalized']/a.loc['P0','distance_normalized']),
                    radius95_ratio=a.loc[name,'radius95']/a.loc['P0','radius95']))
    pd.DataFrame(rows).to_csv(OUT/'sensitivity_leave_one_environment.csv',index=False,encoding='utf-8-sig')


def bootstrap_parameters():
    roles=load_roles();raw=subset(load_raw('train'),roles['fit_environments'])
    bundle=json.loads((OUT/'final_mean.json').read_text(encoding='utf-8'));records=rescale(raw,bundle['scales']);rng=np.random.default_rng(20261125);rows=[]
    for source in bundle['parameters']:
        rs=[r for r in records if r.dataset==source];envs=sorted({r.environment_id for r in rs})
        for b in range(100):
            boot=[]
            for j,env in enumerate(rng.choice(envs,len(envs),replace=True)):
                for r in rs:
                    if r.environment_id!=env:continue
                    rr=copy.copy(r);rr.environment_id=f'bootstrap_{j}';rr.episode_uuid=f'{r.episode_uuid}_bootstrap{j}';boot.append(rr)
            p=fit_linear(boot,2,4,initial=bundle['parameters'][source],multistart=False)
            rows.append(dict(dataset=source,replicate=b,q=p['q'],r=p['r'],optimizer_success=p['optimizer_success'],source_fit_environments=len(envs)))
        log('Parameter bootstrap '+source+' completed (100 environment resamples)')
    d=pd.DataFrame(rows);d.to_csv(OUT/'final_parameter_bootstrap.csv',index=False,encoding='utf-8-sig');ci=[]
    for s,g in d.groupby('dataset'):
        for p in ['q','r']:
            lo,med,hi=np.quantile(g[p],[.025,.5,.975]);ci.append(dict(dataset=s,parameter=p,estimate=bundle['parameters'][s][p],
                median=med,lower95=lo,upper95=hi,successful_refits=int(g.optimizer_success.sum()),replicates=len(g),
                source_fit_environments=int(g.source_fit_environments.iloc[0]),normalization_scale_held_fixed=True,
                interval_role='descriptive percentile; conditional on gamma, scale and selected model; few environments'))
    pd.DataFrame(ci).to_csv(OUT/'final_parameter_intervals.csv',index=False,encoding='utf-8-sig')


if __name__=='__main__':
    local_parameters();region_levels();deletion();bootstrap_parameters()
    save_json(OUT/'sensitivity_protocol.json',dict(post_freeze=True,reselection=False,not_global_Sobol=True,
        perturbations=VARIANTS,probability_recalibration='same four training calibration environments for every perturbation',
        no_test_parameter_sweep=True,bootstrap_replicates=100,bootstrap_unit='source environment; fixed fitted source scale and gamma'))
