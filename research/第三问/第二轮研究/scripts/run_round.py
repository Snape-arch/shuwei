from policy_v2 import *
from concurrent.futures import ProcessPoolExecutor,as_completed
import hashlib,pickle,datetime
P=read(ROUND/'实验协议_v2.json');RESULT=ROUND/'results';MODELS={};BANK=None;ROLE=None;CAL=None
def init(role):
    global MODELS,BANK,ROLE,CAL
    ROLE=role;split='test' if role=='new_seed_audit' else role;BANK=units(split)
    MODELS={k:pickle.load((OUT/n).open('rb')) for k,n in [('selected','duration_selected.pkl'),('prior','duration_family.pkl')]}
    if (RESULT/'calibrator.pkl').exists():
        from calibration import Calibrator
        CAL=pickle.load((RESULT/'calibrator.pkl').open('rb'))
    backend()
def one(spec,case,seed,alpha,beta):
    model=MODELS['prior' if spec.get('prior') else 'selected'];split='test' if ROLE=='new_seed_audit' else ROLE
    w=Trial(case,split,seed,alpha,beta,model,BANK);p=RoundPolicy(w.J,w.jobs.family_id,w.case,model,spec,CAL);ms=[]
    while not w.terminal:
        action,di=p.act(w.view(),alpha,beta);ms.append(di['policy_ms']);w.step(action,di)
    r=dict(case_id=case,split=split,role=ROLE,seed=int(seed),alpha=alpha,beta=beta,method=spec['label'],**w.metrics(),policy_ms=sum(ms),decision_ms_max=max(ms),action_scenarios=p.work,branch_solves=p.branch_solves)
    logs=[dict(case_id=case,seed=int(seed),alpha=alpha,beta=beta,method=spec['label'],action_index=k,**log) for k,log in enumerate(w.logs)]
    return r,logs
def batch(task):
    spec,case,a,b,seeds=task;folder=RESULT/f'runs_{ROLE}'/spec['label'];folder.mkdir(parents=True,exist_ok=True);tag=f'{case}_a{a:g}_b{b:g}';rows=[];logs=[]
    for seed in seeds:
        r,ls=one(spec,case,seed,a,b);rows.append(r);logs.extend(ls)
    pd.DataFrame(rows).to_parquet(folder/f'{tag}_trials.parquet',index=False);pd.DataFrame(logs).to_parquet(folder/f'{tag}_events.parquet',index=False,compression='zstd')
    return dict(method=spec['label'],case=case,alpha=a,beta=b,trials=len(rows),rate=float(np.mean([r['weighted_on_time_rate'] for r in rows])),seconds=sum(r['policy_ms'] for r in rows)/1000,invalid=sum(r['invalid_actions'] for r in rows))
def aggregate(role):
    f=pd.concat([pd.read_parquet(p) for p in (RESULT/f'runs_{role}').glob('*/*_trials.parquet')],ignore_index=True)
    f.to_csv(RESULT/f'trials_{role}.csv',index=False,encoding='utf-8-sig');f.to_parquet(RESULT/f'trials_{role}.parquet',index=False)
    return f
def run(role,workers=4):
    if role=='new_seed_audit':
        freeze=read(RESULT/'policy_freeze_v2.json');assert all(sha(ROUND/p)==h for p,h in freeze['files'].items())
    seeds=P['validation_seeds' if role=='validation' else 'new_seed_audit'];tasks=[]
    for spec in P['specs']:
        if role=='new_seed_audit' and spec['label'] not in P.get('new_seed_methods',[s['label'] for s in P['specs']]):continue
        for case in ['S1','S2','S3']:
            for mapping in P['mappings']:
                a,b=mapping['alpha'],mapping['beta'];path=RESULT/f'runs_{role}'/spec['label']/f'{case}_a{a:g}_b{b:g}_trials.parquet'
                if not path.exists():tasks.append((spec,case,a,b,seeds))
    start=time.perf_counter()
    with ProcessPoolExecutor(max_workers=workers,initializer=init,initargs=(role,)) as pool:
        fut={pool.submit(batch,t):t for t in tasks}
        for k,fu in enumerate(as_completed(fut),1):
            row=fu.result();save(RESULT/f'progress_{role}.json',dict(batch=k,total=len(tasks),elapsed=time.perf_counter()-start,last=row));print(json.dumps(dict(batch=k,total=len(tasks),**row)),flush=True)
    f=aggregate(role);expected=len(P.get('new_seed_methods',P['specs'])) if role=='new_seed_audit' else len(P['specs']);assert len(f)==expected*450;assert f.invalid_actions.sum()==0
    print('DONE',role,len(f),flush=True)
