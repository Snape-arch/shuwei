"""Training-only duration models and coherent progressive-summary simulation."""
from q3_data import *
from scipy.special import ndtr,ndtri,log_ndtr,ndtri_exp
from sklearn.decomposition import PCA
from sklearn.model_selection import GroupKFold
from sklearn.linear_model import Ridge
import pickle,time
LOW=np.log(1.2)

def units(split):return pd.read_parquet(OUT/f'prefix_units_{split}.parquet')
def columns(q,with_state=True):return [f'q{q:g}_{n}' for n in FEATURES if with_state or 'damped' not in n]
def weights(f):
    g=f.groupby(['environment_id','episode_uuid']).size();counts=f.groupby('environment_id').episode_uuid.nunique();E=f.environment_id.nunique()
    return np.array([1/(E*counts[e]*g[(e,r)]) for e,r in zip(f.environment_id,f.episode_uuid)])
def stats(loc,sd):
    loc=np.asarray(loc);sd=np.asarray(sd);v=sd**2;z=(loc-LOW)/sd;logden=log_ndtr(z)
    m=np.exp(loc+.5*v+log_ndtr(z+sd)-logden);m2=np.exp(2*loc+2*v+log_ndtr(z+2*sd)-logden)
    return m,np.sqrt(np.maximum(m2-m*m,0))
def quantile(loc,sd,u):
    return np.exp(loc-sd*ndtri_exp(log_ndtr((loc-LOW)/sd)+np.log1p(-np.asarray(u))))
def cdf(x,loc,sd):
    x=np.asarray(x);v=-np.expm1(log_ndtr((loc-np.log(np.maximum(x,1e-12)))/sd)-log_ndtr((loc-LOW)/sd));return np.where(x<1.2,0,np.clip(v,0,1))

class DurationModel:
    def __init__(self,name='joint2_s65'):
        self.name=name;self.rank=int(__import__('re').search(r'joint(\d+)',name)[1]) if name.startswith('joint') else 2;self.with_state=not name.endswith('no_state');self.shrink=.25 if name.endswith('s25') else .65;self.cross=.5 if name=='joint2_tempered' else 0. if name=='family' else 1.
    def fit(self,f):
        self.transforms=[];pcs=[]
        for q in LEVELS:
            X=f[columns(q,self.with_state)].to_numpy();center=np.median(X,axis=0);scale=np.maximum(np.quantile(X,.75,axis=0)-np.quantile(X,.25,axis=0),.05);Z=np.clip((X-center)/scale,-5,5);pca=PCA(n_components=self.rank,svd_solver='full').fit(Z);pc=pca.transform(Z);ps=np.maximum(pc.std(axis=0),.1);pcs.append(pc/ps);self.transforms.append((center,scale,pca,ps))
        Z=np.c_[*pcs,np.log(f.duration_s.to_numpy())];self.dim=3*self.rank;self.params={};ww=weights(f);mean=ww@Z;res=Z.copy()
        for fam in FAMILY:
            take=f.family_id.to_numpy()==fam
            if take.any():res[take]-=np.average(Z[take],axis=0,weights=ww[take])
            else:pass
        pooled=res.T@(ww[:,None]*res);pooled=(1-self.shrink)*pooled+self.shrink*np.diag(np.diag(pooled));pooled+=np.diag(np.r_[np.full(self.dim,1e-3),.03])
        for fam in FAMILY:
            take=f.family_id.to_numpy()==fam;n=int(take.sum());ratio=n/(n+10)
            mu=ratio*np.average(Z[take],axis=0,weights=ww[take])+(1-ratio)*mean if n else mean.copy()
            if n>2:
                rr=Z[take]-np.average(Z[take],axis=0,weights=ww[take]);w=ww[take]/ww[take].sum();S=rr.T@(w[:,None]*rr);S=(1-self.shrink)*S+self.shrink*np.diag(np.diag(S));c=n/(n+30);cov=c*S+(1-c)*pooled+np.eye(self.dim+1)*.005
            else:cov=pooled.copy()
            cov[-1,:-1]*=self.cross;cov[:-1,-1]*=self.cross
            self.params[fam]=(mu,cov)
        self.cache={};self.training_environments=sorted(f.environment_id.unique().tolist());self.training_units=len(f)
        return self
    def transform(self,X,qindex):
        a,sc,pca,ps=self.transforms[qindex];Z=np.clip((np.asarray(X)-a)/sc,-5,5);return np.clip(pca.transform(np.atleast_2d(Z))/ps,-5,5)
    def observe(self,row,qindex):
        return np.concatenate([self.transform(row[columns(q,self.with_state)].to_numpy(float),j).ravel() for j,q in enumerate(LEVELS[:qindex+1])])
    def coefficients(self,fam,level):
        key=(fam,level)
        if key not in self.cache:
            mu,C=self.params[fam];k=self.rank*(level+1);O=np.arange(k);U=np.arange(k,self.dim+1)
            A=np.linalg.solve(C[:k,:k],C[:k,k:]).T if k else np.zeros((len(U),0));cov=C[k:,k:]-A@C[:k,k:];cov=(cov+cov.T)/2+np.eye(len(U))*1e-10
            self.cache[key]=(mu[U],mu[O],A,cov)
        return self.cache[key]
    def predict_log(self,fam,level,observed):
        m,o,A,C=self.coefficients(fam,level);loc=m[-1]+(np.asarray(observed)-o)@A[-1];return loc,float(np.sqrt(max(C[-1,-1],1e-9)))
    def draw_job(self,fam,level,observed,count,rng):
        m,o,A,C=self.coefficients(fam,level);cond=m+A@(np.asarray(observed)-o);sd=np.sqrt(max(C[-1,-1],1e-9));y=cond[-1]-sd*ndtri_exp(log_ndtr((cond[-1]-LOW)/sd)+np.log1p(-rng.random(count)));Z=np.zeros((count,self.dim+1));k=self.rank*(level+1);Z[:,:k]=observed;Z[:,-1]=y
        if k<self.dim:
            a=C[:-1,-1]/C[-1,-1];V=C[:-1,:-1]-np.outer(C[:-1,-1],C[-1,:-1])/C[-1,-1];L=np.linalg.cholesky((V+V.T)/2+np.eye(len(V))*1e-8)
            Z[:,k:-1]=cond[:-1]+(y-cond[-1])[:,None]*a+rng.normal(size=(count,self.dim-k))@L.T
        return Z
    def predict_frame(self,f,qindex):
        loc=[];sd=[]
        for _,r in f.iterrows():
            a,b=self.predict_log(r.family_id,qindex,self.observe(r,qindex));loc.append(float(a));sd.append(float(b))
        return np.asarray(loc),np.asarray(sd)

