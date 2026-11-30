"""Post-freeze explanatory ablations and audit; do not change selected models.

AI-assisted OpenAI Codex 2026-11-20. No new model is selected on the reused test.
"""
import copy,json
import numpy as np
import pandas as pd
from scipy.integrate import quad
from scipy.stats import multivariate_normal,multivariate_t
from sklearn.metrics import average_precision_score
from v2_data import (ROOT,UP,OUT,CFG,old,METRIC_SCALES,SOURCES,rescale,subset,score,save_json,sha)
from v2_models import (Forecast,state_forecast,concatenate,moments,density,evaluate,fit_gamma_head,apply_gamma_head,return_head,stop_variance)
from v2_experiments import make_core,summary

def verify_extra():
    v=json.loads((OUT/'v2_frozen_manifest.json').read_text(encoding='utf-8'))
    assert all(sha(ROOT/p)==h for p,h in v['files'].items())
    rng=np.random.default_rng(20261121);n=4;h=np.array([.2,.5,1,2]);scale=METRIC_SCALES['EgoDemo']
    frame=pd.DataFrame(dict(dataset=['EgoDemo']*n,model_fit_scale=[scale]*n,actual_lead_s=h,
        target_x=rng.normal(size=n),target_y=rng.normal(size=n),target_z=rng.normal(size=n)))
    post=np.zeros((n,18));post[:,:6]=rng.normal(size=(n,6));post[:,9]=.2;post[:,10]=post[:,12]=.03;post[:,13]=.8
    params={'EgoDemo':dict(q=2.,r=.01)}
    A=-np.expm1(-4*h)/4;B=-np.expm1(-8*h)/8
    means=post[:,:3]+A[:,None]*post[:,3:6];var=.2+2*A*.03+A*A*.8+2*(h-2*A+B)/16+.01
    f=Forecast(frame,means[:,None,:],var[:,None,None,None]*np.eye(3)[None,None,:,:],np.ones((n,1)),rng.normal(size=(n,4)),post)
    nested=return_head(f,params,0.,4.)
    np.testing.assert_allclose(nested.means,f.means,atol=1e-12);np.testing.assert_allclose(nested.covariances,f.covariances,atol=1e-12)
    for slow,fast in [(.25,2.),(.5,4.),(1.,8.)]:
        for hh in h:
            fun=lambda u:(np.exp(-slow*u)-np.exp(-fast*u))/(fast-slow)
            analytic=((-np.expm1(-2*slow*hh)/(2*slow))-2*(-np.expm1(-(slow+fast)*hh)/(slow+fast))+(-np.expm1(-2*fast*hh)/(2*fast)))/(fast-slow)**2
            np.testing.assert_allclose(analytic,quad(lambda u:fun(u)**2,0,hh)[0],atol=1e-12)
    stopped=stop_variance(f);added=stopped.covariances-f.covariances
    assert np.linalg.eigvalsh(added).min()>-1e-12
    mixed=Forecast(frame,np.concatenate([f.means,f.means+1],axis=1),np.concatenate([f.covariances,2*f.covariances],axis=1),np.tile([.3,.7],(n,1)))
    mu,_=moments(mixed);target=frame[['target_x','target_y','target_z']].to_numpy();k=2.3
    actual=density(mixed,temperature=k);expected=[]
    for i in range(n):
        terms=[]
        for j in range(2):
            m=mu[i]+np.sqrt(k)*(mixed.means[i,j]-mu[i]);c=k*mixed.covariances[i,j]
            terms.append(mixed.weights[i,j]*multivariate_normal.pdf(target[i],m,c))
        expected.append(np.log(sum(terms)))
    np.testing.assert_allclose(actual,expected,atol=1e-12)
    student=copy.copy(f);student.df=4
    for i in range(n):np.testing.assert_allclose(density(student)[i],multivariate_t.logpdf(target[i],f.means[i,0],f.covariances[i,0],df=4),atol=1e-12)
    _,student_cov=moments(student);np.testing.assert_allclose(student_cov,2*f.covariances[:,0])
    head=dict(center=[0]*4,spread=[1]*4,active=True,beta=[-1,.3,.2,-.1,.05])
    output=apply_gamma_head(f,head,params)
    changed=copy.copy(f);changed.frame=f.frame.copy();changed.frame[['target_x','target_y','target_z']]+=1000
    other=apply_gamma_head(changed,head,params)
    np.testing.assert_array_equal(output.means,other.means);np.testing.assert_array_equal(output.covariances,other.covariances)
    record=dict(passed=True,frozen_files_unchanged=True,OU_nested_in_return_head=True,return_noise_integral_checks=12,
        stop_extra_covariance_PSD=True,affine_true_mixture_density_verified=True,Student_scatter_covariance_verified=True,
        future_target_values_do_not_enter_conditional_forecast=True)
    save_json(OUT/'additional_verification.json',record)

