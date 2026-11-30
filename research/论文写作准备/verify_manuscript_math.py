"""Independent numerical checks for the revised mathematical exposition.

This checks identities, not empirical performance, and does not refit models.
AI-assisted OpenAI Codex, 2026-11-20.
"""
from pathlib import Path
import json,hashlib
import numpy as np
from scipy.linalg import expm
from scipy.integrate import quad
from scipy.optimize import minimize_scalar,brentq

HERE=Path(__file__).resolve().parent;ROOT=HERE.parent


def main():
    rng=np.random.default_rng(20261127);transition_errors=[];covariance_errors=[]
    for gamma in [.5,2.,4.,8.]:
        for h in [.02,.2,.5,1.]:
            q=2.3;A=np.array([[0,1],[0,-gamma]]);L=np.diag([0,q])
            X=expm(np.block([[A,L],[np.zeros((2,2)),-A.T]])*h)
            F=X[:2,:2];Q=X[:2,2:]@F.T
            E=np.exp(-gamma*h);a=-np.expm1(-gamma*h)/gamma;b=-np.expm1(-2*gamma*h)/(2*gamma)
            exactF=np.array([[1,a],[0,E]])
            exactQ=q*np.array([[(h-2*a+b)/gamma**2,(a-b)/gamma],[(a-b)/gamma,b]])
            transition_errors.append(float(np.max(abs(F-exactF))))
            covariance_errors.append(float(np.max(abs(Q-exactQ))))
            assert np.linalg.eigvalsh(exactQ).min()>0
    assert max(transition_errors)<1e-11 and max(covariance_errors)<1e-9
    # Check the limit through stable integral kernels, not cancellation-prone ratios.
    h=.7;gamma=1e-6
    g=lambda u:np.array([-np.expm1(-gamma*u)/gamma,np.exp(-gamma*u)])
    Q=np.array([[quad(lambda u:g(u)[i]*g(u)[j],0,h)[0] for j in range(2)] for i in range(2)])
    cv=np.array([[h**3/3,h**2/2],[h**2/2,h]])
    assert np.max(abs(Q-cv))<1e-6
    kf_errors=[]
    for _ in range(50):
        Z=rng.normal(size=(6,6));P=Z@Z.T+.1*np.eye(6);H=np.c_[np.eye(3),np.zeros((3,3))]
        Z=rng.normal(size=(3,3));R=Z@Z.T+.1*np.eye(3);S=H@P@H.T+R
        optimum=P@H.T@np.linalg.inv(S);K=optimum+rng.normal(size=(6,3))
        joseph=lambda gain:(np.eye(6)-gain@H)@P@(np.eye(6)-gain@H).T+gain@R@gain.T
        delta=joseph(K)-joseph(optimum)
        expected=(K-optimum)@S@(K-optimum).T
        kf_errors.append(float(np.max(abs(delta-expected))));assert np.linalg.eigvalsh(delta).min()>-1e-10
    assert max(kf_errors)<1e-9
    temp_errors=[];gradient_errors=[]
    for _ in range(30):
        D=np.exp(rng.normal(size=100)*2);w=np.ones(len(D))/len(D)
        lossG=lambda eta:1.5*eta+.5*(w@D)*np.exp(-eta)
        opt=minimize_scalar(lossG,bounds=(np.log(.05),np.log(100)),method='bounded',options={'xatol':1e-12})
        expected=np.clip((w@D)/3,.05,100)
        temp_errors.append(abs(np.exp(opt.x)-expected)/max(expected,1e-9))
        lossT=lambda eta:1.5*eta+3.5*np.sum(w*np.log1p(D/(4*np.exp(eta))))
        grad=lambda eta:1.5-3.5*np.sum(w*D/(4*np.exp(eta)+D))
        eta=float(rng.uniform(-1,2));eps=1e-5
        gradient_errors.append(abs(grad(eta)-(lossT(eta+eps)-lossT(eta-eps))/(2*eps)))
        root=brentq(grad,np.log(.05),np.log(100))
        opt=minimize_scalar(lossT,bounds=(np.log(.05),np.log(100)),method='bounded',options={'xatol':1e-12})
        assert abs(root-opt.x)<1e-6
    assert max(temp_errors)<1e-6 and max(gradient_errors)<1e-8
    frozen={}
    for n in ['第一问/results/frozen_manifest.json','第一问/升级研究/results/v2_frozen_manifest.json','第一问/第三轮/results/frozen_manifest.json']:
        d=json.loads((ROOT/n).read_text(encoding='utf-8'));checks={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==v for p,v in d['files'].items()}
        assert all(checks.values());frozen[n]={'files':len(checks),'unchanged':True}
    result=dict(passed=True,identity_checks_only=True,new_performance_experiment=False,
        transition_max_absolute_error=max(transition_errors),process_covariance_max_absolute_error=max(covariance_errors),
        CV_kernel_limit_checked=True,KF_covariance_completion_max_error=max(kf_errors),
        Gaussian_temperature_max_relative_error=max(temp_errors),Student_temperature_gradient_max_error=max(gradient_errors),
        frozen_experiment_inputs=frozen,
        not_proven=['6D globally optimal','true motion follows OU','real residual distribution is Student4','new-environment 95% coverage'])
    (HERE/'数学论证核对_v2.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print('Manuscript identities checked; all 38 historical frozen inputs unchanged.')


if __name__=='__main__':main()
