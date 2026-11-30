"""Positive directional/history covariance heads with analytic t4 gradients.

The learned matrix is an actual covariance. Student4 scatter is half of it.
AI-assisted implementation: OpenAI Codex, 2026-11-20.
"""
import numpy as np
import pandas as pd
from scipy.optimize import minimize,brentq
from scipy.special import gammaln
from scipy.stats import f as f_distribution
from v3_common import CFG,Forecast,moments,density,window_weights,weighted_quantile
from v2_models import evaluate as old_evaluate

KNOTS=np.array([.2,.5,1.]);NU=4.;EPS=CFG['covariance_heads']['epsilon_metric_units_squared']

def time_basis(h):
    x=np.log(np.maximum(np.asarray(h,float),1e-6));k=np.log(KNOTS);B=np.zeros((len(x),3))
    B[:,0]=np.clip((k[1]-x)/(k[1]-k[0]),0,1);B[:,2]=np.clip((x-k[1])/(k[2]-k[1]),0,1)
    B[:,1]=1-B[:,0]-B[:,2];return B

def init_head(frame,family,ridge=.1):
    primary=frame[frame.horizon_s.isin(KNOTS)]
    H=primary[['log_speed','log_motion_change']].to_numpy()
    center=np.median(H,axis=0);spread=np.maximum(np.quantile(H,.75,axis=0)-np.quantile(H,.25,axis=0),.1)
    history=family in ['P2','P3'];direction=family in ['P1','P3']
    p=3+2*int(history);v0=max(float(np.quantile(primary.speed,.2)),1e-3)
    return dict(family=family,ridge=ridge,history=history,direction=direction,center=center.tolist(),spread=spread.tolist(),
        v0=v0,beta=[0.]*(p*(2 if direction else 1)),parameters=p*(2 if direction else 1),
        covariance_definition='actual covariance; Student4 scatter = covariance/2')

def design(frame,head):
    B=time_basis(frame.actual_lead_s.to_numpy())
    if head['history']:
        H=frame[['log_speed','log_motion_change']].to_numpy();H=np.clip((H-head['center'])/head['spread'],-4,4);B=np.c_[B,H]
    return B

def geometry(frame,v0):
    v=frame[['velocity_x','velocity_y','velocity_z']].to_numpy();speed=np.linalg.norm(v,axis=1)
    u=v/np.maximum(speed[:,None],1e-12);rho=speed**2/(speed**2+v0*v0)
    return u,rho

def objective_factory(frame,head):
    frame=frame[frame.horizon_s.isin(KNOTS)].copy();X=design(frame,head);p=X.shape[1]
    e=frame[['target_x','target_y','target_z']].to_numpy()-frame[['base_mean_x','base_mean_y','base_mean_z']].to_numpy()
    u,rho=geometry(frame,head['v0']);ep=np.sum(e*u,axis=1)**2;et=np.maximum(np.sum(e*e,axis=1)-ep,0)
    c0=2*frame.base_scatter_var.to_numpy();w=window_weights(frame)
    constant=gammaln(NU/2)-gammaln((NU+3)/2)+1.5*np.log(NU*np.pi)
    penalty=np.r_[np.full(3,.001),np.full(p-3,head['ridge'])]
    def objective(beta):
        bt=beta[:p];bp=beta[p:] if head['direction'] else bt
        lt=X@bt;lp=X@bp;at=np.exp(np.clip(lt,-3,3));ap=np.exp(np.clip(lp,-3,3))
        sa=at*(1-rho)+ap*rho;ct=c0*at*at+EPS;ca=c0*sa*sa+EPS
        mahal=2*(ep/ca+et/ct)
        nll=constant+.5*(np.log(ca)+2*np.log(ct)-3*np.log(2))+(NU+3)/2*np.log1p(mahal/NU)
        dca=.5-(NU+3)*ep/(ca*(NU+mahal));dct=1-(NU+3)*et/(ct*(NU+mahal))
        glt=(dca*2*(ca-EPS)/ca*at*(1-rho)/sa+dct*2*(ct-EPS)/ct)*((lt>-3)&(lt<3))
        glp=dca*2*(ca-EPS)/ca*ap*rho/sa*((lp>-3)&(lp<3))
        loss=float(w@nll+.5*np.sum(penalty*bt*bt));gt=X.T@(w*glt)+penalty*bt
        if head['direction']:
            loss+=.5*np.sum(penalty*bp*bp)+.01*np.sum((bp-bt)**2)
            gp=X.T@(w*glp)+penalty*bp+.02*(bp-bt);gt+=.02*(bt-bp)
            gradient=np.r_[gt,gp]
        else:gradient=gt+X.T@(w*glp)
        return loss,gradient
    return objective

def fit_head(frame,family,ridge=.1):
    head=init_head(frame,family,ridge)
    if family=='P0':head.update(beta=[],parameters=0,optimizer_success=True);return head
    objective=objective_factory(frame,head);results=[]
    for initial in [0.,.3]:
        x=np.zeros(head['parameters']);p=head['parameters']//(2 if head['direction'] else 1);x[:3]=initial
        if head['direction']:x[p:p+3]=initial
        result=minimize(objective,x,jac=True,method='L-BFGS-B',options={'maxiter':220,'ftol':1e-10});results.append(result)
    result=min(results,key=lambda x:x.fun)
    head.update(beta=result.x.tolist(),optimizer_success=bool(result.success),training_NLL_regularized=float(result.fun),iterations=int(result.nit))
    return head

