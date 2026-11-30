"""Alternating-order timing on identical public states; no model selection or fitting."""
from policy_v2 import *
def main():
    model=pickle.load((OUT/'duration_selected.pkl').open('rb'));bank=units('validation');rows=[]
    for case in ['S1','S2','S3']:
        w=Trial(case,'validation',2026111700,model=model,bank=bank);statepolicy=RoundPolicy(w.J,w.jobs.family_id,w.case,model,dict(label='state_generator',M=64));k=0
        while not w.terminal:
            if k in [0,3,6]:
                v=w.view()
                for rep in range(12):
                    specs=[dict(label='rolling64',M=64),dict(label='adaptive_base',M=64,adaptive=True)]
                    if rep%2:specs.reverse()
                    for spec in specs:
                        p=RoundPolicy(w.J,w.jobs.family_id,w.case,model,spec);tic=time.perf_counter();act,diag=p.act(v);elapsed=(time.perf_counter()-tic)*1000
                        rows.append(dict(case_id=case,stage=k,repetition=rep,method=spec['label'],ms=elapsed,work=p.work,action=str(act)))
            a,d=statepolicy.act(w.view());w.step(a,d);k+=1
    f=pd.DataFrame(rows);f.to_csv(ROUND/'results/paired_timing_benchmark.csv',index=False,encoding='utf-8-sig');s=f.groupby('method')[['ms','work']].mean();save(ROUND/'results/paired_timing_summary.json',dict(states=f.groupby(['case_id','stage']).ngroups,repetitions=12,alternating_order=True,mean=s.reset_index().to_dict('records'),timing_reduction=1-float(s.loc['adaptive_base','ms']/s.loc['rolling64','ms']),work_reduction=1-float(s.loc['adaptive_base','work']/s.loc['rolling64','work'])))
    print(s.to_string(),flush=True)
if __name__=='__main__':main()
