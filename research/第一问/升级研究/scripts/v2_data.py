"""Immutable v1 imports, v2 environment roles and fitting-only normalization.

AI-assisted implementation: OpenAI Codex, 2026-11-20.
"""
from pathlib import Path
import sys,json,itertools,hashlib,copy
import numpy as np
import pandas as pd
HERE=Path(__file__).resolve();UP=HERE.parents[1];Q1=UP.parent;ROOT=Q1.parent
sys.path.insert(0,str(Q1/'scripts'))
import q1_common as old
CFG=json.loads((UP/'实验协议_v2.json').read_text(encoding='utf-8'))
OUT=UP/'results';FIG=UP/'figures'
OUT.mkdir(exist_ok=True);FIG.mkdir(exist_ok=True)
SOURCES=old.SOURCES;METRIC_SCALES=old.SCALES
save_json=old.save_json;sha=old.sha

def create_roles():
    df=pd.read_csv(ROOT/'C题数据处理/processed/record_index_generated.csv');d=df[df.split=='train']
    env=sorted(d.environment_id.unique());rng=np.random.default_rng(CFG['seed'])
    source_env={s:set(d.loc[d.dataset==s,'environment_id']) for s in SOURCES}
    valid=[]
    for c in itertools.combinations(env,4):
        cs=set(c);records=int(d.environment_id.isin(cs).sum())
        if not (8<=records<=18):continue
        if all(cs&v and len(v-cs)>=2 for v in source_env.values()):valid.append(c)
    calibration=list(valid[int(rng.integers(len(valid)))]);fit=[e for e in env if e not in calibration]
    for attempt in range(10000):
        shuffled=np.array(fit)[rng.permutation(len(fit))];folds=[sorted(x.tolist()) for x in np.array_split(shuffled,3)]
        if all(all((set(fit)-set(f))&source_env[s] for s in SOURCES) for f in folds):break
    else:raise RuntimeError('Cannot build source-preserving folds')
    roles=dict(seed=CFG['seed'],fit_environments=fit,calibration_environments=calibration,
               inner_folds=folds,selection_uses='metadata_only_no_prediction_errors',
               source_environment_counts={s:dict(fit=len(set(fit)&v),calibration=len(set(calibration)&v)) for s,v in source_env.items()})
    save_json(OUT/'environment_roles.json',roles)
    r=df[['dataset','episode_uuid','environment_id','split','timestamps']].copy()
    r['v2_role']=np.where(r.split=='train',np.where(r.environment_id.isin(calibration),'calibration','model_fit'),r.split)
    r.to_csv(OUT/'record_roles.csv',index=False,encoding='utf-8-sig');return roles

def fit_scales(records):
    values={s:[] for s in SOURCES}
    for r in records:
        t=r.t;j=np.searchsorted(t,t+.2-1e-6);i=np.flatnonzero(j<len(t));j=j[i]
        m=r.good[i]&r.good[j]&(t[j]-t[i]<=.2+1.5*np.median(np.diff(t)))
        if m.any():values[r.dataset].append(float(np.median(np.linalg.norm(r.z[j[m]]-r.z[i[m]],axis=1)*r.scale)))
    scales={s:float(np.median(v)) for s,v in values.items()}
    assert all(np.isfinite(x) and x>0 for x in scales.values());return scales

def rescale(records,scales):
    result=[]
    for r in records:
        rr=copy.copy(r);rr.z=np.ascontiguousarray(r.z*r.scale/scales[r.dataset]);rr.scale=scales[r.dataset]
        result.append(rr)
    return result

def subset(records,environments):return [r for r in records if r.environment_id in set(environments)]

def window_weights(frame):
    """Equal horizons, then environments, records and hands, then windows."""
    keys=['horizon_s','environment_id','episode_uuid','hand']
    g=frame.groupby(keys).size().rename('n').reset_index()
    g['hands']=g.groupby(['horizon_s','environment_id','episode_uuid'])['hand'].transform('nunique')
    g['records']=g.groupby(['horizon_s','environment_id'])['episode_uuid'].transform('nunique')
    g['envs']=g.groupby(['horizon_s'])['environment_id'].transform('nunique')
    g['weight']=1./g.n/g.hands/g.records/g.envs/frame.horizon_s.nunique()
    mapping=g.set_index(keys).weight
    index=pd.MultiIndex.from_frame(frame[keys]);w=mapping.reindex(index).to_numpy()
    return w/w.sum()

def score(frame):
    d=frame[frame.horizon_s.isin([.2,.5,1.])]
    return float(np.sum(window_weights(d)*d.distance_normalized.to_numpy()))

def weighted_quantile(values,weights,q):
    v=np.asarray(values);w=np.asarray(weights);order=np.argsort(v)
    v=v[order];w=w[order];cdf=np.cumsum(w)/w.sum()
    return float(v[min(np.searchsorted(cdf,q),len(v)-1)])

def baseline_audit():
    f=json.loads((Q1/'results/frozen_manifest.json').read_text(encoding='utf-8'))
    checks={p:sha(ROOT/p)==h for p,h in f['files'].items()}
    assert all(checks.values())
    engine=json.loads((Q1/'audit/experiment_engine_verification.json').read_text())
    old_summary=json.loads((Q1/'results/analysis_summary.json').read_text())
    report=dict(v1_files_unchanged=True,files_checked=len(checks),engine_reference_passed=engine['passed'],
        original_test_known=True,test_claims_restricted=True,original_results=old_summary,
        review_sha256=sha(UP/'资料/实验复盘_收到版.md'),protocol_sha256=sha(UP/'实验协议_v2.json'))
    save_json(OUT/'baseline_audit.json',report);return report

if __name__=='__main__':
    print(json.dumps(baseline_audit(),ensure_ascii=False,indent=2));print(json.dumps(create_roles(),ensure_ascii=False,indent=2))
