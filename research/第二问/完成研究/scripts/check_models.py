from value_common import *
errors=[];checks=[]
for fold in ['0','1','2','final']:
    f=pd.read_parquet(OUT/('final_training_pairs_oof.parquet' if fold=='final' else f'outer{fold}_training_pairs.parquet')).iloc[::173].head(80).copy()
    for name in ['ridge','gam','tree','history']:
        model=read(OUT/f'model_{fold}_{name}.json');arr=pack(model);pred,sd,ood=predict_value(f,model)
        for row,(ix,r) in enumerate(f.iterrows()):
            x=np.ascontiguousarray([r[f'f{j}'] for j in range(14)],float);o=np.zeros(3);backend().correction_predict(arr,x,o)
            err=max(abs(o[0]*model['yscale']-pred[row]),abs(o[1]*model['yscale']-sd[row]));assert err<1e-8 and bool(o[2])==bool(ood[row]);errors.append(err)
        checks.append(dict(fold=fold,model=name,rows=len(f)))
save(OUT/'model_export_verification.json',dict(passed=True,cases=checks,max_discrepancy=max(errors),cross_language_rows=len(errors)))
print('model exports passed',len(errors),max(errors),flush=True)
