"""Independent event reconstruction, including disclosure and Bayesian history checks."""
from policy_v3 import *
import random
def close(x,y):assert abs(float(x)-float(y))<1e-6,(x,y)
def main():
    protocol=read(R/'实验协议_v3.json');source=pd.read_csv(META/'source_segment_index.csv');tasks=pd.read_csv(META/'tasks.csv').fillna('');base=pickle.load((OUT/'duration_selected.pkl').open('rb'));specs={s['label']:s for s in protocol['specs']};datasets=[]
    precision='--precision' in sys.argv
    for role,split in ([('precision','test')] if precision else [('validation','validation'),('confirmation','test')]):
        folders=list((RES/f'runs_{role}').iterdir());expected=len(read(RES/'precision_registration.json')['methods']) if role=='precision' else len(specs) if role=='validation' else len(protocol['confirmation_methods']);assert len(folders)==expected
        datasets.append((role,split,units(split),base,sorted((RES/f'runs_{role}').glob('*/*_trials.parquet')),None))
    for fold in ([] if precision else range(2)):
        fit=pickle.load((RES/f'cv_fits/fold{fold}.pkl').open('rb'));bank=units('train');bank=bank[bank.environment_id.isin(fit['held_environments'])];assert not set(fit['training_environments'])&set(fit['held_environments']);datasets.append((f'transfer{fold}','train',bank,fit['base'],sorted((RES/'environment_transfer').glob(f'fold{fold}_*_trials.parquet')),fold))
    total=events_count=feedback_checks=fallbacks=0;details=[]
    for role,split,bank,model,paths,fold in datasets:
        lookuprows={row.unit_id:row for _,row in bank.iterrows()};summary={u:model.observe(row,2) for u,row in lookuprows.items()};allowed=set(lookuprows);rank=model.rank
        for path in paths:
            trials=pd.read_parquet(path);logs=pd.read_parquet(path.with_name(path.name.replace('_trials','_events')));assert len(trials)==(90 if fold is not None else 120 if role=='precision' else 30)
            for tr in trials.itertuples(index=False):
                spec=specs[tr.method];case=next(c for c in CON['cases'] if c['case_id']==tr.case_id);jobs=tasks[tasks.case_id==tr.case_id].sort_values('job_id').reset_index(drop=True);n=len(jobs);lookup={j:i for i,j in enumerate(jobs.job_id)};H=case['horizon_s'];B=case['cost_budget'];K=case['observation_limit'];rng=random.Random(int(tr.seed));assigned=[]
                for fam in jobs.family_id:
                    pool=source[(source.eligible==1)&(source.split==split)&(source.family_id==fam)&source.unit_id.isin(allowed)].unit_id.tolist();assigned.append(rng.choice(pool))
                g=logs[(logs.seed==tr.seed)&(logs.case_id==tr.case_id)&(logs.alpha==tr.alpha)&(logs.beta==tr.beta)].sort_values('action_index');assert list(g.action_index)==list(range(len(g)))
                C=np.full(n,H,dtype=float);done=np.zeros(n,bool);attempt=np.zeros(n,bool);levels=np.full(n,-1);feedback=np.full(n,np.nan);t=cost=over=idle=travel=occupation=0.;zone=reviews=censored=0
                if spec.get('feedback'):
                    fs=dict(spec)
                    if fold is not None:fs['feedback_prior']=read(RES/f'cv_fits/fold{fold}_feedback_prior.json')['tau']
                    checker=Policy3(np.zeros((n,6)),jobs.family_id,case,model,fs)
                for r in g.itertuples(index=False):
                    assert bool(r.valid);close(r.time_before,t);close(r.cost_before,cost);assert r.zone_before==zone;levels[(levels<0)&(jobs.release_s.to_numpy()<=t+1e-9)]=0
                    assert np.array_equal(json.loads(r.available_levels),levels);visible=json.loads(r.visible_summary)
                    expected_prefix=np.concatenate([summary[assigned[i]][:rank*(int(q)+1)] if q>=0 else np.empty(0) for i,q in enumerate(levels)]);actual_prefix=np.array([x for obs in visible for x in obs]);assert np.allclose(actual_prefix,expected_prefix,rtol=0,atol=1e-9);assert [len(obs) for obs in visible]==[rank*(int(q)+1) for q in levels]
                    if spec.get('feedback'):
                        from types import SimpleNamespace
                        checker.update_feedback(SimpleNamespace(feedback=feedback,observed=visible),tr.alpha,tr.beta);recorded=json.loads(r.feedback_beliefs)
                        for f,x in checker.feedback_summary.items():
                            assert recorded[f]['observed']==x['observed'];close(recorded[f]['posterior_mean'],x['posterior_mean']);close(recorded[f]['posterior_sd'],x['posterior_sd'])
                        feedback_checks+=1
                    if hasattr(r,'legacy_legal_fallback') and r.legacy_legal_fallback is True:fallbacks+=1
                    typ=r.action;i=lookup[r.job_id] if r.job_id else None
                    if typ in ['review','execute']:assert jobs.release_s.iloc[i]<=t+1e-9 and not attempt[i]
                    if typ=='execute':
                        predecessors=[lookup[p] for p in str(jobs.predecessors.iloc[i]).split('|') if p];assert all(done[p] for p in predecessors);b=r.reservation;assert np.isfinite(b) and b>=.2-1e-9
                        d=np.linalg.norm(ZONES[zone]-ZONES[int(jobs.zone_id.iloc[i][1:])]);s=t+d+.5;fee=2+.1*b+.2*d;assert s+b<=H+1e-9 and cost+fee<=B+1e-9
                        uid=assigned[i];truth=lookuprows[uid].duration_s;assert r.executed_source_unit==uid;close(r.source_duration_s,truth);p=tr.alpha*truth+tr.beta;cs=s+p>H+1e-9;close(r.service_start,s);assert bool(r.censored)==cs
                        observed=min(p,H-s);oo=max(observed-b,0);ii=0 if cs else max(b-p,0);close(r.overrun,oo);close(r.reserved_idle,ii);over+=oo;idle+=ii;attempt[i]=True;travel+=d+.5
                        if cs:t=H;censored+=1
                        else:C[i]=s+p;done[i]=True;t=s+max(p,b);feedback[i]=p
                        occupation+=t-s;cost+=fee;zone=int(jobs.zone_id.iloc[i][1:]);close(r.completion_time,C[i]);close(r.source_reference_disclosed_at,t)
                    elif typ=='review':assert levels[i]<2 and reviews<K and t+1<=H+1e-9 and cost+1<=B+1e-9;t+=1;cost+=1;reviews+=1;levels[i]+=1;close(r.return_time,t)
                    elif typ=='wait':assert r.wait_s>0 and t+r.wait_s<=H+1e-9;t+=r.wait_s
                    elif typ=='stop':pass
                    else:raise AssertionError(typ)
                    close(r.time_after,t);close(r.cost_after,cost);assert r.zone_after==zone
                w=jobs.priority_weight.to_numpy();W=w.sum();expected=dict(weighted_on_time_rate=w@(done&(C<=jobs.due_s.to_numpy()+1e-9))/W,weighted_completion_rate=w@done/W,weighted_tardiness_s=w@np.maximum(C-jobs.due_s.to_numpy(),0),cost=cost,observations=reviews,elapsed_s=t,observed_overrun_s=over,reserved_idle_s=idle,censored_units=censored,travel_changeover_s=travel,equipment_occupation_s=occupation,actions=len(g))
                for k,x in expected.items():close(getattr(tr,k),x)
                assert tr.invalid_actions==0 and bool(tr.valid_protocol) and len(g)<=200;total+=1;events_count+=len(g)
            details.append(dict(role=role,path=str(path.relative_to(R)),trials=len(trials),passed=True))
            if len(details)%15==0:print('AUDIT PROGRESS',role,len(details),total,events_count,flush=True)
        print('AUDITED',role,total,events_count,flush=True)
    assert all(sha(ROOT/x)==h for x,h in protocol['previous_files'].items());freeze=read(RES/'freeze_v3.json');assert all(sha(R/x)==h for x,h in freeze['files'].items())
    save(RES/('integrity_audit_precision.json' if precision else 'integrity_audit_v3.json'),dict(passed=True,trials=total,events=events_count,feedback_posteriors_reconstructed=feedback_checks,legacy_fallback_events=fallbacks,all_source_rng_and_metrics_reconstructed=True,all_visible_prefixes_checked=True,zero_invalid_actions=True,previous_rounds_unchanged=True,freeze_unchanged=True,environment_fits_isolated=True,details=details));print('AUDIT COMPLETE',total,events_count,feedback_checks,flush=True)
if __name__=='__main__':main()
