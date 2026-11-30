"""Sequential matched timing; includes feedback, excludes simulator stepping."""
import run_v3 as rr
from policy_v3 import *
def main():
    rr.init('confirmation');p=read(R/'实验协议_v3.json');names=['v2_adaptive','adaptive_clean','base64','feedback_adaptive','feedback_point_s1'];specs={s['label']:s for s in p['specs']};rows=[]
    for name in names:rr.one(specs[name],'S1',2026112200,1.,.5)
    for repeat in range(3):
        for case in ['S1','S2','S3']:
            for seed in [2026112200,2026112201,2026112202,2026112203]:
                for name in names[repeat:]+names[:repeat]:
                    row,_=rr.one(specs[name],case,seed,1.,.5);rows.append(dict(repeat=repeat,**row))
    f=pd.DataFrame(rows);f.to_csv(RES/'matched_timing_trials.csv',index=False,encoding='utf-8-sig');f.groupby('method').agg(mean_ms=('wall_policy_ms','mean'),median_ms=('wall_policy_ms','median'),p95_ms=('wall_policy_ms',lambda x:float(x.quantile(.95))),mean_work=('action_scenarios','mean')).to_csv(RES/'matched_timing_summary.csv',encoding='utf-8-sig');print(f.groupby('method').wall_policy_ms.mean().to_string())
if __name__=='__main__':main()
