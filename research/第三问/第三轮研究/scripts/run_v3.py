from policy_v3 import *
from concurrent.futures import ProcessPoolExecutor,as_completed
import datetime
P=read(R/'实验协议_v3.json');MODELS={};BANK=None;ROLE=None;VALUE=None
def init(role):
    global MODELS,BANK,ROLE,VALUE
    ROLE=role;BANK=units('test' if role=='confirmation' else 'validation');model=pickle.load((OUT/'duration_selected.pkl').open('rb'));MODELS={'base':model}
    for eta in [.25,.5,.75]:MODELS[f'shrink{eta}']=information_shrink(model,eta)
    if (RES/'family_shrink.json').exists():MODELS['family_shrink']=information_shrink(model,read(RES/'family_shrink.json')['strengths'])
    if (RES/'duration_affine.json').exists():
        d=read(RES/'duration_affine.json');MODELS['calibrated']=affine(model,d['a'],d['b'])
    if (RES/'terminal_value.pkl').exists():VALUE=pickle.load((RES/'terminal_value.pkl').open('rb'))
    native()
def one(spec,case,seed,a,b):
    key='family_shrink' if spec.get('family_shrink') else f'shrink{spec["eta"]}' if 'eta' in spec else 'calibrated' if spec.get('calibrated') else 'base';model=MODELS[key];w=Trial(case,'test' if ROLE=='confirmation' else 'validation',seed,a,b,model,BANK);pol=Policy3(w.J,w.jobs.family_id,w.case,model,spec,VALUE);ms=[]
    wall_ms=0.
    while not w.terminal:
        tic=time.perf_counter();action,d=pol.act(w.view(),a,b);wall_ms+=(time.perf_counter()-tic)*1000;ms.append(d['policy_ms']);w.step(action,d)
    row=dict(role=ROLE,split=w.split,case_id=case,seed=seed,alpha=a,beta=b,method=spec['label'],**w.metrics(),policy_ms=sum(ms),wall_policy_ms=wall_ms,action_scenarios=pol.work,native_operations=pol.native_operations)
    logs=[dict(case_id=case,seed=seed,alpha=a,beta=b,method=spec['label'],action_index=k,**d) for k,d in enumerate(w.logs)]
    return row,logs
def batch(t):
    spec,case,a,b,seeds=t;folder=RES/f'runs_{ROLE}'/spec['label'];folder.mkdir(parents=True,exist_ok=True);tag=f'{case}_a{a:g}_b{b:g}';rows=[];logs=[]
    for seed in seeds:
        x,l=one(spec,case,seed,a,b);rows.append(x);logs+=l
    pd.DataFrame(rows).to_parquet(folder/f'{tag}_trials.parquet',index=False);pd.DataFrame(logs).to_parquet(folder/f'{tag}_events.parquet',index=False,compression='zstd');return dict(method=spec['label'],case=case,a=a,b=b,trials=len(rows),rate=np.mean([r['weighted_on_time_rate'] for r in rows]),seconds=sum(r['policy_ms'] for r in rows)/1000)
def aggregate(role):
    f=pd.concat([pd.read_parquet(p) for p in (RES/f'runs_{role}').glob('*/*_trials.parquet')],ignore_index=True);f.to_parquet(RES/f'trials_{role}.parquet',index=False);f.to_csv(RES/f'trials_{role}.csv',index=False,encoding='utf-8-sig');return f
def run(role):
    p=read(R/'实验协议_v3.json');specs=p['specs'];seeds=p['screen_seeds'] if role=='screen' else p['validation_seeds'] if role=='validation' else p['new_assignment_seeds']
    if role=='confirmation':
        frozen=read(RES/'freeze_v3.json');assert all(sha(R/x)==h for x,h in frozen['files'].items());specs=[s for s in specs if s['label'] in p['confirmation_methods']]
    native();tasks=[]
    for spec in specs:
        for case in ['S1','S2','S3']:
            for m in p['mappings']:
                a,b=m['alpha'],m['beta'];dest=RES/f'runs_{role}'/spec['label']/f'{case}_a{a:g}_b{b:g}_trials.parquet'
                if not dest.exists():tasks.append((spec,case,a,b,seeds))
    tic=time.perf_counter()
    with ProcessPoolExecutor(max_workers=4,initializer=init,initargs=(role,)) as pool:
        for k,fu in enumerate(as_completed([pool.submit(batch,t) for t in tasks]),1):
            x=fu.result();save(RES/f'progress_{role}.json',dict(batch=k,total=len(tasks),seconds=time.perf_counter()-tic,last=x));print(json.dumps(dict(batch=k,total=len(tasks),**x)),flush=True)
    f=aggregate(role);assert len(f)==len(specs)*15*len(seeds);assert f.invalid_actions.sum()==0;print('COMPLETE',role,len(f),flush=True)
