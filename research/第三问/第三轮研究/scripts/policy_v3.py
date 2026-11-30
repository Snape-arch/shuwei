import os,sys
os.environ['OMP_NUM_THREADS']='1';os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['MKL_NUM_THREADS']='1'
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R.parent/'第二轮研究/scripts'))
from policy_v2 import *
import ctypes,subprocess,pickle,copy
RES=R/'results';NF=20;_NATIVE=None
def native():
    global _NATIVE
    if _NATIVE is None:
        src=R/'scripts/native_v3.c';dll=R/'build/native_v3_plus.dll';ext=R/'scripts/native_extension.inc'
        if not src.exists():src.write_text((FIRST/'scripts/q3_native.c').read_text(encoding='utf-8')+'\n#include "native_extension.inc"\n',encoding='utf-8')
        if not dll.exists() or max(src.stat().st_mtime,ext.stat().st_mtime)>dll.stat().st_mtime:
            subprocess.run(['C:/Program Files/LLVM/bin/clang.exe','--target=x86_64-w64-windows-gnu','--sysroot=D:/mingw64','-std=c11','-O3','-shared','-fuse-ld=lld','-L','D:/mingw64/lib/gcc/x86_64-w64-mingw32/8.1.0','-L','D:/mingw64/x86_64-w64-mingw32/lib',str(src),'-o',str(dll)],check=True)
        _NATIVE=ctypes.CDLL(str(dll));d=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS');i=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
        _NATIVE.evaluate3.argtypes=[ctypes.c_int]*4+[d,d,d,i,i,d,d,d,i,d,i,ctypes.c_int]+[ctypes.c_double]*4+[d];_NATIVE.evaluate3.restype=None
        _NATIVE.deep3.argtypes=[ctypes.c_int]*5+[d,d,d,i,i,d,d,d,i,d]+[ctypes.c_double]*4+[d];_NATIVE.deep3.restype=None
    return _NATIVE
def affine(model,a=0.,b=1.):
    model=copy.deepcopy(model);model.cache={}
    for fam,(mu,C) in model.params.items():
        mu=mu.copy();C=C.copy();mu[-1]=a+b*mu[-1];C[-1,:]*=b;C[:,-1]*=b;model.params[fam]=(mu,C)
    return model
def information_shrink(model,eta):
    model=copy.deepcopy(model);model.cache={}
    for fam,(mu,C) in model.params.items():
        strength=eta[fam] if isinstance(eta,dict) else eta;C=C.copy();C[:-1,-1]*=strength;C[-1,:-1]*=strength;model.params[fam]=(mu.copy(),C)
    return model
