"""Fixed-size supplemental precision study, no tuning or repeated stopping."""
import run_v3 as rr
from policy_v3 import *
from concurrent.futures import ProcessPoolExecutor,as_completed
import datetime
def initialize():rr.init('confirmation')
def task(t):
    spec,case,a,b,seeds=t;folder=RES/'runs_precision'/spec['label'];folder.mkdir(parents=True,exist_ok=True);rows=[];logs=[]
    for seed in seeds:
        row,events=rr.one(spec,case,seed,a,b);row['role']='precision';rows.append(row);logs+=events
    tag=f'{case}_a{a:g}_b{b:g}';pd.DataFrame(rows).to_parquet(folder/f'{tag}_trials.parquet',index=False);pd.DataFrame(logs).to_parquet(folder/f'{tag}_events.parquet',index=False,compression='zstd');return dict(method=spec['label'],case=case,alpha=a,beta=b,rate=float(np.mean([r['weighted_on_time_rate'] for r in rows])))
def main():
    p=read(R/'实验协议_v3.json');freeze=read(RES/'freeze_v3.json');assert all(sha(R/x)==h for x,h in freeze['files'].items());dest=RES/'precision_registration.json'
    if not dest.exists():save(dest,dict(registered_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),after_initial_confirmation=True,initial_30_gain=.0050694444444444,reason='Initial 30-seed paired interval includes zero; improve precision with one prespecified fixed-size sample, no model tuning',seeds=list(range(2026112300,2026112420)),methods=['v2_adaptive','adaptive_clean','feedback_adaptive','feedback_point_s1'],selected='feedback_adaptive',fixed_trials=7200,primary_comparison='feedback_adaptive versus v2_adaptive in this separate 120-seed sample',no_optional_stopping=True,source_status=p['new_assignment_status']))
    reg=read(dest);specs=[s for s in p['specs'] if s['label'] in reg['methods']];tasks=[]
    for s in specs:
        for c in ['S1','S2','S3']:
            for m in p['mappings']:
                if not (RES/f'runs_precision/{s["label"]}/{c}_a{m["alpha"]:g}_b{m["beta"]:g}_trials.parquet').exists():tasks.append((s,c,m['alpha'],m['beta'],reg['seeds']))
    with ProcessPoolExecutor(max_workers=4,initializer=initialize) as ex:
        for k,fu in enumerate(as_completed([ex.submit(task,t) for t in tasks]),1):print(k,len(tasks),fu.result(),flush=True)
    f=pd.concat([pd.read_parquet(q) for q in (RES/'runs_precision').glob('*/*_trials.parquet')],ignore_index=True);assert len(f)==reg['fixed_trials'];f.to_parquet(RES/'trials_precision.parquet',index=False);f.to_csv(RES/'trials_precision.csv',index=False,encoding='utf-8-sig');print('PRECISION COMPLETE',len(f),flush=True)
if __name__=='__main__':main()
