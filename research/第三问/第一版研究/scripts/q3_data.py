"""Offline prefix extraction. Hidden labels and row identifiers never enter features."""
from pathlib import Path
import json,hashlib,shutil,sys
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[3];BASE=ROOT/'第三问/第一版研究';OUT=BASE/'results';META=ROOT/'C题数据处理/metadata/Restocking_Problem_and_Data_EN/Restocking_Tasks_and_Constraints'
LEVELS=[.2,.6,1.];FAMILY=['P','A','L']
FEATURES=['log_frames','log_rate','finite_fraction','quality_bad','quality_known','left_net','right_net','left_path','right_path','left_speed50','right_speed50','left_speed90','right_speed90','left_accel','right_accel','left_tortuosity','right_tortuosity','hand_distance','hand_distance_change','shape_variation','left_rotation','right_rotation','head_path','head_rotation','left_damped_speed','right_damped_speed','left_damped_residual','right_damped_residual']
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def save(p,x):Path(p).write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def stat(x,q=.5):
    x=np.asarray(x);x=x[np.isfinite(x)];return float(np.quantile(x,q)) if len(x) else 0.
def angle_path(q):
    q=np.asarray(q,float)
    if len(q)<2:return 0.
    norm=np.linalg.norm(q,axis=1);good=np.isfinite(q).all(axis=1)&(norm>1e-9);qq=q/np.maximum(norm[:,None],1e-9)
    d=np.clip(np.abs(np.sum(qq[1:]*qq[:-1],axis=1)),0,1);return float(np.sum(2*np.arccos(d[good[1:]&good[:-1]])))
def features(t,xyz,quat,head,headq,bad,known):
    # xyz: frames x hands x 21 x 3. All derivatives start inside this prefix.
    n=len(t)
    if not n:return np.zeros(len(FEATURES))
    span=np.linalg.norm(xyz[:,:,9]-xyz[:,:,0],axis=-1);scale=max(stat(span),1e-8)
    pos=xyz[:,:,0]/scale;dt=np.diff(t);validdt=dt>1e-9
    f=[np.log1p(n),np.log1p((n-1)/max(t[-1]-t[0],.001)),float(np.isfinite(xyz).all(axis=-1).mean()),float(np.mean(bad)),float(np.mean(known))]
    net=[];path=[];v50=[];v90=[];acc=[];tort=[];ds=[];res=[];rots=[]
    for h in range(2):
        p=pos[:,h];finite=np.isfinite(p).all(axis=1);dp=np.linalg.norm(np.diff(p,axis=0),axis=1);use=validdt&finite[1:]&finite[:-1];v=dp[use]/dt[use]
        ix=np.flatnonzero(finite);end=float(np.linalg.norm(p[ix[-1]]-p[ix[0]])) if len(ix)>1 else 0.;distance=float(dp[use].sum())
        net.append(end);path.append(distance);v50.append(stat(v));v90.append(stat(v,.9));acc.append(stat(np.abs(np.diff(v))/np.maximum(np.median(dt) if len(dt) else 1.,1e-3)));tort.append(min(20.,distance/max(end,.01)));rots.append(angle_path(quat[:,h,0])/max(t[-1]-t[0],.001))
        if len(ix)>2:
            tt=t[ix]-t[ix[0]];A=np.c_[np.ones(len(tt)),-np.expm1(-4*tt)/4];b=np.linalg.lstsq(A,p[ix],rcond=None)[0];ds.append(float(np.linalg.norm(b[1])*np.exp(-4*tt[-1])));res.append(float(np.sqrt(np.mean((p[ix]-A@b)**2))))
        else:ds.append(0.);res.append(0.)
    hd=np.linalg.norm(pos[:,0]-pos[:,1],axis=1);shape=np.linalg.norm(xyz-xyz[:,:,:1,:],axis=-1)/scale
    hp=np.asarray(head)/scale;headpath=np.linalg.norm(np.diff(hp,axis=0),axis=1);headpath=headpath[np.isfinite(headpath)]
    f+=net+path+v50+v90+acc+tort+[stat(hd),stat(np.abs(np.diff(hd))),stat(np.nanstd(shape,axis=0))]+rots+[float(headpath.sum()),angle_path(headq)]+ds+res
    assert len(f)==len(FEATURES)
    a=np.nan_to_num(np.asarray(f),nan=0.,posinf=0.,neginf=0.)
    # Log nonnegative motion magnitudes; masks and sample/rate channels retain scale.
    a[5:]=np.log1p(np.maximum(a[5:],0));return a

