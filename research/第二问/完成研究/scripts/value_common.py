"""Completion-round support; old Q1/Q2 outputs remain read-only."""
from pathlib import Path
import sys,ctypes,subprocess,pickle,time,json,hashlib,copy
import numpy as np
import pandas as pd
HERE=Path(__file__).resolve();BASE=HERE.parents[1];ROOT=HERE.parents[3];OUT=BASE/'results';FIG=BASE/'figures'
sys.path.insert(0,str(ROOT/'第二问/scripts'))
import q2_common as q2
from q2_common import old,ROLES,METRIC_SCALES,read,save,sha,bundle,qcal,qarray,q_at,make_bank,meta,weights,weighted_quantile
PRO=read(BASE/'实验协议_v2.json');FIRST=read(ROOT/'第二问/results/frozen_policy_parameters.json')
FEATURES=['log_3V','log_speed','age','remaining_budget_fraction','remaining_time','delay','total_budget','DP_gap_scaled','usable_delay_fraction','log_visible_change','log_last_NIS','velocity_alignment','source_Pro','source_Standard']
_LIB=None
def backend():
    global _LIB
    if _LIB is not None:return _LIB
    src=BASE/'scripts/value_native.c';dest=BASE/'build/value_native.dll'
    if not dest.exists() or dest.stat().st_mtime<src.stat().st_mtime:
        subprocess.run(['C:/Program Files/LLVM/bin/clang.exe','--target=x86_64-w64-windows-gnu','--sysroot=D:/mingw64','-std=c11','-O3','-shared','-fuse-ld=lld','-L','D:/mingw64/lib/gcc/x86_64-w64-mingw32/8.1.0','-L','D:/mingw64/x86_64-w64-mingw32/lib',str(src),'-o',str(dest)],check=True)
    _LIB=ctypes.CDLL(str(dest));dp=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS');ip=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
    _LIB.replay_v2.argtypes=[ctypes.c_int,dp,dp,ip,dp,dp,dp,dp,ip,dp,ctypes.c_uint64,dp];_LIB.replay_v2.restype=None
    _LIB.pair_labels.argtypes=[ctypes.c_int,dp,dp,ip,ip,dp,dp,dp,dp,ip,dp,ctypes.c_uint64,ctypes.c_uint64,dp];_LIB.pair_labels.restype=ctypes.c_int
    _LIB.correction_predict.argtypes=[dp,dp,dp];_LIB.correction_predict.restype=None
    _LIB.action_v2.argtypes=[ctypes.c_int,dp,ctypes.c_int,dp,dp,ip,dp,dp];_LIB.action_v2.restype=None
    return _LIB
def tag(s):return f'L{s["L"]:g}_B{s["B"]}_D{s["d"]:g}'
def settings(w,s,fold=None,loss='risk',kind=5,params=None):
    cfg=FIRST if fold is None else FIRST['outer_configs'][str(fold)]
    beta=[0,1,0,0] if loss=='cov' else cfg['heads']['quality' if loss=='quality' else 'risk']['beta']
    mode=0
    if loss=='mde':beta=read(OUT/'mde_heads.json')[str(fold) if fold is not None else 'final']['beta'];mode=1
    p=dict(rho=0.,kappa=0.,horizon=1.,lambda_factor=0.,threshold=0.);p.update(params or {})
    source=w.r.dataset;quality=cfg['quality'][source];scale=cfg['training_rms']**2
    cq=qarray(qcal_cached(fold),source)
    a=np.array([w.q,w.noise,s['d'],p['lambda_factor']*scale,p['horizon'],p['rho'],p['kappa'],scale,p['threshold'],quality['pi'],quality['rate'],*beta,*cq],dtype=float)
    opts=np.array([s['B'],kind,mode,0,old.SOURCES.index(source)],dtype=np.int32)
    return a,opts
_CAL={}
def qcal_cached(fold):
    if fold not in _CAL:_CAL[fold]=qcal(fold)
    return _CAL[fold]
def initial_features(w):
    r=w.r;i=int(w.rows[0]);j=max(0,int(np.searchsorted(r.t,r.t[i]-.2)))
    dt=r.t[i]-r.t[j];v=(r.z[i]-r.z[j])/max(dt,.001);u=w.x[3:];den=np.linalg.norm(v)*np.linalg.norm(u)
    return np.array([np.linalg.norm(u-v),0.,float(v@u/den) if den>1e-9 else 0.])
def replay(w,s,fold=None,loss='risk',kind=5,params=None,model=None,mask=None):
    a,i=settings(w,s,fold,loss,kind,params);out=np.zeros((len(w.t),25));model=np.ascontiguousarray(model if model is not None else [0.],float)
    if mask is None:mask=q2.uniform_mask(len(w.t)-1,s['B'])
    backend().replay_v2(len(w.t)-1,w.t,w.z,w.bad,w.x,w.P,initial_features(w),a,i,model,mask,out)
    return out
