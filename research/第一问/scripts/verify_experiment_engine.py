"""Independent 6x6 reference, causal suffix and window checks. AI-assisted 2026-11-20."""
from types import SimpleNamespace
import json
import numpy as np
from scipy.integrate import quad
from q1_common import BASE, load_records, run_kf, transition_arrays, save_json

def reference(r,params,s):
    n=len(r.t);o=np.empty((n,14));x=np.zeros(6);P=np.eye(6);acc=0
    H=np.c_[np.eye(3),np.zeros((3,3))];I=np.eye(6)
    for i in range(n):
        if i==0 or r.gap[i]:
            x=np.r_[r.z[i],np.zeros(3)];P=np.diag([params['r']]*3+[params['vvar']]*3);acc=0
            o[i]=np.r_[x,P[0,0],P[0,3],P[3,3],np.nan,params['q'],params['r'],np.nan,acc]
            continue
        dt=r.t[i]-r.t[i-1];prev_v=x[3:].copy()
        qe=params['q']*(1+s.get('gain',0)*np.clip(acc/params['ascale'],0,10))
        A,E,qpp,qpv,qvv=transition_arrays(dt,s.get('gamma',0),qe)
        F=np.block([[np.eye(3),A*np.eye(3)],[np.zeros((3,3)),E*np.eye(3)]])
        Q=np.block([[qpp*np.eye(3),qpv*np.eye(3)],[qpv*np.eye(3),qvv*np.eye(3)]])
        xp=F@x;Pp=F@P@F.T+Q
        rr=params['r']*(params['lambda'] if s.get('quality') and r.bad[i] else 1)
        nu=r.z[i]-H@xp;S=H@Pp@H.T+rr*np.eye(3)
        nis=float(nu@np.linalg.solve(S,nu));nll=.5*(nis+np.linalg.slogdet(S)[1]+3*np.log(2*np.pi))
        if s.get('drop') and r.bad[i]:x=xp;P=Pp
        else:
            weight=min(1,np.sqrt(s.get('tau',1e30)/max(nis,1e-12)));rr/=weight
            S=H@Pp@H.T+rr*np.eye(3);K=np.linalg.solve(S,H@Pp).T
            x=xp+K@nu;M=I-K@H;P=M@Pp@M.T+K@(rr*np.eye(3))@K.T
        alpha=1-np.exp(-dt/.2);acc=(1-alpha)*acc+alpha*np.linalg.norm((x[3:]-prev_v)/dt)
        qnext=params['q']*(1+s.get('gain',0)*np.clip(acc/params['ascale'],0,10))
        o[i]=np.r_[x,P[0,0],P[0,3],P[3,3],nis,qnext,rr,nll,acc]
    return o

def main():
    rng=np.random.default_rng(20261120);n=130
    t=np.r_[0,np.cumsum(rng.uniform(.025,.045,n-1))]
    z=np.ascontiguousarray(np.c_[np.sin(t),np.cos(2*t),.2*t]+rng.normal(0,.02,(n,3)))
    z[60]+=np.array([4,-3,2]);bad=np.zeros(n,np.int32);bad[55:65]=1
    gap=np.zeros(n,np.int32);gap[90]=1
    r=SimpleNamespace(t=t,z=z,bad=bad,gap=gap,episode_uuid='synthetic',hand='left')
    params=dict(q=2.,r=.03,vvar=1.,**{'lambda':15.},ascale=2.)
    specs=[{}, {'quality':True},{'drop':True},{'gain':2.},{'tau':7.8147},
           {'quality':True,'gain':1.,'tau':11.3448},{'gamma':2.}]
    errors=[]
    for s in specs:
        actual=run_kf(r,params,s);expected=reference(r,params,s)
        np.testing.assert_allclose(actual,expected,rtol=2e-10,atol=2e-9,equal_nan=True)
        errors.append(float(np.nanmax(np.abs(actual-expected))))
        cut=75;changed=SimpleNamespace(**r.__dict__);changed.z=z.copy();changed.bad=bad.copy()
        changed.z[cut+1:]+=rng.normal(100,30,(n-cut-1,3));changed.bad[cut+1:]=1-changed.bad[cut+1:]
        other=run_kf(changed,params,s)
        np.testing.assert_array_equal(actual[:cut+1],other[:cut+1])
    for gamma in [.5,1,2,8]:
        for h in [.03,.2,1,2]:
            A,E,qpp,qpv,qvv=transition_arrays(h,gamma,2.)
            g=lambda u: -np.expm1(-gamma*u)/gamma
            b=lambda u: np.exp(-gamma*u)
            exact=np.array([2*quad(lambda u:g(u)**2,0,h)[0],2*quad(lambda u:g(u)*b(u),0,h)[0],2*quad(lambda u:b(u)**2,0,h)[0]])
            np.testing.assert_allclose([qpp,qpv,qvv],exact,rtol=1e-9,atol=1e-11)
    import pandas as pd
    records=load_records('train');fresh=[]
    for rr in records:
        w=rr.windows.copy();w['episode_uuid']=rr.episode_uuid;w['hand']=rr.hand;fresh.append(w)
    fresh=pd.concat(fresh,ignore_index=True)
    old=pd.read_parquet(BASE/'audit/train_forecast_window_manifest.parquet')
    keys=['episode_uuid','hand','horizon_s','origin_row','target_row']
    pd.testing.assert_frame_equal(fresh[keys].sort_values(keys).reset_index(drop=True),old[keys].sort_values(keys).reset_index(drop=True),check_dtype=False)
    result=dict(passed=True,full_6D_reference_cases=len(specs),max_absolute_difference=max(errors),
                future_suffix_mutation_checks=len(specs),damped_covariance_quadrature_checks=16,
                training_window_pairs_matched=len(fresh),test_trajectories_read=False)
    save_json(BASE/'audit/experiment_engine_verification.json',result);print(json.dumps(result,indent=2))

if __name__=='__main__':main()