def extract(split):
    index=pd.read_csv(META/'source_segment_index.csv');index=index[(index.eligible==1)&(index.split==split)].copy()
    flags=pd.read_parquet(ROOT/f'C题数据处理/processed/splits/{split}_hand_observations.parquet',columns=['episode_uuid','frame_index','hand','is_bad_source','quality_known'])
    records=[];empty=[];start=__import__('time').perf_counter()
    for (dataset,sample),g in index.groupby(['dataset','sample'],sort=False):
        jp=ROOT/f'C题数据处理/processed/joints/{dataset}/{sample}.parquet';pp=ROOT/f'C题数据处理/processed/poses/{dataset}/{sample}.parquet'
        j=pd.read_parquet(jp);p=pd.read_parquet(pp);uid=g.episode_uuid.iloc[0];fl=flags[flags.episode_uuid==uid]
        frames=j.drop_duplicates('frame_index').sort_values('frame_index')[['frame_index','timestamp_s']];ids=frames.frame_index.to_numpy();times=frames.timestamp_s.to_numpy(float)
        order=pd.MultiIndex.from_product([ids,['left','right'],range(21)],names=['frame_index','hand','joint_index'])
        jj=j.set_index(['frame_index','hand','joint_index']).reindex(order);coords=jj[['x_source','y_source','z_source']].to_numpy(float).reshape(len(ids),2,21,3);rot=jj[['qw_source','qx_source','qy_source','qz_source']].to_numpy(float).reshape(len(ids),2,21,4)
        ff=fl.set_index(['frame_index','hand']).reindex(pd.MultiIndex.from_product([ids,['left','right']],names=['frame_index','hand']))
        bad=ff.is_bad_source.fillna(0).to_numpy(float).reshape(len(ids),2);known=ff.quality_known.fillna(False).to_numpy(float).reshape(len(ids),2)
        hh=p[p.object=='head'].set_index('frame_index').reindex(ids);head=hh[['x_source','y_source','z_source']].to_numpy(float);hq=hh[['qw_source','qx_source','qy_source','qz_source']].to_numpy(float)
        for rid,row in g.iterrows():
            item=dict(pool_row=int(rid),unit_id=row.unit_id,dataset=dataset,sample=sample,episode_uuid=uid,environment_id=row.environment_id,family_id=row.family_id,split=split,duration_s=float(row.end_s-row.start_s))
            assert abs(item['duration_s']-row.duration_s)<1e-8 and item['duration_s']>=1.2-1e-9
            for q in LEVELS:
                take=(times>=row.start_s)&(times<=row.start_s+q)
                if not take.any():empty.append(dict(unit_id=row.unit_id,level=q))
                v=features(times[take]-row.start_s,coords[take],rot[take],head[take],hq[take],bad[take],known[take]);item.update({f'q{q:g}_{name}':float(x) for name,x in zip(FEATURES,v)})
                item[f'n{q:g}']=int(take.sum());item[f'last{q:g}']=float(times[take][-1]-row.start_s) if take.any() else -1.
            records.append(item)
    result=pd.DataFrame(records).sort_values('pool_row');result.to_parquet(OUT/f'prefix_units_{split}.parquet',index=False)
    save(OUT/f'prefix_audit_{split}.json',dict(split=split,units=len(result),environments=int(result.environment_id.nunique()),families=result.family_id.value_counts().to_dict(),empty_prefixes=empty,feature_count=len(FEATURES),no_cross_prefix_derivatives=True,no_source_identifiers_in_features=True,raw_prefixes_not_prefilled=True,seconds=__import__('time').perf_counter()-start))
    print(f'extracted {split}: {len(result)} units, {len(empty)} empty prefixes',flush=True)

def initialize():
    official=BASE/'资料/官方';official.mkdir(exist_ok=True)
    for n in ['common_conditions.json','tasks.csv','service_zones.csv','job_families.csv','source_segment_index.csv','record_split.csv','Problem_3_Requirements.pdf']:shutil.copy2(META/n,official/n)
    shutil.copy2('C:/Users/34712/Downloads/数维杯C题_第三问_完整建模创新评估与升级实验路线.md',BASE/'资料/第三问建模建议_收到版.md')
    conditions=read(META/'common_conditions.json')
    save(BASE/'实验协议_v1.json',dict(version='q3-first-20261121',objective='lexicographic expected weighted on-time completion; completion, tardiness, cost as tie-breakers',official_validation_seeds=conditions['validation_seeds'],self_defined_test_seeds=list(range(2026111800,2026111830)),test_seed_status='user-authorized self-defined held-out seeds; not organizer final seeds',mappings=[dict(alpha=1.,beta=.5),dict(alpha=.75,beta=.5),dict(alpha=1.5,beta=.5),dict(alpha=1.,beta=0.),dict(alpha=1.,beta=1.)],cases=conditions['cases'],fit='16 official training environments; grouped CV; validation for selection; freeze before test',policy_seed=82137,policy_does_not_receive_trial_seed=True,prefix_levels=LEVELS,source_sampling='random.Random(seed).choice; CSV pool order; sorted jobs; reinitialized per case',joint_information_model='shrunk Gaussian model of training prefix-summary latent variables and log duration; conditional joint simulation; no nearest-prefix lookup',core_particle_count=32,screen_top_k=3,paired_margin_candidates=[0.,.5,1.],reserve_main=.2,methods=['EDD','SPT','weighted_rule','CP_mean_rolling','SAA_static','SAA_rolling','random_review','fixed_review','variance_review','criticality_review','VOI_all','VOI_screen','VOI_no_boundary','VOI_no_critical','VOI_one_level','VOI_no_gate','prior_rolling','reserve_mean','reserve_q90'],extra_diagnostics=['training-group duration CV','prefix-level distribution calibration','joint-model/no-state-feature ablation','candidate screening misses and action changes','particle count 16/32/64','top-k 1/3/5','reservation Pareto','CP-SAT status/gap and fixed time budget','independent protocol tests and hidden-future replacement','all common metrics and paired seed-block differences'],conditions_sha256=sha(META/'common_conditions.json')))
    save(OUT/'官方输入核对.json',dict(files={n:sha(META/n) for n in ['common_conditions.json','tasks.csv','service_zones.csv','source_segment_index.csv','record_split.csv','Problem_3_Requirements.pdf']},requirements_pdf_found=True,tasks_and_evaluation_md_absent=True,pdf_is_complete_protocol=True))
    print('Protocol and independent held-out seeds saved before test.',flush=True)

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('--stage',choices=['initialize','train','validation','test'],required=True);args=ap.parse_args()
    if args.stage=='initialize':initialize()
    else:extract(args.stage)
