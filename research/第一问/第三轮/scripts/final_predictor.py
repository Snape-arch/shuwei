"""Final P0 probability interface, retaining the audited available-history KF.

AI-assisted OpenAI Codex 2026-11-20. Q2 policy remains to be implemented.
"""
import json
import numpy as np
import pandas as pd
from v3_common import OUT
from v3_heads import calibration_arrays
from predict_interface import HistoryPredictor


class FinalPredictor:
    def __init__(self,source):
        self.source=source;self.base=HistoryPredictor(source,method='Damped6')
        self.cal=json.loads((OUT/'final_calibrators.json').read_text(encoding='utf-8'))['P0']
        decision=json.loads((OUT/'final_decision.json').read_text(encoding='utf-8'))
        if decision['final_probability_model']!='P0':raise RuntimeError('This final interface is for the accepted P0 model only.')

    def predict(self,capture_times,positions_source,quality_bad,available_times,now_s,horizon_s):
        d=self.base.predict(capture_times,positions_source,quality_bad,available_times,now_s,horizon_s)
        lead=d['effective_prediction_lead_s']
        f=pd.DataFrame(dict(dataset=[self.source],horizon_s=[max(lead,1e-12)],actual_lead_s=[lead]))
        a={k:float(v[0]) for k,v in calibration_arrays(f,self.cal,nominal=False).items()}
        # Base covariance V is Gaussian record-reference covariance. The final
        # Student4 scatter is temperature*V, actual covariance twice that.
        V=np.asarray(d['covariance_source']);C=2*V
        d.update(method='Final_P0_Damped6_Student4_cal',Student_df=4,
            covariance_source=(a['temperature']*C).tolist(),
            component_matrices_source=[(a['temperature']*V).tolist()],component_matrix_kind='Student_scatter',
            region_shape_source=C.tolist(),region90_threshold=a['q90'],region95_threshold=a['q95'],
            density_temperature=a['temperature'],
            calibration_horizon_within_studied_range=bool(.1<=lead<=2),
            physical_state_dimension=6,quality_R_adaptation=False,
            coverage_guarantee=False,
            caveat='Empirical regions concern noisy recorded references; arbitrary-lead interpolation and intermittent-observation policies require Q2 replay.')
        return d
