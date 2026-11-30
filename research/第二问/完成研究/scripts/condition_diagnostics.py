"""Near-zero/high-impact and visible-quality diagnostics, no parameter updates."""
from value_common import *
from run_completion import banks
chosen=read(OUT/'candidate_selection.json')['corrected'];rows=[]
datasets=[('training_cv',pd.read_parquet(OUT/'final_training_pairs_oof.parquet'))]
held=pd.read_parquet(OUT/'heldout_diagnostic_pairs.parquet');datasets += [(r,g.copy()) for r,g in held.groupby('role')]
for role,f in datasets:
    configs=[(int(k),g.copy()) for k,g in f.groupby('fold')] if role=='training_cv' else [(None,f.copy())]
    for fold,g in configs:
        if fold is None:bb=build_banks(old.load_records(role,allow_test=role=='test'),bundle())
        else:bb=banks(fold)
        lookup={w.id:w for bank in bb.values() for w in bank};cfg=FIRST if fold is None else FIRST['outer_configs'][str(fold)];scale=cfg['training_rms']**2;g['f7']=g.dp_gap/scale
        model=read(OUT/f'model_{fold if fold is not None else "final"}_{chosen["family"]}.json');pred,sd,ood=predict_value(g,model);true=g.paired_gap.to_numpy();base=g.dp_gap.to_numpy();corrected=base+chosen['rho']*pred;action=corrected>1e-12;fallback=ood|(np.abs(corrected)<=chosen['kappa']*chosen['rho']*sd);action[fallback]=base[fallback]>1e-12
        g['base_estimate']=base;g['corrected_estimate']=corrected;g['base_action']=base>1e-12;g['corrected_action']=action;g['impact']=np.where(np.abs(true)>.01*scale,'high_impact','near_zero');g['last_return_bad']=0;smap={tag(s):s for s in PRO['scenarios']}
        for key,ix in g.groupby(['window_id','scenario','history']).groups.items():
            wid,scenario,history=key;o=replay(lookup[wid],smap[scenario],fold,kind={'none':0,'uniform':1,'risk':5}[history]);g.loc[ix,'last_return_bad']=[int(o[int(k),6]) for k in g.loc[ix,'k']]
        for category in ['impact','scenario','cohort','last_return_bad','dataset','environment_id']:
            for condition,h in g.groupby(category):
                ww=label_weights(h);target=h.paired_gap.to_numpy()
                for method in ['base','corrected']:
                    estimate=h[method+'_estimate'].to_numpy();a=h[method+'_action'].to_numpy();rows.append(dict(role=role,fold=-1 if fold is None else fold,category=category,condition=str(condition),estimate=method,rows=len(h),windows=int(h.window_id.nunique()),environments=int(h.environment_id.nunique()),MAE=float(ww@np.abs(estimate-target)),sign_accuracy=float(ww@(a==(target>1e-12))),paired_regret=float(ww@(np.abs(target)*(a!=(target>1e-12)))),mean_abs_paired_gain=float(ww@np.abs(target))))
    print('condition diagnostics',role,flush=True)
pd.DataFrame(rows).to_csv(OUT/'action_gap_condition_diagnostics.csv',index=False,encoding='utf-8-sig')
