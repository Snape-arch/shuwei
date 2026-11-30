from policy_v3 import *
from scipy.optimize import minimize
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from concurrent.futures import ProcessPoolExecutor,as_completed
import q3_world as world_module
from calibration import folds as environment_folds
THRESHOLDS=np.array([2.,4.,6.,8.,12.,16.,24.,32.])
def raw_predictions(model,frame):
    rows=[]
    for _,r in frame.iterrows():
        for level in range(3):
            loc,sd=model.predict_log(r.family_id,level,model.observe(r,level));rows.append(dict(unit_id=r.unit_id,environment_id=r.environment_id,episode_uuid=r.episode_uuid,family_id=r.family_id,level=level,truth=r.duration_s,loc=float(loc),sd=float(sd)))
    return pd.DataFrame(rows)
def loss_weights(frame):
    # Fixed official family mix is approximated equally across P/A/L; environment/record balance within family.
    out=np.zeros(len(frame))
    for fam in FAMILY:
        take=frame.family_id.to_numpy()==fam
        if take.any():out[take]=weights(frame[take])/3
    return out/out.sum()
def brier(frame,a=0.,b=1.):
    pr=cdf(THRESHOLDS[None,:],a+b*frame['loc'].to_numpy()[:,None],b*frame.sd.to_numpy()[:,None]);truth=frame.truth.to_numpy()[:,None]<=THRESHOLDS;return ((pr-truth)**2).mean(axis=1)
def fit_affine(frame):
    w=loss_weights(frame);fun=lambda x:float(w@brier(frame,*x)+.002*(x[0]**2+(x[1]-1)**2));result=minimize(fun,[0.,1.],method='L-BFGS-B',bounds=[(-.6,.6),(.6,1.4)]);return result.x
def duration():
    frame=units('train');envs=sorted(frame.environment_id.unique());raw=[];nested=[]
    # Every model in the inner calibration excludes the outer held-out environment.
    for e in envs:
        tr=frame[frame.environment_id!=e];ev=frame[frame.environment_id==e];m=DurationModel('joint6_no_state').fit(tr);pr=raw_predictions(m,ev);raw.append(pr);inner=[]
        for ee in sorted(tr.environment_id.unique()):
            inner_model=DurationModel('joint6_no_state').fit(tr[tr.environment_id!=ee]);inner.append(raw_predictions(inner_model,tr[tr.environment_id==ee]).query('level==0'))
        ip=pd.concat(inner,ignore_index=True);a,b=fit_affine(ip);pr=pr.copy();pr['brier_raw']=brier(pr);pr['brier_nested']=brier(pr,a,b);pr['calibration_a']=a;pr['calibration_b']=b;nested.append(pr);print('nested duration LOEO',e,'a,b',a,b,flush=True)
    f=pd.concat(raw,ignore_index=True);g=pd.concat(nested,ignore_index=True);f.to_parquet(RES/'duration_loeo_raw.parquet',index=False);g.to_csv(RES/'duration_nested_loeo.csv',index=False,encoding='utf-8-sig')
    q=f[f.level==0];a,b=fit_affine(q);qq=g[g.level==0];w=loss_weights(qq);base=float(w@qq.brier_raw);new=float(w@qq.brier_nested)
    save(RES/'duration_affine.json',dict(a=float(a),b=float(b),trained_on='training-only LOEO predictions, visible 0.2s prefix; coherent affine Gaussian log-duration law',thresholds=THRESHOLDS.tolist(),nested_outer_environments=16,inner_model_never_sees_outer_environment=True,nested_brier_raw=base,nested_brier_calibrated=new,admitted=bool(new<base),task_correlation='Official independent with-replacement source sampling; no common task latent added'))
    print('DURATION COMPLETE',a,b,base,new,flush=True)
def teacher_task(arg):
    fold,case,seed,a,b,groups=arg;frame=units('train');tr=frame[frame.environment_id.map(groups)!=fold];bank=frame[frame.environment_id.map(groups)==fold];model=DurationModel('joint6_no_state').fit(tr)
    world_module._POOLS.clear()
    for fam in FAMILY:
        eligible=set(bank[bank.family_id==fam].unit_id);world_module._POOLS[('train',fam)]=[u for u in world_module._SOURCE_INDEX.unit_id if u in eligible]
    w=Trial(case,'train',seed,a,b,model,bank);teacher=Policy3(w.J,w.jobs.family_id,w.case,model,dict(label='training_teacher',M=128,policies=[0,1,3,5]));rows=[];W=w.J[:,2].sum()
    while not w.terminal:
        v=w.view();probe=Policy3(w.J,w.jobs.family_id,w.case,model,dict(label='baseline_continuation',M=64,policies=[0]));d,p=probe.samples(v,a,b,64);out=probe.evaluate3(v,[('continue',None,0.)],d,p,a,b,depth=0);x=out[0,0,0,4:24];base=float(out[0,0,:,0].mean()/W)
        row=dict(fold=fold,case_id=case,seed=seed,alpha=a,beta=b,time=v.time,baseline_value=base);row.update({f'x{k}':float(v) for k,v in enumerate(x)});rows.append(row)
        act,di=teacher.act(v,a,b);w.step(act,di)
    target=w.metrics()['weighted_on_time_rate']
    for row in rows:row['final_teacher_rate']=target;row['residual']=target-row['baseline_value']
    return rows
def terminal():
    frame=units('train');groups=environment_folds(frame);P=read(R/'实验协议_v3.json');tasks=[(fold,c,seed,m['alpha'],m['beta'],groups) for fold in range(2) for c in ['S1','S2','S3'] for m in P['mappings'] for seed in [2026110900,2026110901]];rows=[]
    with ProcessPoolExecutor(max_workers=4) as pool:
        for k,fu in enumerate(as_completed([pool.submit(teacher_task,t) for t in tasks]),1):rows+=fu.result();print('terminal labels',k,len(tasks),len(rows),flush=True)
    f=pd.DataFrame(rows);X=f[[f'x{k}' for k in range(NF)]].to_numpy();y=f.residual.to_numpy();allfit=[]
    for ridge in [.3,3.,30.,300.]:
        pred=np.empty(len(f))
        for fold in range(2):
            tr=f.fold.to_numpy()!=fold;ev=~tr;model=make_pipeline(StandardScaler(),Ridge(alpha=ridge)).fit(X[tr],y[tr]);pred[ev]=model.predict(X[ev])
        allfit.append((float(np.mean((pred-y)**2)),ridge,pred))
    mse,ridge,pred=min(allfit,key=lambda x:x[0]);model=make_pipeline(StandardScaler(),Ridge(alpha=ridge)).fit(X,y)
    with (RES/'terminal_value.pkl').open('wb') as fp:pickle.dump(model,fp)
    f['fold_out_prediction']=pred;f.to_parquet(RES/'terminal_training_states.parquet',index=False);save(RES/'terminal_fit.json',dict(labels=len(f),environment_groups=groups,ridge=ridge,fold_out_mse=mse,zero_mse=float(np.mean(y*y)),admitted=bool(mse<float(np.mean(y*y))),teacher='M128 portfolio [0,1,3,5], fitted duration model excludes all evaluation-pool environments',training_labels_only=True,target='actual complete causal teacher return minus model-based expected baseline continuation return'))
    print('TERMINAL COMPLETE',len(f),ridge,mse,float(np.mean(y*y)),flush=True)
if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['duration','terminal']);a=ap.parse_args();globals()[a.stage]()
