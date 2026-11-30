"""Causal state candidates and genuine mixture densities. AI-assisted 2026-11-20."""
from __future__ import annotations
import ctypes,subprocess,copy
from dataclasses import dataclass
import numpy as np
import pandas as pd
from scipy.optimize import minimize,minimize_scalar
from scipy.special import expit,logsumexp,gammaln
from scipy.linalg import expm
from v2_data import (UP,OUT,CFG,SOURCES,METRIC_SCALES,old,window_weights,save_json)

_LIB=None
def backend():
    global _LIB
    if _LIB is not None:return _LIB
    src=UP/'scripts/v2_native.c';dest=UP/'build/v2_native.dll';dest.parent.mkdir(exist_ok=True)
    if not dest.exists() or src.stat().st_mtime>dest.stat().st_mtime:
        command=['C:/Program Files/LLVM/bin/clang.exe','--target=x86_64-w64-windows-gnu','--sysroot=D:/mingw64','-std=c11','-O3','-shared','-fuse-ld=lld',
                 '-L','D:/mingw64/lib/gcc/x86_64-w64-mingw32/8.1.0','-L','D:/mingw64/x86_64-w64-mingw32/lib',str(src),'-o',str(dest)]
        subprocess.run(command,check=True)
    _LIB=ctypes.CDLL(str(dest));dp=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS');ip=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
    _LIB.run_linear.argtypes=[ctypes.c_int,dp,dp,ip,ip,ctypes.c_int]+[ctypes.c_double]*6+[dp];_LIB.run_linear.restype=ctypes.c_int
    return _LIB

def linear_filter(record,params,model=2,gamma=4.,quality=False):
    lib=backend();o=np.empty((len(record.t),20),float)
    code=lib.run_linear(len(record.t),record.t,record.z,record.bad,record.gap,model,gamma,
        params['q'],params['r'],params['vvar'],params['avar'],params.get('lambda',1.) if quality else 1.,o)
    if code:raise RuntimeError(f'Native KF code {code}: {record.episode_uuid}')
    return o

def linear_transition(h,model,gamma,q):
    h=np.asarray(h,float);n=h.size;F=np.zeros((n,3,3));Q=np.zeros_like(F)
    F[:,0,0]=1
    if model==0:Q[:,0,0]=q*h;return F,Q
    if model<=2:
        A,E,qpp,qpv,qvv=old.transition_arrays(h,gamma,q)
        F[:,0,1]=A;F[:,1,1]=E;Q[:,0,0]=qpp;Q[:,0,1]=Q[:,1,0]=qpv;Q[:,1,1]=qvv;return F,Q
    F[:,1,1]=F[:,2,2]=1;F[:,0,1]=h
    if model==3 or gamma<1e-8:
        F[:,0,2]=h*h/2;F[:,1,2]=h
        Q[:,0,0]=q*h**5/20;Q[:,0,1]=Q[:,1,0]=q*h**4/8
        Q[:,0,2]=Q[:,2,0]=q*h**3/6;Q[:,1,1]=q*h**3/3
        Q[:,1,2]=Q[:,2,1]=q*h*h/2;Q[:,2,2]=q*h;return F,Q
    A=np.array([[0,1,0],[0,0,1],[0,0,-gamma]],float);L=np.zeros((3,3));L[2,2]=q
    for duration in np.unique(h):
        M=np.block([[A,L],[np.zeros((3,3)),-A.T]])*duration
        B=expm(M);ff=B[:3,:3];qq=B[:3,3:]@ff.T;idx=np.flatnonzero(h==duration)
        F[idx]=ff;Q[idx]=(qq+qq.T)/2
    return F,Q