class RidgeDuration:
    def __init__(self):self.name='ridge_log'
    def fit(self,f):
        self.models=[];self.transforms=[]
        for q in LEVELS:
            X=f[columns(q)].to_numpy();center=np.median(X,axis=0);scale=np.maximum(np.quantile(X,.75,axis=0)-np.quantile(X,.25,axis=0),.05);Z=np.c_[np.clip((X-center)/scale,-5,5),np.array([[r==fam for fam in FAMILY] for r in f.family_id])];y=np.log(f.duration_s.to_numpy());w=weights(f);model=Ridge(alpha=3.).fit(Z,y,sample_weight=w*len(f));sd=max(.25,float(np.sqrt(w@((y-model.predict(Z))**2))));self.models.append((model,sd));self.transforms.append((center,scale))
        return self
    def predict_frame(self,f,qindex):
        q=LEVELS[qindex];c,s=self.transforms[qindex];X=f[columns(q)].to_numpy();Z=np.c_[np.clip((X-c)/s,-5,5),np.array([[r==fam for fam in FAMILY] for r in f.family_id])];m,sd=self.models[qindex];return np.clip(m.predict(Z),LOW-2,np.log(500.)),np.full(len(f),sd)

NAMES=['family','ridge_log','joint2_s65','joint2_s25','joint3_s65','joint2_tempered','joint2_no_state','joint6_s25','joint6_s65','joint8_s25','joint8_s65','joint6_no_state']
def fit_model(name,f):return (RidgeDuration() if name=='ridge_log' else DurationModel(name)).fit(f)
def predictions(model,f,role,fold=-1):
    rows=[]
    for qi,q in enumerate(LEVELS):
        loc,sd=model.predict_frame(f,qi);mean,sdev=stats(loc,sd);yy=f.duration_s.to_numpy();q05=quantile(loc,sd,.05);q95=quantile(loc,sd,.95);samples=quantile(loc[:,None],sd[:,None],(np.arange(64)+.5)/64);crps=np.abs(samples-yy[:,None]).mean(axis=1)-(samples*(2*np.arange(1,65)-65)).sum(axis=1)/(64**2)
        nll=np.log(yy*sd)+.5*((np.log(yy)-loc)/sd)**2+.5*np.log(2*np.pi)+log_ndtr((loc-LOW)/sd)
        for i,(_,r) in enumerate(f.iterrows()):rows.append(dict(model=model.name,role=role,fold=fold,unit_id=r.unit_id,environment_id=r.environment_id,episode_uuid=r.episode_uuid,family_id=r.family_id,prefix_s=q,truth=yy[i],mean=mean[i],sd=sdev[i],q05=q05[i],q95=q95[i],ae=abs(mean[i]-yy[i]),se=(mean[i]-yy[i])**2,crps=crps[i],nll=nll[i],covered=float(q05[i]<=yy[i]<=q95[i]),width=q95[i]-q05[i],pit=float(cdf(yy[i],loc[i],sd[i]))))
    return pd.DataFrame(rows)
