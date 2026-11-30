"""Restartable paired experiments, four numerical worker processes, frozen tests."""
import os
os.environ['OMP_NUM_THREADS']='1';os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['MKL_NUM_THREADS']='1'
from q3_policy import *
from concurrent.futures import ProcessPoolExecutor,as_completed
import platform,importlib.metadata as metadata
from datetime import datetime,timezone
PRO=read(BASE/'实验协议_v1.json')
SPECS=[dict(label=n,method=n,M=32,topk=3,margin=.5) for n in PRO['methods']]
SPECS.extend([dict(label='VOI_screen_m0',method='VOI_screen',M=32,topk=3,margin=0.),dict(label='VOI_screen_m1',method='VOI_screen',M=32,topk=3,margin=1.),dict(label='VOI_screen_M16',method='VOI_screen',M=16,topk=3,margin=.5),dict(label='VOI_screen_M64',method='VOI_screen',M=64,topk=3,margin=.5),dict(label='VOI_screen_k1',method='VOI_screen',M=32,topk=1,margin=.5),dict(label='VOI_screen_k5',method='VOI_screen',M=32,topk=5,margin=.5)])
SPECS.append(dict(label='no_state_rolling',method='SAA_rolling',M=32,topk=3,margin=.5))
SPECS.append(dict(label='with_state_rolling',method='SAA_rolling',M=32,topk=3,margin=.5))
_MODELS={};_BANK=None;_SPLIT=None
def init_worker(split):
    global _MODELS,_BANK,_SPLIT
    _SPLIT=split;_BANK=units(split)
    for key,name in [('selected','duration_selected.pkl'),('prior','duration_family.pkl'),('no_state','duration_joint6_no_state.pkl'),('with_state','duration_joint6_s65.pkl')]:
        with (OUT/name).open('rb') as fp:_MODELS[key]=pickle.load(fp)
    backend()
def one(spec,case,seed,alpha,beta,record=True):
    model=_MODELS['prior' if spec['label']=='prior_rolling' else 'no_state' if spec['label']=='no_state_rolling' else 'with_state' if spec['label']=='with_state_rolling' else 'selected'];world=Trial(case,_SPLIT,seed,alpha,beta,model,_BANK);policy=Policy(world.J,world.jobs.family_id,world.case,model,spec['method'],spec['M'],spec['topk'],spec['margin']);ms=[];tic=time.perf_counter()
    while not world.terminal:
        action,d=policy.act(world.view(),alpha,beta);ms.append(d['policy_ms']);world.step(action,d)
    row=dict(case_id=case,split=_SPLIT,seed=int(seed),alpha=alpha,beta=beta,method=spec['label'],**world.metrics(),policy_ms=float(sum(ms)),decision_ms_mean=float(np.mean(ms)),decision_ms_max=float(max(ms)),runtime_s=time.perf_counter()-tic,rollout_candidates=sum(d.get('rollout_candidates',0) for d in policy.diagnostics),review_candidates=sum(d.get('review_candidates',0) for d in policy.diagnostics),review_evaluated=sum(d.get('review_evaluated',0) for d in policy.diagnostics),cp_calls=len(policy.cp_records),cp_optimal=sum(x['status']=='OPTIMAL' for x in policy.cp_records),cp_unknown=sum(x['status']=='UNKNOWN' for x in policy.cp_records))
    logs=[]
    if record:
        for k,d in enumerate(world.logs):logs.append(dict(case_id=case,split=_SPLIT,seed=int(seed),alpha=alpha,beta=beta,method=spec['label'],action_index=k,**d))
    return row,logs
def batch(task):
    spec,case,alpha,beta,seeds=task;folder=OUT/f'runs_{_SPLIT}'/spec['label'];folder.mkdir(parents=True,exist_ok=True);tag=f'{case}_a{alpha:g}_b{beta:g}';rows=[];logs=[]
    for seed in seeds:
        r,l=one(spec,case,seed,alpha,beta);rows.append(r);logs.extend(l)
    f=pd.DataFrame(rows);f.to_parquet(folder/f'{tag}_trials.parquet',index=False);pd.DataFrame(logs).to_parquet(folder/f'{tag}_events.parquet',index=False,compression='zstd');return dict(method=spec['label'],case=case,alpha=alpha,beta=beta,trials=len(f),on_time=float(f.weighted_on_time_rate.mean()),invalid=int(f.invalid_actions.sum()),seconds=float(f.runtime_s.sum()))
def aggregate(split):
    files=list((OUT/f'runs_{split}').glob('*/*_trials.parquet'));f=pd.concat([pd.read_parquet(p) for p in files],ignore_index=True);f.to_csv(OUT/f'scheduling_trials_{split}.csv',index=False,encoding='utf-8-sig');f.to_parquet(OUT/f'scheduling_trials_{split}.parquet',index=False)
    keys=['method','case_id','alpha','beta'];numeric=[x for x in f.select_dtypes(include='number').columns if x not in keys+['seed']];sm=f.groupby(keys)[numeric].mean().reset_index();sm.to_csv(OUT/f'scheduling_summary_{split}.csv',index=False,encoding='utf-8-sig');return f
