"""Independent event accounting against the official equations and source roster."""
from q3_data import *
import importlib.metadata as metadata,platform,time
def close(a,b):assert abs(float(a)-float(b))<1e-6,(a,b)
def main():
    tic=time.perf_counter();con=read(META/'common_conditions.json');task=pd.read_csv(META/'tasks.csv').fillna('');zones=pd.read_csv(META/'service_zones.csv')[['x','y']].to_numpy();index=pd.read_csv(META/'source_segment_index.csv').set_index('unit_id');report=[];total_events=0;trial_count=0
    for role in ['validation','test']:
        assignments=pd.read_csv(OUT/f'source_assignments_{role}.csv').set_index(['case_id','seed','job_id'])
        folders=list((OUT/f'runs_{role}').glob('*'))+list((OUT/f'matched_{role}').glob('*'))
        for folder in folders:
            for path in folder.glob('*_trials.parquet'):
                f=pd.read_parquet(path);events=pd.read_parquet(path.with_name(path.name.replace('_trials','_events')));assert len(f)==30
                for _,trial in f.iterrows():
                    case=next(x for x in con['cases'] if x['case_id']==trial.case_id);jobs=task[task.case_id==trial.case_id].sort_values('job_id').reset_index(drop=True);n=len(jobs);H=case['horizon_s'];lookup={name:i for i,name in enumerate(jobs.job_id)}
                    g=events[events.seed==trial.seed].sort_values('action_index');assert list(g.action_index)==list(range(len(g)));C=np.full(n,H,float);done=np.zeros(n,bool);attempt=np.zeros(n,bool);levels=np.full(n,-1,int);t=0.;cost=0.;zone=0;reviews=0;over=0.;idle=0.;censored=0;travel=0.;occupation=0.
                    for _,r in g.iterrows():
                        assert bool(r.valid);close(r.time_before,t);close(r.cost_before,cost);assert r.zone_before==zone
                        levels[(levels<0)&(jobs.release_s.to_numpy()<=t+1e-9)]=0;assert np.array_equal(json.loads(r.available_levels),levels)
                        visible=json.loads(r.visible_summary)
                        for q,z in zip(levels,visible):assert len(z)==0 if q<0 else len(z) in [2*(q+1),3*(q+1),6*(q+1),8*(q+1)]
                        typ=r.action;i=lookup[r.job_id] if r.job_id else None
                        if typ in ['execute','review']:assert jobs.release_s.iloc[i]<=t+1e-9 and not attempt[i]
                        if typ=='execute':
                            preds=[lookup[p] for p in str(jobs.predecessors.iloc[i]).split('|') if p];assert all(done[p] for p in preds);b=r.reservation;assert b>=.2-1e-9 and np.isfinite(b)
                            D=float(np.linalg.norm(zones[zone]-zones[int(jobs.zone_id.iloc[i][1:])]))
                            s=t+D+.5;assert s+b<=H+1e-9;fee=2+.1*b+.2*D;assert cost+fee<=case['cost_budget']+1e-9
                            source=assignments.loc[(trial.case_id,trial.seed,r.job_id)];assert r.executed_source_unit==source.unit_id;assert index.loc[source.unit_id,'split']==role;close(r.source_duration_s,source.duration_s)
                            p=trial.alpha*source.duration_s+trial.beta;cs=s+p>H+1e-9;close(r.service_start,s);assert bool(r.censored)==cs
                            observed=min(p,H-s);oo=max(observed-b,0);ii=0 if cs else max(b-p,0);close(r.overrun,oo);close(r.reserved_idle,ii);over+=oo;idle+=ii;attempt[i]=True;travel+=D+.5
                            if cs:t=H;censored+=1
                            else:C[i]=s+p;done[i]=True;t=s+max(p,b)
                            occupation+=t-s;zone=int(jobs.zone_id.iloc[i][1:]);cost+=fee;close(r.time_after,t);close(r.completion_time,C[i]);close(r.source_reference_disclosed_at,t)
                        elif typ=='review':
                            assert levels[i]<2 and reviews<case['observation_limit'];assert t+1<=H+1e-9 and cost+1<=case['cost_budget']+1e-9;t+=1;cost+=1;reviews+=1;levels[i]+=1;close(r.return_time,t)
                        elif typ=='wait':assert r.wait_s>0 and t+r.wait_s<=H+1e-9;t+=r.wait_s
                        elif typ=='stop':pass
                        else:raise AssertionError(typ)
                        close(r.time_after,t);close(r.cost_after,cost);assert r.zone_after==zone
                    w=jobs.priority_weight.to_numpy();W=w.sum();close(trial.weighted_completion_rate,w@done/W);close(trial.weighted_on_time_rate,w@(done&(C<=jobs.due_s.to_numpy()+1e-9))/W);close(trial.weighted_tardiness_s,w@np.maximum(C-jobs.due_s.to_numpy(),0));close(trial.cost,cost);close(trial.observations,reviews);close(trial.elapsed_s,t);close(trial.observed_overrun_s,over);close(trial.reserved_idle_s,idle);close(trial.censored_units,censored);close(trial.travel_changeover_s,travel);close(trial.equipment_occupation_s,occupation);close(trial.actions,len(g));assert len(g)<=200 and trial.invalid_actions==0 and bool(trial.valid_protocol);trial_count+=1;total_events+=len(g)
            report.append(dict(role=role,method=folder.name,batches=len(list(folder.glob('*_trials.parquet'))),passed=True))
        print('audited role',role,'cumulative trials',trial_count,flush=True)
    data={role:pd.read_parquet(OUT/f'prefix_units_{role}.parquet') for role in ['train','validation','test']};envs={role:set(df.environment_id) for role,df in data.items()};assert len(envs['train'])==16 and len(envs['validation'])==4 and len(envs['test'])==4
    assert not(envs['train']&envs['validation'] or envs['train']&envs['test'] or envs['validation']&envs['test']);assert sum(len(x) for x in data.values())==343
    for df in data.values():
        for q in LEVELS:assert (df[f'last{q:g}']<=q+1e-10).all()
        assert (df['n0.2']<=df['n0.6']).all() and (df['n0.6']<=df['n1']).all()
    frozen=read(OUT/'policy_freeze.json');assert all(sha(ROOT/p)==h for p,h in frozen['files'].items());old=[]
    for rel in ['第一问/results/frozen_manifest.json','第一问/升级研究/results/v2_frozen_manifest.json','第一问/第三轮/results/frozen_manifest.json','第二问/完成研究/results/final_freeze.json']:
        m=read(ROOT/rel);assert all(sha(ROOT/p)==h for p,h in m['files'].items());old.append(dict(manifest=rel,unchanged=True,files=len(m['files'])))
    assert trial_count==27000 and all(r['batches']==15 for r in report)
    save(OUT/'final_integrity_audit.json',dict(passed=True,trials=trial_count,events=total_events,methods=30,trials_per_method_per_role=450,roles=['validation','self-defined held-out test'],mappings=5,cases=3,invalid_actions=0,independent_event_accounting=True,source_assignments_shared=True,all_official_metrics_checked=True,environment_split_disjoint=True,all_eligible_units_used=True,raw_prefix_endpoints_respected=True,frozen_policy_unchanged=True,prior_questions=old,details=report,seconds=time.perf_counter()-tic))
    env={n:metadata.version(n) for n in ['numpy','pandas','scipy','scikit-learn','pyarrow','matplotlib']};env.update(python=platform.python_version(),platform=platform.platform(),ortools='9.15.6755',workers=4,solver='single-thread CP-SAT; deterministic search budget 0.05; native C rollouts',native_compiler='LLVM clang MinGW target; D:/mingw64 sysroot')
    save(BASE/'environment.json',env);print('INTEGRITY PASSED',trial_count,total_events,flush=True)
if __name__=='__main__':main()
