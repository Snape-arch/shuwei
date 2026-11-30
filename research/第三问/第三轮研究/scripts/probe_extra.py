from run_v3 import *
def probe_task(task):
    spec=task;rows=[]
    for case in ['S1','S2','S3']:
        for m in P['mappings']:
            for seed in P['screen_seeds']:
                r,_=one(spec,case,seed,m['alpha'],m['beta']);rows.append(r)
    return rows
if __name__=='__main__':
    specs=[s for s in P['specs'] if s.get('deep') or s.get('family_shrink') or 'eta' in s];rows=[]
    with ProcessPoolExecutor(max_workers=4,initializer=init,initargs=('validation',)) as pool:
        for fu in as_completed([pool.submit(probe_task,s) for s in specs]):
            data=fu.result();rows+=data;print(data[0]['method'],np.mean([r['weighted_on_time_rate'] for r in data]),np.mean([r['policy_ms'] for r in data]),flush=True)
    pd.DataFrame(rows).to_csv(RES/'extra_development_probe.csv',index=False,encoding='utf-8-sig')
