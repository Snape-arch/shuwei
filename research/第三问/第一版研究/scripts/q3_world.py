"""Official event simulator. The policy sees View, never source assignments."""
from q3_models import *
from dataclasses import dataclass,field
import random,copy
CON=read(META/'common_conditions.json');TASKS=pd.read_csv(META/'tasks.csv').fillna('');ZONES=np.ascontiguousarray(pd.read_csv(META/'service_zones.csv')[['x','y']].to_numpy(float));_SOURCE_INDEX=pd.read_csv(META/'source_segment_index.csv');_BANK_LOOKUP={};_LATENT_LOOKUP={};_BANK_KEEP={};_POOLS={}
@dataclass(frozen=True)
class View:
    time:float
    cost:float
    zone:int
    reviews:int
    done:int
    attempted:int
    actions:int
    levels:tuple
    observed:tuple
    completions:tuple
    feedback:tuple

class Trial:
    def __init__(self,case,split,seed,alpha=1.,beta=.5,model=None,bank=None):
        self.case=next(x for x in CON['cases'] if x['case_id']==case);self.jobs=TASKS[TASKS.case_id==case].sort_values('job_id').reset_index(drop=True);self.n=len(self.jobs);self.split=split;self.seed=int(seed);self.alpha=alpha;self.beta=beta;self.model=model
        bank=units(split) if bank is None else bank;self.bank=bank;self.index=_SOURCE_INDEX;rng=random.Random(self.seed);self.private=[]
        key=id(bank)
        _BANK_KEEP[key]=bank
        if key not in _BANK_LOOKUP:_BANK_LOOKUP[key]={r.unit_id:r for _,r in bank.iterrows()}
        latentkey=(key,id(model))
        if latentkey not in _LATENT_LOOKUP:_LATENT_LOOKUP[latentkey]={u:tuple(model.observe(r,2)) for u,r in _BANK_LOOKUP[key].items()}
        self.private_summary=[]
        for _,job in self.jobs.iterrows():
            poolkey=(split,job.family_id)
            if poolkey not in _POOLS:_POOLS[poolkey]=self.index[(self.index.eligible==1)&(self.index.split==split)&(self.index.family_id==job.family_id)].unit_id.tolist()
            uid=rng.choice(_POOLS[poolkey]);self.private.append(_BANK_LOOKUP[key][uid]);self.private_summary.append(_LATENT_LOOKUP[latentkey][uid])
        self.t=0.;self.cost=0.;self.zone=0;self.reviews=0;self.done=0;self.attempt=0;self.actions=0;self.levels=np.full(self.n,-1,int);self.C=np.full(self.n,self.H,float);self.feedback=np.full(self.n,np.nan);self.logs=[];self.terminal=False;self.invalid=0;self.overrun=0.;self.idle=0.;self.censored=0;self.travel=0.;self.occupation=0.
        self.J=np.zeros((self.n,6));self.pred=[]
        for i,r in self.jobs.iterrows():
            pm=sum(1<<int(self.jobs.index[self.jobs.job_id==p][0]) for p in str(r.predecessors).split('|') if p);self.pred.append(pm);self.J[i]=[r.release_s,r.due_s,r.priority_weight,int(r.zone_id[1:]),pm,0]
        for i in range(self.n):
            desc=0
            for _ in range(self.n):
                for k in range(self.n):
                    if self.pred[k]&((1<<i)|desc):desc|=1<<k
            self.J[i,5]=sum(self.J[k,2] for k in range(self.n) if desc&(1<<k))
        self.release()
    @property
    def H(self):return self.case['horizon_s']
    @property
    def B(self):return self.case['cost_budget']
    @property
    def K(self):return self.case['observation_limit']
    def release(self):
        self.levels[(self.levels<0)&(self.J[:,0]<=self.t+1e-9)]=0
    def view(self):
        self.release();obs=[]
        for i,q in enumerate(self.levels):obs.append(self.private_summary[i][:self.model.rank*(int(q)+1)] if q>=0 else ())
        return View(self.t,self.cost,self.zone,self.reviews,self.done,self.attempt,self.actions,tuple(map(int,self.levels)),tuple(obs),tuple(self.C),tuple(self.feedback))
    def legal(self,action):
        typ,i,value=action
        if self.actions>=CON['max_actions']:return False,'action_limit'
        if typ=='stop':return True,''
        if typ=='wait':return (bool(np.isfinite(value) and value>0 and self.t+value<=self.H+1e-9),'wait_bounds')
        if i is None or i<0 or i>=self.n:return False,'unknown_job'
        if self.J[i,0]>self.t+1e-9:return False,'unreleased'
        if self.attempt&(1<<i):return False,'repeated'
        if typ=='review':return (bool(self.levels[i]<2 and self.reviews<self.K and self.cost+1<=self.B+1e-9 and self.t+1<=self.H+1e-9),'review_bounds')
        if typ!='execute':return False,'unknown_action'
        if self.done&self.pred[i]!=self.pred[i]:return False,'predecessor'
        d=float(np.linalg.norm(ZONES[self.zone]-ZONES[int(self.J[i,3])]))
        return (bool(np.isfinite(value) and value>=.2-1e-9 and self.cost+2+.1*value+.2*d<=self.B+1e-9 and self.t+d+.5+value<=self.H+1e-9),'execution_bounds')
    def step(self,action,diagnostic=None):
        before=self.view();typ,i,value=action;valid,reason=self.legal(action)
        log=dict(time_before=self.t,time_after=self.t,action=typ,job_id=self.jobs.job_id.iloc[i] if i is not None and 0<=i<self.n else '',cost_before=self.cost,cost_after=self.cost,zone_before=self.zone,zone_after=self.zone,done_before=self.done,attempted_before=self.attempt,available_levels=json.dumps(before.levels),available_jobs=[self.jobs.job_id.iloc[k] for k in range(self.n) if self.levels[k]>=0],reservation=value if typ=='execute' else 0.,wait_s=value if typ=='wait' else 0.,valid=valid,invalid_reason='' if valid else reason)
        log['visible_summary']=json.dumps(before.observed)
        if diagnostic:log.update(diagnostic)
        self.actions+=1
        if not valid:self.invalid+=1;self.terminal=True
        elif typ=='stop':self.terminal=True
        elif typ=='wait':self.t+=value
        elif typ=='review':self.t+=1;self.cost+=1;self.reviews+=1;self.levels[i]+=1;log.update(return_time=self.t,new_level=int(self.levels[i]))
        else:
            d=float(np.linalg.norm(ZONES[self.zone]-ZONES[int(self.J[i,3])]))
            start=self.t+d+.5;b=float(value);p=self.alpha*float(self.private[i].duration_s)+self.beta;self.cost+=2+.1*b+.2*d;self.zone=int(self.J[i,3]);self.attempt|=1<<i;self.travel+=d+.5
            censored=start+p>self.H+1e-9;observed_p=min(p,self.H-start);over=max(observed_p-b,0.);idle=max(b-p,0.) if not censored else 0.;self.overrun+=over;self.idle+=idle
            if censored:self.t=float(self.H);self.terminal=True;self.censored+=1
            else:self.C[i]=start+p;self.done|=1<<i;self.feedback[i]=p;self.t=start+max(p,b)
            self.occupation+=self.t-start;log.update(service_start=start,completion_time=self.C[i],equipment_available=self.t,observed_service_s=observed_p,overrun=over,reserved_idle=idle,censored=censored,executed_source_unit=self.private[i].unit_id,source_duration_s=float(self.private[i].duration_s),source_reference_disclosed_at=self.t)
        if self.t>=self.H-1e-9:self.terminal=True
        self.release();log.update(time_after=self.t,cost_after=self.cost,zone_after=self.zone,done_after=self.done,reviews_after=self.reviews);self.logs.append(log)
    def metrics(self):
        w=self.J[:,2];W=w.sum();completed=np.array([bool(self.done&(1<<i)) for i in range(self.n)]);ontime=completed&(self.C<=self.J[:,1]+1e-9)
        return dict(weighted_completion_rate=float(w@completed/W),weighted_on_time_rate=float(w@ontime/W),weighted_tardiness_s=float(w@np.maximum(self.C-self.J[:,1],0)),cost=self.cost,observations=self.reviews,elapsed_s=self.t,observed_overrun_s=self.overrun,reserved_idle_s=self.idle,censored_units=self.censored,invalid_actions=self.invalid,valid_protocol=self.invalid==0,completed_units=int(completed.sum()),executed_units=self.attempt.bit_count(),completed_weight=float(w@completed),on_time_weight=float(w@ontime),travel_changeover_s=self.travel,equipment_occupation_s=self.occupation,actions=self.actions)
