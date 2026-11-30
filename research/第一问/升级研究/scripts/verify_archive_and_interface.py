"""Independent saved-metric recomputation and available-prefix replay checks."""
import json
import numpy as np
import pandas as pd
from v2_data import ROOT,Q1,OUT,old,save_json
from predict_interface import HistoryPredictor

def main():
    differences=[];scores={}
    for role in ['train','validation','test']:
        d=pd.read_parquet(Q1/'results'/f'{role}_predictions.parquet')
        subset=d[d.method.isin(['B0','M0_KF','M1_R','D0_damped_KF'])]
        means=subset.groupby(['method','horizon_s','environment_id','episode_uuid','hand']).distance_normalized.mean()
        byrecord=means.groupby(['method','horizon_s','environment_id','episode_uuid']).mean()
        byenv=byrecord.groupby(['method','horizon_s','environment_id']).mean()
        result=byenv.groupby(['method','horizon_s']).mean().rename('recomputed')
        original=pd.read_csv(Q1/'results'/f'{role}_overall.csv').set_index(['method','horizon_s']).distance_normalized
        delta=(result-original.reindex(result.index)).abs();differences.extend(delta.tolist());assert delta.max()<1e-11
        j=result.reset_index();j=j[j.horizon_s.isin([.2,.5,1])].groupby('method').recomputed.mean()
        scores[role]=j.to_dict()
    # Recompute selected archived point errors directly against original preserved
    # normalized-source positions. This is a numerical audit, not model selection.
    rng=np.random.default_rng(20261121);direct_checks=0
    for role in ['validation','test']:
        predictions=pd.read_parquet(Q1/'results'/f'{role}_predictions.parquet')
        sample=predictions[predictions.method.isin(['M0_KF','D0_damped_KF'])].sample(24,random_state=20261121)
        records=old.load_records(role,allow_test=(role=='test'));lookup={(r.episode_uuid,r.hand):r for r in records}
        for row in sample.itertuples(index=False):
            r=lookup[(row.episode_uuid,row.hand)];target=r.z[row.target_row]*r.scale+r.raw_first
            pred=np.array([row.prediction_x_source,row.prediction_y_source,row.prediction_z_source])
            np.testing.assert_allclose(np.linalg.norm(pred-target),row.distance_source,atol=1e-11);direct_checks+=1
    test=scores['test'];r_gain=(test['M0_KF']-test['M1_R'])/test['M0_KF']*100;d_gain=(test['B0']-test['D0_damped_KF'])/test['B0']*100
    save_json(OUT/'v1_metrics_recomputed.json',dict(passed=True,max_macro_difference=max(differences),source_coordinate_error_checks=direct_checks,
        J=scores,test_R_gain_percent=r_gain,test_Damped_gain_vs_hold_percent=d_gain,changes_to_v1=False))
    # Mean replay matches frozen v2 validation windows for all supported core types.
    predictions=pd.read_parquet(OUT/'validation_predictions.parquet');records=old.load_records('validation');chosen={}
    for r in records:chosen.setdefault(r.dataset,r)
    checks=0;maxdiff=0.
    for source,r in chosen.items():
        w=r.windows[(r.windows.horizon_s==.2)&r.windows.target_reference_candidate].iloc[0]
        i=int(w.origin_row);h=float(w.actual_lead_s);positions=r.z*r.scale+r.raw_first
        for method in ['Damped6_Student4_cal','Conditional_cal','Mix_history_cal','CV_R_cal','CA9_cal','RW3_cal']:
            predictor=HistoryPredictor(source,method);answer=predictor.predict(r.t,positions,r.bad,r.t,float(r.t[i]),h)
            row=predictions[(predictions.method==method)&(predictions.episode_uuid==r.episode_uuid)&(predictions.hand==r.hand)&(predictions.origin_row==i)&(predictions.horizon_s==.2)].iloc[0]
            expected=row[['prediction_x','prediction_y','prediction_z']].to_numpy(float)*old.SCALES[source]+r.raw_first
            error=float(np.max(np.abs(expected-answer['mean_source'])));maxdiff=max(maxdiff,error)
            np.testing.assert_allclose(expected,answer['mean_source'],atol=2e-9)
            P=np.asarray(answer['posterior_state_covariance_at_last_capture_source']);assert np.linalg.eigvalsh(P).min()>-1e-10
            checks+=1
    save_json(OUT/'interface_replay_verification.json',dict(passed=True,mean_replay_checks=checks,max_mean_difference_source_units=maxdiff,
        calibrated_region_matching_scope='API arbitrary-lead interpolation differs from nominal-h benchmark lookup; mean equality checked',
        new_independent_test_confirmation=False))
    print('v1 independent recomputation and v2 interface replay passed:',direct_checks,'source error checks,',checks,'API cases.')

if __name__=='__main__':main()
