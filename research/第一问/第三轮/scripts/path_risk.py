"""Frozen-origin 1-second checkpoint risk, not a continuous-time guarantee.

AI-assisted implementation, OpenAI Codex 2026-11-20. No refitting on evaluation.
"""
import copy,json
import numpy as np
import pandas as pd
from v3_common import ROOT,BASE,OUT,CFG,load_roles,load_raw,subset,forecast_records,save_json,sha,window_weights,weighted_quantile
from v3_heads import apply_head,evaluate,calibration_arrays


def cohort(raw):
    out=[];counts=[]
    for r in raw:
        rr=copy.copy(r);t=r.t;dt=float(np.median(np.diff(t)));block=np.cumsum(r.gap)
        badprefix=np.r_[0,np.cumsum(~r.good)];qualityprefix=np.r_[0,np.cumsum(r.bad)];rows=[];origins=np.unique(r.windows.origin_row)
        kept=0
        for i in origins:
            ends=np.searchsorted(t,t[i]+np.asarray(CFG['path_risk']['check_grid_s'])-1e-6)
            if ends[-1]>=len(t):continue
            if block[ends[-1]]!=block[i] or badprefix[ends[-1]+1]-badprefix[i]:continue
            leads=t[ends]-t[i]
            if np.any(leads>np.asarray(CFG['path_risk']['check_grid_s'])+1.5*dt):continue
            kept+=1
            left=int(np.searchsorted(t,t[i]-.5-1e-6))
            history_bad=bool(qualityprefix[i+1]-qualityprefix[left])
            for h,j,lead in zip(CFG['path_risk']['check_grid_s'],ends,leads):
                rows.append(dict(origin_row=int(i),target_row=int(j),horizon_s=h,actual_lead_s=float(lead),
                    target_reference_candidate=True,origin_bad=False,target_bad=False,
                    history_bad_within_0p5s=history_bad,all_good_path=True))
        rr.windows=pd.DataFrame(rows,columns=r.windows.columns);out.append(rr)
        counts.append(dict(dataset=r.dataset,environment_id=r.environment_id,episode_uuid=r.episode_uuid,
            hand=r.hand,split=r.split,available_origins=len(origins),qualified_complete_paths=kept))
    return out,pd.DataFrame(counts)


def paths(base,head,cal):
    fc=apply_head(base,head);points=evaluate(fc,cal,nominal=False)
    q=calibration_arrays(fc.frame,cal,nominal=False)['q95']
    points['relative_score95']=points.mahalanobis2_raw.to_numpy()/q
    group=['dataset','environment_id','episode_uuid','hand','split','origin_row']
    p=points.groupby(group,sort=False).agg(max_reference_discrepancy=('distance_normalized','max'),
        max_relative_score=('relative_score95','max'),point_radius_mean=('radius95','mean'),
        point_radius_max=('radius95','max'),checkpoints=('horizon_s','size')).reset_index()
    assert (p.checkpoints==10).all()
    return p,points


def macro(d,by):
    fields=['joint_point95','joint_path95','max_reference_discrepancy','point_radius_mean','path_radius_mean','point_radius_max','path_radius_max']
    g=by+['environment_id','episode_uuid','hand'];a=d.groupby(g)[fields].mean().reset_index()
    a=a.groupby(by+['environment_id','episode_uuid'])[fields].mean().reset_index()
    env=a.groupby(by+['environment_id'])[fields].mean().reset_index()
    return env.groupby(by)[fields].mean().reset_index(),env


def main():
    bundle=json.loads((OUT/'final_mean.json').read_text(encoding='utf-8'))
    heads=json.loads((OUT/'final_heads.json').read_text(encoding='utf-8'))
    cals=json.loads((OUT/'final_calibrators.json').read_text(encoding='utf-8'))
    roles=load_roles();selection=json.loads((OUT/'final_decision.json').read_text(encoding='utf-8'))
    names=list(dict.fromkeys(['P0',selection['final_probability_model'],selection['CV_chosen']]))
    calibrated={};datasets=[];counts=[];allpoints=[]
    for split in ['calibration','validation','reused_test']:
        raw=subset(load_raw('train'),roles['calibration_environments']) if split=='calibration' else load_raw('test' if split=='reused_test' else split,allow_test=split=='reused_test')
        records,count=cohort(raw);count['role']=split;counts.append(count)
        base=forecast_records([r for r in records if len(r.windows)],bundle)
        base.to_parquet(OUT/f'path_{split}_base.parquet',index=False,compression='zstd')
        for name in names:
            p,points=paths(base,heads[name],cals[name]);p['method']=name;p['role']=split
            if split=='calibration':
                weights=window_weights(p.assign(horizon_s=1.0))
                calibrated[name]=max(1.,float(weighted_quantile(p.max_relative_score.to_numpy(),weights,.95)))
            k=calibrated[name];p['path_factor_squared']=k
            p['joint_point95']=(p.max_relative_score<=1).astype(float)
            p['joint_path95']=(p.max_relative_score<=k).astype(float)
            p['path_radius_mean']=np.sqrt(k)*p.point_radius_mean
            p['path_radius_max']=np.sqrt(k)*p.point_radius_max
            points['method']=name;points['role']=split
            datasets.append(p);allpoints.append(points)
    result=pd.concat(datasets,ignore_index=True);result.to_parquet(OUT/'path_by_origin.parquet',index=False)
    pd.concat(allpoints,ignore_index=True).to_parquet(OUT/'path_checkpoints.parquet',index=False,compression='zstd')
    pd.concat(counts,ignore_index=True).to_csv(OUT/'path_qualification_counts.csv',index=False,encoding='utf-8-sig')
    overall,env=macro(result,['role','method']);overall.to_csv(OUT/'path_summary.csv',index=False,encoding='utf-8-sig')
    env.to_csv(OUT/'path_by_environment.csv',index=False,encoding='utf-8-sig')
    macro(result,['role','method','dataset'])[0].to_csv(OUT/'path_by_source.csv',index=False,encoding='utf-8-sig')
    save_json(OUT/'path_protocol_and_factors.json',dict(factors_squared=calibrated,checkpoint_count=10,
        origin_frozen=True,qualified_observed_reference_proxy=True,continuous_time_guarantee=False,
        same_point_and_path_calibration_set=True,independent_test_confirmation=False,
        requires_second_question_dropout_policy_evaluation=True,script_sha256=sha(__file__)))
    print(overall.to_string(index=False))


if __name__=='__main__':main()