class Policy3(RoundPolicy):
    def __init__(self,J,families,case,model,spec,value=None):
        super().__init__(J,families,case,model,spec);self.spec=spec;self.value=value;self.native_operations=0;self.certified=0;self.base_model=model;self.feedback_summary={}
        if spec.get('feedback'):self.feedback_prior=spec.get('feedback_prior',read(RES/'feedback_prior.json')['tau'])
    def update_feedback(self,v,alpha,beta):
        grid=np.linspace(-2.,2.,81);params={};summary={}
        for fam in FAMILY:
            tau=self.feedback_prior[fam]*self.spec.get('tau_scale',1.);logw=-.5*(grid/max(tau,.05))**2;errors=[]
            for i,f in enumerate(self.families):
                if f!=fam or not np.isfinite(v.feedback[i]):continue
                y=np.log(max(1.2,(v.feedback[i]-beta)/alpha));m,s=self.base_model.predict_log(fam,0,np.asarray(v.observed[i])[:self.base_model.rank]);errors.append(y-float(m));logw+=-.5*((y-m-grid)/s)**2-log_ndtr((m+grid-LOW)/s)
            logw-=logw.max();ww=np.exp(logw);ww/=ww.sum();mean=float(ww@grid) if errors else 0.;var=float(ww@((grid-mean)**2))
            if self.spec['feedback']=='naive':mean=float(np.clip(np.mean(errors),-2,2)) if errors else 0.;var=0.
            mu,C=self.base_model.params[fam];mu=mu.copy();mu[-1]+=mean;C=C.copy()
            if self.spec['feedback']=='moments':C[-1,-1]+=var
            params[fam]=(mu,C);summary[fam]=dict(observed=len(errors),posterior_mean=mean,posterior_sd=np.sqrt(var))
        updated=copy.copy(self.base_model);updated.params=params;updated.cache={};self.model=updated;self.feedback_summary=summary
    def evaluate3(self,v,actions,dur,pred,a,b,policies=None,depth=None):
        pol=np.ascontiguousarray(policies if policies is not None else self.spec.get('policies',[0]),np.int32);M=len(dur);aa=np.asarray([[{'stop':0,'execute':1,'wait':3,'continue':4}[t],-1 if i is None else i] for t,i,_ in actions],np.int32);av=np.asarray([v.time+x if t=='wait' else x for t,i,x in actions],float);out=np.zeros((len(pol),len(actions),M,NF+5));cur=np.asarray([v.time,v.cost,v.zone,v.reviews]);masks=np.array([v.done,v.attempted,v.actions],np.int32)
        native().evaluate3(len(self.J),M,len(actions),len(pol),self.J,ZONES,cur,masks,np.asarray(v.levels,np.int32),np.asarray(v.completions,float),np.ascontiguousarray(dur),np.ascontiguousarray(pred),aa,av,pol,self.spec.get('depth',1) if depth is None else depth,self.case['horizon_s'],self.case['cost_budget'],a,b,out)
        self.work+=len(pol)*len(actions)*M;self.native_operations+=int(out[:,:,:,-1].sum());return out
    def corrected(self,out):
        vals=out[:,:,:,:4].copy()
        if self.spec.get('value') and self.value is not None:
            features=out[:,:,:,4:4+NF];corr=self.value.predict(features.reshape(-1,NF)).reshape(features.shape[:-1]);bound=features[:,:,:,3];corr=np.clip(corr,-bound,bound)
            vals[:,:,:,0]+=self.spec.get('value_scale',1.)*self.J[:,2].sum()*corr
        return vals
    def act(self,v,alpha=1.,beta=.5):
        if self.spec.get('feedback'):self.update_feedback(v,alpha,beta)
        if self.spec.get('legacy'):
            oldspec=self.spec;self.spec=dict(label='legacy',M=self.M,adaptive=True)
            try:action,diag=super().act(v,alpha,beta)
            except ValueError as error:
                if 'max' not in str(error) or 'empty' not in str(error):raise
                fallback=Policy3(self.J,self.families,self.case,self.model,dict(label='legacy_legal_fallback',M=64,policies=[0]));action,diag=fallback.act(v,alpha,beta);diag['legacy_legal_fallback']=True;self.work+=fallback.work;self.native_operations+=fallback.native_operations;self.diagnostics.append(diag)
            finally:self.spec=oldspec
            return action,diag
        tic=time.perf_counter();before=self.work;ops=self.native_operations;cur=self.beliefs(v,alpha,beta);actions,_=self.candidates(v,cur);dur,pred=self.samples(v,alpha,beta,max(64,self.M));dur=dur[:self.M];pred=pred[:self.M];pol=self.spec.get('policies',[0]);depth=self.spec.get('depth',1)
        if self.spec.get('adaptive_depth'):
            ready=[i for t,i,_ in actions if t=='execute'];remaining=(self.case['horizon_s']-v.time)/self.case['horizon_s'];critical=any(self.J[i,5]>0 for i in ready);tight=any(0<self.J[i,1]-v.time-cur[i,0]<20 for i in ready)
            depth=3 if critical and tight else 2 if critical or remaining<.4 else 1
        certified=False
        if self.spec.get('confidence') or self.spec.get('empirical'):
            out=self.evaluate3(v,actions,dur[:16],pred[:16],alpha,beta,depth=depth);used=16;active=list(range(len(actions)));K=max(1,len(actions)*(len(actions)-1)//2*3);delta=.005;W=self.J[:,2].sum()
            for target in [32,64]:
                vv=self.corrected(out);mu=vv[0].mean(axis=1);best=max(active,key=lambda k:tuple(np.round(mu[k],10)));good=[];certified=True
                for k in active:
                    if k==best:good.append(k);continue
                    diff=(vv[0,best,:,0]-vv[0,k,:,0])/W;n=len(diff);logh=np.log(4*K/.05);loge=np.log(8*K/.05);span=3. if self.spec.get('value') else 1.;rad=min(span*np.sqrt(2*logh/n),np.sqrt(2*diff.var(ddof=1)*loge/n)+14*span*loge/(3*(n-1)))
                    if self.spec.get('empirical'):rad=1.5*diff.std(ddof=1)/np.sqrt(n);delta=0.
                    if diff.mean()-rad < -delta:certified=False
                    if diff.mean()-rad<=delta:good.append(k)
                active=good
                if certified:break
                extra=self.evaluate3(v,[actions[k] for k in active],dur[used:target],pred[used:target],alpha,beta,depth=depth);ext=np.repeat(out.mean(axis=2,keepdims=True),target-used,axis=2)
                for j,k in enumerate(active):ext[:,k]=extra[:,j]
                out=np.concatenate([out,ext],axis=2);used=target
            means=self.corrected(out).mean(axis=2);j=max(active,key=lambda k:tuple(np.round(means[0,k],10)));h=0
            if self.spec.get('empirical'):certified=False
        else:
            out=self.evaluate3(v,actions,dur,pred,alpha,beta,depth=depth);values=self.corrected(out)
            if self.spec.get('cvar'):
                scores=values[:,:,:,0];worst=np.sort(scores,axis=2)[:,:,:max(1,int(.2*self.M))].mean(axis=2);mean=values.mean(axis=2);mean[:,:,0]=(1-self.spec['cvar'])*mean[:,:,0]+self.spec['cvar']*worst
            else:mean=values.mean(axis=2)
            h,j=max(((h,j) for h in range(len(pol)) for j in range(len(actions))),key=lambda x:tuple(np.round(mean[x],10)));used=self.M
            if self.spec.get('deep'):
                shortlist=sorted(range(len(actions)),key=lambda k:tuple(mean[0,k]),reverse=True)[:self.spec.get('beam',2)];aa=np.array([[{'stop':0,'execute':1,'wait':3}[actions[k][0]],-1 if actions[k][1] is None else actions[k][1]] for k in shortlist],np.int32);av=np.array([v.time+actions[k][2] if actions[k][0]=='wait' else actions[k][2] for k in shortlist],float);O=self.spec.get('outer',8);I=self.spec.get('inner',8);deep=np.zeros((len(shortlist),O,6))
                native().deep3(len(self.J),len(dur),len(shortlist),O,I,self.J,ZONES,np.array([v.time,v.cost,v.zone,v.reviews]),np.array([v.done,v.attempted,v.actions],np.int32),np.asarray(v.levels,np.int32),np.asarray(v.completions,float),np.ascontiguousarray(dur),np.ascontiguousarray(pred),aa,av,self.case['horizon_s'],self.case['cost_budget'],alpha,beta,deep)
                for z,k in enumerate(shortlist):mean[0,k]+=self.spec.get('deep_scale',1.)*deep[z,:,:4].mean(axis=0)
                self.work+=int(deep[:,:,5].sum());self.native_operations+=int(deep[:,:,4].sum());h=0;j=winner(mean[0]);depth=2
        action=actions[j];diag=dict(policy_ms=(time.perf_counter()-tic)*1000,action_scenarios=self.work-before,native_operations=self.native_operations-ops,mc_scenarios=used,lookahead_depth=depth,continuation_policy=pol[h],confidence_certified=certified,rollout_candidates=len(actions),review_candidates=0,review_evaluated=0)
        diag['generated_scenarios']=max(64,self.M)
        if self.spec.get('feedback'):diag['feedback_beliefs']=json.dumps(self.feedback_summary)
        self.diagnostics.append(diag);return action,diag