def freeze():
    f=aggregate('validation');g=f.groupby('method').agg(rate=('weighted_on_time_rate','mean'),work=('action_scenarios','mean'),ms=('policy_ms','mean'));cv=pd.read_csv(RES/'environment_transfer_trials.csv').groupby('method').weighted_on_time_rate.mean();g['transfer_rate']=cv;g['transfer_gain']=cv-cv['v2_adaptive'];candidates=g[(g.transfer_gain>=-1e-12)&~g.index.str.contains('high_budget')];best=candidates.rate.max();eligible=candidates[candidates.rate>=best-.002];selected=eligible.sort_values(['work','ms']).index[0];p=read(R/'实验协议_v3.json')
    names=['v2_adaptive','base64','adaptive_clean',selected,'feedback_point_s1','feedback_moments','feedback_naive','affine_calibrated','base128','certified64'];p['confirmation_methods']=list(dict.fromkeys(names));p['selection_applied']=dict(environment_transfer_gate='Both folds completed; nonnegative pooled transfer gain vs frozen v2',validation_gate='Within .002 of highest primary among transfer-admitted methods, then minimum action-scenario work',selected=selected,new_assignment_results_seen=False);save(R/'实验协议_v3.json',p);save(RES/'final_policy_v3.json',dict(selected=selected,specification=next(s for s in p['specs'] if s['label']==selected),validation=g.reset_index().to_dict('records'),tolerance_absolute=.002))
    files=[R/'实验协议_v3.json',RES/'final_policy_v3.json']+[R/'scripts'/n for n in ['policy_v3.py','native_extension.inc','native_v3.c','run_v3.py','train_components.py','environment_transfer.py','feedback_transfer.py','register_feedback.py']]+list((R/'build').glob('*.dll'))+[q for q in [RES/'duration_affine.json',RES/'terminal_value.pkl',RES/'feedback_prior.json',RES/'family_shrink.json'] if q.exists()]+list((RES/'cv_fits').glob('*.pkl'))+list((RES/'cv_fits').glob('*_feedback_prior.json'))
    save(RES/'freeze_v3.json',dict(frozen_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_new_assignment_results=True,files={str(q.relative_to(R)):sha(q) for q in files if q.is_file()},previous=p['previous_files']));print('FROZEN',selected,g.to_string(),flush=True)
def verify():
    init('validation')
    m=MODELS['base'];w=Trial('S3','validation',2026111700,model=m,bank=BANK);p=Policy3(w.J,w.jobs.family_id,w.case,m,dict(label='base64',M=64,policies=[0]));old=Policy(w.J,w.jobs.family_id,w.case,m,'SAA_rolling',64);v=w.view();d,pr=p.samples(v,1.,.5,64);values=p.evaluate3(v,p.candidates(v,p.beliefs(v,1.,.5))[0],d,pr,1.,.5);oldvals=old.evaluate(v,p.candidates(v,p.beliefs(v,1.,.5))[0],d,pr,1.,.5);assert np.allclose(values[0,:,:,:4],oldvals,atol=1e-9)
    a1=Policy3(w.J,w.jobs.family_id,w.case,m,dict(label='a',M=64,policies=[0])).act(v)[0];a2=old.act(v)[0];assert a1==a2
    altered=d.copy();altered[:]=77777;before=p.evaluate3(v,[('continue',None,0.)],d,pr,1.,.5,depth=0);after=p.evaluate3(v,[('continue',None,0.)],altered,pr,1.,.5,depth=0);assert np.allclose(before[:,:,:,4:24],after[:,:,:,4:24]);assert all(sha(ROOT/x)==h for x,h in P['previous_files'].items())
    save(RES/'protocol_checks.json',dict(passed=True,native_baseline_equivalence=True,current_features_do_not_read_unexecuted_durations=True,previous_rounds_unchanged=True));print('PROTOCOL PASSED')
if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['verify','screen','validation','freeze','confirmation']);a=ap.parse_args()
    if a.stage in ['verify','freeze']:globals()[a.stage]()
    else:run(a.stage)
