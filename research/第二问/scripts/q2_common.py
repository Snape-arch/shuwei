"""Causal Q2 experiment support. Never writes to frozen Q1 outputs."""
from pathlib import Path
import sys,json,copy,ctypes,subprocess,hashlib
from dataclasses import dataclass
import numpy as np
import pandas as pd
from scipy.optimize import lsq_linear
ROOT=Path(__file__).resolve().parents[2];BASE=ROOT/'第二问';OUT=BASE/'results'
for p in [ROOT/'第一问/scripts',ROOT/'第一问/升级研究/scripts',ROOT/'第一问/第三轮/scripts']:
    sys.path.insert(0,str(p))
import q1_common as old
from v2_models import linear_filter
from v2_data import rescale,METRIC_SCALES,weighted_quantile
ROLES=json.loads((ROOT/'第一问/升级研究/results/environment_roles.json').read_text(encoding='utf-8'))
PROTOCOL=json.loads((BASE/'配置/回放实验协议_v1.json').read_text(encoding='utf-8'))
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def save(p,v):Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def bundle(name='final_mean'):return read(ROOT/f'第一问/第三轮/results/{name}.json')
def qcal(outer=None):
    if outer is None:return read(ROOT/'第一问/第三轮/results/final_calibrators.json')['P0']
    from v3_heads import apply_head,calibrate
    f=pd.read_parquet(ROOT/f'第一问/第三轮/results/outer{outer}_calibration_base.parquet')
    return calibrate(apply_head(f,{'family':'P0'}))
def qarray(cal,source):return np.array([cal[str(h)]['sources'][source]['q95'] for h in [.1,.2,.5,1.,2.]])
def q_at(cq,age):return np.exp(np.interp(np.log(np.maximum(age,1e-12)),np.log([.1,.2,.5,1.,2.]),np.log(cq)))
_LIB=None
def backend():
    global _LIB
    if _LIB is not None:return _LIB
    src=BASE/'scripts/q2_native.c';dest=BASE/'build/q2_native.dll'
    if not dest.exists() or dest.stat().st_mtime<src.stat().st_mtime:
        subprocess.run(['C:/Program Files/LLVM/bin/clang.exe','--target=x86_64-w64-windows-gnu','--sysroot=D:/mingw64','-std=c11','-O3','-shared','-fuse-ld=lld','-L','D:/mingw64/lib/gcc/x86_64-w64-mingw32/8.1.0','-L','D:/mingw64/x86_64-w64-mingw32/lib',str(src),'-o',str(dest)],check=True)
    _LIB=ctypes.CDLL(str(dest));dp=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS');ip=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
    _LIB.replay.argtypes=[ctypes.c_int,dp,dp,ip,dp,dp]+[ctypes.c_double]*3+[ctypes.c_int,ctypes.c_double,ctypes.c_int]+[ctypes.c_double]*2+[dp,dp]+[ctypes.c_double]*2+[ctypes.c_uint64,dp]
    _LIB.replay.restype=None;return _LIB
@dataclass
class Window:
    r:object;rows:np.ndarray;t:np.ndarray;z:np.ndarray;bad:np.ndarray;good:np.ndarray;x:np.ndarray;P:np.ndarray;q:float;noise:float;cohort:str;id:str;length:float