def freeze():
    f=aggregate('validation');sm=f.groupby('method').agg(rate=('weighted_on_time_rate','mean'),cost=('cost','mean'),reviews=('observations','mean'),ms=('policy_ms','mean')).sort_values('rate',ascending=False)
    best=sm.rate.max();close=sm[sm.rate>=best-.005].index.tolist();lookup={s['label']:s for s in P['specs']}
    selected=min(close,key=lambda k:(bool(lookup[k].get('review') or lookup[k].get('legacy') or lookup[k].get('legacy_all') or lookup[k].get('naive')),lookup[k]['M'],sm.loc[k,'ms']))
    save(RESULT/'final_policy_v2.json',dict(selected=selected,specification=lookup[selected],validation=sm.reset_index().to_dict('records'),tolerance_absolute=.005,new_seed_status=P['new_seed_status']))
    files=[ROUND/'实验协议_v2.json',RESULT/'final_policy_v2.json',RESULT/'calibrator.pkl']+list((ROUND/'scripts').glob('*.py'))
    save(RESULT/'policy_freeze_v2.json',dict(frozen_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_new_seed_results=True,files={str(p.relative_to(ROUND)):sha(p) for p in files if p.exists()},first_round_files=P['prior_files'],selection_does_not_use_new_seed_results=True))
    print('FROZEN',selected,sm.to_string(),flush=True)
def pilot():
    init('validation')
    for spec in P['specs']:
        if spec.get('calibration') and CAL is None:continue
        r,_=one(spec,'S2',P['validation_seeds'][0],1.,.5);print(spec['label'],r['weighted_on_time_rate'],round(r['policy_ms']),r['observations'],r['invalid_actions'],r['action_scenarios'],flush=True)
def legacy_correction():
    # Correct a pilot implementation mismatch: first-round legacy top-k is 3, new boundary top-k is 2.
    source=(RESULT/'runs_validation/old_screen64').resolve();target=(RESULT/'exploration/legacy_topk2_validation').resolve();workspace=ROUND.parents[1].resolve()
    assert source.is_relative_to(workspace) and target.is_relative_to(workspace)
    if source.exists() and not target.exists():
        target.parent.mkdir(exist_ok=True);__import__('shutil').move(str(source),str(target))
    spec=next(s for s in P['specs'] if s['label']=='old_screen64');tasks=[(spec,c,m['alpha'],m['beta'],P['validation_seeds']) for c in ['S1','S2','S3'] for m in P['mappings']]
    with ProcessPoolExecutor(max_workers=2,initializer=init,initargs=('validation',)) as pool:
        for k,f in enumerate(as_completed([pool.submit(batch,t) for t in tasks]),1):print('legacy topk3 corrected',k,len(tasks),f.result(),flush=True)
    save(RESULT/'legacy_baseline_correction.json',dict(reason='restore first-round top-k=3, previously pilot used common top-k=2',prior_results_retained=str(target.relative_to(ROUND)),new_methods_unchanged=True))
if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['pilot','validation','freeze','new_seed_audit','legacy_correction']);ap.add_argument('--workers',type=int,default=4);a=ap.parse_args()
    if a.stage in ['validation','new_seed_audit']:run(a.stage,a.workers)
    else:globals()[a.stage]()
