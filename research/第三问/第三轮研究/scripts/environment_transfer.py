from policy_v3 import *
from train_components import raw_predictions,fit_affine,brier,loss_weights
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from concurrent.futures import ProcessPoolExecutor,as_completed
import q3_world as wm
def pool(bank):
    wm._POOLS.clear()
    for fam in FAMILY:
        ids=set(bank[bank.family_id==fam].unit_id);wm._POOLS[('train',fam)]=[u for u in wm._SOURCE_INDEX.unit_id if u in ids];assert wm._POOLS[('train',fam)]
def fit_fold(fold):
    frame=units('train');groups=read(RES/'terminal_fit.json')['environment_groups'];tr=frame[frame.environment_id.map(groups)!=fold];held=frame[frame.environment_id.map(groups)==fold];model=DurationModel('joint6_no_state').fit(tr);assert not set(tr.environment_id)&set(held.environment_id);inner=[];shrinkrows=[]
    for e in sorted(tr.environment_id.unique()):
        m=DurationModel('joint6_no_state').fit(tr[tr.environment_id!=e]);ev=tr[tr.environment_id==e];inner.append(raw_predictions(m,ev).query('level==0'))
        for eta in [0,.25,.5,.75,1.]:
            z=raw_predictions(information_shrink(m,eta),ev).query('level==0');z['brier']=brier(z);z['eta']=eta;shrinkrows.append(z)
    ip=pd.concat(inner,ignore_index=True);a,b=fit_affine(ip);ss=pd.concat(shrinkrows,ignore_index=True).groupby(['family_id','eta','environment_id']).brier.mean().groupby(['family_id','eta']).mean();strengths={fam:float(ss.loc[fam].idxmin()) for fam in FAMILY};cal=affine(model,a,b);family=information_shrink(model,strengths)
    # All trajectory labels and all fitted parameters stay within these eight training environments.
    pool(tr);rows=[];P=read(R/'实验协议_v3.json')
    for case in ['S1','S2','S3']:
        for mapping in P['mappings']:
            for seed in [2026110700,2026110701]:
                aa,bb=mapping['alpha'],mapping['beta'];w=Trial(case,'train',seed,aa,bb,model,tr);teacher=Policy3(w.J,w.jobs.family_id,w.case,model,dict(label='teacher',M=128,policies=[0,1,3,5]));trial=[]
                while not w.terminal:
                    v=w.view();probe=Policy3(w.J,w.jobs.family_id,w.case,model,dict(label='probe',M=64,policies=[0]));d,p=probe.samples(v,aa,bb,64);out=probe.evaluate3(v,[('continue',None,0.)],d,p,aa,bb,depth=0);x=out[0,0,0,4:24];row={f'x{k}':float(x[k]) for k in range(NF)};row['baseline']=float(out[0,0,:,0].mean()/w.J[:,2].sum());trial.append(row);action,diag=teacher.act(v,aa,bb);w.step(action,diag)
                rate=w.metrics()['weighted_on_time_rate']
                for row in trial:row['target']=rate-row['baseline'];rows.append(row)
    labels=pd.DataFrame(rows);value=make_pipeline(StandardScaler(),Ridge(alpha=300.)).fit(labels[[f'x{k}' for k in range(NF)]],labels.target)
    target=RES/'cv_fits';target.mkdir(exist_ok=True);labels.to_parquet(target/f'fold{fold}_value_training.parquet',index=False)
    data=dict(base=model,calibrated=cal,family_shrink=family,value=value,training_environments=sorted(tr.environment_id.unique()),held_environments=sorted(held.environment_id.unique()),affine=[float(a),float(b)],strengths=strengths)
    for eta in [.25,.5,.75]:data[f'shrink{eta}']=information_shrink(model,eta)
    with (target/f'fold{fold}.pkl').open('wb') as fp:pickle.dump(data,fp)
    print('fold fit complete',fold,len(labels),a,b,strengths,flush=True)
def evaluate_task(t):
    fold,spec=t;fit=pickle.load((RES/f'cv_fits/fold{fold}.pkl').open('rb'));frame=units('train');bank=frame[frame.environment_id.isin(fit['held_environments'])];pool(bank);model=fit['family_shrink' if spec.get('family_shrink') else f'shrink{spec["eta"]}' if 'eta' in spec else 'calibrated' if spec.get('calibrated') else 'base'];P=read(R/'实验协议_v3.json');rows=[];logs=[]
    scaler=fit['value'].steps[0][1]
    if hasattr(scaler,'feature_names_in_'):del scaler.feature_names_in_
    for case in ['S1','S2','S3']:
        for mapping in P['mappings']:
            a,b=mapping['alpha'],mapping['beta']
            for seed in range(2026110600,2026110606):
                w=Trial(case,'train',seed,a,b,model,bank);p=Policy3(w.J,w.jobs.family_id,w.case,model,spec,fit['value']);ms=0.
                while not w.terminal:
                    action,diag=p.act(w.view(),a,b);ms+=diag['policy_ms'];w.step(action,diag)
                rows.append(dict(fold=fold,method=spec['label'],case_id=case,seed=seed,alpha=a,beta=b,policy_ms=ms,action_scenarios=p.work,native_operations=p.native_operations,**w.metrics()))
                logs += [dict(fold=fold,method=spec['label'],case_id=case,seed=seed,alpha=a,beta=b,action_index=k,**log) for k,log in enumerate(w.logs)]
    target=RES/'environment_transfer';target.mkdir(exist_ok=True);tag=f'fold{fold}_{spec["label"]}';pd.DataFrame(rows).to_parquet(target/f'{tag}_trials.parquet',index=False);pd.DataFrame(logs).to_parquet(target/f'{tag}_events.parquet',index=False,compression='zstd');return dict(fold=fold,method=spec['label'],rate=float(np.mean([r['weighted_on_time_rate'] for r in rows])),trials=len(rows))
def main():
    p=read(R/'实验协议_v3.json');names=['v2_adaptive','base64','continuation5_64','affine_calibrated','family_shrink64','family_shrink_rule5','V_L3_s0.5','deep32_half','deep64','cvar10','cvar25']
    p['transfer_methods']=names;p['transfer_registration']=dict(before_transfer_results=True,complete_fit_environment_isolation=True,training_value_labels='Causal teacher trajectories within outer-training pool only; no held-out records or labels in either duration, calibration or terminal value fit',six_seeds_per_case_mapping_per_fold=True,admission='prefer positive validation gain and nonnegative pooled environment-transfer gain; report both folds and uncertainty rather than calling this a new blind environment test');save(R/'实验协议_v3.json',p)
    with ProcessPoolExecutor(max_workers=2) as executor:list(executor.map(fit_fold,range(2)))
    tasks=[(fold,s) for fold in range(2) for s in p['specs'] if s['label'] in names]
    with ProcessPoolExecutor(max_workers=4) as executor:
        for k,fu in enumerate(as_completed([executor.submit(evaluate_task,t) for t in tasks]),1):print('transfer',k,len(tasks),fu.result(),flush=True)
    f=pd.concat([pd.read_parquet(q) for q in (RES/'environment_transfer').glob('*_trials.parquet')],ignore_index=True);f.to_csv(RES/'environment_transfer_trials.csv',index=False,encoding='utf-8-sig');print('ENVIRONMENT TRANSFER COMPLETE',len(f),flush=True)
if __name__=='__main__':main()
