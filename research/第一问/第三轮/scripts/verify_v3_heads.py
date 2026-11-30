"""Independent t density, gradient, covariance geometry and causal checks."""
import numpy as np
import pandas as pd
from scipy.optimize._numdiff import approx_derivative
from scipy.stats import multivariate_t,f as f_distribution
from v3_common import OUT,save_json
from v3_heads import init_head,objective_factory,apply_head,geometry,evaluate,NU
from v2_models import density,moments

def main():
    frame=pd.read_parquet(OUT/'final_head_training_OOF.parquet')
    frame=frame[frame.horizon_s.isin([.2,.5,1])].sample(400,random_state=20261123).reset_index(drop=True)
    rng=np.random.default_rng(20261123);differences=[]
    for family in ['P_time','P1','P2','P3']:
        head=init_head(frame,family,.1);beta=rng.normal(0,.1,head['parameters']);objective=objective_factory(frame,head)
        value,gradient=objective(beta);numeric=approx_derivative(lambda b:np.array([objective(b)[0]]),beta,method='3-point').reshape(-1)
        np.testing.assert_allclose(gradient,numeric,atol=1e-6,rtol=2e-5);differences.append(float(np.max(np.abs(gradient-numeric))))
        head['beta']=beta.tolist();fc=apply_head(frame,head);mu,C=moments(fc)
        assert np.linalg.eigvalsh(C).min()>0
        if family=='P3':
            X=__import__('v3_heads').design(frame,head);p=X.shape[1];at=np.exp(np.clip(X@beta[:p],-3,3));ap=np.exp(np.clip(X@beta[p:],-3,3));u,rho=geometry(frame,head['v0'])
            for k in range(10):
                A=at[k]*np.eye(3)+(ap[k]-at[k])*rho[k]*np.outer(u[k],u[k]);C0=2*frame.base_scatter_var.iloc[k]*np.eye(3)
                expected=A@C0@A.T+1e-10*np.eye(3);np.testing.assert_allclose(C[k],expected,atol=1e-10)
        for k in range(4):
            target=frame.loc[k,['target_x','target_y','target_z']].to_numpy(float)
            np.testing.assert_allclose(density(fc)[k],multivariate_t.logpdf(target,mu[k],C[k]/2,df=4),atol=1e-9)
        changed=frame.copy();changed[['target_x','target_y','target_z']]+=1000
        other=apply_head(changed,head);np.testing.assert_array_equal(fc.means,other.means);np.testing.assert_array_equal(fc.covariances,other.covariances)
    head=init_head(frame,'P3');head['beta']=[.1]*head['parameters'];zero=frame.copy();zero[['velocity_x','velocity_y','velocity_z']]=0
    fc=apply_head(zero,head);_,C=moments(fc)
    np.testing.assert_allclose(C[:,0,0],C[:,1,1]);np.testing.assert_allclose(C[:,0,1],0,atol=1e-12)
    # Correct t4 covariance threshold, not Gaussian chi-square.
    simulated=multivariate_t.rvs(np.zeros(3),np.eye(3),df=4,size=100000,random_state=20261123)
    mahal_cov=np.sum(simulated**2,axis=1)/2;cutoff=1.5*f_distribution.ppf(.95,3,4)
    coverage=float(np.mean(mahal_cov<=cutoff));assert abs(coverage-.95)<.004
    save_json(OUT/'head_verification.json',dict(passed=True,analytic_gradient_max_difference=max(differences),
        smooth_A_covariance_congruence_verified=True,zero_speed_isotropic=True,positive_definite=True,
        Student_scatter_is_half_actual_covariance=True,nominal_t_region_simulated_coverage=coverage,
        future_target_payload_not_in_covariance_prediction=True))
    print('v3 head checks passed, gradient difference',max(differences),'t4 nominal coverage',coverage)

if __name__=='__main__':main()