def pilot():
    init_worker('validation');rows=[]
    for method in ['EDD','CP_mean_rolling','SAA_static','SAA_rolling','VOI_all','VOI_screen']:
        spec=next(x for x in SPECS if x['label']==method)
        for case in ['S1','S2','S3']:
            r,_=one(spec,case,2026111700,1.,.5,False);rows.append(r);print(method,case,round(r['weighted_on_time_rate'],3),round(r['runtime_s'],3),'s',r['invalid_actions'],'invalid',flush=True)
    f=pd.DataFrame(rows);f.to_csv(OUT/'pilot_validation.csv',index=False,encoding='utf-8-sig');assert f.invalid_actions.sum()==0
def source_roster(split,seeds):
    bank=units(split);model=pickle.load((OUT/'duration_selected.pkl').open('rb'));rows=[]
    for case in ['S1','S2','S3']:
        for seed in seeds:
            w=Trial(case,split,seed,model=model,bank=bank)
            for i,r in enumerate(w.private):rows.append(dict(case_id=case,seed=seed,split=split,job_id=w.jobs.job_id.iloc[i],unit_id=r.unit_id,family_id=r.family_id,environment_id=r.environment_id,duration_s=r.duration_s))
    pd.DataFrame(rows).to_csv(OUT/f'source_assignments_{split}.csv',index=False,encoding='utf-8-sig')
def run(split,workers=4):
    assert read(OUT/'protocol_verification.json')['passed'];backend();seeds=PRO['official_validation_seeds'] if split=='validation' else PRO['self_defined_test_seeds']
    if split=='test':
        frozen=read(OUT/'policy_freeze.json');assert all(sha(ROOT/p)==h for p,h in frozen['files'].items())
    source_roster(split,seeds);tasks=[]
    for spec in SPECS:
        for case in ['S1','S2','S3']:
            for mapping in PRO['mappings']:
                a,b=mapping['alpha'],mapping['beta'];path=OUT/f'runs_{split}'/spec['label']/f'{case}_a{a:g}_b{b:g}_trials.parquet'
                if not path.exists():tasks.append((spec,case,a,b,seeds))
    save(OUT/'scheduling_registry.json',dict(specifications=SPECS,role=split,trials_per_method=450,validation_seeds=PRO['official_validation_seeds'],self_defined_test_seeds=PRO['self_defined_test_seeds']))
    tic=time.perf_counter();done=0
    with ProcessPoolExecutor(max_workers=workers,initializer=init_worker,initargs=(split,)) as pool:
        futures={pool.submit(batch,t):t for t in tasks}
        for fu in as_completed(futures):
            result=fu.result();done+=1;save(OUT/f'progress_{split}.json',dict(completed_batches=done,total_new_batches=len(tasks),seconds=time.perf_counter()-tic,last=result));print(json.dumps(dict(batch=done,total=len(tasks),**result),ensure_ascii=False),flush=True)
    f=aggregate(split);expected=len(SPECS)*450;assert len(f)==expected;print(f'FINISHED {split}: {len(f)} trials; invalid={int(f.invalid_actions.sum())}',flush=True)
def freeze():
    f=aggregate('validation');assert f.invalid_actions.sum()==0
    score=f.groupby('method').weighted_on_time_rate.mean().sort_values(ascending=False);best=float(score.iloc[0]);candidates=score[score>=best-.005].index.tolist();runtime=f.groupby('method').policy_ms.mean();preference=['EDD','SPT','weighted_rule','SAA_rolling','prior_rolling','CP_mean_rolling','SAA_static','VOI_screen','VOI_all']
    selected=min(candidates,key=lambda n:(preference.index(n) if n in preference else len(preference),runtime[n]))
    spec=next(x for x in SPECS if x['label']==selected);duration={'with_state_rolling':'joint6_s65','no_state_rolling':'joint6_no_state','prior_rolling':'family'}.get(selected,read(OUT/'duration_selection.json')['selected']);save(OUT/'final_policy.json',dict(selected=selected,specification=spec,duration_model=duration,selection='mean validation weighted on-time rate across 3 cases and 5 mappings; within 0.005 prefer simpler registered policy',validation_scores=score.to_dict(),validation_trials_per_method=450,test_seed_status='self-defined held-out; user authorized; not official final',test_seeds=PRO['self_defined_test_seeds']))
    files=[BASE/'实验协议_v1.json',OUT/'final_policy.json',OUT/'duration_selection.json']+[BASE/'scripts'/n for n in ['q3_data.py','q3_models.py','q3_world.py','q3_planner.py','q3_policy.py','q3_native.c','run_q3.py']]+list(OUT.glob('duration_*.pkl'))
    save(OUT/'policy_freeze.json',dict(frozen_at=datetime.now(timezone.utc).isoformat(),before_test=True,files={str(p.relative_to(ROOT)):sha(p) for p in files},source='validation selection only; no test prefixes or scheduling outcomes used'))
    print('FROZEN',selected,'validation score',score[selected],flush=True)
if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('--stage',choices=['pilot','validation','freeze','test'],required=True);ap.add_argument('--workers',type=int,default=4);args=ap.parse_args()
    if args.stage in ['validation','test']:run(args.stage,args.workers)
    else:globals()[args.stage]()
