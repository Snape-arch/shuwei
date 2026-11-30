"""Causal irregular-input -> fixed-time velocity AR controls. AI-assisted 2026-11-20."""
import numpy as np
from scipy.optimize import minimize
from v2_data import METRIC_SCALES,SOURCES
from v2_models import pack_frame

def slopes(t,z,grid,width=.12):
    grid=np.asarray(grid,float);hi=np.searchsorted(t,grid+1e-8,side='right');lo=np.searchsorted(t,grid-width-1e-8)
    prefix=lambda a:np.r_[0,np.cumsum(a)]
    S=prefix(t);SS=prefix(t*t);Z=np.vstack([np.zeros(3),np.cumsum(z,axis=0)]);TZ=np.vstack([np.zeros(3),np.cumsum(z*t[:,None],axis=0)])
    n=hi-lo;st=S[hi]-S[lo];st2=SS[hi]-SS[lo];sz=Z[hi]-Z[lo];stz=TZ[hi]-TZ[lo]
    den=st2-st*st/np.maximum(n,1);result=np.zeros((len(grid),3));valid=(n>=3)&(den>1e-10)
    result[valid]=(stz[valid]-st[valid,None]*sz[valid]/n[valid,None])/den[valid,None]
    return result,valid

def fit_ar(records,order):
    params={}
    for source in SOURCES:
        rs=[r for r in records if r.dataset==source];envs={r.environment_id for r in rs};items=[]
        for r in rs:
            grid=np.arange(r.t[0]+.2,r.t[-1],.04);z=r.z*r.scale/METRIC_SCALES[source]
            v,valid=slopes(r.t,z,grid)
            idx=np.arange(order,len(v));m=valid[idx]
            for lag in range(1,order+1):m&=valid[idx-lag]
            idx=idx[m]
            if not len(idx):continue
            envcount=sum(x.environment_id==r.environment_id for x in rs)
            ww=np.full(len(idx),1/len(envs)/envcount/len(idx))
            items.append((v[idx],v[idx-1],v[idx-2] if order==2 else np.zeros_like(v[idx]),ww))
        y=np.concatenate([x[0] for x in items]);x1=np.concatenate([x[1] for x in items]);x2=np.concatenate([x[2] for x in items]);w=np.concatenate([x[3] for x in items]);w/=w.sum();ridge=.01
        if order==1:
            phi=float(np.clip(np.sum(w*np.sum(x1*y,axis=1))/(np.sum(w*np.sum(x1*x1,axis=1))+ridge),0,.9999))
            params[source]=dict(order=1,phi=[phi],gamma_equivalent_per_s=float(-np.log(max(phi,1e-12))/.04),fit_pairs=len(y))
        else:
            def obj(k):
                a=k[0]*(1-k[1]);b=k[1];err=a*x1+b*x2-y
                loss=float(np.sum(w*np.sum(err**2,axis=1))+ridge*(a*a+b*b))
                ga=2*np.sum(w*np.sum(err*x1,axis=1))+2*ridge*a;gb=2*np.sum(w*np.sum(err*x2,axis=1))+2*ridge*b
                return loss,np.array([ga*(1-k[1]),-k[0]*ga+gb])
            fit=minimize(obj,[.8,0.],jac=True,method='L-BFGS-B',bounds=[(-.99,.99),(-.99,.99)])
            a=float(fit.x[0]*(1-fit.x[1]));b=float(fit.x[1]);roots=np.roots([1,-a,-b])
            assert np.max(np.abs(roots))<1+1e-10
            params[source]=dict(order=2,phi=[a,b],max_root_magnitude=float(np.max(np.abs(roots))),fit_pairs=len(y))
    return params

def forecast_ar(r,params):
    w=r.windows[r.windows.target_reference_candidate].copy();ii=w.origin_row.to_numpy(int)
    h=w.actual_lead_s.to_numpy(float);factor=r.scale/METRIC_SCALES[r.dataset];z=r.z*factor;t0=r.t[ii]
    v0,ok0=slopes(r.t,z,t0);v1,ok1=slopes(r.t,z,t0-.04)
    a=params['phi'][0];b=params['phi'][1] if params['order']==2 else 0.
    remaining=h.copy();disp=np.zeros((len(h),3));current=v0.copy();previous=v1.copy()
    for step in range(int(np.ceil(h.max()/.04))+1):
        delta=np.minimum(.04,np.maximum(remaining,0));nxt=a*current+b*previous
        frac=delta/.04;disp+=delta[:,None]*(current+.5*frac[:,None]*(nxt-current))
        previous,current=current,nxt;remaining-=delta
    pred=z[ii]+disp;frame=pack_frame(r,w);target=frame[['target_x','target_y','target_z']].to_numpy();dist=np.linalg.norm(pred-target,axis=1)
    frame['distance_normalized']=dist;frame['distance_source']=dist*METRIC_SCALES[r.dataset];frame['squared_distance_normalized']=dist**2
    frame['nll']=np.nan;frame['covered90']=frame['covered95']=frame['radius90']=frame['radius95']=np.nan
    frame['fallback']=(~ok0)|((~ok1)&(params['order']==2))
    for k,a in enumerate('xyz'):frame['prediction_'+a]=pred[:,k]
    return frame
