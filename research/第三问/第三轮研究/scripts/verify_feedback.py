import run_v3 as r
from policy_v3 import *
r.init('validation');m=r.MODELS['base'];w=Trial('S3','validation',2026111700,model=m,bank=r.BANK);spec=dict(label='feedback_test',M=64,policies=[0],feedback='point');p=Policy3(w.J,w.jobs.family_id,w.case,m,spec);original=copy.deepcopy(m.params);v=w.view();p.update_feedback(v,1.,.5)
assert all(x['observed']==0 and x['posterior_mean']==0 for x in p.feedback_summary.values())
a0=Policy3(w.J,w.jobs.family_id,w.case,m,dict(label='base',M=64,policies=[0])).act(v)[0];assert p.act(v)[0]==a0
while not w.terminal:
    v=w.view();a,d=p.act(v);w.step(a,d)
    if np.isfinite(w.view().feedback).any():break
v=w.view();p.update_feedback(v,1.,.5);s=copy.deepcopy(p.feedback_summary);p.update_feedback(v,1.,.5);assert p.feedback_summary==s
assert sum(x['observed'] for x in s.values())==np.isfinite(v.feedback).sum()
assert all(np.array_equal(m.params[f][k],original[f][k]) for f in FAMILY for k in [0,1])
fresh=Trial('S3','validation',2026111701,model=m,bank=r.BANK);p2=Policy3(fresh.J,fresh.jobs.family_id,fresh.case,m,spec);p2.update_feedback(fresh.view(),1.,.5);assert all(x['observed']==0 and x['posterior_mean']==0 for x in p2.feedback_summary.values())
save(RES/'feedback_checks.json',dict(passed=True,empty_feedback_equals_baseline=True,repeat_update_not_double_counted=True,returned_feedback_count_correct=True,base_model_immutable=True,new_trial_reset=True));print('FEEDBACK CHECKS PASSED',s)
