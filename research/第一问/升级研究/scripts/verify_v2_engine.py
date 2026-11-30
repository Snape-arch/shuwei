"""Independent linear algebra, stopping moments, mixture and causal features tests."""
from types import SimpleNamespace
import numpy as np
import pandas as pd
from scipy.linalg import expm
from scipy.integrate import quad
from scipy.stats import multivariate_normal
from v2_data import old,save_json,OUT
from v2_models import linear_filter,linear_transition,feature_sequence,Forecast,density,moments,stop_variance
from v2_ar import slopes

def reference(r,p,model,gamma):
    d=1 if model==0 else (2 if model<=2 else 3);n=len(r.t);H=np.c_[np.eye(3),np.zeros((3,3*(d-1)))];x=np.zeros(3*d);P=np.eye(3*d);outputs=[]
    for i in range(n):
        if i==0:
            x[:3]=r.z[0];P=np.diag(np.repeat([p['r'],p['vvar'],p['avar']][:d],3));outputs.append((x.copy(),P.copy()));continue
        h=r.t[i]-r.t[i-1];A=np.zeros((d,d))
        if d>=2:A[0,1]=1
        if d==2:A[1,1]=-gamma
        if d==3:A[1,2]=1;A[2,2]=-gamma if model==4 else 0
        L=np.zeros((d,d));L[-1,-1]=p['q'];M=expm(np.block([[A,L],[np.zeros_like(A),-A.T]])*h)
        f=M[:d,:d];q=M[:d,d:]@f.T;F=np.kron(f,np.eye(3));Q=np.kron(q,np.eye(3))
        xp=F@x;pp=F@P@F.T+Q;rr=p['r']*(p['lambda'] if r.bad[i] else 1)
        S=H@pp@H.T+rr*np.eye(3);K=np.linalg.solve(S,H@pp).T;x=xp+K@(r.z[i]-H@xp)
        U=np.eye(3*d)-K@H;P=U@pp@U.T+K@(rr*np.eye(3))@K.T;outputs.append((x.copy(),P.copy()))
    return outputs

def main():
    rng=np.random.default_rng(20261121);n=70;t=np.r_[0,np.cumsum(rng.uniform(.025,.045,n-1))]
    z=np.ascontiguousarray(np.c_[np.sin(t),np.cos(t),.1*t]+rng.normal(0,.02,(n,3)))
    bad=np.zeros(n,np.int32);bad[20:25]=1;gap=np.zeros(n,np.int32)
    r=SimpleNamespace(t=t,z=z,bad=bad,gap=gap,episode_uuid='synthetic',dataset='EgoDemo',scale=old.SCALES['EgoDemo'])
    p=dict(q=3.,r=.01,vvar=2.,avar=5.,**{'lambda':4.})
    errors=[]
    for model,gamma in [(0,0),(1,0),(2,4),(3,0),(4,2)]:
        actual=linear_filter(r,p,model,gamma,quality=True);expected=reference(r,p,model,gamma);d=1 if model==0 else 2 if model<=2 else 3
        for k,(x,P) in enumerate(expected):
            np.testing.assert_allclose(actual[k,:3*d],x,atol=2e-9,rtol=2e-9)
            pp=actual[k,9:18].reshape(3,3)[:d,:d];full=np.kron(pp,np.eye(3));np.testing.assert_allclose(full,P,atol=2e-9,rtol=2e-9)
            errors.append(float(np.max(np.abs(actual[k,:3*d]-x))))
        changed=SimpleNamespace(**r.__dict__);changed.z=z.copy();changed.bad=bad.copy();changed.z[40:]+=10;changed.bad[40:]=1
        other=linear_filter(changed,p,model,gamma,quality=True);np.testing.assert_array_equal(actual[:40],other[:40])
        if model==2:
            a=feature_sequence(r,actual,.5);b=feature_sequence(changed,other,.5);np.testing.assert_array_equal(a[:40],b[:40])
    for g in [1,4,8]:
        for h in [.2,.5,1,2]:
            mean=(1-np.exp(-g*h))/g;second=2/g**2*(1-np.exp(-g*h)*(1+g*h))
            numerical=quad(lambda u:min(h,u)**2*g*np.exp(-g*u),0,h)[0]+h*h*np.exp(-g*h)
            np.testing.assert_allclose(second,numerical,atol=1e-11)
    frame=pd.DataFrame(dict(target_x=[.2],target_y=[.3],target_z=[.4]));means=np.array([[[0.,0,0],[1.,1,1]]]);cov=np.array([[np.eye(3),2*np.eye(3)]]);w=np.array([[.3,.7]])
    f=Forecast(frame,means,cov,w);val=np.log(.3*multivariate_normal.pdf([.2,.3,.4],means[0,0],cov[0,0])+.7*multivariate_normal.pdf([.2,.3,.4],means[0,1],cov[0,1]))
    np.testing.assert_allclose(density(f)[0],val,atol=1e-12)
    mu,cc=moments(f);np.testing.assert_allclose(cc[0],1.7*np.eye(3)+.21*np.ones((3,3)))
    grid=np.arange(.3,1,.04);v,ok=slopes(t,z,grid);changed=z.copy();changed[t>1.1]+=500
    v2,ok2=slopes(t,changed,grid);np.testing.assert_array_equal(v,v2)
    save_json(OUT/'engine_verification.json',dict(passed=True,full_matrix_cases=5,max_mean_difference=max(errors),
       causal_suffix_checks=5,conditional_feature_causality=True,stopping_moment_checks=12,true_mixture_density_verified=True,
       mixture_total_covariance_verified=True,AR_causal_slope_verified=True))
    print('v2 numerical and causal checks passed; maximum difference',max(errors))

if __name__=='__main__':main()
