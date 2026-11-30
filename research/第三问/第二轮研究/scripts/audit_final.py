"""Independent reconstruction from public tables, Python source-pool RNG and event logs."""
from policy_v2 import *
import random
RESULT=ROUND/'results'
def close(x,y):assert abs(float(x)-float(y))<1e-6,(x,y)
def main():
    protocol=read(ROUND/'实验协议_v2.json');source=pd.read_csv(META/'source_segment_index.csv');tasks=pd.read_csv(META/'tasks.csv').fillna('');models={key:pickle.load((OUT/name).open('rb')) for key,name in [('selected','duration_selected.pkl'),('prior','duration_family.pkl')]};summaries={};row_lookup={};total=0;events_count=0;details=[]
    for split in ['validation','test']:
        bank=units(split);row_lookup[split]={r.unit_id:r for _,r in bank.iterrows()}
        for name,model in models.items():summaries[(split,name)]={r.unit_id:model.observe(r,2) for _,r in bank.iterrows()}
    for role,split in [('validation','validation'),('new_seed_audit','test')]:
        folders=sorted((RESULT/f'runs_{role}').glob('*'));expected=len(protocol['specs']) if role=='validation' else len(protocol['new_seed_methods']);assert len(folders)==expected
        for folder in folders:
            paths=list(folder.glob('*_trials.parquet'));assert len(paths)==15
            for path in paths:
                trials=pd.read_parquet(path);logs=pd.read_parquet(path.with_name(path.name.replace('_trials','_events')));assert len(trials)==30
                for tr in trials.itertuples(index=False):
                    case=next(c for c in CON['cases'] if c['case_id']==tr.case_id);jobs=tasks[tasks.case_id==tr.case_id].sort_values('job_id').reset_index(drop=True);n=len(jobs);lookup={j:i for i,j in enumerate(jobs.job_id)};H=case['horizon_s'];B=case['cost_budget'];K=case['observation_limit'];rng=random.Random(int(tr.seed));assigned=[]
                    for fam in jobs.family_id:
                        pool=source[(source.eligible==1)&(source.split==split)&(source.family_id==fam)].unit_id.tolist();assigned.append(rng.choice(pool))
                    g=logs[logs.seed==tr.seed].sort_values('action_index');assert list(g.action_index)==list(range(len(g)))
                    C=np.full(n,H,dtype=float);done=np.zeros(n,bool);attempt=np.zeros(n,bool);levels=np.full(n,-1);t=cost=over=idle=travel=occupation=0.;zone=reviews=censored=0;modelname='prior' if tr.method=='prior64' else 'selected';rank=models[modelname].rank
                    for r in g.itertuples(index=False):
                        assert bool(r.valid);close(r.time_before,t);close(r.cost_before,cost);assert r.zone_before==zone;levels[(levels<0)&(jobs.release_s.to_numpy()<=t+1e-9)]=0
                        assert np.array_equal(json.loads(r.available_levels),levels);visible=json.loads(r.visible_summary)
                        for i,q in enumerate(levels):
                            expected=summaries[(split,modelname)][assigned[i]][:rank*(int(q)+1)] if q>=0 else []
                            assert np.allclose(visible[i],expected,rtol=0,atol=1e-9)
                        typ=r.action;i=lookup[r.job_id] if r.job_id else None
                        if typ in ['review','execute']:assert jobs.release_s.iloc[i]<=t+1e-9 and not attempt[i]
                        if typ=='execute':
                            predecessors=[lookup[p] for p in str(jobs.predecessors.iloc[i]).split('|') if p];assert all(done[p] for p in predecessors);b=r.reservation;assert np.isfinite(b) and b>=.2-1e-9
                            d=np.linalg.norm(ZONES[zone]-ZONES[int(jobs.zone_id.iloc[i][1:])]);s=t+d+.5;fee=2+.1*b+.2*d;assert s+b<=H+1e-9 and cost+fee<=B+1e-9
                            uid=assigned[i];truth=row_lookup[split][uid].duration_s;assert r.executed_source_unit==uid;close(r.source_duration_s,truth);p=tr.alpha*truth+tr.beta;cs=s+p>H+1e-9;close(r.service_start,s);assert bool(r.censored)==cs
                            observed=min(p,H-s);oo=max(observed-b,0);ii=0 if cs else max(b-p,0);close(r.overrun,oo);close(r.reserved_idle,ii);over+=oo;idle+=ii;attempt[i]=True;travel+=d+.5
                            if cs:t=H;censored+=1
                            else:C[i]=s+p;done[i]=True;t=s+max(p,b)
                            occupation+=t-s;cost+=fee;zone=int(jobs.zone_id.iloc[i][1:]);close(r.completion_time,C[i]);close(r.source_reference_disclosed_at,t)
                        elif typ=='review':
                            assert levels[i]<2 and reviews<K and t+1<=H+1e-9 and cost+1<=B+1e-9;t+=1;cost+=1;reviews+=1;levels[i]+=1;close(r.return_time,t)
                        elif typ=='wait':assert r.wait_s>0 and t+r.wait_s<=H+1e-9;t+=r.wait_s
                        elif typ=='stop':pass
                        else:raise AssertionError(typ)
                        close(r.time_after,t);close(r.cost_after,cost);assert r.zone_after==zone
                    w=jobs.priority_weight.to_numpy();W=w.sum();expected=dict(weighted_on_time_rate=w@(done&(C<=jobs.due_s.to_numpy()+1e-9))/W,weighted_completion_rate=w@done/W,weighted_tardiness_s=w@np.maximum(C-jobs.due_s.to_numpy(),0),cost=cost,observations=reviews,elapsed_s=t,observed_overrun_s=over,reserved_idle_s=idle,censored_units=censored,travel_changeover_s=travel,equipment_occupation_s=occupation,actions=len(g))
                    for k,x in expected.items():close(getattr(tr,k),x)
                    assert tr.invalid_actions==0 and bool(tr.valid_protocol) and len(g)<=200;total+=1;events_count+=len(g)
            details.append(dict(role=role,method=folder.name,trials=450,passed=True));print('audited',role,folder.name,flush=True)
    assert total==(len(protocol['specs'])+len(protocol['new_seed_methods']))*450;assert all(sha(ROOT/p)==h for p,h in protocol['prior_files'].items())
    freeze=read(RESULT/'policy_freeze_v2.json');assert all(sha(ROUND/p)==h for p,h in freeze['files'].items())
    pairs=pd.read_parquet(RESULT/'calibration_training_pairs.parquet');groups=read(RESULT/'calibration_environment_folds.json')['environment_fold'];assert all(groups[e]==k for e,k in zip(pairs.source_environment,pairs.fold))
    save(RESULT/'final_integrity_audit_v2.json',dict(passed=True,trials=total,events=events_count,validation_policies=len(protocol['specs']),supplemental_policies=len(protocol['new_seed_methods']),trials_per_policy_per_role=450,all_common_metrics_reconstructed=True,all_visible_prefix_summaries_checked_against_legal_level=True,source_rng_reconstructed_from_official_pool_order=True,invalid_actions=0,training_only_calibration=True,calibration_pairs=len(pairs),first_round_files_unchanged=True,second_round_freeze_unchanged=True,new_seed_status=protocol['new_seed_status'],details=details))
    print('AUDIT COMPLETE',total,events_count,flush=True)
if __name__=='__main__':main()
