"""Metrics and effect sizes after evaluation, no action or parameter changes."""
from value_common import *
f=pd.read_parquet(OUT/'evaluation_windows.parquet');f.loc[f.method.isin(['none','uniform','raw_threshold','cal_threshold']),'action_flips']=0
f.to_parquet(OUT/'evaluation_windows.parquet',index=False);sm=summarize(f,['role','scenario','cohort','method']);sm.to_csv(OUT/'evaluation_summary.csv',index=False,encoding='utf-8-sig')
primary=f[(f.scenario=='L1_B2_D0.1')&(f.cohort=='qualified')];env=summarize(primary,['role','environment_id','method']);env.to_csv(OUT/'environment_summary.csv',index=False,encoding='utf-8-sig');summarize(primary,['role','dataset','method']).to_csv(OUT/'source_summary.csv',index=False,encoding='utf-8-sig')
paired=[];rng=np.random.default_rng(PRO['seed'])
for role in ['calibration','validation','test']:
    g=env[env.role==role].pivot(index='environment_id',columns='method',values='mse')
    for base in ['uniform','cov_dp','risk_dp']:
        for method in ['corrected','iteration','final']:
            a=g[method].to_numpy();b=g[base].to_numpy();ix=rng.integers(0,len(g),(20000,len(g)));boot=100*(1-a[ix].mean(axis=1)/b[ix].mean(axis=1));paired.append(dict(role=role,method=method,base=base,gain_percent=float(100*(1-a.mean()/b.mean())),wins=int((a<b).sum()),environments=len(g),lo=float(np.quantile(boot,.025)),hi=float(np.quantile(boot,.975))))
pd.DataFrame(paired).to_csv(OUT/'paired_effects.csv',index=False,encoding='utf-8-sig')
cost=pd.read_parquet(OUT/'cost_windows.parquet');rows=[]
for key,g in cost.groupby(['role','lambda_factor']):
    ww=weights(g);d=dict(role=key[0],lambda_factor=float(key[1]),mse=float(ww@g.mse),mde=float(ww@g.mde),requests=float(ww@g.requests))
    for mult in PRO['tolerance_training_RMS_factors']:d[f'exceed_{mult:g}']=float(ww@g[f'exceed_{mult:g}'])
    rows.append(d)
ct=pd.DataFrame(rows);ct.to_csv(OUT/'cost_summary.csv',index=False,encoding='utf-8-sig');spec=read(OUT/'final_policy.json');tol=[]
for mult,policy in spec['tolerance_policies'].items():
    for role in ['calibration','validation','test']:
        d=ct[(ct.role==role)&(ct.lambda_factor==policy['lambda_factor'])].iloc[0]
        tol.append(dict(role=role,tolerance_factor=float(mult),delta=policy['delta_final_normalized'],lambda_factor=policy['lambda_factor'],training_feasible=policy['training_constraint_feasible'],requests=float(d.requests),exceedance=float(d[f'exceed_{float(mult):g}']),observed_constraint_met=bool(d[f'exceed_{float(mult):g}']<=.05)))
pd.DataFrame(tol).to_csv(OUT/'tolerance_policy_summary.csv',index=False,encoding='utf-8-sig')
runtime=pd.read_csv(OUT/'runtime_samples.csv');rt=runtime.groupby('method').ms_per_window.agg(['median',lambda x:x.quantile(.95)]);rt.columns=['median_ms','p95_ms'];rt.to_csv(OUT/'runtime_summary.csv',encoding='utf-8-sig')
# Worst paired failures and gains are retained, not only favorable examples.
p=primary[primary.role.isin(['validation','test'])].pivot_table(index=['role','window_id','dataset','environment_id','episode_uuid','hand'],columns='method',values='mse').reset_index();p['corrected_minus_risk']=p.corrected-p.risk_dp;p.sort_values('corrected_minus_risk').to_csv(OUT/'paired_window_failures.csv',index=False,encoding='utf-8-sig')
print('postprocessing complete',flush=True)