def fit_linear(records,model=2,gamma=4.,initial=None,multistart=True):
    velocities=[];accelerations=[];rvals=[]
    for r in records:
        dt=np.diff(r.t);v=np.diff(r.z,axis=0)/dt[:,None];mask=r.good[1:]&r.good[:-1]
        velocities.extend((np.sum(v[mask]**2,axis=1)/3).tolist())
        if len(v)>1:accelerations.extend((np.sum((np.diff(v,axis=0)/dt[1:,None])**2,axis=1)/3).tolist())
        rvals.extend((np.sum(np.diff(r.z,n=2,axis=0)**2,axis=1)/18).tolist())
    vvar=max(float(np.median(velocities)),1e-8);avar=max(float(np.median(accelerations)),1e-8)
    r0=max(float(np.median(rvals)),1e-9);q0=max(avar*.033,1e-6)
    if model==0:q0=max(vvar*.033,1e-6)
    if model>=3:q0=max(avar/.033,1e-6)
    bounds=[(np.log(1e-8),np.log(1e10)),(np.log(1e-12),np.log(1e3))]
    envs=sorted({r.environment_id for r in records});weights={}
    for e in envs:
        er=[r for r in records if r.environment_id==e]
        for r in er:weights[(r.episode_uuid,r.hand)]=1/len(envs)/len(er)
    def obj(x,lam=1.):
        p=dict(q=float(np.exp(x[0])),r=float(np.exp(x[1])),vvar=vvar,avar=avar,**{'lambda':lam});loss=0
        try:
            for r in records:
                o=linear_filter(r,p,model,gamma,quality=lam!=1);m=r.warm&np.isfinite(o[:,19])
                loss+=weights[(r.episode_uuid,r.hand)]*float(o[m,19].mean())
            return loss
        except RuntimeError:return 1e40
    if initial:q0=initial['q'];r0=initial['r']
    starts=[(q0,r0)] if not multistart else [(q0,r0),(q0*.01,r0*.1),(q0*100,r0*.01)]
    candidates=[]
    for q,r in starts:
        x0=np.clip(np.log([q,r]),np.array(bounds)[:,0],np.array(bounds)[:,1])
        fit=minimize(obj,x0,method='L-BFGS-B',bounds=bounds,options={'maxiter':180,'ftol':1e-9});candidates.append(fit)
    fit=min(candidates,key=lambda x:x.fun)
    p=dict(q=float(np.exp(fit.x[0])),r=float(np.exp(fit.x[1])),vvar=vvar,avar=avar,
           **{'lambda':1.},model=model,gamma=gamma,NLL=float(fit.fun),optimizer_success=bool(fit.success))
    if model==1:
        fn=lambda l:obj(fit.x,np.exp(l))
        opt=minimize_scalar(fn,bounds=(0,np.log(1000)),method='bounded')
        opts=[(0,fn(0)),(float(opt.x),float(opt.fun)),(np.log(1000),fn(np.log(1000)))];l,_=min(opts,key=lambda x:x[1]);p['lambda']=float(np.exp(l))
    return p

def feature_sequence(r,o,speed_threshold):
    v=o[:,3:6]*r.scale/METRIC_SCALES[r.dataset];speed=np.linalg.norm(v,axis=1)
    t=r.t;acc=np.zeros(len(t));age=np.zeros(len(t));cos=np.zeros(len(t))
    for i in range(1,len(t)):
        dt=t[i]-t[i-1];a=np.linalg.norm(v[i]-v[i-1])/dt
        alpha=-np.expm1(-dt/.2);acc[i]=(1-alpha)*acc[i-1]+alpha*a
        age[i]=min(2.,age[i-1]+dt) if speed[i]>=speed_threshold else 0.
        j=max(0,int(np.searchsorted(t,t[i]-.2,side='right'))-1);den=speed[i]*speed[j]
        cos[i]=float(np.clip(v[i]@v[j]/den,-1,1)) if den>1e-8 else 0.
        if r.gap[i]:acc[i]=0;age[i]=0
    return np.c_[np.log1p(speed),np.log1p(acc),cos,np.log1p(age)]

@dataclass
class Forecast:
    frame:pd.DataFrame
    means:np.ndarray  # n x components x xyz, in locked metric units
    covariances:np.ndarray  # n x components x 3 x 3
    weights:np.ndarray  # n x components
    features:np.ndarray|None=None
    posterior:np.ndarray|None=None
    df:float|None=None

