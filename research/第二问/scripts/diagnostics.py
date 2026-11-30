"""Post-freeze diagnostics, no policy tuning."""
import time,platform,os
from q2_common import *
config=read(OUT/'frozen_policy_parameters.json');cal=qcal();mean=bundle();rows=[];growth=[];timing=[];quality_rows=[];ablation=[]
cv=read(ROOT/'第一问/升级研究/results/fit_bundle.json')
cvmean={'scales':cv['scales'],'parameters':cv['linear']['CV6']}
for split in ['train','validation','test']:
    records=old.load_records(split,allow_test=split=='test')
    if split=='train':records=[r for r in records if r.environment_id in ROLES['calibration_environments']]
    bank=make_bank(records,mean,1.);cvpost={}
    for r,rr in zip(records,rescale(records,cvmean['scales'])):
        post=linear_filter(rr,cvmean['parameters'][r.dataset],model=1,gamma=0.,quality=False)
        cvpost[(r.episode_uuid,r.hand)]=post[:,:6]*(rr.scale/r.scale)
    # CV parameters are only used in a no-query predictor ablation. Native Q2
    # gamma is fixed at 4, so evaluate CV analytically from its own causal prefix.
    role='calibration' if split=='train' else split
    for w in bank:
        beta=config['heads']['quality']['beta'];off=beta.copy();off[3]=0
        a=run(w,7,beta=beta,quality=config['quality'][w.r.dataset]);b=run(w,7,beta=off,quality=config['quality'][w.r.dataset])
        ablation.append(dict(**meta(w),role=role,schedule_changed=bool(np.any(a[:,7]!=b[:,7])),prediction_changed=bool(np.any(a[:,:3]!=b[:,:3]))))
        if w.cohort!='qualified':continue
        cx=cvpost[(w.r.episode_uuid,w.r.hand)][w.rows[0]]
        for name,pred in [('hold',np.tile(w.z[0],(len(w.t),1))),('CV_no_query',cx[:3]+w.t[:,None]*cx[3:])]:
            e=np.linalg.norm(pred[1:]-w.z[1:],axis=1);rows.append(dict(**meta(w),role=role,method=name,mse=float(np.mean(e**2)),mde=float(e.mean()),requests=0))
    for w in make_bank(records,mean,2.):
        if w.cohort!='qualified':continue
        o=run(w,0,0,.1);err=np.linalg.norm(o[:,:3]-w.z,axis=1)
        for k in range(1,len(w.t)):
            growth.append(dict(**meta(w),role=role,k=k,age=float(w.t[k]),distance=float(err[k]),squared_error=float(err[k]**2)))
    for r in records:
        ix=np.searchsorted(r.t,np.arange(r.t[0],r.t[-1]-.2,.2));jx=np.searchsorted(r.t,r.t[ix]+.2-1e-8);valid=jx<len(r.t);ix=ix[valid];jx=jx[valid]
        qp=config['quality'][r.dataset];p=qp['pi']+(r.bad[ix]-qp['pi'])*np.exp(-qp['rate']*(r.t[jx]-r.t[ix]));y=r.bad[jx]
        quality_rows.append(dict(dataset=r.dataset,environment_id=r.environment_id,episode_uuid=r.episode_uuid,hand=r.hand,role=role,frames=len(r.t),bad_frames=int(r.bad.sum()),pairs=len(ix),brier_markov=float(np.mean((p-y)**2)),brier_stationary=float(np.mean((qp['pi']-y)**2)),bad_origins=int(r.bad[ix].sum())))
    if split=='validation':
        # Runtime excludes data loading/plotting; includes Python/native call and
        # output allocation. Clock and machine details are stored for reproducibility.
        for w in bank[:100]:
            for name,kind,head in [('uniform',1,None),('greedy',4,'risk'),('cov_dp',5,None),('risk_dp',6,'risk')]:
                beta=config['heads'][head]['beta'] if head else None
                run(w,kind,beta=beta)
                t0=time.perf_counter_ns()
                for _ in range(5):run(w,kind,beta=beta)
                ms=(time.perf_counter_ns()-t0)/5/1e6;timing.append(dict(method=name,window_id=w.id,ms_per_window=ms))
pd.DataFrame(rows).to_csv(OUT/'predictor_ablation_windows.csv',index=False,encoding='utf-8-sig')
pd.DataFrame(growth).to_parquet(OUT/'missing_duration_growth.parquet',index=False)
pd.DataFrame(quality_rows).to_csv(OUT/'quality_recovery_diagnostics.csv',index=False,encoding='utf-8-sig')
pd.DataFrame(timing).to_csv(OUT/'runtime_samples.csv',index=False,encoding='utf-8-sig')
pd.DataFrame(ablation).to_csv(OUT/'quality_term_ablation.csv',index=False,encoding='utf-8-sig')
save(OUT/'runtime_environment.json',dict(python=platform.python_version(),platform=platform.platform(),processor=platform.processor(),logical_cpus=os.cpu_count(),definition='median/p95 ms per complete 1s native replay window; five repeated calls, first 100 validation windows; warmup excluded; not end-to-end robot latency'))
print('diagnostics saved',len(rows),len(growth),len(quality_rows),flush=True)