def summarize(f):
    rows=[]
    for key,g in f.groupby(['model','role','prefix_s']):
        w=weights(g);d=dict(zip(['model','role','prefix_s'],key));d.update(units=len(g),environments=g.environment_id.nunique())
        for col in ['ae','se','crps','nll','covered','width']:d[col]=float(w@g[col].to_numpy())
        d['rmse']=np.sqrt(d['se']);rows.append(d)
    return pd.DataFrame(rows)
def train():
    start=time.perf_counter();f=units('train');val=units('validation');allpred=[]
    folds=list(GroupKFold(4).split(f,groups=f.environment_id))
    for name in NAMES:
        for k,(tr,ev) in enumerate(folds):allpred.append(predictions(fit_model(name,f.iloc[tr]),f.iloc[ev],'training_cv',k))
        model=fit_model(name,f);allpred.append(predictions(model,val,'validation'))
        with (OUT/f'duration_{name}.pkl').open('wb') as fp:pickle.dump(model,fp)
        print('duration model fitted:',name,flush=True)
    pred=pd.concat(allpred,ignore_index=True);pred.to_parquet(OUT/'duration_predictions_selection.parquet',index=False);sm=summarize(pred);sm.to_csv(OUT/'duration_summary_selection.csv',index=False,encoding='utf-8-sig')
    # Review simulation needs a joint model; single-stage Ridge remains a
    # prediction-only comparator and is not given an artificial review generator.
    candidates=sm[(sm.role=='validation')&sm.model.str.startswith(('joint','family'))].groupby('model').crps.mean().sort_values();best=float(candidates.iloc[0]);close=candidates[candidates<=best*1.01]
    simplicity={n:i for i,n in enumerate(['family','joint2_tempered','joint2_s65','joint2_no_state','joint2_s25','joint3_s65','joint6_no_state','joint6_s65','joint6_s25','joint8_s65','joint8_s25'])};chosen=min(close.index,key=lambda n:simplicity[n])
    model=fit_model(chosen,f)
    with (OUT/'duration_selected.pkl').open('wb') as fp:pickle.dump(model,fp)
    save(OUT/'duration_selection.json',dict(selected=chosen,criterion='validation environment-macro CRPS averaged over three levels; within 1% prefer simpler joint law',scores=candidates.to_dict(),training_environments=16,validation_environments=4,training_units=len(f),validation_units=len(val),joint_resampling_has_no_prefix_lookup=True,seconds=time.perf_counter()-start))
    print('selected duration:',chosen,candidates.to_dict(),flush=True)
def test():
    assert (OUT/'policy_freeze.json').exists();f=units('test');pred=[]
    for name in NAMES:
        with (OUT/f'duration_{name}.pkl').open('rb') as fp:model=pickle.load(fp)
        pred.append(predictions(model,f,'test'))
    p=pd.concat(pred,ignore_index=True);p.to_parquet(OUT/'duration_predictions_test.parquet',index=False);summarize(p).to_csv(OUT/'duration_summary_test.csv',index=False,encoding='utf-8-sig')
if __name__=='__main__':
    sys.modules['q3_models']=sys.modules[__name__]
    DurationModel.__module__='q3_models';RidgeDuration.__module__='q3_models'
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('--stage',choices=['train','test'],required=True);a=ap.parse_args();globals()[a.stage]()
