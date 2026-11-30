"""Final bounded covariance comparisons, with fully nested residual fitting.

AI-assisted OpenAI Codex 2026-11-20. All P families keep the same mean.
"""
import argparse,datetime,json,copy
import numpy as np
import pandas as pd
from v3_common import ROOT,BASE,OUT,CFG,UP,load_roles,load_raw,forecast_records,save_json,sha,log
from v3_heads import fit_head,apply_head,calibrate,evaluate,fit_mean_control,apply_mean_control
from v2_experiments import summary

def candidates():
    return [('P0','P0',.1),('P_time','P_time',.1),('P1','P1',.1),
            ('P2_r0.1','P2',.1),('P2_r1.0','P2',1.),('P3_r0.1','P3',.1),('P3_r1.0','P3',1.)]

def summarize_and_save(d,role):
    d.to_parquet(OUT/f'{role}_predictions.parquet',index=False,compression='zstd')
    overall,env=summary(d);overall.to_csv(OUT/f'{role}_by_horizon.csv',index=False,encoding='utf-8-sig');env.to_csv(OUT/f'{role}_by_environment.csv',index=False,encoding='utf-8-sig')
    summary(d,['dataset','method','horizon_s'])[0].to_csv(OUT/f'{role}_by_source.csv',index=False,encoding='utf-8-sig')
    for feature in ['history_bad_within_0p5s','origin_bad','all_good_path']:
        summary(d,['method','horizon_s',feature])[0].to_csv(OUT/f'{role}_by_{feature}.csv',index=False,encoding='utf-8-sig')
    return overall,env

def rank_candidates(overall,env):
    primary=overall[overall.horizon_s.isin([.2,.5,1])];base=primary[primary.method=='P0'].set_index('horizon_s')
    e=env[env.horizon_s.isin([.2,.5,1])].groupby(['method','environment_id']).nll.mean().unstack(0)
    rows=[]
    for method,g in primary.groupby('method'):
        if method=='M1_mean':continue
        g=g.set_index('horizon_s');gain=float(base.nll.mean()-g.nll.mean());ratio=float(g.radius95.mean()/base.radius95.mean())
        drop=float((base.covered95-g.covered95).max());improved=int((e[method]<e.P0).sum())
        eligible=bool(gain>=.05 and ratio<=1.1 and drop<=.02 and improved>=np.ceil(2/3*len(e)))
        rows.append(dict(method=method,NLL=float(g.nll.mean()),NLL_gain_vs_P0=gain,radius95_ratio=ratio,max_coverage95_drop=drop,
            environments_improved=improved,environments=len(e),eligible=eligible))
    table=pd.DataFrame(rows);table.to_csv(OUT/'CV_candidate_acceptance.csv',index=False,encoding='utf-8-sig')
    eligible=table[table.eligible]
    if not len(eligible):return 'P0'
    best=float(eligible.NLL.min());near=eligible[eligible.NLL<=best+.02].copy()
    counts={'P_time':3,'P1':6,'P2_r0.1':5,'P2_r1.0':5,'P3_r0.1':10,'P3_r1.0':10}
    near['parameters']=near.method.map(counts);near['history']=near.method.str.startswith(('P2','P3'))
    near['ridge_preference']=near.method.str.endswith('r1.0')
    return str(near.sort_values(['parameters','history','ridge_preference'],ascending=[True,True,False]).method.iloc[0])

def crossvalidate():
    rows=[];heads={};mean_trigger=json.loads((OUT/'diagnostic_gates.json').read_text())['mean_head_triggered']
    for fold in range(3):
        tr=pd.read_parquet(OUT/f'outer{fold}_head_training_residuals.parquet');held=pd.read_parquet(OUT/f'outer{fold}_heldout_residuals.parquet');cal=pd.read_parquet(OUT/f'outer{fold}_calibration_base.parquet')
        for name,family,ridge in candidates():
            head=fit_head(tr,family,ridge);heads[f'{fold}_{name}']=head
            c=calibrate(apply_head(cal,head));fc=apply_head(held,head);d=evaluate(fc,c);d['method']=name;d['outer_fold']=fold;rows.append(d)
            log(f'outer {fold+1}/3 {name}: optimizer={head["optimizer_success"]}')
        if mean_trigger:
            head=fit_mean_control(tr);heads[f'{fold}_M1_mean']=head;c=calibrate(apply_mean_control(cal,head))
            d=evaluate(apply_mean_control(held,head),c);d['method']='M1_mean';d['outer_fold']=fold;rows.append(d)
    data=pd.concat(rows,ignore_index=True);overall,env=summarize_and_save(data,'nested_CV')
    save_json(OUT/'nested_heads.json',heads);chosen=rank_candidates(overall,env);save_json(OUT/'CV_selection.json',dict(chosen=chosen,selected_before_validation=True))
    return chosen