def pack_frame(r,w):
    f=w.copy();f['dataset']=r.dataset;f['episode_uuid']=r.episode_uuid;f['environment_id']=r.environment_id;f['hand']=r.hand;f['split']=r.split
    factor=r.scale/METRIC_SCALES[r.dataset];j=f.target_row.to_numpy(int)
    target=r.z[j]*factor
    for k,a in enumerate('xyz'):f['target_'+a]=target[:,k]
    f['metric_scale']=METRIC_SCALES[r.dataset];f['model_fit_scale']=r.scale
    return f

def state_forecast(r,params,model,gamma,quality=False,speed_threshold=0.):
    o=linear_filter(r,params,model,gamma,quality);w=r.windows[r.windows.target_reference_candidate].copy()
    i=w.origin_row.to_numpy(int);h=w.actual_lead_s.to_numpy(float);factor=r.scale/METRIC_SCALES[r.dataset]
    F,Q=linear_transition(h,model,gamma,params['q']);means_state=o[i,:9].reshape(-1,3,3)
    mean=np.einsum('ni,nij->nj',F[:,0,:],means_state)*factor
    P=o[i,9:18].reshape(-1,3,3)
    var=(np.einsum('ni,nij,nj->n',F[:,0,:],P,F[:,0,:])+Q[:,0,0]+params['r'])*factor**2
    cov=var[:,None,None]*np.eye(3)[None,:,:]
    features=feature_sequence(r,o,speed_threshold)[i] if model in [1,2] else None
    post=np.c_[o[i,:9]*factor,o[i,9:18]*factor**2]
    return Forecast(pack_frame(r,w),mean[:,None,:],cov[:,None,:,:],np.ones((len(w),1)),features,post)

def concatenate(items):
    return Forecast(pd.concat([x.frame for x in items],ignore_index=True),np.concatenate([x.means for x in items]),
                    np.concatenate([x.covariances for x in items]),np.concatenate([x.weights for x in items]),
                    np.concatenate([x.features for x in items]) if all(x.features is not None for x in items) else None,
                    np.concatenate([x.posterior for x in items]) if all(x.posterior is not None for x in items) else None)

def moments(f):
    mu=np.einsum('nk,nkj->nj',f.weights,f.means);delta=f.means-mu[:,None,:]
    within=f.covariances*(f.df/(f.df-2) if f.df else 1.)
    cov=np.einsum('nk,nkij->nij',f.weights,within+delta[:,:,:,None]*delta[:,:,None,:])
    return mu,cov

def density(f,target=None,temperature=1.):
    if target is None:target=f.frame[['target_x','target_y','target_z']].to_numpy()
    mu,_=moments(f);temp=np.broadcast_to(np.asarray(temperature,float),(len(mu),))
    yy=mu+(target-mu)/np.sqrt(temp[:,None]);delta=yy[:,None,:]-f.means
    inv=np.linalg.inv(f.covariances);mahal=np.einsum('nki,nkij,nkj->nk',delta,inv,delta)
    logdet=np.linalg.slogdet(f.covariances)[1]
    if f.df:
        nu=f.df;lp=gammaln((nu+3)/2)-gammaln(nu/2)-1.5*np.log(nu*np.pi)-.5*logdet-(nu+3)/2*np.log1p(mahal/nu)
    else:lp=-.5*(mahal+logdet+3*np.log(2*np.pi))
    return logsumexp(np.log(np.maximum(f.weights,1e-300))+lp,axis=1)-1.5*np.log(temp)

