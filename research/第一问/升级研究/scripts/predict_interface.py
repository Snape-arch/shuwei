"""Available-history-only probability interface for Q2 research.

It does not implement query scheduling or promise physical 95% coverage.
AI-assisted implementation: OpenAI Codex, 2026-11-20.
"""
from types import SimpleNamespace
import copy,json
import numpy as np
import pandas as pd
from v2_data import OUT,METRIC_SCALES,old,save_json
from v2_models import (Forecast,linear_filter,feature_sequence,linear_transition,
    apply_gamma_head,apply_mixture,stop_variance,return_head,moments)
from v2_experiments import calibration_arrays

class HistoryPredictor:
    def __init__(self,source,method='Damped6_Student4_cal'):
        self.source=source
        self.bundle=json.loads((OUT/'fit_bundle.json').read_text(encoding='utf-8'))
        self.specs=json.loads((OUT/'final_model_specs.json').read_text(encoding='utf-8'))
        self.calibration=json.loads((OUT/'calibration_parameters.json').read_text(encoding='utf-8'))
        if source not in METRIC_SCALES:raise ValueError('Source must be legally available metadata, not inferred from hidden IDs.')
        self.method=method

    def predict(self,capture_times,positions_source,quality_bad,available_times,now_s,horizon_s):
        """Use only payloads with capture<=now and actual arrival<=now.

        Missing observations are represented by unavailable rows, never by zeros.
        The whole visible prefix is replayed for clarity; native filtering is fast.
        A late returned payload is updated at capture time, then propagated forward.
        Callers must provide true availability times from their experiment protocol.
        """
        capture=np.asarray(capture_times,float);available=np.asarray(available_times,float)
        if not np.isfinite([now_s,horizon_s]).all():raise ValueError('Current time and horizon must be finite.')
        if capture.ndim!=1 or available.shape!=capture.shape:raise ValueError('Time arrays must be aligned.')
        mask=(capture<=now_s)&(available<=now_s)
        # Validate/use payloads only after masking, so hidden future NaNs/values do
        # not affect current inference. Metadata timestamps do not reveal positions.
        t=np.ascontiguousarray(capture[mask]);z=np.asarray(positions_source,float)[mask];bad=np.ascontiguousarray(np.asarray(quality_bad,np.int32)[mask])
        if not len(t):raise ValueError('No observations have actually arrived.')
        if z.shape!=(len(t),3) or bad.shape!=(len(t),):raise ValueError('Provide one representative 3D point per time, for one hand; select keypoint 0 before calling.')
        if not np.isin(bad,[0,1]).all():raise ValueError('Visible quality flags must be known binary flags.')
        if horizon_s<0 or not np.isfinite(z).all() or np.any(np.diff(t)<=0):raise ValueError('Visible observations must be finite and time ordered.')
        if np.any(available[mask]<capture[mask]):raise ValueError('An observation cannot arrive before its capture time.')
        first=z[0].copy();scale=self.bundle['scales'][self.source];metric=METRIC_SCALES[self.source]
        rr=SimpleNamespace(t=t,z=np.ascontiguousarray((z-first)/scale),bad=bad,gap=np.zeros(len(t),np.int32),
            dataset=self.source,scale=scale,episode_uuid='available_history_only')
        delta=float(now_s+horizon_s-t[-1]);factor=scale/metric
        frame=pd.DataFrame(dict(dataset=[self.source],model_fit_scale=[scale],actual_lead_s=[delta],horizon_s=[max(delta,1e-12)],
            target_x=[0.],target_y=[0.],target_z=[0.]))
        def base(label,quality=False):
            p=self.bundle['linear'][label][self.source];o=linear_filter(rr,p,p['model'],p['gamma'],quality)
            F,Q=linear_transition(np.array([delta]),p['model'],p['gamma'],p['q']);means=o[-1,:9].reshape(3,3)
            mean=(F[0,0]@means)*factor;P=o[-1,9:18].reshape(3,3)
            var=(F[0,0]@P@F[0,0]+Q[0,0,0]+p['r'])*factor**2
            features=feature_sequence(rr,o,self.bundle['speed_thresholds'][self.source])[-1:]
            post=np.c_[o[-1:,:9]*factor,o[-1:,9:18]*factor**2]
            return Forecast(frame.copy(),mean[None,None,:],var*np.eye(3)[None,None,:,:],np.ones((1,1)),features,post),o
        method=self.method
        student=method=='Damped6_Student4_cal';calibrated=method.endswith('_cal')
        name='Damped6' if student else method.removesuffix('_cal')
        spec=self.specs.get(name)
        if spec is None:raise ValueError('Unsupported probabilistic family: '+method)
        if spec['kind']=='linear':
            label='CV6' if spec['reference']=='CV_R' else spec['reference'];fc,o=base(label,spec['reference']=='CV_R')
        else:
            damped,o=base('Damped6')
            if spec['kind']=='gamma':fc=apply_gamma_head(damped,spec['head'],self.bundle['linear']['Damped6'])
            elif spec['kind']=='mixture':cv,_=base('CV6');fc=apply_mixture(cv,damped,spec['head'])
            elif spec['kind']=='stop':fc=stop_variance(damped)
            elif spec['kind']=='return':fc=return_head(damped,self.bundle['linear']['Damped6'],spec['slow'],spec['fast'])
            else:raise ValueError('Point-only AR/holding models have no native probability distribution.')
        if student:fc.df=4.
        mu,cov=moments(fc)
        temperature=1.;q90=6.251388631170325;q95=7.814727903251179
        if calibrated:
            key='Damped6_Student4' if student else name
            tt,qq90,qq95=calibration_arrays(fc,self.calibration[key]);temperature=float(tt[0]);q90=float(qq90[0]);q95=float(qq95[0])
        component_means=mu[:,None,:]+np.sqrt(temperature)*(fc.means-mu[:,None,:])
        # Component matrices are Gaussian covariances, or Student scatter matrices.
        component_matrices=temperature*fc.covariances
        posterior_label=spec['reference'] if spec['kind']=='linear' else 'Damped6'
        if posterior_label=='CV_R':posterior_label='CV6'
        posterior_model=self.bundle['linear'][posterior_label][self.source]['model']
        derivative_dimension=1 if posterior_model==0 else (2 if posterior_model<=2 else 3)
        posterior=o[-1,:3*derivative_dimension]*scale;posterior[:3]+=first
        posterior_cov=np.kron(o[-1,9:18].reshape(3,3)[:derivative_dimension,:derivative_dimension],np.eye(3))*scale**2
        return dict(method=method,source=self.source,now_s=float(now_s),target_time_s=float(now_s+horizon_s),
            last_capture_time_s=float(t[-1]),effective_prediction_lead_s=delta,visible_observations=len(t),
            mean_source=(mu[0]*metric+first).tolist(),covariance_source=(temperature*cov[0]*metric**2).tolist(),
            weights=fc.weights[0].tolist(),component_means_source=(component_means[0]*metric+first).tolist(),
            component_matrices_source=(component_matrices[0]*metric**2).tolist(),component_matrix_kind='Student_scatter' if student else 'Gaussian_covariance',
            Student_df=4 if student else None,
            region_shape_source=(temperature*cov[0]*metric**2).tolist(),region90_threshold=q90/temperature,region95_threshold=q95/temperature,
            posterior_state_mean_at_last_capture_source=posterior.tolist(),
            posterior_state_covariance_at_last_capture_source=posterior_cov.tolist(),
            posterior_state_role='base filtering state; mixtures are represented separately by forecast components',
            calibration_horizon_within_studied_range=bool(.2<=delta<=2),
            distribution_target='future recorded keypoint reference, not independent physical truth',
            coverage_guarantee=False,
            caveat='arbitrary-h calibration interpolation and missing-observation replay require Q2 validation; source metadata must be permitted')