def final_models():
    tr=pd.read_parquet(OUT/'final_head_training_OOF.parquet');cal=pd.read_parquet(OUT/'final_calibration_base.parquet')
    models={};calibrators={}
    for name,family,ridge in candidates():
        head=fit_head(tr,family,ridge);models[name]=head;calibrators[name]=calibrate(apply_head(cal,head))
    if json.loads((OUT/'diagnostic_gates.json').read_text())['mean_head_triggered']:
        models['M1_mean']=fit_mean_control(tr);calibrators['M1_mean']=calibrate(apply_mean_control(cal,models['M1_mean']))
    # Gaussian/time calibration is a distribution-shape control, not a new mean.
    fc=apply_head(cal,models['P0']);fc.df=None;calibrators['Gaussian_cal']=calibrate(fc)
    save_json(OUT/'final_heads.json',models);save_json(OUT/'final_calibrators.json',calibrators)
    return models,calibrators

def evaluate_final(base,models,cals,role):
    rows=[];reference_mean=None
    for name,head in models.items():
        fc=apply_mean_control(base,head) if name=='M1_mean' else apply_head(base,head)
        if name!='M1_mean':
            if reference_mean is None:reference_mean=fc.means.copy()
            else:np.testing.assert_array_equal(reference_mean,fc.means)
        d=evaluate(fc,cals[name]);d['method']=name;rows.append(d)
    fc=apply_head(base,models['P0']);raw=evaluate(fc);raw['method']='Student4_raw';rows.append(raw)
    fc.df=None;gauss=evaluate(fc,cals['Gaussian_cal']);gauss['method']='Gaussian_cal';rows.append(gauss)
    raw=evaluate(fc);raw['method']='Gaussian_raw';rows.append(raw)
    data=pd.concat(rows,ignore_index=True);return summarize_and_save(data,role)

def validation_acceptance(chosen,overall):
    d=overall[overall.horizon_s.isin([.2,.5,1])];base=d[d.method=='P0'].set_index('horizon_s');g=d[d.method==chosen].set_index('horizon_s')
    gain=float(base.nll.mean()-g.nll.mean());ratio=float(g.radius95.mean()/base.radius95.mean());drop=float((base.covered95-g.covered95).max())
    accept=chosen!='P0' and gain>=.05 and ratio<=1.1 and drop<=.02
    final=chosen if accept else 'P0'
    decision=dict(CV_chosen=chosen,validation_NLL_gain=gain,validation_radius95_ratio=ratio,validation_max_coverage_drop=drop,
        accepted=bool(accept),final_probability_model=final,point_mean_fixed=True,validation_previously_used_in_prior_rounds=True)
    save_json(OUT/'final_decision.json',decision);return decision

def freeze():
    paths=list((BASE/'scripts').glob('*.py'))+[BASE/'实验协议_v3.json',OUT/'final_heads.json',OUT/'final_calibrators.json',OUT/'final_mean.json',OUT/'final_decision.json']
    paths+=[UP/'results/v2_frozen_manifest.json',UP/'results/environment_roles.json']
    save_json(OUT/'frozen_manifest.json',dict(frozen_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        version=CFG['version'],test_already_seen=True,test_claim='exploratory repeated evaluation',files={str(p.relative_to(ROOT)):sha(p) for p in paths}))

def develop():
    if (OUT/'reused_test_predictions.parquet').exists():raise RuntimeError('Final third-round results already exist; do not silently redevelop.')
    chosen=crossvalidate();models,cals=final_models();bundle=json.loads((OUT/'final_mean.json').read_text())
    val=forecast_records(load_raw('validation'),bundle);val.to_parquet(OUT/'validation_base.parquet',index=False,compression='zstd')
    overall,_=evaluate_final(val,models,cals,'validation');decision=validation_acceptance(chosen,overall)
    evaluate_final(pd.read_parquet(OUT/'final_calibration_base.parquet'),models,cals,'calibration')
    freeze();log('Third-round models frozen: '+str(decision))

def test():
    frozen=json.loads((OUT/'frozen_manifest.json').read_text())
    for path,h in frozen['files'].items():
        if sha(ROOT/path)!=h:raise RuntimeError('Frozen input changed: '+path)
    bundle=json.loads((OUT/'final_mean.json').read_text());models=json.loads((OUT/'final_heads.json').read_text());cals=json.loads((OUT/'final_calibrators.json').read_text())
    data=forecast_records(load_raw('test',allow_test=True),bundle);data.to_parquet(OUT/'reused_test_base.parquet',index=False,compression='zstd')
    evaluate_final(data,models,cals,'reused_test')
    save_json(OUT/'reused_test_manifest.json',dict(evaluated_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),frozen_manifest_sha256=sha(OUT/'frozen_manifest.json'),independent_confirmation=False,parameters_retuned_on_test=False))
    log('Exploratory reused-test comparison complete.')

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--stage',choices=['develop','test'],default='develop');args=a.parse_args()
    develop() if args.stage=='develop' else test()
