"""Separate unchanged classical comparator; does not enter ongoing 19-policy aggregation."""
from run_round import *
def cpbatch(args):
    case,a,b,seeds=args;spec=dict(label='CP_mean64',M=64,cp=True);rows=[];logs=[]
    for seed in seeds:
        r,l=one(spec,case,seed,a,b);rows.append(r);logs.extend(l)
    folder=RESULT/'benchmark_validation/CP_mean64';folder.mkdir(parents=True,exist_ok=True);tag=f'{case}_a{a:g}_b{b:g}'
    pd.DataFrame(rows).to_parquet(folder/f'{tag}_trials.parquet',index=False);pd.DataFrame(logs).to_parquet(folder/f'{tag}_events.parquet',index=False,compression='zstd');return dict(case=case,alpha=a,beta=b,rate=float(np.mean([r['weighted_on_time_rate'] for r in rows])))
if __name__=='__main__':
    tasks=[(c,m['alpha'],m['beta'],P['validation_seeds']) for c in ['S1','S2','S3'] for m in P['mappings']]
    with ProcessPoolExecutor(max_workers=2,initializer=init,initargs=('validation',)) as pool:
        for k,f in enumerate(as_completed([pool.submit(cpbatch,t) for t in tasks]),1):print(k,len(tasks),f.result(),flush=True)
