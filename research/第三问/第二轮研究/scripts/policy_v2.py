"""Round two: bounded conditional information trees, causal replay and adaptive SAA."""
import os,sys
os.environ['OMP_NUM_THREADS']='1';os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['MKL_NUM_THREADS']='1'
from pathlib import Path
ROUND=Path(__file__).resolve().parents[1];FIRST=ROUND.parent/'第一版研究'
sys.path.insert(0,str(FIRST/'scripts'))
from q3_policy import *
from dataclasses import replace
from scipy.special import ndtri_exp,log_ndtr

def winner(values):return max(range(len(values)),key=lambda j:tuple(np.round(values[j],10)))

class RoundPolicy(Policy):
    def __init__(self,J,families,case,model,spec,calibrator=None):
        method='CP_mean_rolling' if spec.get('cp') else spec.get('naive','VOI_all' if spec.get('legacy_all') else 'VOI_screen' if spec.get('legacy') else 'SAA_rolling')
        super().__init__(J,families,case,model,method,spec['M'],3 if spec.get('legacy') else 2,.5)
        self.spec=spec;self.calibrator=calibrator;self.work=0;self.branch_solves=0;self._static_route=None;self.branch_rng=np.random.default_rng(332711)
    def evaluate(self,v,actions,dur,pred,alpha,beta):
        old=self.M;self.M=len(dur)
        try:
            self.work+=len(dur)*len(actions)
            return super().evaluate(v,actions,dur,pred,alpha,beta)
        finally:self.M=old
    def samples(self,v,alpha,beta,count):
        old=self.M;self.M=count
        try:return self.scenarios(v,alpha,beta)
        finally:self.M=old
    def base(self,v,a,b,adaptive=False):
        current=self.beliefs(v,a,b);actions,reviews=self.candidates(v,current);dur,pred=self.samples(v,a,b,self.M)
        if self.spec.get('mean'):
            dur[:]=current[:,0]
            for i in range(len(self.J)):pred[:,i,:,:]=current[i]
        if not adaptive:
            vals=self.evaluate(v,actions,dur,pred,a,b);j=winner(vals.mean(axis=1));used=self.M
        else:
            vals=self.evaluate(v,actions,dur[:16],pred[:16],a,b);used=16;active=list(range(len(actions)))
            for target in [32,64]:
                j=winner(vals.mean(axis=1));mu=vals[:,:,0].mean(axis=1)
                keep=[]
                for k in active:
                    diff=vals[k,:,0]-vals[j,:,0];se=diff.std(ddof=1)/np.sqrt(used)
                    if k==j or diff.mean()+1.5*se>=-1e-9:keep.append(k)
                if len(keep)<=1:break
                # The work cap counts every action-scenario pair; discarded actions get no extra draws.
                extra=self.evaluate(v,[actions[k] for k in keep],dur[used:target],pred[used:target],a,b)
                extended=np.empty((len(actions),target,4));extended[:,:used]=vals
                for k in range(len(actions)):
                    if k in keep:extended[k,used:]=extra[keep.index(k)]
                    else:extended[k,used:]=vals[k].mean(axis=0)
                vals=extended;used=target;active=keep
            j=max(active,key=lambda k:tuple(np.round(vals[k].mean(axis=0),10)))
        return current,actions,reviews,dur,pred,vals,j,used
    def sample_latent(self,v,count):
        return [None if v.attempted&(1<<i) else self.model.draw_job(f,v.levels[i],v.observed[i],count,self.rng) for i,f in enumerate(self.families)]
    def scenario_from_latent(self,v,Z,a,b):
        count=next(len(z) for z in Z if z is not None);n=len(self.J);dur=np.empty((count,n));pred=np.empty((count,n,4,5))
        for i,z in enumerate(Z):
            if z is None:dur[:,i]=1.2;pred[:,i]=[1.2,0.,1.,.2,0.];continue
            dur[:,i]=a*np.exp(z[:,-1])+b
            for level in range(-1,3):
                loc,sd=self.model.predict_log(self.families[i],level,z[:,:self.model.rank*(level+1)]);mean,dev=stats(loc,sd)
                pred[:,i,level+1,0]=a*mean+b;pred[:,i,level+1,1]=loc;pred[:,i,level+1,2]=sd;pred[:,i,level+1,3]=.2;pred[:,i,level+1,4]=a*dev
        return np.ascontiguousarray(dur),np.ascontiguousarray(pred)
    def review_view(self,v,i,Z,m):
        t=v.time+1;levels=list(v.levels);obs=list(v.observed);levels[i]+=1
        for k in range(len(self.J)):
            if levels[k]<0 and self.J[k,0]<=t+1e-9:levels[k]=0
            if levels[k]>=0 and Z[k] is not None:
                obs[k]=tuple(Z[k][m,:self.model.rank*(levels[k]+1)])
        return replace(v,time=t,cost=v.cost+1,reviews=v.reviews+1,actions=v.actions+1,levels=tuple(levels),observed=tuple(obs))
    def branch(self,v,target,depth,a,b,Z,m,assessment):
        """Choose with fresh conditional draws; score with an outer draw not used in that choice."""
        nv=self.review_view(v,target,Z,m);self.branch_solves+=1
        old=self.M;self.M=16
        try:cur,acts,revs,di,pi,values,j,_=self.base(nv,a,b)
        finally:self.M=old
        action=acts[j]
        if depth>1 and v.levels[target]==0 and any(x[1]==target for x in revs):
            # Optional second purchase, selected from four independent conditional outcomes.
            zz=self.sample_latent(nv,4);dd,pp=self.scenario_from_latent(nv,zz,a,b)
            base_outer=self.evaluate(nv,[action],dd,pp,a,b)[0]
            second=[]
            for k in range(4):second.append(self.branch(nv,target,1,a,b,zz,k,(dd[k:k+1],pp[k:k+1]))[0])
            second=np.asarray(second);diff=second[:,0]-base_outer[:,0]
            if diff.mean()>.5*diff.std(ddof=1)/2+1e-9:action=('review',target,0.)
        dd,pp=assessment
        if action[0]=='review':
            # The optional purchase was decided without the outer hidden duration.
            return self.branch(nv,target,1,a,b,Z,m,assessment)
        return self.evaluate(nv,[action],dd,pp,a,b)[0,0],action
    def tree_value(self,v,i,depth,a,b,Z,dd,pp):
        vals=[];seconds=0
        for m in range(len(dd)):
            value,chosen=self.branch(v,i,depth,a,b,Z,m,(dd[m:m+1],pp[m:m+1]));vals.append(value);seconds+=int(chosen[0]=='review')
        return np.asarray(vals),seconds
    def boundary(self,v,reviews,cur,actions,values,a,b):
        # A marginal posterior probe changes one job's belief, never uses the sampled true duration.
        means=values.mean(axis=1);j=winner(means);best=actions[j];basekeys=np.array([self.rule_score(v,k,cur,a,b) for k in range(len(self.J))]);ranked=[]
        for action in reviews:
            i=action[1];q=v.levels[i];mu,o,A,C=self.model.coefficients(self.families[i],q);r=self.model.rank
            explanatory=float(C[-1,:r]@np.linalg.solve(C[:r,:r],C[:r,-1])) if len(C)>r else 0.
            shift=np.sqrt(max(explanatory,0.));gains=[];switch=[]
            for z in [-1.28,-.52,.52,1.28]:
                alt=cur.copy();alt[i,1]+=z*shift;mm,ss=stats(alt[i,1],alt[i,2]);alt[i,0]=a*float(mm)+b;alt[i,4]=a*float(ss)
                ks=np.array([self.rule_score(v,k,alt,a,b) for k in range(len(self.J))]);eligible=[x[1] for x in actions if x[0]=='execute']
                lead=max(eligible,key=lambda k:ks[k]) if eligible else None
                switch.append(lead != (best[1] if best[0]=='execute' else None));gains.append(max(ks[k]-basekeys[k] for k in eligible) if eligible else 0.)
            proxy=float(np.mean(switch))*(float(np.mean(np.maximum(gains,0)))+.01)*(self.J[i,2]+.1*self.J[i,5])
            ranked.append((proxy,i))
        keep={i for _,i in sorted(ranked,key=lambda x:(-x[0],x[1]))[:self.topk]}
        return [x for x in reviews if x[1] in keep],ranked
    def rule_score(self,v,i,cur,a,b):
        d=np.linalg.norm(ZONES[v.zone]-ZONES[int(self.J[i,3])]);start=max(v.time,self.J[i,0])+d+.5
        pon=float(cdf((self.J[i,1]-start-b)/a,cur[i,1],cur[i,2]));cap=float(cdf((self.case['horizon_s']-start-b)/a,cur[i,1],cur[i,2]))
        return (self.J[i,2]*(.02+pon)+.1*self.J[i,5]*cap)/np.sqrt(max(.2,cur[i,0]+d+.5))
    def features(self,v,i,cur,actions,values,net,se):
        W=self.J[:,2].sum();H=self.case['horizon_s'];B=self.case['cost_budget'];d=np.linalg.norm(ZONES[v.zone]-ZONES[int(self.J[i,3])]);rank=np.sort(values[:,:,0].mean(axis=1));gap=rank[-1]-rank[-2] if len(rank)>1 else 0
        return np.asarray([net/W,se/W,v.levels[i],cur[i,0]/H,cur[i,4]/H,(self.J[i,1]-v.time-d-.5-cur[i,0])/H,self.J[i,2]/W,self.J[i,5]/W,(B-v.cost)/B,(H-v.time)/H,(self.case['observation_limit']-v.reviews)/max(1,self.case['observation_limit']),gap/W],float)
    def commit_route(self,v,first,cur,alpha,beta):
        # Complete the selected first-action rollout at conditional means, then commit that order.
        route=[];nv=v;action=first
        for _ in range(len(self.J)*3):
            typ,i,b=action
            if typ=='stop':break
            if typ=='wait':nv=replace(nv,time=nv.time+b,actions=nv.actions+1)
            else:
                route.append(i);d=np.linalg.norm(ZONES[nv.zone]-ZONES[int(self.J[i,3])]);C=nv.time+d+.5+cur[i,0];comps=list(nv.completions);comps[i]=C
                nv=replace(nv,time=C,cost=nv.cost+2.02+.2*d,zone=int(self.J[i,3]),done=nv.done|(1<<i),attempted=nv.attempted|(1<<i),actions=nv.actions+1,completions=tuple(comps))
            if nv.time>=self.case['horizon_s']:break
            acts,_=self.candidates(nv,cur);ready=[x for x in acts if x[0]=='execute']
            action=max(ready,key=lambda x:self.rule_score(nv,x[1],cur,alpha,beta)) if ready else next((x for x in acts if x[0]=='wait'),acts[-1])
        return route
    def act(self,v,alpha=1.,beta=.5):
        tic=time.perf_counter();before=self.work
        if self.spec.get('cp') or self.spec.get('legacy') or self.spec.get('legacy_all') or self.spec.get('naive'):
            action,diag=super().act(v,alpha,beta);diag['action_scenarios']=self.work-before;return action,diag
        cur,acts,revs,dd,pp,vals,j,used=self.base(v,alpha,beta,self.spec.get('adaptive',False));action=acts[j]
        diag=dict(rollout_candidates=len(acts),review_candidates=len(revs),review_evaluated=0,mc_scenarios=used,base_value=float(vals[j,:,0].mean()),branch_solves=0)
        if self.spec.get('static'):
            if self._static_route is None:
                if self.spec.get('static_extra'):
                    d2,p2=self.samples(v,alpha,beta,64*len(self.J));j=winner(self.evaluate(v,acts,d2,p2,alpha,beta).mean(axis=1));action=acts[j]
                self._static_route=self.commit_route(v,action,cur,alpha,beta)
            while self._static_route:
                i=self._static_route[0]
                if self.J[i,0]>v.time+1e-9:action=('wait',None,float(self.J[i,0]-v.time));break
                matching=next((x for x in acts if x[0]=='execute' and x[1]==i),None);self._static_route.pop(0)
                if matching is not None:action=matching;break
            else:action=('stop',None,0.)
        if self.spec.get('review') and revs:
            root_rng=self.rng;self.rng=self.branch_rng
            keep,ranking=self.boundary(v,revs,cur,acts,vals,alpha,beta);diag['review_evaluated']=len(keep);diag['boundary_rank']=json.dumps(ranking)
            Z=self.sample_latent(v,4);od,op=self.scenario_from_latent(v,Z,alpha,beta);base=self.evaluate(v,[action],od,op,alpha,beta)[0];choices=[]
            for _,i,_ in keep:
                beforebranch=self.branch_solves;rv,_=self.tree_value(v,i,self.spec.get('depth',1),alpha,beta,Z,od,op);delta=rv[:,0]-base[:,0];net=float(delta.mean());se=float(delta.std(ddof=1)/2);feat=self.features(v,i,cur,acts,vals,net,se);score=net;unc=se
                if self.spec.get('calibration') and self.calibrator is not None:
                    score,unc=self.calibrator.estimate(feat,self.spec['calibration']);score*=self.J[:,2].sum();unc*=self.J[:,2].sum()
                score-=(.5+self.spec.get('kappa',0.))*unc
                choices.append((score,i,net,se,self.branch_solves-beforebranch))
            score,i,net,se,bs=max(choices)
            diag.update(best_net_voi=net,paired_se=se,best_review=i,calibrated_lower_value=score,branch_solves=sum(x[-1] for x in choices),review_values=json.dumps(choices))
            if score>1e-9:action=('review',i,0.)
            self.rng=root_rng
        diag.update(action_scenarios=self.work-before,policy_ms=(time.perf_counter()-tic)*1000)
        self.diagnostics.append(diag);return action,diag
