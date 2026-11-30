from policy_v3 import *
def effects(frame,role):
    keys=['case_id','alpha','beta','seed']+(['fold'] if 'fold' in frame else []);base=frame[frame.method=='v2_adaptive'].set_index(keys).weighted_on_time_rate;rows=[];rng=np.random.default_rng(2201122)
    for method,g in frame.groupby('method'):
        z=g.set_index(keys).weighted_on_time_rate-base;z=z.dropna().reset_index(name='gain');blocks=z.groupby('seed').gain.mean().to_numpy();boot=blocks[rng.integers(0,len(blocks),(10000,len(blocks)))].mean(axis=1);lo,hi=np.quantile(boot,[.025,.975]);rows.append(dict(role=role,method=method,n=len(g),rate=g.weighted_on_time_rate.mean(),gain=z.gain.mean(),ci_low=lo,ci_high=hi,positive_fraction=float((boot>0).mean()),work=g.action_scenarios.mean(),policy_ms=g.policy_ms.mean(),wall_policy_ms=g.wall_policy_ms.mean() if 'wall_policy_ms' in g else np.nan,completion=g.weighted_completion_rate.mean(),tardiness=g.weighted_tardiness_s.mean(),cost=g.cost.mean(),bottom20=float(g.weighted_on_time_rate.nsmallest(max(1,int(.2*len(g)))).mean()),n_seed_blocks=len(blocks)))
    return pd.DataFrame(rows).sort_values('rate',ascending=False)
def main():
    frames={'validation':pd.read_parquet(RES/'trials_validation.parquet'),'confirmation':pd.read_parquet(RES/'trials_confirmation.parquet'),'transfer':pd.read_csv(RES/'environment_transfer_trials.csv')};summaries=[]
    if (RES/'trials_precision.parquet').exists():frames['precision']=pd.read_parquet(RES/'trials_precision.parquet')
    for role,f in frames.items():
        e=effects(f,role);e.to_csv(RES/f'summary_{role}.csv',index=False,encoding='utf-8-sig');summaries.append(e)
        by=f.groupby(['method','case_id','alpha','beta']).agg(rate=('weighted_on_time_rate','mean'),work=('action_scenarios','mean')).reset_index();by.to_csv(RES/f'contexts_{role}.csv',index=False,encoding='utf-8-sig')
    s=pd.concat(summaries);s.to_csv(RES/'paired_effects_all.csv',index=False,encoding='utf-8-sig');frames['transfer'].groupby(['method','fold']).weighted_on_time_rate.mean().unstack().to_csv(RES/'transfer_folds.csv',encoding='utf-8-sig')
    ablations=[]
    for role,f in frames.items():
        if 'adaptive_clean' not in set(f.method):continue
        z=f[f.method!='v2_adaptive'].copy();z.loc[z.method=='adaptive_clean','method']='v2_adaptive';q=effects(z,role);q['reference']='adaptive_clean';ablations.append(q)
    pd.concat(ablations).to_csv(RES/'effects_vs_clean.csv',index=False,encoding='utf-8-sig')
    diagnostics=[]
    for role in ['validation','confirmation']:
        for method in ['base64','adaptive_clean','v2_adaptive','feedback_adaptive','feedback_point_s1','feedback_moments','feedback_naive','certified64','dual_certified']:
            paths=list((RES/f'runs_{role}'/method).glob('*_events.parquet'))
            if not paths:continue
            e=pd.concat([pd.read_parquet(q) for q in paths],ignore_index=True);diagnostics.append(dict(role=role,method=method,events=len(e),mean_evaluated_scenarios=e.mc_scenarios.mean(),certificate_fraction=e.confidence_certified.fillna(False).mean() if 'confidence_certified' in e else np.nan,natural_feedback_decisions=e.feedback_beliefs.notna().sum() if 'feedback_beliefs' in e else 0))
    pd.DataFrame(diagnostics).to_csv(RES/'sampling_diagnostics.csv',index=False,encoding='utf-8-sig')
    f=frames['validation'];clean=f[f.method=='adaptive_clean'].sort_values(['case_id','alpha','beta','seed']);old=f[f.method=='v2_adaptive'].sort_values(['case_id','alpha','beta','seed']);save(RES/'clean_baseline_equivalence.json',dict(validation_primary_identical=bool(np.array_equal(clean.weighted_on_time_rate.to_numpy(),old.weighted_on_time_rate.to_numpy())),max_difference=float(np.max(np.abs(clean.weighted_on_time_rate.to_numpy()-old.weighted_on_time_rate.to_numpy())))))
    save(RES/'analysis_notes.json',dict(primary='Unweighted mean over 3 cases x 5 mappings x 30 common assignment seeds; task weights normalized inside each trial',bootstrap='10000 paired seed-block resamples, preserving all cases/mappings and both fixed transfer folds for a sampled seed',interval_scope='Conditional on the existing source pools; 2 transfer folds and 6 seeds do not establish population-wide environment coverage',confirmation_selection='Frozen before inspecting these 30 new assignment seeds; same four already inspected test environments',timing='Use wall_policy_ms in confirmation for end-to-end policy time including Bayesian update. Earlier validation policy_ms excludes the update overhead and is core planning time only.',terminal_mse='Training crossfit prediction improvement is not automatically a scheduling improvement'))
    print(s[s.method.isin(['feedback_adaptive','v2_adaptive','base64','adaptive_clean','feedback_point_s1','feedback_naive','feedback_moments','base128','affine_calibrated'])][['role','method','rate','gain','ci_low','ci_high','work','wall_policy_ms']].to_string(index=False))
if __name__=='__main__':main()
