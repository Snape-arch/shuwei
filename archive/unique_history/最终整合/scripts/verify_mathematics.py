from pathlib import Path
import sys,json,hashlib,itertools
import numpy as np
from scipy.linalg import expm
from scipy.integrate import quad
from scipy.special import ndtr
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'最终整合/核验'
def save(name,d):(OUT/name).write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def main():
    sys.path.insert(0,str(ROOT/'第一问/scripts'));import q1_common as qc
    rng=np.random.default_rng(20261122);maxerr=0.;min_psd=0.;n=0
    for gamma in [.5,3.,4.,5.,8.]:
        for h in [.001,.01,.04,.1,.5,1.,2.]:
            q=2.7;a,E,qpp,qpv,qvv=qc.transition_arrays(np.array([h]),gamma,q);F=np.array([[1,a[0]],[0,E[0]]]);exact=expm(np.array([[0.,1.],[0.,-gamma]])*h);np.testing.assert_allclose(F,exact,rtol=1e-11,atol=1e-12)
            g=lambda x:np.array([-np.expm1(-gamma*x)/gamma,np.exp(-gamma*x)]);Q=np.array([[qpp[0],qpv[0]],[qpv[0],qvv[0]]]);integ=np.array([[q*quad(lambda x:g(x)[i]*g(x)[j],0,h,epsabs=1e-12)[0] for j in range(2)] for i in range(2)]);np.testing.assert_allclose(Q,integ,rtol=1e-7,atol=1e-11);maxerr=max(maxerr,float(np.max(np.abs(Q-integ))));min_psd=min(min_psd,float(np.linalg.eigvalsh(Q).min()));H=np.array([[1.,0.]]);assert np.linalg.matrix_rank(np.vstack([H,H@F]))==2;n+=1
    for k in range(120):
        A=rng.normal(size=(6,6));P=A@A.T;R=np.eye(3)*rng.uniform(.01,2);H=np.c_[np.eye(3),np.zeros((3,3))];S=H@P@H.T+R;K=P@H.T@np.linalg.inv(S);I=np.eye(6);post=(I-K@H)@P@(I-K@H).T+K@R@K.T;assert np.linalg.eigvalsh(post).min()>-1e-9;bad=K+rng.normal(size=(6,3));post2=(I-bad@H)@P@(I-bad@H).T+bad@R@bad.T;assert np.linalg.eigvalsh(post2-post).min()>-1e-8
    for m in range(1,10):assert int(np.ceil(.9083682*m))==m
    for G,hat in rng.normal(size=(1000,2)):
        regret=abs(G)*((G>0)!=(hat>0));assert regret<=abs(G-hat)+1e-12
    for theta in [-2.,-.7,0.,.8,2.]:
        mu=.6+theta;sd=.8;low=np.log(1.2);den=ndtr((mu-low)/sd);v=quad(lambda y:np.exp(-.5*((y-mu)/sd)**2)/(np.sqrt(2*np.pi)*sd*den),low,np.inf)[0];assert abs(v-1)<1e-8
    save('数学独立数值核对.json',dict(passed=True,OU_matrix_exponential_and_integral_cases=n,max_process_covariance_error=maxerr,min_process_eigenvalue=min_psd,position_velocity_observability_cases=n,Joseph_and_linear_optimality_cases=120,action_regret_inequality_cases=1000,full_horizon_equivalence_m_1_to_9=True,truncated_likelihood_normalization_cases=5,qualifier='Numerical checks supplement the written derivations; not a proof of global empirical optimality'))
    # Re-run the existing independent planner checks while redirecting its report,
    # so no original result or frozen research file is modified.
    sys.path.insert(0,str(ROOT/'第二问/完成研究/scripts'));import run_completion as rc
    rc.save=lambda path,d:save('第二问本次递推与因果复核.json',d);rc.verify()
    for manifest in ['第一问/第三轮/results/final_verification.json','第二问/完成研究/results/final_audit.json','第三问/第三轮研究/results/integrity_audit_v3.json','第三问/第三轮研究/results/integrity_audit_precision.json']:
        d=json.loads((ROOT/manifest).read_text(encoding='utf-8'));assert d['passed']
    frozen=json.loads((OUT/'整合前冻结基线.json').read_text(encoding='utf-8'));assert all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in frozen['files'].items());save('旧模型与结果保持核验.json',dict(passed=True,files=len(frozen['files']),all_frozen_hashes_unchanged=True));print('MATH AND PLANNER VERIFIED',flush=True)
if __name__=='__main__':main()
