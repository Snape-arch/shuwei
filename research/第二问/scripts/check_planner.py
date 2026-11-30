"""Independent action-sequence enumeration and stronger future isolation check."""
import itertools
from q2_common import *
rec=old.load_records('train');bank=make_bank(rec[:4],bundle(),1.)
cases=[];future=[]
for w in bank[::max(1,len(bank)//2)][:2]:
    for B in [1,2]:
        for delay in [0.,.1,.2]:
            for cost in [0.,.1]:
                o=run(w,5,B,delay,lam=cost)
                objective=lambda a:float(np.diff(w.t)@(3*a[1:,3])/(w.t[-1]-w.t[0])+cost*a[:,7].sum())
                actual=objective(o);best=float('inf')
                for count in range(B+1):
                    for ix in itertools.combinations(range(1,len(w.t)-1),count):
                        a=run(w,1,B,delay,mask=sum(1<<k for k in ix));best=min(best,objective(a))
                assert abs(actual-best)<1e-8,(actual,best)
                cases.append(dict(budget=B,delay=delay,cost=cost,dp=actual,enumeration=best))
    for kind in [2,3,4,5,6,7]:
        beta=[1,1,2,1] if kind>=4 else None
        a=run(w,kind,2,.2,threshold=.5,beta=beta)
        ww=copy.copy(w);ww.z=w.z.copy();ww.z[1:]=1e6;ww.bad=w.bad.copy();ww.bad[1:]=1-ww.bad[1:]
        b=run(ww,kind,2,.2,threshold=.5,beta=beta)
        arrived=np.flatnonzero(a[:,8]);stop=int(arrived[0]) if len(arrived) else len(a)
        diff=float(np.max(np.abs(a[:stop]-b[:stop])))
        assert diff==0;future.append(dict(kind=kind,checked_before_step=stop,difference=diff))
save(OUT/'planner_verification.json',dict(passed=True,enumeration_cases=cases,adaptive_future_isolation=future,scope='exact for registered deterministic covariance surrogate on discrete clock; not proof of optimal real policy'))
print('passed',len(cases),'enumeration cases,',len(future),'future isolation cases',flush=True)