def pairs(w,s,fold=None,kind=5,selected=None,model=None,params=None):
    a,i=settings(w,s,fold,'risk',kind,params);model=np.ascontiguousarray(model if model is not None else [0.],float);out=np.empty((len(w.t),20))
    if selected is None:selected=sum(1<<k for k in range(1,len(w.t)-1))
    n=backend().pair_labels(len(w.t)-1,w.t,w.z,w.bad,np.ascontiguousarray(w.good,dtype=np.int32),w.x,w.P,initial_features(w),a,i,model,q2.uniform_mask(len(w.t)-1,s['B']),selected,out)
    return out[:n]
def score(w,o,s,method,role):
    d=q2.window_score(w,o,qarray(qcal_cached(None),w.r.dataset));d.update(method=method,role=role,scenario=tag(s),budget=s['B'],delay=s['d'],waiting_s=float(sum(min(s['d'],w.t[-1]-w.t[k]) for k in np.flatnonzero(o[:,7]))),mean_gap=float(o[1:-1,11].mean()),action_flips=int(np.sum((o[:,7]!=o[:,21])&(o[:,17]>0))),ood_steps=int(o[:,20].sum()))
    pending=None
    for k in range(len(w.t)):
        if o[k,8]:
            j=int(o[k,12]);assert j==pending and w.t[k]+1e-9>=w.t[j]+s['d'];pending=None
        if o[k,7]:assert pending is None;pending=k
    assert d['requests']<=s['B'];return d
def summarize(f,keys):
    rows=[]
    for key,g in f.groupby(keys,sort=False):
        if not isinstance(key,tuple):key=(key,)
        d=dict(zip(keys,key));ww=weights(g);d.update(windows=len(g),environments=int(g.environment_id.nunique()))
        for name in ['mse','mde','requests','waiting_s','point_coverage','path_covered','mean_radius','action_flips','ood_steps']:
            if name in g:d[name]=float(ww@g[name].to_numpy(float))
        d['rmse']=float(np.sqrt(d['mse']));rows.append(d)
    return pd.DataFrame(rows)
def fit_mde():
    from scipy.optimize import lsq_linear
    results={}
    for key in ['0','1','2','final']:
        file=ROOT/'第二问/results'/('final_risk_training_oof.parquet' if key=='final' else f'outer{key}_risk_training.parquet')
        f=pd.read_parquet(file);X=np.c_[np.ones(len(f)),np.sqrt(f.f1),np.sqrt(f.f2)];y=np.sqrt(f.y.to_numpy())
        # Same hierarchy as first-round risk head, with checkpoint/exploration allocation.
        u=f.drop_duplicates(['window_id','exploration']);wm=pd.Series(weights(u),index=pd.MultiIndex.from_frame(u[['window_id','exploration']]));ix=pd.MultiIndex.from_frame(f[['window_id','exploration']]);ct=f.groupby(['window_id','exploration']).size();ww=wm.reindex(ix).to_numpy()/ct.reindex(ix).to_numpy();ww/=ww.sum()
        sc=np.maximum(np.median(X,axis=0),1e-3);Z=X/sc;A=np.vstack([Z*np.sqrt(ww[:,None]),np.eye(3)*.1]);b=np.r_[y*np.sqrt(ww),np.zeros(3)];fit=lsq_linear(A,b,bounds=(0,np.inf));results[key]=dict(beta=[*(fit.x/sc).tolist(),0.],fit='nonnegative distance regression, fixed ridge')
    save(OUT/'mde_heads.json',results)

def build_banks(records,mean):return {L:make_bank(records,mean,L) for L in [.5,1.,2.]}
def generate_labels(records,mean,fold=None,continuation=None,params=None):
    banks=build_banks(records,mean);rows=[]
    for s in PRO['scenarios']:
        for w in banks[s['L']][::2]:
            # Three distinct visible histories; hidden references enter labels only.
            for history,kind in [('none',0),('uniform',1),('risk',5)]:
                if continuation is not None and kind==5:kind=6;history='corrected'
                o=replay(w,s,fold,kind=kind,model=continuation,params=params)
                legal=np.flatnonzero(o[:,17]);seed=int(hashlib.sha256((w.id+tag(s)+history).encode()).hexdigest()[:8],16);rng=np.random.default_rng(seed)
                chosen=rng.choice(legal,min(2,len(legal)),replace=False) if len(legal) else []
                selected=sum(1<<int(k) for k in chosen)
                for row in pairs(w,s,fold,kind,selected,continuation,params):
                    item=meta(w);item.update(scenario=tag(s),history=history,k=int(row[19]),dp_gap=float(row[14]),paired_gap=float(row[15]),paired_mde_gap=float(row[16]),wait_cost=float(row[17]),request_cost=float(row[18]))
                    item.update({f'f{j}':float(row[j]) for j in range(14)});rows.append(item)
    return pd.DataFrame(rows)

