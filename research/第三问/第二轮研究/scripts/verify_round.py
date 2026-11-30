from run_round import *
def main():
    init('validation');import run_round as rr
    model=rr.MODELS['selected'];w=Trial('S2','validation',2026111700,model=model,bank=rr.BANK);v=w.view();checks={}
    s=dict(label='rolling64',M=64);p=RoundPolicy(w.J,w.jobs.family_id,w.case,model,s);q=Policy(w.J,w.jobs.family_id,w.case,model,'SAA_rolling',64)
    a,d=p.act(v);aa,dd=q.act(v);assert a==aa and abs(d['base_value']-dd['base_value'])<1e-10;checks['first_round_base_equivalence']=True
    # Pure input interface: future source IDs, duration and later prefix never enter policy.act.
    for depth in [1,2]:
        spec=dict(label='tree',M=64,review=True,depth=depth);p=RoundPolicy(w.J,w.jobs.family_id,w.case,model,spec);q=RoundPolicy(w.J,w.jobs.family_id,w.case,model,spec)
        hidden=copy.deepcopy(w)
        hidden.private_summary=[tuple(z[:model.rank])+tuple(np.ones(len(z)-model.rank)*999) for z in hidden.private_summary]
        for row in hidden.private:row['duration_s']=99999.
        assert json.dumps(hidden.view().__dict__,sort_keys=True)==json.dumps(v.__dict__,sort_keys=True)
        assert p.act(v)[0]==q.act(hidden.view())[0]
    checks['hidden_future_replacement']=True
    p=RoundPolicy(w.J,w.jobs.family_id,w.case,model,s);cur=p.beliefs(v,1.,.5);_,revs=p.candidates(v,cur);i=revs[0][1];Z=p.sample_latent(v,4);od,op=p.scenario_from_latent(v,Z,1.,.5);nv=p.review_view(v,i,Z,0)
    assert nv.time==v.time+1 and nv.cost==v.cost+1 and nv.reviews==v.reviews+1 and nv.levels[i]==v.levels[i]+1
    checks['review_cost_time_deducted_once']=True
    p.rng=np.random.default_rng(919);value,act=p.branch(v,i,1,1.,.5,Z,0,(od[:1],op[:1]));p.rng=np.random.default_rng(919)
    altered=od[:1].copy();altered[:]=999.;value2,act2=p.branch(v,i,1,1.,.5,Z,0,(altered,op[:1]));assert act==act2
    checks['inner_action_independent_of_outer_assessment_duration']=True
    frame=units('train');from calibration import folds
    g=folds(frame)
    for fold in range(2):
        tr=set(frame[frame.environment_id.map(g)!=fold].environment_id);ev=set(frame[frame.environment_id.map(g)==fold].environment_id);assert not tr&ev
        assert set(frame[frame.environment_id.map(g)==fold].family_id)==set(FAMILY)
    checks['calibration_environment_crossfit_and_family_support']=True
    assert all(sha(ROOT/path)==h for path,h in P['prior_files'].items());checks['first_round_files_unchanged']=True
    save(RESULT/'protocol_checks_v2.json',dict(passed=True,checks=checks));print(json.dumps(checks),flush=True)
if __name__=='__main__':main()
