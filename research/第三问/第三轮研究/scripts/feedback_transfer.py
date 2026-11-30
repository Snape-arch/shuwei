from environment_transfer import *
from register_feedback import fit_prior
def prepare(fold):
    dest=RES/f'cv_fits/fold{fold}.pkl';fit=pickle.load(dest.open('rb'));frame=units('train');tr=frame[frame.environment_id.isin(fit['training_environments'])];rows=[]
    for e in sorted(tr.environment_id.unique()):
        model=DurationModel('joint6_no_state').fit(tr[tr.environment_id!=e]);rows.append(raw_predictions(model,tr[tr.environment_id==e]))
    tau,detail=fit_prior(pd.concat(rows,ignore_index=True));save(RES/f'cv_fits/fold{fold}_feedback_prior.json',dict(tau=tau,training_environments=fit['training_environments']));return fold,tau
def main():
    p=read(R/'实验协议_v3.json');specs=[s for s in p['specs'] if s.get('feedback')];priors=dict(prepare(f) for f in range(2));p['feedback_transfer_registration']=dict(training_only_prior=True,methods=[s['label'] for s in specs],before_confirmation=True);save(R/'实验协议_v3.json',p);tasks=[]
    for fold in range(2):
        for spec in specs:
            if (RES/f'environment_transfer/fold{fold}_{spec["label"]}_trials.parquet').exists():continue
            spec=dict(spec,feedback_prior=priors[fold]);tasks.append((fold,spec))
    with ProcessPoolExecutor(max_workers=4) as ex:
        for k,fu in enumerate(as_completed([ex.submit(evaluate_task,t) for t in tasks]),1):print(k,len(tasks),fu.result(),flush=True)
    f=pd.concat([pd.read_parquet(q) for q in (RES/'environment_transfer').glob('*_trials.parquet')],ignore_index=True);f.to_csv(RES/'environment_transfer_trials.csv',index=False,encoding='utf-8-sig');print('FEEDBACK TRANSFER COMPLETE',len(f))
if __name__=='__main__':main()