def evaluate(f,region90=None,region95=None,temperature=1.):
    frame=f.frame.copy();target=frame[['target_x','target_y','target_z']].to_numpy();mu,cov=moments(f)
    delta=target-mu;dist=np.linalg.norm(delta,axis=1);iv=np.linalg.inv(cov);mah=np.einsum('ni,nij,nj->n',delta,iv,delta)
    frame['distance_normalized']=dist;frame['distance_source']=dist*frame.metric_scale
    frame['nll']=-density(f,temperature=temperature);frame['mahalanobis2_raw']=mah
    c90=6.251388631170325 if region90 is None else region90;c95=7.814727903251179 if region95 is None else region95
    if region90 is None:c90=np.asarray(c90)*temperature
    if region95 is None:c95=np.asarray(c95)*temperature
    frame['covered90']=(mah<=c90).astype(float);frame['covered95']=(mah<=c95).astype(float)
    det=np.linalg.det(cov);frame['radius90']=np.sqrt(c90)*det**(1/6);frame['radius95']=np.sqrt(c95)*det**(1/6)
    frame['temperature']=temperature;frame['region90_threshold_raw']=c90;frame['region95_threshold_raw']=c95
    frame['squared_distance_normalized']=dist**2
    for k,a in enumerate('xyz'):frame['prediction_'+a]=mu[:,k]
    return frame

def head_scaler(features):
    center=np.median(features,axis=0);spread=np.quantile(features,.75,axis=0)-np.quantile(features,.25,axis=0)
    spread=np.maximum(spread,.1);return center,spread

def design(features,head,active=True):
    if not active:return np.ones((len(features),1))
    center=np.asarray(head['center']);spread=np.asarray(head['spread'])
    return np.c_[np.ones(len(features)),np.clip((features-center)/spread,-4,4)]

def fit_gamma_head(f,ridge=.1,active=True):
    primary=f.frame.horizon_s.isin([.2,.5,1]).to_numpy();features=f.features[primary]
    center,spread=head_scaler(features);head=dict(center=center.tolist(),spread=spread.tolist(),active=active,ridge=ridge)
    X=design(features,head,active);h=f.frame.actual_lead_s.to_numpy()[primary];post=f.posterior[primary]
    p=post[:,:3];v=post[:,3:6];target=f.frame[['target_x','target_y','target_z']].to_numpy()[primary]
    w=window_weights(f.frame.loc[primary]);gmin,gmax=CFG['models']['conditional_head']['gamma_bounds']
    initial=np.zeros(X.shape[1]);initial[0]=np.log((4-gmin)/(gmax-4))
    def objective(beta):
        ss=expit(X@beta);g=gmin+(gmax-gmin)*ss;ee=np.exp(-g*h);A=-np.expm1(-g*h)/g
        residual=p+A[:,None]*v-target;norm=np.sqrt(np.sum(residual**2,axis=1)+1e-10)
        dA=(ee*(g*h+1)-1)/g**2
        derivative=w*np.sum(residual*v,axis=1)/norm*dA*(gmax-gmin)*ss*(1-ss)
        reg=beta.copy();reg[0]=0
        return float(w@norm+ridge*(reg@reg)/2),X.T@derivative+ridge*reg
    result=minimize(objective,initial,method='L-BFGS-B',jac=True,options={'maxiter':250,'ftol':1e-10})
    head.update(beta=result.x.tolist(),success=bool(result.success),training_J=float(result.fun));return head

def apply_gamma_head(base,head,params):
    f=copy.copy(base);X=design(base.features,head,head['active']);gmin,gmax=CFG['models']['conditional_head']['gamma_bounds']
    gamma=gmin+(gmax-gmin)*expit(X@np.asarray(head['beta']));h=f.frame.actual_lead_s.to_numpy()
    A=-np.expm1(-gamma*h)/gamma;E=np.exp(-gamma*h);B=-np.expm1(-2*gamma*h)/(2*gamma)
    f.means=(base.posterior[:,:3]+A[:,None]*base.posterior[:,3:6])[:,None,:]
    postP=base.posterior[:,9:].reshape(-1,3,3)
    factor2=(base.frame.model_fit_scale.to_numpy()/base.frame.dataset.map(METRIC_SCALES).to_numpy())**2
    q=base.frame.dataset.map({d:p['q'] for d,p in params.items()}).to_numpy()*factor2
    r=base.frame.dataset.map({d:p['r'] for d,p in params.items()}).to_numpy()*factor2
    variance=postP[:,0,0]+2*A*postP[:,0,1]+A*A*postP[:,1,1]+q*(h-2*A+B)/gamma**2+r
    f.covariances=variance[:,None,None,None]*np.eye(3)[None,None,:,:];f.frame=base.frame.copy();f.frame['predicted_gamma']=gamma
    return f

