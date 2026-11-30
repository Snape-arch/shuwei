from environment_transfer import *
if __name__=='__main__':
    p=read(R/'实验协议_v3.json');spec=dict(label='adaptive_clean',M=64,policies=[0],empirical=True)
    if not any(s['label']==spec['label'] for s in p['specs']):p['specs'].append(spec)
    p['clean_ablation_registration']=dict(before_confirmation=True,purpose='Isolate natural-feedback adaptation from surviving-candidate implementation correction',method=spec['label']);save(R/'实验协议_v3.json',p)
    with ProcessPoolExecutor(max_workers=2) as ex:
        for x in ex.map(evaluate_task,[(0,spec),(1,spec)]):print(x,flush=True)
    f=pd.concat([pd.read_parquet(q) for q in (RES/'environment_transfer').glob('*_trials.parquet')],ignore_index=True);f.to_csv(RES/'environment_transfer_trials.csv',index=False,encoding='utf-8-sig')
