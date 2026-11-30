"""Post-freeze conservative-region sensitivity. No test-informed tuning.

The rule is fixed as the maximum of four calibration-environment quantiles,
using only reserved calibration labels. Development was prompted by coverage
failure already seen in the reused test, so this is explicitly exploratory.
It changes regions, never the frozen predictor/density or primary selection.
"""
import json
import numpy as np
import pandas as pd
from v2_data import OUT,save_json,window_weights,weighted_quantile
from v2_experiments import summary

def main():
    cal=pd.read_parquet(OUT/'calibration_predictions.parquet');models=['Damped6_Student4_cal','Conditional_cal']
    rules={};rows=[]
    for method in models:
        rules[method]={}
        for h in [.2,.5,1.,2.]:
            g=cal[(cal.method==method)&(cal.horizon_s==h)];byenv=[]
            for env,e in g.groupby('environment_id'):
                w=window_weights(e)
                byenv.append(dict(environment_id=env,q90=weighted_quantile(e.mahalanobis2_raw,w,.9),q95=weighted_quantile(e.mahalanobis2_raw,w,.95),windows=len(e)))
            rules[method][str(h)]=dict(q90=max(x['q90'] for x in byenv),q95=max(x['q95'] for x in byenv),calibration_environment_quantiles=byenv)
    for role in ['validation','reused_test']:
        d=pd.read_parquet(OUT/f'{role}_predictions.parquet')
        data=[]
        for method in models:
            g=d[d.method==method].copy();g['region_variant']='original';data.append(g)
            e=g.copy();e['region_variant']='calibration_environment_envelope'
            q90=np.array([rules[method][str(h)]['q90'] for h in e.horizon_s]);q95=np.array([rules[method][str(h)]['q95'] for h in e.horizon_s])
            shape_factor=e.radius95.to_numpy()/np.sqrt(e.region95_threshold_raw.to_numpy())
            e['covered90']=(e.mahalanobis2_raw.to_numpy()<=q90).astype(float);e['covered95']=(e.mahalanobis2_raw.to_numpy()<=q95).astype(float)
            e['radius90']=shape_factor*np.sqrt(q90);e['radius95']=shape_factor*np.sqrt(q95)
            e['region90_threshold_raw']=q90;e['region95_threshold_raw']=q95;data.append(e)
        frame=pd.concat(data,ignore_index=True);result,_=summary(frame,['method','region_variant','horizon_s']);result['role']=role;rows.append(result)
    output=pd.concat(rows,ignore_index=True);output.to_csv(OUT/'conservative_region_sensitivity.csv',index=False,encoding='utf-8-sig')
    save_json(OUT/'conservative_region_rules.json',dict(rules=rules,mean_and_density_unchanged=True,
        rule_fitted_only_on_calibration=True,posthoc_motivated_by_coverage_failures=True,
        replaces_original_frozen_selection=False,independent_confirmation=False,coverage_guarantee=False))
    print(output[['role','method','region_variant','horizon_s','covered95','radius95']].round(4).to_string(index=False))

if __name__=='__main__':main()
