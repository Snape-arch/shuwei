"""Bounded staged Q2 evaluation. Run --stage verify|train|evaluate."""
import argparse,time,pickle
from q2_common import *

def verify():
    from final_predictor import FinalPredictor
    rec=old.load_records('train');mean=bundle();cal=qcal();bank=make_bank(rec[:6],mean,1.)
    errors=[];variance_errors=[];causal=[];audit=[]
    for w in bank[::max(1,len(bank)//6)][:6]:
        cq=qarray(cal,w.r.dataset);o=run(w,1,2,.1,cq=cq)
        initial=int(w.rows[0]);captured=[]
        for k in range(1,len(w.t)):
            if o[k-1,7]:captured.append(k-1)
            ix=np.r_[np.arange(initial+1),w.rows[captured]].astype(int)
            times=w.r.t[ix];raw=w.r.z[ix]*w.r.scale+w.r.raw_first
            avail=times.copy();avail[initial+1:]+=.1
            now=w.r.t[initial]+w.t[k]
            p=FinalPredictor(w.r.dataset).predict(times,raw,w.r.bad[ix],avail,now,0.)
            expected=(np.asarray(p['mean_source'])-w.r.raw_first)/w.r.scale
            errors.append(float(np.max(np.abs(expected-o[k,:3]))))
            V=float(np.asarray(p['region_shape_source'])[0,0]/2/w.r.scale**2)
            variance_errors.append(abs(V-o[k,3]))
        # Future replacement under fixed schedule: values cannot affect predictions before arrival.
        ww=copy.copy(w);ww.z=w.z.copy();ww.bad=w.bad.copy();ww.z[5:]=1e8;ww.bad[5:]=1-ww.bad[5:]
        alt=run(ww,1,2,.1,cq=cq);causal.append(float(np.max(np.abs(o[:5,:7]-alt[:5,:7]))))
        for B in [0,1,2,4]:
            for d in [0.,.1,.2]:
                a=run(w,5,B,d,cq=cq);events=[];pending=None
                for k in range(len(w.t)):
                    if a[k,8]:
                        j=int(a[k,12]);assert w.t[k]+1e-9>=w.t[j]+d;assert j==pending;pending=None
                    if a[k,7]:assert pending is None;pending=k;events.append(k)
                assert len(events)<=B
                audit.append(dict(B=B,delay=d,requests=len(events)))
    assert max(errors)<1e-8 and max(variance_errors)<1e-8 and max(causal)==0
    report=dict(passed=True,interface_comparisons=len(errors),maximum_normalized_mean_discrepancy=max(errors),maximum_normalized_variance_discrepancy=max(variance_errors),future_replacement_maximum_discrepancy=max(causal),timing_budget_cases=len(audit),scenario_cases=audit)
    save(OUT/'engine_verification.json',report);print(json.dumps(report,ensure_ascii=False)[:900],flush=True)

def explore_for(records,mean,cal,quality):
    bank=make_bank(records,mean,2.);return exploration(bank,cal,quality)

def train():
    assert read(OUT/'engine_verification.json')['passed']
    start=time.time();records=old.load_records('train');fitset=set(ROLES['fit_environments']);records=[r for r in records if r.environment_id in fitset]
    configs={};outerframes=[];cv=[];scale_rows=[]
    thresholds=PROTOCOL['threshold_grid_training_rms_multipliers']
    for k,held in enumerate(ROLES['inner_folds']):
        print(f'outer {k}: nested exploration',flush=True)
        outertrain=fitset-set(held);tr=[r for r in records if r.environment_id in outertrain];quality=quality_fit(tr);inner=[]
        for j in range(3):
            m=bundle(f'outer{k}_inner{j}_mean');innerheld=outertrain-set(m['trained_environments']);rr=[r for r in tr if r.environment_id in innerheld]
            inner.append(explore_for(rr,m,qcal(k),quality))
        f=pd.concat(inner,ignore_index=True);f.to_parquet(OUT/f'outer{k}_risk_training.parquet',index=False)
        heads={name:fit_head(f,q) for name,q in [('risk',False),('quality',True)]}
        mean=bundle(f'outer{k}_mean');cal=qcal(k);rr=[r for r in records if r.environment_id in held]
        outer=explore_for(rr,mean,cal,quality);outerframes.append(outer)
        bank=make_bank(rr,mean,1.);bank=[w for w in bank if w.cohort=='qualified']
        # Threshold scale uses only nested training exploration, never outer-held outcomes.
        ff=f[f.exploration=='none'];win=ff.groupby(['window_id','environment_id','episode_uuid','hand'],as_index=False).y.mean().rename(columns={'y':'mse'})
        rms=float(np.sqrt(weights(win)@win.mse));scale_rows.append(rms)
        config=dict(heads=heads,quality=quality,training_rms=rms);configs[str(k)]=config
        specs=[('none',0,0,None),('uniform',1,0,None),('greedy',4,0,'risk'),('cov_dp',5,0,None),('risk_dp',6,0,'risk'),('quality_dp',7,0,'quality')]
        for typ,kind in [('raw_threshold',2),('cal_threshold',3)]:
            specs.extend([(typ,kind,m,None) for m in thresholds])
        for name,kind,m,head in specs:
            for w in bank:
                cq=qarray(cal,w.r.dataset);beta=config['heads'][head]['beta'] if head else None
                o=run(w,kind,2,.1,threshold=m*rms,beta=beta,cq=cq,quality=quality[w.r.dataset]);d=window_score(w,o,cq);d.update(method=name,threshold_multiplier=m,fold=k);cv.append(d)
        print(f'outer {k} completed, windows={len(bank)}, elapsed={time.time()-start:.1f}s',flush=True)
    cv=pd.DataFrame(cv);cv.to_parquet(OUT/'training_cv_windows.parquet',index=False)
    summary=summarize(cv,['method','threshold_multiplier']);summary.to_csv(OUT/'training_cv_summary.csv',index=False,encoding='utf-8-sig')
    selected={}
    for name in ['raw_threshold','cal_threshold']:
        g=summary[summary.method==name];g=g[g.mse<=g.mse.min()*1.01];best=g.sort_values(['requests','mse']).iloc[0];selected[name]=float(best.threshold_multiplier)
    f=pd.concat(outerframes,ignore_index=True);f.to_parquet(OUT/'final_risk_training_oof.parquet',index=False)
    heads={name:fit_head(f,q) for name,q in [('risk',False),('quality',True)]}
    ff=f[f.exploration=='none'];win=ff.groupby(['window_id','environment_id','episode_uuid','hand'],as_index=False).y.mean().rename(columns={'y':'mse'})
    rms=float(np.sqrt(weights(win)@win.mse));config=dict(heads=heads,quality=quality_fit(records),training_rms=rms,threshold_multipliers=selected,outer_configs=configs,claims='training environment cross-fitting; reused Q1 base bundles; not independent re-selection of Q1')
    save(OUT/'frozen_policy_parameters.json',config)
    frozen={str(p.relative_to(ROOT)):sha(p) for p in [BASE/'配置/回放实验协议_v1.json',BASE/'scripts/q2_common.py',BASE/'scripts/q2_native.c',OUT/'frozen_policy_parameters.json']}
    save(OUT/'policy_freeze.json',dict(files=frozen,before_q2_test=True,training_seconds=time.time()-start))
    print(summary.to_string(index=False),flush=True);print('POLICIES FROZEN',flush=True)

def evaluate():
    freeze=read(OUT/'policy_freeze.json');assert all(sha(ROOT/p)==h for p,h in freeze['files'].items())
    config=read(OUT/'frozen_policy_parameters.json');mean=bundle();cal=qcal();allrows=[];traces=[];events=[];rosters=[]
    scenarios=[PROTOCOL['primary']]+PROTOCOL['sensitivity'];start=time.time()
    for split in ['train','validation','test']:
        rec=old.load_records(split,allow_test=split=='test')
        if split=='train':rec=[r for r in rec if r.environment_id in ROLES['calibration_environments']]
        banks={}
        for sidx,s in enumerate(scenarios):
            L=s['window_s'];B=s['budget'];delay=s['latency_s'];scenario=f'L{L:g}_B{B}_D{delay:g}'
            if L not in banks:banks[L]=make_bank(rec,mean,L)
            bank=banks[L]
            specs=[('none',0,None),('uniform',1,None),('raw_threshold',2,None),('cal_threshold',3,None),('greedy',4,'risk'),('cov_dp',5,None),('risk_dp',6,'risk'),('quality_dp',7,'quality')]
            for name,kind,head in specs:
                for w in bank:
                    cq=qarray(cal,w.r.dataset);beta=config['heads'][head]['beta'] if head else None
                    threshold=config['threshold_multipliers'].get(name,0)*config['training_rms']
                    o=run(w,kind,B,delay,threshold,beta,cq=cq,quality=config['quality'][w.r.dataset]);d=window_score(w,o,cq)
                    d.update(method=name,scenario=scenario,latency_s=delay,budget=B,role='calibration' if split=='train' else split)
                    d['waiting_s']=float(sum(min(delay,max(0,w.t[-1]-w.t[k])) for k in np.flatnonzero(o[:,7])))
                    # Audit every trace, not only traces selected for figures.
                    pending=None
                    for k in range(len(w.t)):
                        if o[k,8]:
                            j=int(o[k,12]);assert pending==j;assert w.t[k]+1e-9>=w.t[j]+delay;pending=None
                        if o[k,7]:assert pending is None;pending=k
                    assert d['requests']<=B
                    allrows.append(d)
                    if sidx==0:
                        if name=='none':rosters.append(meta(w))
                        for k in range(1,len(w.t)):
                            traces.append(dict(**meta(w),method=name,role=d['role'],k=k,time_s=float(w.t[k]),reference_good=bool(w.good[k]),bad=int(w.bad[k]),pred_x=o[k,0],pred_y=o[k,1],pred_z=o[k,2],ref_x=w.z[k,0],ref_y=w.z[k,1],ref_z=w.z[k,2],V=o[k,3],age=o[k,4],speed2=o[k,5],last_bad=o[k,6],request=int(o[k,7]),arrival=int(o[k,8]),remaining=int(o[k,9]),pending=int(o[k,10]),radius=float(np.sqrt(2*q_at(cq,o[k,4])*o[k,3]))))
                            if o[k,7]:events.append(dict(**meta(w),method=name,role=d['role'],capture_time_s=float(w.t[k]),request_time_s=float(w.t[k]),arrival_time_s=float(w.t[k]+delay),first_use_time_s=next((float(w.t[j]) for j in range(k+1,len(w.t)) if o[j,8] and int(o[j,12])==k),None)))
            print(f'{split} {scenario}: {len(bank)} windows, elapsed {time.time()-start:.1f}s',flush=True)
        # primary cost frontier, fixed training scale; no re-tuning on val/test.
        bank=banks[1.]
        for name,kind,head in [('cov_dp',5,None),('risk_dp',6,'risk')]:
            for mult in PROTOCOL['cost_training_mse_multipliers']:
                for w in bank:
                    if w.cohort!='qualified':continue
                    cq=qarray(cal,w.r.dataset);beta=config['heads'][head]['beta'] if head else None
                    o=run(w,kind,2,.1,beta=beta,lam=mult*config['training_rms']**2,cq=cq,quality=config['quality'][w.r.dataset]);d=window_score(w,o,cq)
                    d.update(method=name,cost_multiplier=mult,role='calibration' if split=='train' else split);events_dummy=0
                    # Separate frontier table from resource scenario table.
                    if 'frontier' not in locals():frontier=[]
                    frontier.append(d)
    f=pd.DataFrame(allrows);f.to_parquet(OUT/'evaluation_windows.parquet',index=False)
    pd.DataFrame(traces).to_parquet(OUT/'primary_traces.parquet',index=False);pd.DataFrame(events).to_csv(OUT/'request_event_audit.csv',index=False,encoding='utf-8-sig');pd.DataFrame(rosters).to_csv(OUT/'primary_window_roster.csv',index=False,encoding='utf-8-sig')
    fd=pd.DataFrame(frontier);fd.to_parquet(OUT/'cost_frontier_windows.parquet',index=False)
    summarize(fd,['role','method','cost_multiplier']).to_csv(OUT/'cost_frontier_summary.csv',index=False,encoding='utf-8-sig')
    summary=summarize(f,['role','scenario','cohort','method']);summary.to_csv(OUT/'evaluation_summary.csv',index=False,encoding='utf-8-sig')
    # Policy-specific whole-checkpoint path inflation; no formal conformal guarantee.
    factors={}
    for (scenario,method),g in f[(f.role=='calibration')&(f.cohort=='qualified')].groupby(['scenario','method']):
        factors[scenario+'|'+method]=max(1.,weighted_quantile(g.path_score,weights(g),.95))
    f['path_factor']=[factors[s+'|'+m] for s,m in zip(f.scenario,f.method)];f['recal_path_covered']=f.path_score<=f.path_factor;f['recal_mean_radius']=f.mean_radius*np.sqrt(f.path_factor)
    rows=[]
    for key,g in f.groupby(['role','scenario','cohort','method']):
        w=weights(g);rows.append(dict(zip(['role','scenario','cohort','method'],key),path_coverage=float(w@g.recal_path_covered),mean_radius=float(w@g.recal_mean_radius),factor=float(g.path_factor.iloc[0])))
    save(OUT/'replay_path_calibration.json',dict(factors=factors,coverage_guarantee=False,calibration_environments=4))
    pd.DataFrame(rows).to_csv(OUT/'recalibration_summary.csv',index=False,encoding='utf-8-sig')
    save(OUT/'evaluation_audit.json',dict(passed=True,scored_windows=len(f),trace_checkpoints=len(traces),request_events=len(events),timing_and_budget_violations=0,seconds=time.time()-start,all_policy_freeze_hashes_unchanged=True))
    print(summary[(summary.scenario=='L1_B2_D0.1')&(summary.cohort=='qualified')].to_string(index=False),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--stage',choices=['verify','train','evaluate'],required=True);a=p.parse_args();globals()[a.stage]()
