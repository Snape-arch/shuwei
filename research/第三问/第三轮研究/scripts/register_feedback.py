from policy_v3 import *
import datetime
def fit_prior(raw):
    q=raw[raw.level==0].copy();z=(q['loc'].to_numpy()-LOW)/q.sd.to_numpy();lam=np.exp(-.5*z*z-.5*np.log(2*np.pi)-log_ndtr(z));q['residual']=np.log(q.truth)-q['loc']-q.sd*lam;q['variance']=q.sd**2*np.maximum(.01,1-z*lam-lam**2);g=q.groupby(['family_id','environment_id']).agg(error=('residual','mean'),n=('residual','size'),variance=('variance','mean')).reset_index();globalvar=max(.04,float(g.error.var(ddof=1)-np.mean(g.variance/g.n)));tau={}
    for fam in FAMILY:
        gg=g[g.family_id==fam];e=len(gg);own=max(.01,float(gg.error.var(ddof=1)-np.mean(gg.variance/gg.n))) if e>1 else globalvar;v=e/(e+4)*own+4/(e+4)*globalvar;tau[fam]=float(np.clip(np.sqrt(max(.01,v)),.2,1.))
    return tau,g
if __name__=='__main__':
    raw=pd.read_parquet(RES/'duration_loeo_raw.parquet');tau,detail=fit_prior(raw);detail.to_csv(RES/'feedback_prior_environment_residuals.csv',index=False,encoding='utf-8-sig');save(RES/'feedback_prior.json',dict(tau=tau,fit='training LOEO truncated-normal log-duration residual environment means, within-group noise subtracted, family variance shrunk to pooled variance',source_environments=16,per_trial_reset=True,no_source_id_in_update=True))
    p=read(R/'实验协议_v3.json');new=[]
    for scale in [.5,1.,2.]:new.append(dict(label=f'feedback_point_s{scale:g}',M=64,policies=[0],feedback='point',tau_scale=scale))
    new += [dict(label='feedback_adaptive',M=64,policies=[0],feedback='point',empirical=True),dict(label='feedback_moments',M=64,policies=[0],feedback='moments'),dict(label='feedback_naive',M=64,policies=[0],feedback='naive')]
    existing={s['label'] for s in p['specs']};p['specs'] +=[s for s in new if s['label'] not in existing];p['feedback_registration']=dict(at=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_confirmation=True,prior=tau,update='Only uncensored returned completion feedback within each trial; likelihood includes minimum-duration truncation; all trial state reset',not_task_shocks='Independent source draws remain the physical generation mechanism; adaptation represents uncertainty about unknown family duration distribution',motivation='Large environment transfer loss despite similar validation; improve distribution adaptation rather than deeper fixed-model planning');save(R/'实验协议_v3.json',p);print('feedback priors',tau,'registered',len(p['specs']))
