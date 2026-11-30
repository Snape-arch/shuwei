"""Independent hand-calculated protocol cases and information isolation checks."""
from q3_policy import *
from dataclasses import replace
import inspect
def run():
    model=pickle.load((OUT/'duration_selected.pkl').open('rb'));bank=units('validation');checks=[]
    def world(case='S1'):return Trial(case,'validation',2026111700,model=model,bank=bank)
    w=world();w.step(('execute',4,.2));assert w.invalid==1 and w.t==0 and w.cost==0;checks.append('unreleased execution terminates without charge')
    w=world();w.step(('review',4,0));assert w.invalid==1;checks.append('unreleased review rejected')
    w=world('S2');w.t=20.;w.release();assert w.legal(('review',8,0))[0];w.step(('review',8,0));assert w.t==21 and w.cost==1 and w.reviews==1 and w.levels[8]==1 and not(w.done&(1<<1));checks.append('review allowed before predecessor completion; graded return at +1')
    w=world('S2');w.t=20.;w.release();w.step(('execute',8,.2));assert w.invalid==1;checks.append('execution requires completed predecessor')
    for b,p,expected_idle,expected_overrun in [(10.,2.,8.,0.),(.2,5.,0.,4.8)]:
        w=world();w.private[0]=w.private[0].copy();w.private[0]['duration_s']=p-.5;w.step(('execute',0,b));assert abs(w.C[0]-(2.5+p))<1e-9 and abs(w.t-(2.5+max(p,b)))<1e-9;assert abs(w.cost-(2+.1*b+.4))<1e-9;assert abs(w.idle-expected_idle)<1e-9 and abs(w.overrun-expected_overrun)<1e-9;checks.append(f'reservation b={b}: exact completion, occupancy, charge, overrun and idle')
    w=world();w.t=97.3;w.private[0]=w.private[0].copy();w.private[0]['duration_s']=5.;assert w.legal(('execute',0,.2))[0];w.step(('execute',0,.2));assert w.censored==1 and w.done==0 and w.t==100 and abs(w.overrun)<1e-8 and w.cost>0;checks.append('accept by reserve then censor unknown long service at H')
    w=world();w.t=98.;w.step(('execute',0,.2));assert w.invalid==1 and w.cost==0;checks.append('planned travel plus reserve crossing H rejected')
    w=world();w.cost=w.B-.5;w.step(('review',0,0));assert w.invalid==1 and w.cost==w.B-.5;checks.append('cost boundary preserves prior consumption')
    w=world();w.step(('review',0,0));w.step(('review',0,0));assert w.levels[0]==2 and w.t==2;w.step(('review',0,0));assert w.invalid==1;checks.append('two review levels and per-job cap')
    w=world();v=w.view();w.step(('wait',None,1.));v2=w.view();assert v.observed==v2.observed and v.levels==v2.levels;checks.append('waiting does not extend visible prefixes')
    w=world();w.actions=200;w.step(('stop',None,0));assert w.invalid==1;checks.append('action limit enforced')
    w=world();w.step(('stop',None,0));r=w.metrics();assert r['weighted_on_time_rate']==0 and r['weighted_completion_rate']==0;assert abs(r['weighted_tardiness_s']-float(w.J[:,2]@np.maximum(100-w.J[:,1],0)))<1e-9;checks.append('unfinished jobs remain in denominators and tardiness')
    # Independent standard-library assignment reconstruction.
    idx=pd.read_csv(META/'source_segment_index.csv');rng=random.Random(2026111700);w=world();uids=[]
    for fam in w.jobs.family_id:
        pool=idx[(idx.split=='validation')&(idx.eligible==1)&(idx.family_id==fam)];uids.append(rng.choice(pool.unit_id.tolist()))
    assert uids==[r.unit_id for r in w.private];checks.append('official Python-random sampling and CSV pool order')
    hidden_checks=0
    for method in ['SAA_rolling','VOI_all','VOI_screen','CP_mean_rolling']:
        for disclosure in range(3):
            w=world()
            for _ in range(disclosure):w.step(('review',0,0.))
            v=w.view();a=Policy(w.J,w.jobs.family_id,w.case,model,method,M=16).act(v)[0]
            for i in range(w.n):
                w.private[i]=w.private[i].copy();w.private[i]['duration_s']=100000.;q=w.levels[i];s=list(w.private_summary[i]);start=model.rank*(q+1);s[start:]=[1e8]*(len(s)-start);w.private_summary[i]=tuple(s)
            w.seed=7;vv=w.view();assert v.observed==vv.observed and v.levels==vv.levels and v.time==vv.time and np.array_equal(v.feedback,vv.feedback,equal_nan=True)
            b=Policy(w.J,w.jobs.family_id,w.case,model,method,M=16).act(vv)[0];assert a==b;hidden_checks+=1
    checks.append('hidden duration, later prefix and seed replacement leaves first action unchanged')
    # A complete tiny trajectory checks the independent C route evaluator.
    w=world();J=w.J[:2].copy();J[:,0]=0;J[:,1]=100;J[:,4:]=0;d=np.array([[2.,3.]],float);cur=np.zeros(4);mask=np.zeros(3,np.int32);route=np.array([[0,1]],np.int32);out=np.zeros((1,1,4));backend().evaluate_routes(2,1,1,J,ZONES,cur,mask,np.full(2,100.),d,route,100.,32.,out);assert np.allclose(out[0,0,:3],[4,4,0]);expectedcost=2.42+2.02+.2*np.sqrt(2.);assert abs(-out[0,0,3]-expectedcost)<1e-9;checks.append('native fixed-route value agrees with hand-calculated two-job trajectory')
    assert 'seed' not in inspect.signature(Policy.act).parameters and 'Trial' not in inspect.getsource(Policy)
    save(OUT/'protocol_verification.json',dict(passed=True,checks=checks,hand_checked_cases=len(checks),hidden_future_cases=hidden_checks,policy_API_has_no_source_truth_or_trial_seed=True))
    print('protocol checks passed:',len(checks),'hidden checks:',hidden_checks,flush=True)
if __name__=='__main__':run()
