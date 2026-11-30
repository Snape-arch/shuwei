from policy_v3 import *
import datetime
if __name__=='__main__':
    p=read(R/'实验协议_v3.json');existing={s['label'] for s in p['specs']};new=[]
    for eta in [.25,.5,.75]:
        for h in [0,5]:new.append(dict(label=f'info{eta:g}_rule{h}',M=64,policies=[h],eta=eta))
    p['specs'] += [s for s in new if s['label'] not in existing]
    p['information_shrink_registration']=dict(at=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_any_new_assignment_results=True,reason='Reduce weakly transferable prefix influence while preserving a single coherent Gaussian joint law',etas=[.25,.5,.75],rule_ids=[0,5],not_fitted_on_validation_labels=True)
    save(R/'实验协议_v3.json',p)
    frame=units('train');rows=[]
    for e in sorted(frame.environment_id.unique()):
        tr=frame[frame.environment_id!=e];ev=frame[frame.environment_id==e];model=DurationModel('joint6_no_state').fit(tr)
        for eta in [0,.25,.5,.75,1.]:
            mm=information_shrink(model,eta)
            for _,r in ev.iterrows():
                m,s=mm.predict_log(r.family_id,0,mm.observe(r,0));threshold=np.array([2.,4.,6.,8.,12.,16.,24.,32.]);prob=cdf(threshold,m,s);brier=float(((prob-(r.duration_s<=threshold))**2).mean());rows.append(dict(environment_id=e,family_id=r.family_id,unit_id=r.unit_id,eta=eta,brier=brier))
    f=pd.DataFrame(rows);f.to_csv(RES/'information_shrink_loeo.csv',index=False,encoding='utf-8-sig');print('registered',len(p['specs']),'settings; shrinkage LOEO complete',flush=True)
