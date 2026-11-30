"""Paired seed-block statistics and complete common-metric summaries."""
from q3_data import *
import pickle
CORE=['EDD','SPT','weighted_rule','CP_mean_rolling','SAA_static','SAA_rolling','random_review','fixed_review','variance_review','criticality_review','VOI_all','VOI_screen','prior_rolling','reserve_mean','reserve_q90','no_state_rolling','with_state_rolling']
def load():
    return pd.concat([pd.read_csv(OUT/f'{kind}_{role}.csv').assign(role=role) for role in ['validation','test'] for kind in ['scheduling_trials','matched_trials']],ignore_index=True)
def main():
    f=load();metrics=['weighted_on_time_rate','weighted_completion_rate','weighted_tardiness_s','cost','observations','elapsed_s','observed_overrun_s','reserved_idle_s','censored_units','invalid_actions','policy_ms','rollout_candidates','review_evaluated']
    sm=f.groupby(['role','method'])[metrics].agg(['mean','std']);sm.columns=['_'.join(x) for x in sm.columns];sm.reset_index().to_csv(OUT/'overall_method_summary.csv',index=False,encoding='utf-8-sig')
    nominal=f[(f.alpha==1)&(f.beta==.5)];nm=nominal.groupby(['role','method','case_id'])[metrics].mean().reset_index();nm['nominal_service_threshold_0p50']=nm.weighted_on_time_rate>=.5;nm.to_csv(OUT/'nominal_case_summary.csv',index=False,encoding='utf-8-sig')
    pairs=[];rng=np.random.default_rng(20261121)
    for role,rolef in f.groupby('role'):
        for base in ['SAA_rolling','SAA_rolling_M64','VOI_all','VOI_all_M64','CP_mean_rolling']:
            for method in rolef.method.unique():
                a=rolef[rolef.method==method];b=rolef[rolef.method==base];joined=a.merge(b,on=['case_id','seed','alpha','beta'],suffixes=('_new','_base'));joined['difference']=joined.weighted_on_time_rate_new-joined.weighted_on_time_rate_base
                groups=[('all',joined)]+[(c,g) for c,g in joined.groupby('case_id')]
                for case,g in groups:
                    block=g.groupby('seed').difference.mean().to_numpy();boot=block[rng.integers(0,len(block),size=(4000,len(block)))].mean(axis=1);pairs.append(dict(role=role,method=method,base=base,case_id=case,seed_blocks=len(block),paired_trials=len(g),mean_difference=float(block.mean()),lo=float(np.quantile(boot,.025)),hi=float(np.quantile(boot,.975)),seed_win_fraction=float((block>0).mean())))
    pd.DataFrame(pairs).to_csv(OUT/'paired_seed_block_effects.csv',index=False,encoding='utf-8-sig')
    # Pointwise primary plots retain all five mappings, not merely nominal data.
    ff=f.groupby(['role','method','case_id','alpha','beta'])[metrics].mean().reset_index();ff.to_csv(OUT/'all_mapping_summary.csv',index=False,encoding='utf-8-sig')
    duration=pd.concat([pd.read_csv(OUT/'duration_summary_selection.csv'),pd.read_csv(OUT/'duration_summary_test.csv')],ignore_index=True);duration.to_csv(OUT/'duration_summary_all.csv',index=False,encoding='utf-8-sig')
    pc=pd.read_parquet(OUT/'prefix_units_train.parquet');pc.groupby('family_id').agg(units=('unit_id','count'),environments=('environment_id','nunique'),records=('episode_uuid','nunique'),mean_duration=('duration_s','mean'),median_duration=('duration_s','median'),max_duration=('duration_s','max')).to_csv(OUT/'training_family_support.csv',encoding='utf-8-sig')
    final=read(OUT/'final_policy.json');chosen=final['selected'];selected=f[f.method==chosen];selected.to_csv(OUT/'selected_policy_trials.csv',index=False,encoding='utf-8-sig')
    modelpath={'with_state_rolling':'duration_joint6_s65.pkl','no_state_rolling':'duration_joint6_no_state.pkl','prior_rolling':'duration_family.pkl'}.get(chosen,'duration_selected.pkl')
    model=pickle.load((OUT/modelpath).open('rb'));portable=dict(model=model.name,rank=model.rank,with_damped_state=model.with_state,prefix_levels=LEVELS,feature_names=FEATURES,minimum_source_duration=1.2,transforms=[dict(center=c.tolist(),scale=s.tolist(),pca_center=p.mean_.tolist(),components=p.components_.tolist(),latent_scale=ps.tolist()) for c,s,p,ps in model.transforms],families={fam:dict(mean=m.tolist(),covariance=C.tolist()) for fam,(m,C) in model.params.items()},original_pickle_sha256=sha(OUT/modelpath))
    save(OUT/'duration_frozen_portable.json',portable)
    print('summaries completed:',len(f),'trials;',chosen,flush=True)
if __name__=='__main__':main()
