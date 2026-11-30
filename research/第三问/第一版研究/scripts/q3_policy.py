"""Causal policy API: public job table, current View, and a frozen model only."""
from q3_planner import *
import ctypes,subprocess
_DLL=None
def backend():
    global _DLL
    if _DLL is not None:return _DLL
    src=BASE/'scripts/q3_native.c';dst=BASE/'build/q3_native.dll'
    if not dst.exists() or dst.stat().st_mtime<src.stat().st_mtime:
        subprocess.run(['C:/Program Files/LLVM/bin/clang.exe','--target=x86_64-w64-windows-gnu','--sysroot=D:/mingw64','-std=c11','-O3','-shared','-fuse-ld=lld','-L','D:/mingw64/lib/gcc/x86_64-w64-mingw32/8.1.0','-L','D:/mingw64/x86_64-w64-mingw32/lib',str(src),'-o',str(dst)],check=True)
    _DLL=ctypes.CDLL(str(dst));d=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS');i=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
    _DLL.evaluate.argtypes=[ctypes.c_int]*3+[d,d,d,i,i,d,d,d,i,d]+[ctypes.c_double]*2+[ctypes.c_int]*2+[ctypes.c_double]*2+[d];_DLL.evaluate.restype=None
    _DLL.evaluate_routes.argtypes=[ctypes.c_int]*3+[d,d,d,i,d,d,i]+[ctypes.c_double]*2+[d];_DLL.evaluate_routes.restype=None
    return _DLL

