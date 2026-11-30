"""Offline task/segment reporting; these labels never enter prediction."""
import numpy as np
import pandas as pd
from v3_common import ROOT,OUT,BASE,load_raw
from v2_experiments import summary


def main():
    index=pd.read_csv(ROOT/'C题数据处理/processed/record_index_generated.csv')
    segments=pd.read_csv(ROOT/'C题数据处理/processed/offline_labels/semantic_segments_from_raw.csv')
    tasks=[]
    for role in ['validation','reused_test']:
        d=pd.read_parquet(OUT/f'{role}_predictions.parquet');d=d[d.method.isin(['P0','P3_r0.1'])]
        d=d.merge(index[['episode_uuid','task_name']],on='episode_uuid',validate='many_to_one')
        a,_=summary(d,['task_name','method','horizon_s']);a['role']=role;tasks.append(a)
        raw=load_raw('test' if role=='reused_test' else role,allow_test=role=='reused_test');time={r.episode_uuid:r.t for r in raw}
        keys=['episode_uuid','hand','origin_row','target_row','horizon_s'];labels=[]
        for uid,g in d[d.method=='P0'].groupby('episode_uuid'):
            s=segments[segments.episode_uuid==uid]
            for row in g.itertuples(index=False):
                tau=time[uid][row.target_row];match=s[(s.start_s<=tau)&(tau<s.end_s)]
                label=str(match.description.iloc[0]) if len(match)==1 else ('__unlabeled__' if len(match)==0 else '__overlapping_labels__')
                labels.append(dict(zip(keys,[uid,row.hand,row.origin_row,row.target_row,row.horizon_s]),semantic_description=label))
        d=d.merge(pd.DataFrame(labels),on=keys,validate='many_to_one')
        a,_=summary(d,['semantic_description','method','horizon_s']);a.to_csv(OUT/f'{role}_by_semantic_description.csv',index=False,encoding='utf-8-sig')
    pd.concat(tasks,ignore_index=True).to_csv(OUT/'descriptive_task_comparison.csv',index=False,encoding='utf-8-sig')
    table=BASE.parent/'定稿包/表格'
    for f in ['descriptive_task_comparison.csv','validation_by_semantic_description.csv','reused_test_by_semantic_description.csv']:
        (table/f).write_bytes((OUT/f).read_bytes())
    print('Offline task/segment groups ready; not a causal or stage recognition claim.')


if __name__=='__main__':main()