def apply_head(frame,head):
    mu=frame[['base_mean_x','base_mean_y','base_mean_z']].to_numpy();var=frame.base_scatter_var.to_numpy()
    if head['family']=='P0':cov=var[:,None,None]*np.eye(3)
    else:
        X=design(frame,head);beta=np.asarray(head['beta']);p=X.shape[1];at=np.exp(np.clip(X@beta[:p],-3,3));ap=np.exp(np.clip(X@beta[p:],-3,3)) if head['direction'] else at
        u,rho=geometry(frame,head['v0']);sa=at*(1-rho)+ap*rho
        ct=2*var*at*at+EPS;ca=2*var*sa*sa+EPS
        actual=ct[:,None,None]*np.eye(3)+(ca-ct)[:,None,None]*(u[:,:,None]*u[:,None,:])
        cov=actual/2
    return Forecast(frame.copy(),mu[:,None,:],cov[:,None,:,:],np.ones((len(frame),1)),df=4.)

def sliced(fc,mask):
    i=np.flatnonzero(mask);return Forecast(fc.frame.iloc[i].reset_index(drop=True),fc.means[i],fc.covariances[i],fc.weights[i],df=4.)

def temp_opt(m,w):
    # m is Mahalanobis squared relative to Student scatter, not covariance.
    fun=lambda logk:1.5-3.5*np.sum(w*m/(4*np.exp(logk)+m))
    lo,hi=np.log(.05),np.log(100.)
    if fun(lo)>=0:return .05
    if fun(hi)<=0:return 100.
    return float(np.exp(brentq(fun,lo,hi,xtol=1e-10)))

def calibrate(fc):
    mu,C=moments(fc);e=fc.frame[['target_x','target_y','target_z']].to_numpy()-mu
    q=np.einsum('ni,nij,nj->n',e,np.linalg.inv(C),e);result={}
    for h in CFG['calibration']['knots_s']:
        gm=fc.frame.horizon_s.to_numpy()==h;f=fc.frame.loc[gm];w=window_weights(f)
        temperature=lambda qq,ww: temp_opt(2*qq,ww) if fc.df else float(np.clip(ww@qq/3,.05,100))
        pooled=dict(temperature=temperature(q[gm],w),q90=weighted_quantile(q[gm],w,.9),q95=weighted_quantile(q[gm],w,.95));sources={}
        for source in fc.frame.dataset.unique():
            m=gm&(fc.frame.dataset.to_numpy()==source);ff=fc.frame.loc[m];ww=window_weights(ff);n=int(ff.environment_id.nunique());rho=n/(n+3)
            local=dict(temperature=temperature(q[m],ww),q90=max(weighted_quantile(q[m],ww,.9),1e-12),q95=max(weighted_quantile(q[m],ww,.95),1e-12))
            sources[source]={k:float(np.exp(rho*np.log(local[k])+(1-rho)*np.log(max(pooled[k],1e-12)))) for k in ['temperature','q90','q95']}
            sources[source].update(calibration_environments=n,local=local)
        result[str(h)]=dict(pooled=pooled,sources=sources)
    return result

def calibration_arrays(frame,params,nominal=True):
    horizon=frame.horizon_s.to_numpy() if nominal else frame.actual_lead_s.to_numpy();knots=np.array(CFG['calibration']['knots_s'])
    arrays={k:np.ones(len(frame)) for k in ['temperature','q90','q95']}
    for source in frame.dataset.unique():
        m=frame.dataset.to_numpy()==source
        for field in arrays:
            vals=[params[str(h)]['sources'][source][field] for h in knots]
            arrays[field][m]=np.exp(np.interp(np.log(np.maximum(horizon[m],1e-6)),np.log(knots),np.log(vals)))
    return arrays

def evaluate(fc,cal=None,nominal=True):
    if cal is not None:
        a=calibration_arrays(fc.frame,cal,nominal);return old_evaluate(fc,a['q90'],a['q95'],a['temperature'])
    # True t4 nominal ellipsoids, expressed with actual covariance = 2*scatter.
    q90=(NU-2)/NU*3*f_distribution.ppf(.90,3,NU) if fc.df else 6.251388631170325
    q95=(NU-2)/NU*3*f_distribution.ppf(.95,3,NU) if fc.df else 7.814727903251179
    return old_evaluate(fc,q90,q95,1.)

def fit_mean_control(frame):
    primary=frame[frame.horizon_s.isin(KNOTS)].copy();head=init_head(primary,'P2',1.0);X=design(primary,head)
    e=primary[['target_x','target_y','target_z']].to_numpy()-primary[['base_mean_x','base_mean_y','base_mean_z']].to_numpy()
    v=primary[['velocity_x','velocity_y','velocity_z']].to_numpy();u=v/np.sqrt(np.sum(v*v,axis=1)+head['v0']**2)[:,None]
    w=window_weights(primary)
    def obj(beta):
        b=X@beta;err=b[:,None]*u-e;norm=np.sqrt(np.sum(err*err,axis=1)+1e-10)
        return float(w@norm+.5*(beta@beta)),X.T@(w*np.sum(err*u,axis=1)/norm)+beta
    opt=minimize(obj,np.zeros(X.shape[1]),method='L-BFGS-B',jac=True,bounds=[(-5,5)]*X.shape[1],options={'maxiter':220,'ftol':1e-10})
    head.update(beta=opt.x.tolist(),family='M1_mean',optimizer_success=bool(opt.success),training_regularized_MDE=float(opt.fun));return head

def apply_mean_control(frame,head):
    fc=apply_head(frame,{'family':'P0'})
    v=frame[['velocity_x','velocity_y','velocity_z']].to_numpy();u=v/np.sqrt(np.sum(v*v,axis=1)+head['v0']**2)[:,None]
    correction=(design(frame,head)@np.asarray(head['beta']))[:,None]*u
    fc.means=fc.means+correction[:,None,:];return fc
