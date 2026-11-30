"""Nested-OOF error diagnostics and predeclared gates; no validation/test."""
import numpy as np
import pandas as pd
from v3_common import OUT,CFG,save_json,window_weights

def run():
    d=pd.read_parquet(OUT/'final_head_training_OOF.parquet');v=d[['velocity_x','velocity_y','velocity_z']].to_numpy();s=np.linalg.norm(v,axis=1)
    u=v/np.maximum(s[:,None],1e-12);e=d[['target_x','target_y','target_z']].to_numpy()-d[['base_mean_x','base_mean_y','base_mean_z']].to_numpy()
    par=np.sum(e*u,axis=1);perp=e-par[:,None]*u;std=np.sqrt(d.base_scatter_var.to_numpy())
    d=d.copy();d['parallel_standardized']=par/std;d['parallel2']=par**2;d['perp2']=np.sum(perp**2,axis=1)/2
    for k,a in enumerate('xyz'):d['perp_'+a]=perp[:,k]
    # Group thresholds are estimated on fitting-OOF features, not future/validation.
    thresholds={name:np.quantile(d[name],[1/3,2/3]).tolist() for name in ['log_speed','log_motion_change']}
    for name,cut in thresholds.items():d[name+'_group']=np.digitize(d[name],cut)
    rows=[]
    for (env,h),g in d[d.horizon_s.isin([.2,.5,1])].groupby(['environment_id','horizon_s']):
        # Center within record/hand before comparing variance directions.
        ratio=[];means=[]
        for (_,hand),r in g.groupby(['episode_uuid','hand']):
            vp=float(np.var(r.parallel_standardized));perp_arr=r[['perp_x','perp_y','perp_z']].to_numpy()/np.sqrt(r.base_scatter_var.to_numpy())[:,None]
            vt=float(np.mean(np.var(perp_arr,axis=0))*3/2)
            ratio.append(vp/max(vt,1e-12));means.append(float(r.parallel_standardized.mean()))
        rows.append(dict(environment_id=env,horizon_s=h,centered_parallel_perpendicular_ratio=float(np.mean(ratio)),signed_mean=float(np.mean(means)),windows=len(g)))
    perenv=pd.DataFrame(rows);perenv.to_csv(OUT/'OOF_direction_by_environment.csv',index=False,encoding='utf-8-sig')
    cells=[];rng=np.random.default_rng(CFG['seed']);mean_gate=False
    for feature in ['log_speed_group','log_motion_change_group']:
        for (h,group),g in d[d.horizon_s.isin([.2,.5,1])].groupby(['horizon_s',feature]):
            record=g.groupby(['environment_id','episode_uuid','hand']).parallel_standardized.mean().groupby(['environment_id','episode_uuid']).mean().groupby('environment_id').mean()
            vals=record.to_numpy();agree=max(float((vals>0).mean()),float((vals<0).mean()));med=float(np.median(vals))
            draws=rng.choice(vals,(1000,len(vals)),replace=True).mean(axis=1);lo,hi=np.quantile(draws,[.025,.975])
            trigger=bool(len(vals)>=8 and agree>=.8 and abs(med)>=.15 and (lo>0 or hi<0));mean_gate|=trigger
            cells.append(dict(feature=feature,horizon_s=h,group=int(group),environments=len(vals),sign_agreement=agree,median_standardized_mean=med,
                lower95=float(lo),upper95=float(hi),mean_head_trigger=trigger,windows=len(g),
                standardized_second_moment=float(np.mean(g.parallel_standardized**2))))
    pd.DataFrame(cells).to_csv(OUT/'OOF_conditional_mean_and_scale.csv',index=False,encoding='utf-8-sig')
    counts=perenv.assign(diff=lambda x:abs(x.centered_parallel_perpendicular_ratio-1)>=.1).groupby('horizon_s')['diff'].sum()
    direction_gate=bool((counts>=8).sum()>=2)
    save_json(OUT/'diagnostic_gates.json',dict(mean_head_triggered=mean_gate,directional_variance_supported=direction_gate,
        direction_environment_counts={str(k):int(v) for k,v in counts.items()},thresholds=thresholds,
        diagnostics_role='development OOF evidence, not independent confirmation'))
    # Remaining tails and environment shifts are reported, not uniquely attributed.
    tail=d.groupby(['dataset','environment_id','horizon_s']).parallel_standardized.agg(['mean','std','count',lambda x:float((np.abs(x)>3).mean())]).reset_index()
    tail=tail.rename(columns={'<lambda_0>':'fraction_abs_over3'});tail.to_csv(OUT/'OOF_tail_and_environment_shift.csv',index=False,encoding='utf-8-sig')
    return dict(mean_head_triggered=mean_gate,directional_variance_supported=direction_gate)

if __name__=='__main__':print(run())