def fit_mixture_head(cv,damped,ridge=.1,active=True):
    mask=cv.frame.horizon_s.isin([.2,.5,1]).to_numpy();features=damped.features[mask]
    center,spread=head_scaler(features);head=dict(center=center.tolist(),spread=spread.tolist(),active=active,ridge=ridge)
    X=design(features,head,active);w=window_weights(damped.frame.loc[mask]);lp0=density(cv)[mask];lp1=density(damped)[mask]
    def obj(beta):
        pi=expit(X@beta);a=np.log(np.maximum(pi,1e-12))+lp0;b=np.log(np.maximum(1-pi,1e-12))+lp1
        den=np.logaddexp(a,b);resp=np.exp(a-den);reg=beta.copy();reg[0]=0
        return float(-w@den+ridge*(reg@reg)/2),X.T@(w*(pi-resp))+ridge*reg
    result=minimize(obj,np.zeros(X.shape[1]),jac=True,method='L-BFGS-B',bounds=[(-10,10)]*X.shape[1],options={'maxiter':200,'ftol':1e-10})
    head.update(beta=result.x.tolist(),success=bool(result.success),training_NLL=float(result.fun));return head

def apply_mixture(cv,damped,head):
    pi=expit(design(damped.features,head,head['active'])@np.asarray(head['beta']))
    return Forecast(damped.frame.copy(),np.concatenate([cv.means,damped.means],axis=1),
        np.concatenate([cv.covariances,damped.covariances],axis=1),np.c_[pi,1-pi],damped.features,damped.posterior)

def stop_variance(base):
    f=copy.copy(base);h=base.frame.actual_lead_s.to_numpy();g=4.;A=-np.expm1(-g*h)/g
    m2=2/g**2*(1-np.exp(-g*h)*(1+g*h));variance=np.maximum(m2-A*A,0.)
    v=base.posterior[:,3:6];P=base.posterior[:,9:].reshape(-1,3,3)
    extra=variance[:,None,None]*(v[:,:,None]*v[:,None,:]+P[:,1,1,None,None]*np.eye(3))
    f.covariances=base.covariances.copy()+extra[:,None,:,:]
    return f

def return_head(base,params,slow,fast):
    """Origin-anchored open-loop spring response. slow=0 nests OU prediction."""
    f=copy.copy(base);h=base.frame.actual_lead_s.to_numpy();gap=fast-slow
    A=(np.exp(-slow*h)-np.exp(-fast*h))/gap
    integral=lambda rate: h if rate==0 else -np.expm1(-rate*h)/rate
    noise_integral=(integral(2*slow)-2*integral(slow+fast)+integral(2*fast))/gap**2
    postP=base.posterior[:,9:].reshape(-1,3,3)
    factor2=(base.frame.model_fit_scale.to_numpy()/base.frame.dataset.map(METRIC_SCALES).to_numpy())**2
    q=base.frame.dataset.map({d:p['q'] for d,p in params.items()}).to_numpy()*factor2
    r=base.frame.dataset.map({d:p['r'] for d,p in params.items()}).to_numpy()*factor2
    variance=postP[:,0,0]+2*A*postP[:,0,1]+A*A*postP[:,1,1]+q*np.maximum(noise_integral,0)+r
    f.means=(base.posterior[:,:3]+A[:,None]*base.posterior[:,3:6])[:,None,:]
    f.covariances=variance[:,None,None,None]*np.eye(3)[None,None,:,:]
    return f