def label_weights(f):
    # Equal scenarios and histories, then environment/record/hand/window, then states.
    w=np.zeros(len(f));f=f.reset_index(drop=True)
    for _,g in f.groupby(['scenario','history']):
        u=g.drop_duplicates('window_id');wm=pd.Series(weights(u),index=u.window_id);count=g.groupby('window_id').size();w[g.index]=wm.reindex(g.window_id).to_numpy()/count.reindex(g.window_id).to_numpy()
    return w/w.sum()
def design(f,model):
    n=model['nf'];X=f[[f'f{j}' for j in range(n)]].to_numpy();Z=(X-np.asarray(model['center']))/np.asarray(model['scale'])
    out=np.c_[np.ones(len(f)),Z]
    if model['family']=='gam':out=np.c_[out,np.maximum(Z[:,:,None]-np.asarray(model['knots'])[None,:,:],0).reshape(len(f),-1)]
    return out
def fit_value(f,family='ridge',enhanced=False,yscale=1.):
    from sklearn.tree import DecisionTreeRegressor
    nf=14 if enhanced else 9;raw=f[[f'f{j}' for j in range(nf)]].to_numpy();center=np.median(raw,axis=0);scale=np.maximum(np.quantile(raw,.75,axis=0)-np.quantile(raw,.25,axis=0),.1);Z=(raw-center)/scale
    model=dict(family=family,nf=nf,center=center.tolist(),scale=scale.tolist(),lo=raw.min(axis=0).tolist(),hi=raw.max(axis=0).tolist(),knots=np.quantile(Z,[.25,.5,.75],axis=0).T.tolist(),yscale=yscale)
    X=design(f,model);w=label_weights(f);target=(f.paired_gap-f.dp_gap).to_numpy()/yscale;lower,upper=np.quantile(target,[.01,.99]);target=np.clip(target,lower,upper);model['target_clip']=[float(lower),float(upper)];coeff=[];trees=[]
    envs=sorted(f.environment_id.unique());model['training_environments']=envs
    for held in [None]+envs:
        use=np.ones(len(f),bool) if held is None else f.environment_id.to_numpy()!=held;ww=w[use];ww/=ww.sum();x=X[use];y=target[use]
        if family!='tree':
            alpha=PRO['models'][family]['alpha'];pen=np.ones(x.shape[1])*alpha;pen[0]=alpha*.01;b=np.linalg.solve(x.T@(ww[:,None]*x)+np.diag(pen),x.T@(ww*y));coeff.append(b.tolist())
        else:
            tree=DecisionTreeRegressor(max_depth=3,min_samples_leaf=150,random_state=PRO['seed']).fit(x[:,1:1+nf],y,sample_weight=ww);t=tree.tree_;node=np.zeros((15,5));node[:,0]=-2;node[:,2:4]=-1
            for j in range(t.node_count):node[j]=[t.feature[j],t.threshold[j],t.children_left[j],t.children_right[j],float(t.value[j].ravel()[0])]
            trees.append(node.tolist())
    model['coefficients']=coeff;model['trees']=trees;return model
def pack(model=None):
    if model is None:return np.array([0.])
    family={'ridge':1,'gam':2,'tree':3}[model['family']];nf=model['nf'];p=1+(4 if family==2 else 1)*nf;nm=len(model['trees'] if family==3 else model['coefficients'])
    arr=[family,nf,p,nm,15,0,0,*model['center'],*model['scale'],*model['lo'],*model['hi'],*np.asarray(model['knots']).ravel()]
    arr.extend(np.asarray(model['trees'] if family==3 else model['coefficients']).ravel());return np.ascontiguousarray(arr,dtype=float)
def predict_value(f,model):
    X=design(f,model)
    if model['family']!='tree':pred=X@np.asarray(model['coefficients']).T
    else:
        pred=np.zeros((len(f),len(model['trees'])))
        for m,tree in enumerate(model['trees']):
            for row in range(len(f)):
                node=0
                for _ in range(6):
                    feat,th,left,right,value=tree[node]
                    if feat<0:pred[row,m]=value;break
                    node=int(left if X[row,1+int(feat)]<=th else right)
    raw=f[[f'f{i}' for i in range(model['nf'])]].to_numpy();lo=np.array(model['lo']);hi=np.array(model['hi']);span=np.maximum(hi-lo,1e-6);ood=((raw<lo-.1*span)|(raw>hi+.1*span)).any(axis=1)
    mean=pred[:,0]*model['yscale'];spread=pred[:,1:].std(axis=1)*model['yscale'];return mean,spread,ood