def feature_ablation():
    roles=json.loads((OUT/'environment_roles.json').read_text(encoding='utf-8'));raw=old.load_records('train')
    names=['speed','acceleration_EMA','direction_cosine','moving_age'];all_predictions=[];parameters={}
    # Ridge chosen before the test was loaded; keep it fixed in posthoc diagnostics.
    selected=json.loads((OUT/'final_model_specs.json').read_text(encoding='utf-8'));ridge=selected['Conditional']['head']['ridge']
    for fold,held in enumerate(roles['inner_folds']):
        bundle=json.loads((OUT/f'fold{fold}_bundle.json').read_text(encoding='utf-8'));train_env=set(roles['fit_environments'])-set(held)
        train=rescale(subset(raw,train_env),bundle['scales']);valid=rescale(subset(raw,held),bundle['scales'])
        make=lambda records:concatenate([state_forecast(r,bundle['linear']['Damped6'][r.dataset],2,4,speed_threshold=bundle['speed_thresholds'][r.dataset]) for r in records])
        a=make(train);b=make(valid)
        for k,name in enumerate(names):
            aa=copy.copy(a);bb=copy.copy(b);aa.features=a.features.copy();bb.features=b.features.copy()
            constant=float(np.median(aa.features[:,k]));aa.features[:,k]=constant;bb.features[:,k]=constant
            head=fit_gamma_head(aa,ridge,True);result=apply_gamma_head(bb,head,bundle['linear']['Damped6']);d=evaluate(result)
            d['method']='without_'+name;d['fold']=fold;all_predictions.append(d);parameters[f'{fold}_{name}']=head
    p=pd.concat(all_predictions,ignore_index=True)
    p.to_parquet(OUT/'posthoc_feature_ablation_cv_predictions.parquet',index=False,compression='zstd')
    overall,env=summary(p);overall.to_csv(OUT/'posthoc_feature_ablation_by_horizon.csv',index=False,encoding='utf-8-sig');env.to_csv(OUT/'posthoc_feature_ablation_by_environment.csv',index=False,encoding='utf-8-sig')
    scores=overall[overall.horizon_s.isin([.2,.5,1])].groupby('method').distance_normalized.mean().rename('J').reset_index()
    reference=pd.read_csv(OUT/'inner_cv_scores.csv');candidate=selected['Conditional']['candidate_id']
    full=float(reference.loc[reference.method==candidate,'J'].iloc[0])
    scores['full_history_J']=full;scores['relative_degradation_percent']=(scores.J/full-1)*100
    scores['role']='posthoc_explanatory_not_new_independent_confirmation';scores.to_csv(OUT/'posthoc_feature_ablation_scores.csv',index=False,encoding='utf-8-sig')
    save_json(OUT/'posthoc_feature_ablation_parameters.json',parameters)
    return scores

def quality_revalidation():
    roles=json.loads((OUT/'environment_roles.json').read_text(encoding='utf-8'));fit=subset(old.load_records('train'),roles['fit_environments'])
    frames=[]
    for r in fit:
        w=r.windows[r.windows.horizon_s==.2].copy();w['dataset']=r.dataset;frames.append(w)
    tr=pd.concat(frames,ignore_index=True);params={}
    for source,g in tr.groupby('dataset'):
        params[source]=dict(frequency=float((g.target_bad.sum()+1)/(len(g)+2)),transition={str(int(b)):float((v.target_bad.sum()+1)/(len(v)+2)) for b,v in g.groupby('origin_bad')})
    rows=[]
    for role in ['validation','test']:
        predictions=[]
        for r in old.load_records(role,allow_test=role=='test'):
            w=r.windows[r.windows.horizon_s==.2].copy();w['dataset']=r.dataset;w['environment_id']=r.environment_id;w['episode_uuid']=r.episode_uuid;w['hand']=r.hand
            for name in ['frequency','transition']:
                q=w.copy();q['method']=name
                q['probability']=params[r.dataset]['frequency'] if name=='frequency' else [params[r.dataset]['transition'].get(str(int(x)),params[r.dataset]['frequency']) for x in q.origin_bad]
                q['Brier']=(q.probability-q.target_bad.astype(float))**2;predictions.append(q)
        d=pd.concat(predictions,ignore_index=True)
        for (source,name),g in d.groupby(['dataset','method']):
            b=g.groupby(['environment_id','episode_uuid','hand']).Brier.mean().groupby(['environment_id','episode_uuid']).mean().groupby('environment_id').mean().mean()
            rows.append(dict(role=role,dataset=source,method=name,Brier=float(b),pairs=len(g),positives=int(g.target_bad.sum()),
                AP=float(average_precision_score(g.target_bad,g.probability)) if g.target_bad.nunique()==2 else np.nan))
    pd.DataFrame(rows).to_csv(OUT/'quality_revalidation.csv',index=False,encoding='utf-8-sig');save_json(OUT/'quality_revalidation_parameters.json',params)

if __name__=='__main__':
    verify_extra();print(feature_ablation().to_string(index=False));quality_revalidation()
    print('Posthoc explanations complete; frozen models and calibration unchanged.')
