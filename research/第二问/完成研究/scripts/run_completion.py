"""Registered completion experiments, staged and restartable."""
import argparse,itertools
from datetime import datetime,timezone
from value_common import *

def verify():
    from final_predictor import FinalPredictor
    rec=old.load_records('train');bank=make_bank(rec[:3],bundle(),.5);checks=[];equiv=[];pairs_check=[]
    for w in bank[::max(1,len(bank)//3)][:3]:
        for d in [0,.1,.2]:
            s={'L':.5,'B':2,'d':d};a=replay(w,s,kind=1);b=q2.run(w,1,2,d)
            equiv.append(float(np.max(np.abs(a[:,:11]-b[:,:11]))));assert equiv[-1]<1e-8
            for B in [1,2]:
                s['B']=B;dp=replay(w,s,loss='cov');cost=lambda x:float(np.mean(3*x[1:,3]));best=float('inf')
                for count in range(B+1):
                    for ix in itertools.combinations(range(1,len(w.t)-1),count):best=min(best,cost(replay(w,s,kind=1,loss='cov',mask=sum(1<<j for j in ix))))
                assert abs(cost(dp)-best)<1e-8;checks.append(abs(cost(dp)-best))
            s['B']=2
            for kind in [1,4,5,6]:
                o=replay(w,s,kind=kind,params={'rho':.5});ww=copy.copy(w);ww.z=w.z.copy();ww.z[1:]=1e7;ww.bad=w.bad.copy();ww.bad[1:]=1-ww.bad[1:]
                alt=replay(ww,s,kind=kind,params={'rho':.5});arr=np.flatnonzero(o[:,8]);stop=int(arr[0]) if len(arr) else len(o);assert np.array_equal(o[:stop],alt[:stop]);score(w,o,s,'verify','train')
            # Last legal decision with no earlier requests: independent Q1 interface.
            k=len(w.t)-2;label=pairs(w,s,kind=0,selected=1<<k)[0];origin=int(w.rows[0]);baseix=np.arange(origin+1)
            costs=[]
            for request in [False,True]:
                ix=np.r_[baseix,w.rows[k]] if request else baseix
                times=w.r.t[ix];raw=w.r.z[ix]*w.r.scale+w.r.raw_first;avail=times.copy()
                if request:avail[-1]+=d
                pred=FinalPredictor(w.r.dataset).predict(times,raw,w.r.bad[ix],avail,w.r.t[origin]+w.t[-1],0)
                mu=(np.asarray(pred['mean_source'])-w.r.raw_first)/w.r.scale;costs.append(float(np.sum((mu-w.z[-1])**2)/(len(w.t)-1)))
            err=abs((costs[0]-costs[1])-label[15]);assert err<1e-8;pairs_check.append(err)
    save(OUT/'engine_verification.json',dict(passed=True,v1_uniform_equivalence_max=max(equiv),DP_enumeration_cases=len(checks),DP_enumeration_max=max(checks),independent_pair_cases=len(pairs_check),independent_pair_max=max(pairs_check),hidden_future_cases=len(equiv)*4))
    print('engine verification passed',flush=True)

def data():
    assert read(OUT/'engine_verification.json')['passed'];fit_mde();records=old.load_records('train');fitset=set(ROLES['fit_environments']);records=[r for r in records if r.environment_id in fitset];oof=[]
    start=time.time()
    for k,held in enumerate(ROLES['inner_folds']):
        trset=fitset-set(held);training=[]
        for j in range(3):
            mean=bundle(f'outer{k}_inner{j}_mean');innerheld=trset-set(mean['trained_environments']);rr=[r for r in records if r.environment_id in innerheld]
            training.append(generate_labels(rr,mean,k));print(f'outer{k} inner{j}: labels {len(training[-1])}, elapsed {time.time()-start:.1f}s',flush=True)
        pd.concat(training,ignore_index=True).to_parquet(OUT/f'outer{k}_training_pairs.parquet',index=False)
        rr=[r for r in records if r.environment_id in held];mean=bundle(f'outer{k}_mean');banks=build_banks(rr,mean)
        with (OUT/f'outer{k}_banks.pkl').open('wb') as file:pickle.dump(banks,file)
        labels=generate_labels(rr,mean,k);labels['fold']=k;oof.append(labels)
        print(f'outer{k} evaluation labels {len(labels)}',flush=True)
    f=pd.concat(oof,ignore_index=True);f['f7']=f.dp_gap/(FIRST['training_rms']**2);f.to_parquet(OUT/'final_training_pairs_oof.parquet',index=False)
    save(OUT/'label_generation.json',dict(seconds=time.time()-start,final_rows=len(f),final_environments=int(f.environment_id.nunique()),counts=f.groupby(['scenario','history']).size().to_dict() if False else f.groupby('scenario').size().to_dict(),continuation='fixed empirical-risk DP; request and wait replan separately',actual_targets_use_future_only_offline=True))

FAMILIES={'ridge':('ridge',False),'gam':('gam',False),'tree':('tree',False),'history':('ridge',True)}
def fit():
    for fold in ['0','1','2','final']:
        f=pd.read_parquet(OUT/('final_training_pairs_oof.parquet' if fold=='final' else f'outer{fold}_training_pairs.parquet'));scale=(FIRST if fold=='final' else FIRST['outer_configs'][fold])['training_rms']**2
        for name,(family,enhanced) in FAMILIES.items():
            model=fit_value(f,family,enhanced,scale);save(OUT/f'model_{fold}_{name}.json',model)
        print(f'fitted {fold}, pairs={len(f)}',flush=True)

_BANKS={};_MODELS={};_SCORES={}
def banks(k):
    if k not in _BANKS:
        with (OUT/f'outer{k}_banks.pkl').open('rb') as file:_BANKS[k]=pickle.load(file)
    return _BANKS[k]
def model(k,name):
    key=(k,name)
    if key not in _MODELS:_MODELS[key]=pack(read(OUT/f'model_{k}_{name}.json'))
    return _MODELS[key]
def cv_evaluate(name='ridge',params=None,loss='risk',kind=6,scenarios=None,save_windows=False):
    params=params or {};scenarios=scenarios or PRO['scenarios'][:1];rows=[]
    for k in range(3):
        for s in scenarios:
            for w in banks(k)[s['L']]:
                if w.cohort!='qualified':continue
                out=replay(w,s,k,loss,kind,params,model(k,name) if kind>=6 else None);d=score(w,out,s,name,'training_cv');d['fold']=k;rows.append(d)
    f=pd.DataFrame(rows);sm=summarize(f,['scenario']);value=float(sm.mse.mean())
    folds=summarize(f,['fold','scenario']).groupby('fold').mse.mean().to_dict()
    return value,folds,f if save_windows else None
def objective(x,name):
    rho,kappa,horizon=map(float,x);key=(name,round(rho,7),round(kappa,7),round(horizon,7))
    if key not in _SCORES:
        value,folds,_=cv_evaluate(name,dict(rho=rho,kappa=kappa,horizon=horizon));_SCORES[key]=(value,folds)
    return _SCORES[key]

def search():
    from sklearn.gaussian_process import GaussianProcessRegressor
    from sklearn.gaussian_process.kernels import ConstantKernel,Matern
    from scipy.stats import norm
    start=time.time();candidate=[]
    for name,kind,loss in [('none',0,'risk'),('uniform',1,'risk'),('cov_dp',5,'cov'),('risk_dp',5,'risk'),('mde_dp',5,'mde'),('greedy',4,'risk'),('quality_dp',5,'quality')]:
        value,folds,f=cv_evaluate('ridge',{},loss,kind,save_windows=True);candidate.append(dict(candidate=name,family=None,rho=0,kappa=0,horizon=1,score=value,folds=folds));f['method']=name;f.to_parquet(OUT/f'cv_{name}.parquet',index=False)
    for name in FAMILIES:
        for rho in [.25,.5,1.]:
            score0,folds=objective([rho,0,1],name);candidate.append(dict(candidate=name+f'_r{rho:g}',family=name,rho=rho,kappa=0,horizon=1,score=score0,folds=folds))
        score0,folds=objective([.5,1,1],name);candidate.append(dict(candidate=name+'_conservative',family=name,rho=.5,kappa=1,horizon=1,score=score0,folds=folds));print(f'family {name} evaluated',flush=True)
    save(OUT/'initial_candidates.json',candidate)
    base=next(c for c in candidate if c['candidate']=='risk_dp');corrected=[c for c in candidate if c['family']]
    chosen=min(corrected,key=lambda x:x['score']);family=chosen['family']
    grid=list(itertools.product([0.,.5,1.],[0.,1.],[.5,1.]));searches=[]
    for seed in PRO['search']['seeds']:
        rng=np.random.default_rng(seed);order=rng.permutation(len(grid));shared=[grid[j] for j in order[:4]]
        for strategy in ['grid','random','BO']:
            xs=[];ys=[];best=float('inf');runstart=time.time()
            for step in range(12):
                if step<4:x=np.array(shared[step])
                elif strategy=='grid':x=np.array(grid[order[step]])
                elif strategy=='random':x=np.r_[rng.random(2),.5+.5*rng.random()]
                else:
                    xx=np.asarray(xs);unit=xx.copy();unit[:,2]=(unit[:,2]-.5)*2
                    gp=GaussianProcessRegressor(kernel=ConstantKernel(1.,constant_value_bounds='fixed')*Matern(length_scale=[.35]*3,length_scale_bounds='fixed',nu=2.5),alpha=1e-6,optimizer=None,normalize_y=True).fit(unit,np.asarray(ys))
                    pool=rng.random((512,3));mu,sd=gp.predict(pool,return_std=True);improve=min(ys)-mu-.005;z=improve/np.maximum(sd,1e-12);ei=improve*norm.cdf(z)+sd*norm.pdf(z);x=pool[int(np.argmax(ei))].copy();x[2]=.5+.5*x[2]
                val,folds=objective(x,family);xs.append(x.tolist());ys.append(val);best=min(best,val)
                searches.append(dict(strategy=strategy,seed=seed,step=step+1,rho=float(x[0]),kappa=float(x[1]),horizon=float(x[2]),score=val,best_so_far=best,family=family,elapsed_s=time.time()-runstart))
            print(f'{strategy} seed={seed} best={best:.6f}, elapsed={time.time()-start:.1f}s',flush=True)
    table=pd.DataFrame(searches);table.to_csv(OUT/'parameter_search.csv',index=False,encoding='utf-8-sig')
    # Complexity rule applied across all evaluated correction settings, not test.
    searchc=[]
    for key,(val,folds) in _SCORES.items():
        name,rho,kappa,horizon=key;searchc.append(dict(candidate='searched',family=name,rho=rho,kappa=kappa,horizon=horizon,score=val,folds=folds))
    searchc+=corrected;minval=min(c['score'] for c in searchc);eligible=[c for c in searchc if c['score']<=minval*1.01]
    chosen=min(eligible,key=lambda c:(c['rho'],-c['horizon'],-c['kappa'],{'ridge':0,'history':1,'gam':2,'tree':3}[c['family']],c['score']))
    cov=next(c for c in candidate if c['candidate']=='cov_dp');risk=base
    chosen['fold_wins_vs_risk']=sum(chosen['folds'][k]<risk['folds'][k] for k in risk['folds'])
    chosen['fold_wins_vs_cov']=sum(chosen['folds'][k]<cov['folds'][k] for k in cov['folds'])
    chosen['accepted_vs_risk']=chosen['score']<=risk['score']*.99 and chosen['fold_wins_vs_risk']>=2
    chosen['accepted_vs_cov']=chosen['score']<=cov['score']*.99 and chosen['fold_wins_vs_cov']>=2
    save(OUT/'candidate_selection.json',dict(corrected=chosen,base_risk=risk,base_cov=cov,search_family=family,all_candidates=candidate,search_seconds=time.time()-start,uses='training CV only; not independent selected-performance estimate'))
    print(json.dumps(chosen,ensure_ascii=False),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--stage',choices=['verify','data','fit','search'],required=True);a=p.parse_args();globals()[a.stage]()
