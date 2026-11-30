"""Frozen state-only request policy. No hidden coordinates accepted by act()."""
from types import SimpleNamespace
from value_common import *
class FrozenObservationPolicy:
    def __init__(self):
        self.spec=read(OUT/'final_policy.json');self.model=read(OUT/'final_value_model.json');self.mean=bundle()
        freeze=read(OUT/'final_freeze.json');assert all(sha(ROOT/p)==h for p,h in freeze['files'].items())
    def resolve(self,scenario):
        spec=self.spec
        if spec['guard_active']:
            rule=spec['resource_guard'].get(tag(scenario))
            if rule and rule['use_correction']:return 'risk',6,dict(spec['guard_parameters'],horizon=1.),pack(self.model)
            return ('risk' if rule and rule['base']=='risk_dp' else 'cov'),5,dict(rho=0.,kappa=0.,horizon=1.),None
        return spec['loss'],spec['kind'],spec['parameters'],pack(self.model) if spec['kind']>=6 else None
    def act_from_q1(self,source,q1_result,window_origin_s,checkpoint_times,k,remaining_budget,request_pending,last_bad,scenario):
        """Adapter for FinalPredictor's last-capture posterior in source units.

        Uses posterior covariance, never Student scatter or future density covariance.
        The deployed 9-feature head does not need the exploratory innovation features.
        """
        if self.model.get('nf',9)>9:raise ValueError('this model requires additional causal history summaries')
        scale=METRIC_SCALES[source];x=np.asarray(q1_result['posterior_state_mean_at_last_capture_source'],float)/scale;P=np.asarray(q1_result['posterior_state_covariance_at_last_capture_source'],float)/scale**2
        answer=self.act(source,checkpoint_times,k,x,P[np.ix_([0,3],[0,3])],float(q1_result['last_capture_time_s'])-window_origin_s,remaining_budget,request_pending,last_bad,scenario,0.,0.,0.)
        answer['predicted_position_source']=(np.asarray(answer['predicted_position'])*scale).tolist()
        answer['reference_variance_per_axis_source']=answer['reference_variance_per_axis']*scale**2
        answer['Q1_region_radius_source']=answer['Q1_region_radius']*scale
        answer['replay_calibrated_radius_source']=answer['replay_calibrated_radius']*scale if answer['replay_calibrated_radius'] is not None else None
        return answer
    def act(self,source,checkpoint_times,k,posterior_mean,posterior_covariance,last_capture_time,remaining_budget,request_pending,last_bad,scenario,visible_change,last_NIS,velocity_alignment):
        """All coordinates in locked Q1 evaluation units; times relative to window.

        posterior_mean: [px,py,pz,vx,vy,vz] at last_capture_time.
        posterior_covariance: shared-axis derivative 2x2 [Ppp,Ppv;Ppv,Pvv].
        visible_change,last_NIS,velocity_alignment: causal summaries from known
        prefix / last returned packet, as defined in value_common and engine.
        Public clock/scenario are predeclared. No future positions/quality.
        """
        t=np.ascontiguousarray(checkpoint_times,float);x=np.asarray(posterior_mean,float);P=np.asarray(posterior_covariance,float)
        if not 1<len(t)<=21 or np.any(np.diff(t)<=0) or not np.isfinite(t).all() or abs(t[0])>1e-8:raise ValueError('supported clock starts at 0, strictly increases, and contains 2..21 checkpoints')
        if scenario['B'] not in [1,2,3,4] or not 0<=scenario['d']<=.2 or not .1<=scenario['L']<=2 or abs(t[-1]-scenario['L'])>.1:raise ValueError('outside declared implementation envelope (B<=4, delay<=.2s, window<=2s)')
        if len(t)!=round(scenario['L']/.1)+1:raise ValueError('supported protocol uses 0.1s nominal checkpoint grid')
        if not 0<=k<len(t) or not 0<=remaining_budget<=scenario['B'] or last_bad not in [0,1] or not 0<=last_capture_time<=t[k]+1e-9:raise ValueError('invalid visible state, time or budget')
        if x.shape!=(6,) or P.shape!=(2,2) or not np.isfinite(x).all() or not np.isfinite(P).all() or not np.allclose(P,P.T) or np.linalg.eigvalsh(P).min()<-1e-8:raise ValueError('invalid posterior mean/covariance')
        if not np.isfinite([visible_change,last_NIS,velocity_alignment]).all():raise ValueError('invalid history summaries')
        loss,kind,params,model=self.resolve(scenario);source_params=self.mean['parameters'][source];factor=self.mean['scales'][source]/METRIC_SCALES[source]
        dummy=SimpleNamespace(r=SimpleNamespace(dataset=source),q=source_params['q']*factor**2,noise=source_params['r']*factor**2)
        a,i=settings(dummy,scenario,None,loss,kind,params);state=np.array([*x,P[0,0],P[0,1],P[1,1],last_capture_time,last_bad,visible_change,last_NIS,velocity_alignment,remaining_budget,0 if request_pending else -1],float);o=np.zeros(25)
        backend().action_v2(len(t)-1,t,int(k),state,a,i,np.ascontiguousarray(model if model is not None else [0.],float),o)
        age=max(1e-12,t[k]-last_capture_time);radius=np.sqrt(2*q_at(qarray(qcal_cached(None),source),age)*o[3])
        calfile=OUT/'path_calibration.json';factor=read(calfile)['factors'].get(tag(scenario)+'|final') if calfile.exists() else None
        return dict(request=bool(o[7]),legal=bool(o[17]),predicted_position=o[:3].tolist(),reference_variance_per_axis=float(o[3]),Q_wait=float(o[15]) if o[17] else None,Q_request=float(o[16]) if o[17] else None,DP_gap=float(o[11]),corrected_gap=float(o[18]),correction_spread=float(o[19]),outside_training_support=bool(o[20]),remaining_budget_after_action=int(o[9]),Q1_region_radius=float(radius),replay_calibrated_radius=float(radius*np.sqrt(factor)) if factor else None,coverage_guarantee=False,resource_rule=self.spec['resource_guard'].get(tag(scenario),{'base':'cov_dp','use_correction':False}))

if __name__=='__main__':
    policy=FrozenObservationPolicy();source='EgoDemo';result=policy.act(source,[0,.1,.2,.3,.4,.5,.6,.7,.8,.9,1.],1,[0,0,0,1,0,0],[[.001,0],[0,1]],0,2,False,0,{'L':1,'B':2,'d':.1},0,0,1)
    print(json.dumps(result,ensure_ascii=False,indent=2))
