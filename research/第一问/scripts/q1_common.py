"""Data, fixed evaluation windows and optimized isotropic KF. AI-assisted 2026-11-20."""
from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
import ctypes, hashlib, json, subprocess, shutil, time
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'第一问'; OUT=BASE/'results'; OUT.mkdir(exist_ok=True)
CFG=json.loads((BASE/'配置/状态与评价协议_v1.json').read_text(encoding='utf-8'))
EXP=json.loads((BASE/'配置/实验实现_v1_1.json').read_text(encoding='utf-8'))
SCALES=json.loads((BASE/'audit/protocol_support_summary.json').read_text(encoding='utf-8'))['source_length_scales_train_only']
SOURCES=['EgoDemo','EgoPro','EgoStandard']

def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def save_json(path,obj):
    Path(path).parent.mkdir(parents=True,exist_ok=True)
    Path(path).write_text(json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')

@dataclass
class Record:
    dataset:str
    episode_uuid:str
    environment_id:str
    hand:str
    split:str
    t:np.ndarray
    z:np.ndarray
    bad:np.ndarray
    gap:np.ndarray
    good:np.ndarray
    frame:np.ndarray
    scale:float
    raw_first:np.ndarray
    warm:np.ndarray
    fit_weight:float=0.0
    windows:pd.DataFrame|None=None

def load_records(split,allow_test=False):
    if split=='test' and not allow_test: raise RuntimeError('Test requires explicit frozen evaluation stage.')
    df=pd.read_parquet(ROOT/CFG['data']['processed_split_directory']/f'{split}_hand_observations.parquet')
    assert set(df.split)=={split}
    records=[]
    for (uid,hand),g in df.groupby(['episode_uuid','hand'],sort=True):
        g=g.sort_values('timestamp_s');t=np.ascontiguousarray(g.timestamp_s.to_numpy(float))
        raw=g[CFG['data']['input_position_columns']].to_numpy(float)
        assert np.isfinite(raw).all() and (np.diff(t)>0).all()
        source=g.dataset.iloc[0];scale=SCALES[source]
        gap=np.ascontiguousarray(g.gap_before.to_numpy(np.int32));block=np.cumsum(gap)
        warm=np.zeros(len(t),bool)
        for b in np.unique(block):
            inds=np.flatnonzero(block==b);warm[inds]=t[inds]-t[inds[0]]>=0.5-1e-6
        r=Record(source,uid,g.environment_id.iloc[0],hand,split,t,
                 np.ascontiguousarray((raw-raw[0])/scale),
                 np.ascontiguousarray(g.is_bad_source.to_numpy(np.int32)),gap,
                 g.reference_candidate.to_numpy(bool),g.frame_index.to_numpy(np.int64),
                 scale,raw[0].copy(),warm)
        r.windows=make_windows(r);records.append(r)
    for source in SOURCES:
        rs=[r for r in records if r.dataset==source]
        envs=sorted({r.environment_id for r in rs})
        for e in envs:
            er=[r for r in rs if r.environment_id==e]
            for r in er:r.fit_weight=1./len(envs)/len(er)
    return records

def make_windows(r):
    f=CFG['forecast'];t=r.t;eps=f['numeric_time_tolerance_s'];dt=float(np.median(np.diff(t)))
    block=np.cumsum(r.gap);finite=np.isfinite(r.z).all(axis=1)
    bprefix=np.r_[0,np.cumsum(r.bad)];nprefix=np.r_[0,np.cumsum(~r.good)]
    origins=[]
    for b in np.unique(block):
        inds=np.flatnonzero(block==b);start,stop=inds[0],inds[-1]
        grid=np.arange(t[start]+f['warmup_s'],t[stop]+eps,f['origin_stride_s'])
        for i in np.unique(np.searchsorted(t,grid-eps)):
            if i>stop or not finite[i]:continue
            left=max(start,int(np.searchsorted(t,t[i]-f['history_summary_window_s']-eps)))
            if int(finite[left:i+1].sum())>=f['minimum_history_samples']:origins.append((int(i),left))
    rows=[]
    for h in f['primary_horizons_s']+f['exploratory_horizons_s']:
        for i,left in origins:
            j=int(np.searchsorted(t,t[i]+h-eps))
            if j>=len(t) or block[j]!=block[i] or t[j]-t[i]>h+1.5*dt:continue
            rows.append((i,j,h,float(t[j]-t[i]),bool(r.good[j]),bool(r.bad[i]),bool(r.bad[j]),
                         bool(bprefix[i+1]-bprefix[left]),bool(nprefix[j+1]-nprefix[i]==0)))
    return pd.DataFrame(rows,columns=['origin_row','target_row','horizon_s','actual_lead_s',
                        'target_reference_candidate','origin_bad','target_bad',
                        'history_bad_within_0p5s','all_good_path'])

_LIB=None
def compile_backend():
    global _LIB
    src=BASE/'scripts/kf_core.cpp';dest=BASE/'build/kf_core.dll';dest.parent.mkdir(exist_ok=True)
    if not dest.exists() or src.stat().st_mtime>dest.stat().st_mtime:
        clang=Path('C:/Program Files/LLVM/bin/clang.exe')
        if clang.exists() and Path('D:/mingw64').exists():
            command=[str(clang),'--target=x86_64-w64-windows-gnu','--sysroot=D:/mingw64','-x','c','-std=c11','-O3','-shared','-fuse-ld=lld',
                     '-L','D:/mingw64/lib/gcc/x86_64-w64-mingw32/8.1.0','-L','D:/mingw64/x86_64-w64-mingw32/lib',str(src),'-o',str(dest)]
        else:
            compiler=shutil.which('gcc')
            if not compiler:raise RuntimeError('A working C compiler is required; see Python reference for model equations.')
            command=[compiler,'-x','c','-O3','-std=c11','-shared','-static-libgcc',str(src),'-o',str(dest)]
        subprocess.run(command,check=True)
    _LIB=ctypes.CDLL(str(dest))
    dp=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')
    ip=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
    _LIB.run_kf.argtypes=[ctypes.c_int,dp,dp,ip,ip]+[ctypes.c_double]*4+[ctypes.c_int]+[ctypes.c_double]*4+[dp]
    _LIB.run_kf.restype=ctypes.c_int
    return dest

def run_kf(r,params,settings=None):
    global _LIB
    if _LIB is None:compile_backend()
    s=settings or {};o=np.empty((len(r.t),14),np.float64)
    status=_LIB.run_kf(len(r.t),r.t,r.z,r.bad,r.gap,
        params['q'],params['r'],params['vvar'],params.get('lambda',1.) if s.get('quality',False) else 1.,
        int(s.get('drop',False)),s.get('gain',0.),params.get('ascale',1.),s.get('tau',1e30),s.get('gamma',0.),o)
    if status:raise RuntimeError(f'KF status {status}: {r.episode_uuid}/{r.hand}')
    return o

def transition_arrays(h,gamma,q):
    h=np.asarray(h,float)
    if gamma<1e-8:
        A=h;E=np.ones_like(h);qpp=q*h**3/3;qpv=q*h**2/2;qvv=q*h
    else:
        E=np.exp(-gamma*h);A=-np.expm1(-gamma*h)/gamma;B=-np.expm1(-2*gamma*h)/(2*gamma)
        qpp=q*(h-2*A+B)/gamma**2;qpv=q*(A-B)/gamma;qvv=q*B
    return A,E,qpp,qpv,qvv

def linear_predictions(r,w,degree,windows):
    origins=windows.origin_row.to_numpy(int);pred=np.empty((len(windows),3));failed=np.zeros(len(windows),bool)
    cache={}
    for i in np.unique(origins):
        lo=int(np.searchsorted(r.t,r.t[i]-w-1e-6));xx=(r.t[lo:i+1]-r.t[i])/w
        z=r.z[lo:i+1];finite=np.isfinite(z).all(axis=1)
        if finite.sum()<max(3,degree+1,5 if degree==2 else 3):cache[i]=None
        else:cache[i]=np.linalg.lstsq(np.vander(xx[finite],degree+1,increasing=True),z[finite],rcond=None)[0]
    for k,(i,h) in enumerate(zip(origins,windows.actual_lead_s)):
        coef=cache[i]
        if coef is None:pred[k]=r.z[i];failed[k]=True
        else:pred[k]=(h/w)**np.arange(degree+1)@coef
    return pred,failed

def predict_record(r,spec,params):
    start=time.perf_counter();w=r.windows[r.windows.target_reference_candidate].copy()
    i=w.origin_row.to_numpy(int);j=w.target_row.to_numpy(int);h=w.actual_lead_s.to_numpy(float)
    kind=spec['kind'];failed=np.zeros(len(w),bool);var=np.full(len(w),np.nan)
    filter_output=None
    if kind=='hold':pred=r.z[i].copy()
    elif kind=='poly':pred,failed=linear_predictions(r,spec['window'],spec['degree'],w)
    else:
        filter_output=run_kf(r,params,spec)
        A,E,qpp,qpv,qvv=transition_arrays(h,spec.get('gamma',0),filter_output[i,10])
        pred=filter_output[i,:3]+A[:,None]*filter_output[i,3:6]
        var=filter_output[i,6]+2*A*filter_output[i,7]+A*A*filter_output[i,8]+qpp+params['r']
    invalid=~np.isfinite(pred).all(axis=1);failed|=invalid;pred[invalid]=r.z[i[invalid]]
    err=np.linalg.norm(pred-r.z[j],axis=1)
    w['dataset']=r.dataset;w['episode_uuid']=r.episode_uuid;w['environment_id']=r.environment_id
    w['hand']=r.hand;w['split']=r.split
    w['distance_normalized']=err;w['distance_source']=err*r.scale;w['squared_distance_source']=(err*r.scale)**2
    w['squared_distance_normalized']=err**2;w['fallback']=failed;w['source_scale']=r.scale
    for k,a in enumerate('xyz'):w['prediction_'+a+'_source']=pred[:,k]*r.scale+r.raw_first[k]
    w['variance_normalized']=var
    valid=np.isfinite(var)&(var>0)&(~invalid)
    nll=np.full(len(w),np.nan);mahal=np.full(len(w),np.nan)
    nll[valid]=.5*(err[valid]**2/var[valid]+3*np.log(var[valid])+3*np.log(2*np.pi))
    mahal[valid]=err[valid]**2/var[valid]
    w['nll_normalized']=nll;w['nll_source']=nll+3*np.log(r.scale);w['mahalanobis2']=mahal
    for level,c in [(90,6.251388631170325),(95,7.814727903251179)]:
        w[f'covered{level}']=np.where(valid,mahal<=c,np.nan)
        w[f'radius{level}_normalized']=np.where(valid,np.sqrt(c*var),np.nan)
    elapsed=time.perf_counter()-start
    w['record_runtime_s']=elapsed
    return w,filter_output

def macro_table(predictions,group_columns):
    keys=list(group_columns)+['environment_id','episode_uuid','hand']
    metrics=['distance_source','distance_normalized','squared_distance_source','squared_distance_normalized',
             'nll_normalized','nll_source','covered90','covered95','radius90_normalized','radius95_normalized','fallback']
    hand=predictions.groupby(keys,dropna=False)[metrics].mean().reset_index()
    quant=predictions.groupby(keys).distance_source.quantile([.5,.9]).unstack().reset_index().rename(columns={.5:'median_distance_source',.9:'P90_distance_source'})
    hand=hand.merge(quant,on=keys)
    fields=metrics+['median_distance_source','P90_distance_source']
    record=hand.groupby(list(group_columns)+['environment_id','episode_uuid'])[fields].mean().reset_index()
    env=record.groupby(list(group_columns)+['environment_id'])[fields].mean().reset_index()
    overall=env.groupby(list(group_columns))[fields].mean().reset_index()
    for v in [env,overall]:
        v['RMSE_3D_source']=np.sqrt(v.squared_distance_source)
        v['RMSE_3D_normalized']=np.sqrt(v.squared_distance_normalized)
    counts=predictions.groupby(list(group_columns)).agg(windows=('distance_source','size'),environments=('environment_id','nunique'),records=('episode_uuid','nunique')).reset_index()
    overall=overall.merge(counts,on=list(group_columns))
    return overall,env

def selection_score(predictions):
    p=predictions[predictions.horizon_s.isin(CFG['forecast']['primary_horizons_s'])]
    _,env=macro_table(p,['horizon_s'])
    return float(env.groupby('horizon_s').distance_normalized.mean().mean())