def make_bank(records,mean,L=1.):
    bank=[]
    for r,rr in zip(records,rescale(records,mean['scales'])):
        pp=mean['parameters'][r.dataset];post=linear_filter(rr,pp,2,4.,False)
        factor=rr.scale/r.scale
        origins=np.unique(np.searchsorted(r.t,np.arange(r.t[0]+.5,r.t[-1]-L+1e-8,1.)-1e-8))
        for i in origins:
            if not r.good[i]:continue
            idx=np.searchsorted(r.t,r.t[i]+np.arange(round(L/.1)+1)*.1-1e-8)
            if idx[-1]>=len(r.t) or np.any(np.diff(idx)<=0):continue
            if np.any(r.gap[i+1:idx[-1]+1]) or np.max(r.t[idx]-(r.t[i]+np.arange(len(idx))*.1))>1.5*np.median(np.diff(r.t)):continue
            good=np.ascontiguousarray(r.good[idx]);cohort='qualified' if r.good[i:idx[-1]+1].all() else 'natural_stress'
            if not good[1:].any():continue
            wid=f'{r.episode_uuid}|{r.hand}|{int(i)}|{L:g}'
            bank.append(Window(r,idx,np.ascontiguousarray(r.t[idx]-r.t[i]),np.ascontiguousarray(r.z[idx]),np.ascontiguousarray(r.bad[idx]),good,
                np.ascontiguousarray(post[i,:6]*factor),np.ascontiguousarray(post[i,[9,10,13]]*factor**2),float(pp['q']*factor**2),float(pp['r']*factor**2),cohort,wid,L))
    return bank
def quality_fit(records):
    result={}
    for source in old.SOURCES:
        counts=np.ones((2,2))*.5
        for r in records:
            if r.dataset!=source:continue
            ix=np.searchsorted(r.t,np.arange(r.t[0],r.t[-1]-.2,.2));jx=np.searchsorted(r.t,r.t[ix]+.2-1e-8)
            m=jx<len(r.t);np.add.at(counts,(r.bad[ix[m]],r.bad[jx[m]]),1)
        prob=counts[:,1]/counts.sum(axis=1);lam=float(np.clip(prob[1]-prob[0],1e-5,.99999))
        result[source]=dict(pi=float(prob[0]/(1-prob[1]+prob[0])),rate=float(-np.log(lam)/.2),transition=prob.tolist(),counts=counts.tolist())
    return result
def uniform_mask(n,B):
    indices=np.unique(np.clip(np.round(np.arange(1,B+1)*n/(B+1)).astype(int),1,n-1));return sum(1<<int(i) for i in indices)
def run(w,kind,B=2,delay=.1,threshold=0.,beta=None,lam=0.,cq=None,quality=None,mask=None):
    if beta is None:beta=[0,1,0,0]
    if cq is None:cq=np.ones(5)
    if quality is None:quality={'pi':.005,'rate':5.}
    if mask is None:mask=uniform_mask(len(w.t)-1,B)
    out=np.zeros((len(w.t),15))
    backend().replay(len(w.t)-1,w.t,w.z,w.bad,w.x,w.P,w.q,w.noise,4.,B,delay,kind,threshold,lam,np.ascontiguousarray(beta,dtype=float),np.ascontiguousarray(cq,dtype=float),quality['pi'],quality['rate'],mask,out)
    return out
def meta(w):return dict(window_id=w.id,dataset=w.r.dataset,environment_id=w.r.environment_id,episode_uuid=w.r.episode_uuid,hand=w.r.hand,split=w.r.split,cohort=w.cohort,window_s=w.length,origin_row=int(w.rows[0]))
def weights(f):
    """Environment -> record -> hand -> window. f has one row per window."""
    g=f.groupby(['environment_id','episode_uuid','hand'],sort=False).size().rename('n').reset_index()
    g['hands']=g.groupby(['environment_id','episode_uuid'])['hand'].transform('nunique')
    g['records']=g.groupby('environment_id')['episode_uuid'].transform('nunique')
    g['w']=1/g.n/g.hands/g.records/f.environment_id.nunique()
    return g.set_index(['environment_id','episode_uuid','hand']).w.reindex(pd.MultiIndex.from_frame(f[['environment_id','episode_uuid','hand']])).to_numpy()