def smoke_check():
    r=old.load_records('validation')[0];cut=min(30,len(r.t)-2);now=float(r.t[cut]);pos=r.z*r.scale+r.raw_first
    predictor=HistoryPredictor(r.dataset)
    # Available timestamps restrict future values before validation or normalization.
    a=predictor.predict(r.t,pos,r.bad,r.t,now,.5)
    changed=pos.copy();changed[cut+1:]=np.nan
    b=predictor.predict(r.t,changed,r.bad,r.t,now,.5)
    np.testing.assert_array_equal(a['mean_source'],b['mean_source']);np.testing.assert_array_equal(a['covariance_source'],b['covariance_source'])
    # The latest captured sample deliberately arrives late; it cannot enter now.
    avail=r.t.copy();avail[cut]=now+1
    c=predictor.predict(r.t,pos,r.bad,avail,now,.5)
    assert c['visible_observations']==a['visible_observations']-1
    try:predictor.predict(r.t,np.repeat(pos[:,None,:],21,axis=1),r.bad,r.t,now,.5)
    except ValueError:pass
    else:raise AssertionError('A full skeleton must not silently enter a single-point predictor.')
    save_json(OUT/'prediction_interface_verification.json',dict(passed=True,future_payload_nan_mutation_invariant=True,
        delayed_observation_not_used_before_arrival=True,wrong_target_shape_rejected=True,coverage_guarantee_claimed=False,example=a))
    print('Available-history interface checks passed.')

if __name__=='__main__':smoke_check()