class Policy:
    def __init__(self,J,families,case,model,method='SAA_rolling',M=32,topk=3,margin=.5,screen_audit=False):
        self.J=np.ascontiguousarray(J,float);self.families=list(families);self.case=case;self.model=model;self.method=method;self.M=M;self.topk=topk;self.margin=margin;self.rng=np.random.default_rng(82137);self.static=None;self.screen_audit=screen_audit;self.cp_records=[];self.diagnostics=[]
    def beliefs(self,v,alpha,beta):
        out=[]
        for i,q in enumerate(v.levels):
            if v.attempted&(1<<i):out.append([1.2,0.,1.,.2,0.]);continue
            loc,sd=self.model.predict_log(self.families[i],q,v.observed[i]);mean,dev=stats(loc,sd);b=.2
            if self.method=='reserve_mean':b=float(alpha*mean+beta)
            elif self.method=='reserve_q90':b=float(alpha*quantile(loc,sd,.9)+beta)
            out.append([float(alpha*mean+beta),float(loc),float(sd),b,float(alpha*dev)])
        return np.asarray(out)
    def candidates(self,v,current):
        H=self.case['horizon_s'];B=self.case['cost_budget'];K=self.case['observation_limit'];exe=[];rev=[]
        for i,r in enumerate(self.J):
            if v.attempted&(1<<i) or r[0]>v.time+1e-9:continue
            if v.levels[i]<2 and v.reviews<K and v.cost+1<=B+1e-9 and v.time+1<=H+1e-9:rev.append(('review',i,0.))
            D=float(np.linalg.norm(ZONES[v.zone]-ZONES[int(r[3])]))
            if (v.done&int(r[4]))==int(r[4]) and v.cost+2+.1*current[i,3]+.2*D<=B+1e-9 and v.time+D+.5+current[i,3]<=H+1e-9:exe.append(('execute',i,float(current[i,3])))
        fut=[r[0] for i,r in enumerate(self.J) if not(v.attempted&(1<<i)) and r[0]>v.time+1e-9 and r[0]<=H]
        if fut:exe.append(('wait',None,float(min(fut)-v.time)))
        exe.append(('stop',None,0.));return exe,rev
    def scenarios(self,v,alpha,beta):
        n=len(self.J);dur=np.empty((self.M,n));pred=np.empty((self.M,n,4,5))
        for i,fam in enumerate(self.families):
            if v.attempted&(1<<i):dur[:,i]=1.2;pred[:,i]=[1.2,0.,1.,.2,0.];continue
            Z=self.model.draw_job(fam,v.levels[i],v.observed[i],self.M,self.rng);dur[:,i]=alpha*np.exp(Z[:,-1])+beta
            for level in range(-1,3):
                loc,sd=self.model.predict_log(fam,level,Z[:,:self.model.rank*(level+1)]);mean,dev=stats(loc,sd);b=np.full(self.M,.2)
                if self.method=='reserve_mean':b=alpha*mean+beta
                elif self.method=='reserve_q90':b=alpha*quantile(loc,sd,.9)+beta
                pred[:,i,level+1,0]=alpha*mean+beta;pred[:,i,level+1,1]=loc;pred[:,i,level+1,2]=sd;pred[:,i,level+1,3]=b;pred[:,i,level+1,4]=alpha*dev
        return np.ascontiguousarray(dur),np.ascontiguousarray(pred)
    def evaluate(self,v,actions,dur,pred,alpha,beta):
        types={'stop':0,'execute':1,'review':2,'wait':3};aa=np.asarray([[types[a],-1 if i is None else i] for a,i,_ in actions],np.int32);values=np.asarray([v.time+x if a=='wait' else x for a,i,x in actions],float);out=np.zeros((len(actions),self.M,4));cur=np.array([v.time,v.cost,v.zone,v.reviews]);masks=np.array([v.done,v.attempted,v.actions],np.int32);lev=np.asarray(v.levels,np.int32);C=np.asarray(v.completions,float)
        backend().evaluate(len(self.J),self.M,len(actions),self.J,ZONES,cur,masks,lev,C,dur,pred,aa,values,self.case['horizon_s'],self.case['cost_budget'],self.case['observation_limit'],200,alpha,beta,out)
        return out
    def static_order(self,v,current,dur):
        order,_,info=plan_cp(self.J,v,current[:,0],current[:,3],self.case['horizon_s'],self.case['cost_budget']);self.cp_records.append(info);routes=[order]
        n=len(self.J)
        for k in range(64):
            remain=set(i for i in range(n) if not v.attempted&(1<<i));done=v.done;path=[];noise=self.rng.gumbel(size=n)
            while remain:
                ready=[i for i in remain if done&int(self.J[i,4])==int(self.J[i,4])]
                if not ready:break
                if k==0:key=lambda i:-self.J[i,1]
                elif k==1:key=lambda i:-current[i,0]
                else:key=lambda i:np.log(self.J[i,2]/max(current[i,0],.2))+noise[i]
                i=max(ready,key=key);path.append(i);done|=1<<i;remain.remove(i)
            routes.append(path)
        rr=np.full((len(routes),n),-1,np.int32)
        for i,r in enumerate(routes):rr[i,:len(r)]=r
        out=np.zeros((len(routes),self.M,4));cur=np.array([v.time,v.cost,v.zone,v.reviews]);masks=np.array([v.done,v.attempted,v.actions],np.int32);backend().evaluate_routes(n,self.M,len(routes),self.J,ZONES,cur,masks,np.asarray(v.completions),dur,rr,self.case['horizon_s'],self.case['cost_budget'],out)
        score=out.mean(axis=1);j=max(range(len(routes)),key=lambda i:tuple(np.round(score[i],10)));return list(routes[j])
    def screen(self,v,rev,current,baseactions,basevals,alpha,beta):
        vals=basevals.mean(axis=1);ordered=sorted(range(len(baseactions)),key=lambda j:tuple(vals[j]),reverse=True);best=[baseactions[j][1] for j in ordered[:2] if baseactions[j][0]=='execute'];gap=max(0,float(vals[ordered[0],0]-vals[ordered[1],0])) if len(ordered)>1 else 0.;scores=[]
        for a in rev:
            i=a[1];D=np.linalg.norm(ZONES[v.zone]-ZONES[int(self.J[i,3])]);slack=self.J[i,1]-v.time-D-.5-current[i,0];pon=float(cdf((self.J[i,1]-v.time-D-.5-beta)/alpha,current[i,1],current[i,2]));critical=self.J[i,2]+self.J[i,5];boundary=.1+4*pon*(1-pon);related=1.+sum(i==j or (int(self.J[j,4])&(1<<i)) for j in best)
            gapfactor=1/(1+gap/max(.05,critical*current[i,4]/max(1.,current[i,0])))
            if self.method=='VOI_no_boundary':boundary=related=gapfactor=1.
            if self.method=='VOI_no_critical':critical=1.
            score=current[i,4]*critical*boundary*related*gapfactor/max(1.,abs(slack));scores.append(score)
        ix=sorted(range(len(rev)),key=lambda j:(-scores[j],rev[j][1]))[:self.topk];return [rev[j] for j in ix],scores
    def act(self,v,alpha=1.,beta=.5):
        tic=time.perf_counter();current=self.beliefs(v,alpha,beta);exe,rev=self.candidates(v,current);diag=dict(rollout_candidates=0,review_candidates=len(rev),review_evaluated=0,mc_scenarios=0)
        if self.method in ['EDD','SPT','weighted_rule']:
            ready=[a for a in exe if a[0]=='execute']
            if ready:
                if self.method=='EDD':key=lambda a:(-self.J[a[1],1],self.J[a[1],2])
                elif self.method=='SPT':key=lambda a:(-current[a[1],0],self.J[a[1],2])
                else:
                    def key(a):
                        i=a[1];D=np.linalg.norm(ZONES[v.zone]-ZONES[int(self.J[i,3])]);p=float(cdf((self.J[i,1]-v.time-D-.5-beta)/alpha,current[i,1],current[i,2]));return (self.J[i,2]*(.02+p)+.10*self.J[i,5])/np.sqrt(current[i,0]+D+.5)
                chosen=max(ready,key=key)
            else:chosen=next((a for a in exe if a[0]=='wait'),exe[-1])
        elif self.method=='CP_mean_rolling':
            order,times,cp=plan_cp(self.J,v,current[:,0],current[:,3],self.case['horizon_s'],self.case['cost_budget'],limit=.05);self.cp_records.append(cp);diag.update(cp_status=cp['status'],cp_gap=cp['gap'])
            if order:
                i=order[0];wait=next((a[2] for a in exe if a[0]=='wait'),np.inf)
                # The first released job can start travelling immediately.
                # CP integer rounding is not a reason for another wait/replan.
                chosen=('wait',None,min(float(self.J[i,0]-v.time),wait)) if self.J[i,0]>v.time+1e-9 else ('execute',i,float(current[i,3]))
            else:chosen=next((a for a in exe if a[0]=='wait'),exe[-1])
        else:
            naive=None
            if rev and self.method in ['fixed_review','random_review','variance_review','criticality_review']:
                if self.method=='fixed_review':naive=min(rev,key=lambda a:(v.levels[a[1]],a[1]))
                elif self.method=='random_review' and self.rng.random()<.4:naive=rev[int(self.rng.integers(len(rev)))]
                elif self.method=='variance_review':naive=max(rev,key=lambda a:current[a[1],4])
                elif self.method=='criticality_review':naive=max(rev,key=lambda a:(self.J[a[1],2]+self.J[a[1],5])*current[a[1],4]/max(1.,abs(self.J[a[1],1]-v.time-current[a[1],0])))
            if naive is not None:chosen=naive
            else:
                dur,pred=self.scenarios(v,alpha,beta) if self.method!='SAA_static' or self.static is None else (None,None)
                if self.method=='SAA_static':
                    if self.static is None:self.static=self.static_order(v,current,dur)
                    chosen=None
                    while self.static and chosen is None:
                        i=self.static[0]
                        if self.J[i,0]>v.time+1e-9:chosen=('wait',None,float(self.J[i,0]-v.time));break
                        a=next((a for a in exe if a[0]=='execute' and a[1]==i),None)
                        if a is not None:chosen=a
                        self.static.pop(0)
                    if chosen is None:chosen=('stop',None,0.)
                else:
                    basevals=self.evaluate(v,exe,dur,pred,alpha,beta);averages=basevals.mean(axis=1);best=max(range(len(exe)),key=lambda j:tuple(np.round(averages[j],10)));chosen=exe[best];diag.update(rollout_candidates=len(exe),mc_scenarios=self.M,base_value=float(averages[best,0]))
                    if self.method.startswith('VOI') and rev:
                        if self.method=='VOI_one_level':rev=[a for a in rev if v.levels[a[1]]==0]
                        screened=rev
                        if self.method in ['VOI_screen','VOI_no_boundary','VOI_no_critical']:
                            screened,sc=self.screen(v,rev,current,exe,basevals,alpha,beta);diag['screen_scores']=json.dumps({str(a[1]):float(s) for a,s in zip(rev,sc)});diag['screen_retained']=json.dumps([a[1] for a in screened])
                        if screened:
                            rv=self.evaluate(v,screened,dur,pred,alpha,beta);av=rv.mean(axis=1);ix=max(range(len(screened)),key=lambda j:tuple(np.round(av[j],10)));diff=rv[ix,:,0]-basevals[best,:,0];se=float(diff.std(ddof=1)/np.sqrt(self.M));net=float(diff.mean());margin=0. if self.method=='VOI_no_gate' else self.margin
                            diag.update(review_evaluated=len(screened),rollout_candidates=len(exe)+len(screened),best_net_voi=net,paired_se=se,best_review=screened[ix][1],review_value=float(av[ix,0]))
                            if net>margin*se+1e-9:chosen=screened[ix]
        diag['policy_ms']=(time.perf_counter()-tic)*1000;self.diagnostics.append(diag);return chosen,diag
