from policy_v2 import *
RESULT=ROUND/'results'
METRICS=['weighted_on_time_rate','weighted_completion_rate','weighted_tardiness_s','cost','observations','elapsed_s','observed_overrun_s','reserved_idle_s','censored_units','invalid_actions','policy_ms','action_scenarios','branch_solves']
def load():return pd.concat([pd.read_parquet(RESULT/f'trials_{role}.parquet') for role in ['validation','new_seed_audit']],ignore_index=True)
def main():
    f=load();rng=np.random.default_rng(29112026);pairs=[]
    sm=f.groupby(['role','method'])[METRICS].agg(['mean','std']);sm.columns=['_'.join(c) for c in sm.columns];sm.reset_index().to_csv(RESULT/'overall_summary.csv',index=False,encoding='utf-8-sig')
    f.groupby(['role','method','case_id','alpha','beta'])[METRICS].mean().reset_index().to_csv(RESULT/'case_mapping_summary.csv',index=False,encoding='utf-8-sig')
    nominal=f[(f.alpha==1)&(f.beta==.5)].groupby(['role','method','case_id'])[METRICS].mean().reset_index();nominal['threshold_0p50_pass']=nominal.weighted_on_time_rate>=.5;nominal.to_csv(RESULT/'nominal_thresholds.csv',index=False,encoding='utf-8-sig')
    selected=read(RESULT/'final_policy_v2.json')['selected']
    for role,g in f.groupby('role'):
        for base in ['rolling64','rolling32','old_screen64','CP_mean64',selected]:
            for method in g.method.unique():
                j=g[g.method==method].merge(g[g.method==base],on=['case_id','seed','alpha','beta'],suffixes=('_new','_base'))
                for case,h in [('all',j)]+list(j.groupby('case_id')):
                    for metric in ['weighted_on_time_rate','cost','policy_ms','action_scenarios']:
                        diff=h[metric+'_new']-h[metric+'_base'];blocks=pd.DataFrame(dict(seed=h.seed,difference=diff)).groupby('seed').difference.mean().to_numpy();boot=blocks[rng.integers(0,len(blocks),size=(5000,len(blocks)))].mean(axis=1)
                        pairs.append(dict(role=role,method=method,base=base,case_id=case,metric=metric,paired_trials=len(h),seed_blocks=len(blocks),difference=float(blocks.mean()),lo=float(np.quantile(boot,.025)),hi=float(np.quantile(boot,.975)),seed_positive_fraction=float((blocks>0).mean())))
    pf=pd.DataFrame(pairs);pf.to_csv(RESULT/'paired_seed_block_effects_v2.csv',index=False,encoding='utf-8-sig')
    # Verify the matched original baseline, not a changed label or changed top-k comparator.
    old=pd.concat([pd.read_csv(OUT/'matched_trials_validation.csv'),pd.read_csv(OUT/'scheduling_trials_validation.csv')],ignore_index=True);new=f[f.role=='validation'];equivalence=[]
    for oldname,newname in [('SAA_rolling_M64','rolling64'),('VOI_screen_M64','old_screen64'),('VOI_all_M64','all_voi64')]:
        j=old[old.method==oldname].merge(new[new.method==newname],on=['case_id','seed','alpha','beta'],suffixes=('_old','_new'))
        differences={metric:float(np.max(np.abs(j[metric+'_old']-j[metric+'_new']))) for metric in ['weighted_on_time_rate','cost','observations']};assert len(j)==450 and max(differences.values())<1e-8
        equivalence.append(dict(old=oldname,new=newname,trials=len(j),maximum_absolute_differences=differences))
    save(RESULT/'first_round_baseline_equivalence.json',dict(passed=True,comparisons=equivalence))
    # Current-root sample sizes and actual bought levels remain visible in event data.
    levelrows=[];stagerows=[]
    for role in ['validation','new_seed_audit']:
        for folder in (RESULT/f'runs_{role}').glob('*'):
            es=pd.concat([pd.read_parquet(p) for p in folder.glob('*_events.parquet')],ignore_index=True)
            paid=es[es.action=='review']
            for level in [1,2]:levelrows.append(dict(role=role,method=folder.name,new_level=level,purchases=int((paid.get('new_level',pd.Series(dtype=float))==level).sum())))
            if 'mc_scenarios' in es:
                for m,c in es.mc_scenarios.dropna().value_counts().items():stagerows.append(dict(role=role,method=folder.name,particles=int(m),decisions=int(c)))
    pd.DataFrame(levelrows).to_csv(RESULT/'review_level_counts.csv',index=False,encoding='utf-8-sig');pd.DataFrame(stagerows).to_csv(RESULT/'adaptive_stage_counts.csv',index=False,encoding='utf-8-sig')
    v=f[f.role=='validation'].groupby('method')[METRICS].mean();t=f[f.role=='new_seed_audit'].groupby('method')[METRICS].mean();mainresult={}
    for role,g in [('validation',v),('new_seed_audit',t)]:
        base=g.loc['rolling64'];pick=g.loc[selected];effect=pf[(pf.role==role)&(pf.method==selected)&(pf.base=='rolling64')&(pf.case_id=='all')&(pf.metric=='weighted_on_time_rate')].iloc[0]
        mainresult[role]=dict(selected_rate=float(pick.weighted_on_time_rate),selected_cost=float(pick.cost),selected_reviews=float(pick.observations),selected_ms=float(pick.policy_ms),baseline64_rate=float(base.weighted_on_time_rate),rate_difference=float(effect.difference),rate_lo=float(effect.lo),rate_hi=float(effect.hi),work_reduction_fraction=float(1-pick.action_scenarios/base.action_scenarios),runtime_reduction_fraction=float(1-pick.policy_ms/base.policy_ms),near_optimal_tolerance_absolute=.005,paired_interval_lower_above_minus_tolerance=bool(effect.lo>=-.005))
    save(RESULT/'conclusion_summary.json',dict(selected=selected,results=mainresult,new_seed_status=read(ROUND/'实验协议_v2.json')['new_seed_status'],trials=len(f),policies=f.method.nunique(),all_nominal_thresholds_passed=bool(nominal.threshold_0p50_pass.all())))
    print(json.dumps(read(RESULT/'conclusion_summary.json')),flush=True)
if __name__=='__main__':main()
