"""Cross-artifact and causal checks after the final experiments."""
import json
import numpy as np
import pandas as pd
from v3_common import ROOT,OUT,load_raw,save_json,sha
from final_predictor import FinalPredictor
from v3_heads import calibration_arrays


def main():
    frozen=json.loads((OUT/'frozen_manifest.json').read_text(encoding='utf-8'))
    checks={p:sha(ROOT/p)==h for p,h in frozen['files'].items()};assert all(checks.values())
    key=['dataset','episode_uuid','hand','origin_row','target_row','horizon_s']
    comparisons=0
    for role in ['nested_CV','validation','reused_test']:
        d=pd.read_parquet(OUT/f'{role}_predictions.parquet');base=d[d.method=='P0'].set_index(key).sort_index()
        for name,g in d.groupby('method'):
            g=g.set_index(key).sort_index();assert g.index.equals(base.index)
            if name!='M1_mean':np.testing.assert_array_equal(g[['prediction_x','prediction_y','prediction_z']],base[['prediction_x','prediction_y','prediction_z']])
            assert np.isfinite(g[['nll','distance_normalized','radius95']].to_numpy()).all();comparisons+=1
    count=0;replay=[]
    val=load_raw('validation');cal=json.loads((OUT/'final_calibrators.json').read_text(encoding='utf-8'))['P0']
    frame=pd.read_parquet(OUT/'validation_base.parquet')
    for source in ['EgoDemo','EgoPro','EgoStandard']:
        r=next(x for x in val if x.dataset==source);pos=r.z*r.scale+r.raw_first
        row=frame[(frame.episode_uuid==r.episode_uuid)&(frame.hand==r.hand)&(frame.horizon_s==.5)].iloc[3]
        i=int(row.origin_row);now=float(r.t[i]);lead=float(row.actual_lead_s);pred=FinalPredictor(source)
        a=pred.predict(r.t,pos,r.bad,r.t,now,lead)
        bpos=pos.copy();bpos[i+1:]=np.nan;b=pred.predict(r.t,bpos,r.bad,r.t,now,lead)
        np.testing.assert_array_equal(a['mean_source'],b['mean_source']);np.testing.assert_array_equal(a['covariance_source'],b['covariance_source'])
        expected=row[['base_mean_x','base_mean_y','base_mean_z']].to_numpy(float)*row.metric_scale+r.raw_first
        np.testing.assert_allclose(a['mean_source'],expected,atol=1e-10,rtol=1e-10)
        np.testing.assert_allclose(a['region_shape_source'],2*row.base_scatter_var*row.metric_scale**2*np.eye(3),atol=1e-10,rtol=1e-10)
        available=r.t.copy();available[i]=now+1;c=pred.predict(r.t,pos,r.bad,available,now,lead)
        assert c['visible_observations']==a['visible_observations']-1
        future_bad=r.bad.copy();future_bad[i+1:]=1-r.bad[i+1:]
        dd=pred.predict(r.t,bpos,future_bad,r.t,now,lead);np.testing.assert_array_equal(a['mean_source'],dd['mean_source'])
        count+=4;replay.append(dict(source=source,origin_row=i,checks=4))
    paths=pd.read_parquet(OUT/'path_by_origin.parquet');assert (paths.checkpoints==10).all()
    assert (paths.joint_path95>=paths.joint_point95).all()
    assert np.all(paths.path_radius_mean>=paths.point_radius_mean)
    save_json(OUT/'final_verification.json',dict(passed=True,frozen_inputs_unchanged=checks,
        same_cohort_method_comparisons=comparisons,fixed_P_family_means_equal=True,
        final_interface_causal_replay_checks=count,interface_replay=replay,
        path_checkpoint_count=10,path_expansion_monotone=True,
        old_test_explicitly_reused=True,independent_test_confirmation=False))
    print('Final verification passed:',comparisons,'cohort comparisons and',count,'interface checks.')


if __name__=='__main__':main()