def window_score(w,o,cq):
    use=w.good.copy();use[0]=False;err2=np.sum((o[:,:3]-w.z)**2,axis=1);r2=2*q_at(cq,o[:,4])*o[:,3]
    ratio=err2[use]/r2[use];requests=np.flatnonzero(o[:,7]);arrivals=np.flatnonzero(o[:,8]);
    d=meta(w);d.update(mse=float(err2[use].mean()),mde=float(np.sqrt(err2[use]).mean()),requests=int(len(requests)),point_coverage=float((ratio<=1).mean()),path_covered=bool((ratio<=1).all()),path_score=float(ratio.max()),mean_radius=float(np.sqrt(r2[use]).mean()),scored_checkpoints=int(use.sum()),waiting_s=float(sum(w.t[k]+.1 for k in [])),nodes=float(o[:,14].sum()))
    return d
def summarize(f,keys=['method']):
    rows=[]
    for key,g in f.groupby(keys,sort=False):
        if not isinstance(key,tuple):key=(key,)
        w=weights(g);d=dict(zip(keys,key));d.update(windows=len(g),environments=int(g.environment_id.nunique()))
        for field in ['mse','mde','requests','point_coverage','path_covered','mean_radius','nodes']:
            if field in g:d[field]=float(w@g[field].to_numpy(float))
        d['rmse']=float(np.sqrt(d['mse']));rows.append(d)
    return pd.DataFrame(rows)
def exploration(bank,cal,quality,seed=20261121):
    rows=[];rng=np.random.default_rng(seed)
    for w in bank:
        n=len(w.t)-1
        for name,kind,B,d in [('none',0,0,.1),('uniform',1,2,.1),('random',1,4,.2),('fast',1,2,0.)]:
            mask=None
            if name=='random':mask=sum(1<<int(i) for i in rng.choice(np.arange(1,n),min(4,n-1),replace=False))
            o=run(w,kind,B,d,quality=quality[w.r.dataset],mask=mask);err=np.sum((o[:,:3]-w.z)**2,axis=1)
            a=(1-np.exp(-4*o[:,4]))/4
            for k in np.flatnonzero(w.good & (np.arange(n+1)>0)):
                rows.append(dict(**meta(w),exploration=name,k=int(k),y=float(err[k]),f0=1.,f1=3*o[k,3],f2=float(a[k]**2*o[k,5]),f3=3*o[k,3]*o[k,6],after_bad=bool(o[k,6])))
    return pd.DataFrame(rows)
def fit_head(f,quality=False):
    # Allocate equal weight to each exploration schedule and each checkpoint within a window.
    key=['window_id','exploration'];u=f.drop_duplicates(key);w0=weights(u)
    mapping=pd.Series(w0,index=pd.MultiIndex.from_frame(u[key]));count=f.groupby(key).size()
    ix=pd.MultiIndex.from_frame(f[key]);w=mapping.reindex(ix).to_numpy()/count.reindex(ix).to_numpy();w/=w.sum()
    p=4 if quality else 3;X=f[[f'f{i}' for i in range(p)]].to_numpy();y=f.y.to_numpy()
    # Sparse quality columns have 75th percentile zero. Positive-value median
    # prevents an almost-zero scaling from silently nullifying ridge shrinkage.
    scale=np.array([max(float(np.median(c[c>0])) if np.any(c>0) else 1.,1e-6) for c in X.T])
    bad=f[f.after_bad];supported=len(bad)>=50 and bad.environment_id.nunique()>=3
    if quality and not supported:p=3;X=X[:,:3];scale=scale[:3]
    penalty=np.ones(p)*.01;penalty[0]=.001
    if p==4:penalty[3]=1.
    Z=X/scale;norm=float(w@y);A=np.vstack([Z*np.sqrt(w[:,None]),np.diag(np.sqrt(penalty))]);target=np.r_[y*np.sqrt(w),np.zeros(p)]
    fit=lsq_linear(A,target,bounds=(0,np.inf),tol=1e-10);beta=np.zeros(4);beta[:p]=fit.x/scale
    return dict(beta=beta.tolist(),training_mse=float(w@(X@beta[:p]-y)**2),training_target_mean=norm,quality_supported=bool(supported),qualified_after_bad_rows=len(bad),after_bad_environments=int(bad.environment_id.nunique()),feature_scale=scale.tolist(),fit_success=bool(fit.success))
