"""Fit-subset-only mechanism diagnostics; all future-derived events are labels."""
import json,time
import numpy as np
import pandas as pd
from scipy.stats import kurtosis,skew
from v2_data import (UP,OUT,CFG,old,SOURCES,METRIC_SCALES,save_json,subset,rescale,fit_scales,window_weights)
from v2_models import (fit_linear,linear_filter,feature_sequence,state_forecast,evaluate)
from v2_ar import slopes,fit_ar

def log(s):print(time.strftime('[%H:%M:%S] ')+s,flush=True)

def fit_bundle(records,scales,gamma_grid=True,singer=False):
    bundle={'scales':scales,'linear':{},'speed_thresholds':{}}
    specs={'CV6':(1,0.),'Damped6':(2,4.),'RW3':(0,0.),'CA9':(3,0.)}
    for source in SOURCES:
        rs=[r for r in records if r.dataset==source]
        for label,(model,gamma) in specs.items():
            bundle['linear'].setdefault(label,{})[source]=fit_linear(rs,model,gamma)
        if gamma_grid:
            for gamma in CFG['models']['fixed_gamma_grid']:
                label=f'Gamma{gamma}'
                bundle['linear'].setdefault(label,{})[source]=(bundle['linear']['Damped6'][source] if gamma==4 else fit_linear(rs,2,gamma,initial=bundle['linear']['Damped6'][source],multistart=False))
        speeds=[]
        for r in rs:
            o=linear_filter(r,bundle['linear']['Damped6'][source],2,4)
            speeds.extend((np.linalg.norm(o[r.warm&r.good,3:6],axis=1)*r.scale/METRIC_SCALES[source]).tolist())
        bundle['speed_thresholds'][source]=float(np.quantile(speeds,.2))
        if singer:
            for gamma in [1.,4.]:
                bundle['linear'].setdefault(f'Singer{gamma}',{})[source]=fit_linear(rs,4,gamma)
        log('fitted '+source+' ('+str(len(rs)//2)+' records)')
    bundle['AR1']=fit_ar(records,1);bundle['AR2']=fit_ar(records,2)
    return bundle

def diagnose(records,bundle):
    memories=[];events=[];residuals=[];accrows=[];common_memories=[]
    for r in records:
        p=bundle['linear']['Damped6'][r.dataset];o=linear_filter(r,p,2,4)
        factor=r.scale/METRIC_SCALES[r.dataset];v=o[:,3:6]*factor;speed=np.linalg.norm(v,axis=1)
        feature=feature_sequence(r,o,bundle['speed_thresholds'][r.dataset]);age=np.expm1(feature[:,3])
        w=r.windows;origins=np.unique(w.origin_row.to_numpy(int));ctx=dict(dataset=r.dataset,environment_id=r.environment_id,episode_uuid=r.episode_uuid,hand=r.hand)
        for h in [.1,.2,.5,1.,2.]:
            jj=np.searchsorted(r.t,r.t[origins]+h-1e-6);valid=jj<len(r.t);ii=origins[valid];jj=jj[valid]
            m=r.good[ii]&r.good[jj]&(r.t[jj]-r.t[ii]<=h+1.5*np.median(np.diff(r.t)))
            ii=ii[m];jj=jj[m]
            for group,mm in [('all',np.ones(len(ii),bool)),('coherent',feature[ii,2]>=.7),('turning',feature[ii,2]<.7),('age_short',age[ii]<.2),('age_long',age[ii]>=.5)]:
                a=ii[mm];b=jj[mm]
                if len(a)<5:continue
                disp=(r.z[b]-r.z[a])*factor;den=float(np.sum(v[a]**2))
                memories.append({**ctx,'horizon_s':h,'group':group,'windows':len(a),
                    'effective_velocity_memory_s':float(np.sum(disp*v[a])/den) if den>1e-12 else np.nan})
        shared=origins.copy();targets={}
        for h in [.1,.2,.5,1.,2.]:
            jj=np.searchsorted(r.t,r.t[origins]+h-1e-6);inside=jj<len(r.t)
            good=np.zeros(len(origins),bool);ii=origins[inside];j=jj[inside]
            good[inside]=r.good[ii]&r.good[j]&(r.t[j]-r.t[ii]<=h+1.5*np.median(np.diff(r.t)))
            shared=np.intersect1d(shared,origins[good]);targets[h]=jj
        if len(shared)>=5:
            for h in [.1,.2,.5,1.,2.]:
                jj=np.searchsorted(r.t,r.t[shared]+h-1e-6);disp=(r.z[jj]-r.z[shared])*factor;den=np.sum(v[shared]**2)
                common_memories.append({**ctx,'horizon_s':h,'windows':len(shared),
                    'effective_velocity_memory_s':float(np.sum(disp*v[shared])/den) if den>1e-12 else np.nan})
        f=state_forecast(r,p,2,4,speed_threshold=bundle['speed_thresholds'][r.dataset]);ev=evaluate(f)
        ii=ev.origin_row.to_numpy(int);target=ev[['target_x','target_y','target_z']].to_numpy();err=target-f.means[:,0,:]
        direction=v[ii]/np.maximum(speed[ii,None],1e-8);par=np.sum(err*direction,axis=1);perp=np.maximum(np.sum(err**2,axis=1)-par**2,0)
        for h in [.2,.5,1,2]:
            m=ev.horizon_s.to_numpy()==h;z=par[m]/np.sqrt(f.covariances[m,0,0,0])
            residuals.append({**ctx,'horizon_s':h,'windows':int(m.sum()),'coverage95':float(ev.loc[m,'covered95'].mean()),
                'standardized_parallel_skew':float(skew(z)),'standardized_parallel_excess_kurtosis':float(kurtosis(z)),
                'parallel_variance_ratio':float(np.mean(par[m]**2/f.covariances[m,0,0,0])),
                'perpendicular_variance_ratio':float(np.mean(perp[m]/(2*f.covariances[m,0,0,0])))})
        for threshold_factor,angle in [(1.,60.),(.5,45.),(1.5,90.)]:
            threshold=bundle['speed_thresholds'][r.dataset]*threshold_factor
            for i in origins:
                if not r.good[i] or speed[i]<threshold:continue
                end=min(len(r.t)-1,int(np.searchsorted(r.t,r.t[i]+2.,side='right'))-1)
                when=float(r.t[end]-r.t[i]);event=False;kind='right_censored';low_start=None
                for j in range(i+1,end+1):
                    if not r.good[j]:when=float(r.t[j-1]-r.t[i]);kind='quality_censored';break
                    if speed[j]<threshold:
                        if low_start is None:low_start=j
                        if r.t[j]-r.t[low_start]>=.1-1e-6:when=float(r.t[low_start]-r.t[i]);event=True;kind='low_speed';break
                    else:low_start=None
                    if speed[j]>=threshold and speed[i]>0:
                        cosine=float(v[i]@v[j]/(speed[i]*speed[j]))
                        if cosine<np.cos(np.deg2rad(angle)):when=float(r.t[j]-r.t[i]);event=True;kind='turn';break
                events.append({**ctx,'origin_row':int(i),'origin_time_s':float(r.t[i]),'history_moving_age_s':float(age[i]),
                    'observed_change_or_censor_s':when,'event':event,'event_kind':kind,'threshold_factor':threshold_factor,'angle_deg':angle,
                    'role':'offline_proxy_label_never_online_input'})
        for width in [.12,.24]:
            grid=np.arange(r.t[0]+.3,r.t[-1],.04);vv,valid=slopes(r.t,r.z*factor,grid,width)
            aa=np.diff(vv,axis=0)/.04;good=valid[1:]&valid[:-1]
            for h in [.08,.2,.48]:
                lag=int(round(h/.04));i=np.arange(len(aa)-lag);m=good[i]&good[i+lag];i=i[m]
                den=np.sum(aa[i]**2)
                accrows.append({**ctx,'velocity_window_s':width,'lag_s':lag*.04,'pairs':len(i),
                    'acceleration_projection_correlation':float(np.sum(aa[i]*aa[i+lag])/den) if den>1e-12 else np.nan})
    pd.DataFrame(memories).to_csv(OUT/'diagnostics_velocity_memory.csv',index=False,encoding='utf-8-sig')
    pd.DataFrame(common_memories).to_csv(OUT/'diagnostics_velocity_memory_common_origins.csv',index=False,encoding='utf-8-sig')
    eventframe=pd.DataFrame(events);eventframe.to_parquet(OUT/'diagnostics_mode_duration.parquet',index=False,compression='zstd')
    pd.DataFrame(residuals).to_csv(OUT/'diagnostics_residual_distribution.csv',index=False,encoding='utf-8-sig')
    acc=pd.DataFrame(accrows);acc.to_csv(OUT/'diagnostics_acceleration_memory.csv',index=False,encoding='utf-8-sig')
    profiles=[]
    for source in SOURCES:
        rs=[r for r in records if r.dataset==source];p=bundle['linear']['CV6'][source]
        envs={r.environment_id for r in rs}
        for a in CFG['diagnostics']['QR_profile_multipliers']:
            for b in CFG['diagnostics']['QR_profile_multipliers']:
                scores=[]
                for r in rs:
                    pp={**p,'q':p['q']*a,'r':p['r']*b};o=linear_filter(r,pp,1,0)
                    scores.append(dict(env=r.environment_id,uid=r.episode_uuid,hand=r.hand,nll=float(o[r.warm,19].mean())))
                sf=pd.DataFrame(scores);loss=float(sf.groupby(['env','uid']).nll.mean().groupby('env').mean().mean())
                profiles.append(dict(dataset=source,q_multiplier=a,r_multiplier=b,NLL=loss,delta_from_fit=loss-p['NLL']))
    pd.DataFrame(profiles).to_csv(OUT/'diagnostics_identifiability.csv',index=False,encoding='utf-8-sig')
    # Require acceleration persistence robust to two causal smoothing windows.
    near=acc[np.isclose(acc.lag_s,.2)].groupby(['environment_id','velocity_window_s']).acceleration_projection_correlation.mean().unstack()
    both=(near>.1).all(axis=1);singer_gate=bool(both.mean()>.5)
    main_events=eventframe[(eventframe.threshold_factor==1)&(eventframe.angle_deg==60)].copy()
    main_events['age_group']=pd.cut(main_events.history_moving_age_s,[-.001,.2,.5,2.001],labels=['short','medium','long'])
    summaries=[]
    for (dataset,group),g in main_events.groupby(['dataset','age_group'],observed=True):
        for h in [.2,.5,1.]:
            observed=(g.observed_change_or_censor_s>=h)|g.event
            known=g[observed];changed=known.event&(known.observed_change_or_censor_s<=h)
            summaries.append(dict(dataset=dataset,age_group=str(group),horizon_s=h,eligible=len(known),
                change_probability=float(changed.mean()) if len(known) else np.nan,censored_early=int((~observed).sum())))
    pd.DataFrame(summaries).to_csv(OUT/'diagnostics_change_probability_by_age.csv',index=False,encoding='utf-8-sig')
    gates=dict(Singer_supported=singer_gate,robust_acceleration_environments=int(both.sum()),environments=len(both),
        minimal_mixture_tested=True,full_IMM_not_yet_justified=True,
        stopping_covariance_tested_as_mechanism_control=True,HSMM_requires_benefit_beyond_simple_controls=True,
        note='event probabilities exclude early-censored pairs; descriptive proxy analysis, not independent-censoring proof')
    save_json(OUT/'diagnostic_gates.json',gates);return gates

def main():
    roles=json=(__import__('json').loads((OUT/'environment_roles.json').read_text(encoding='utf-8')))
    raw=old.load_records('train');fit=subset(raw,roles['fit_environments']);scales=fit_scales(fit);fit=rescale(fit,scales)
    log('Stage B: fit-subset models and diagnostics; calibration not used for fitting')
    if (OUT/'fit_bundle.json').exists():bundle=__import__('json').loads((OUT/'fit_bundle.json').read_text(encoding='utf-8'))
    else:bundle=fit_bundle(fit,scales);save_json(OUT/'fit_bundle.json',bundle)
    gates=diagnose(fit,bundle)
    if gates['Singer_supported']:
        for source in SOURCES:
            rs=[r for r in fit if r.dataset==source]
            for gamma in [1.,4.]:bundle['linear'].setdefault(f'Singer{gamma}',{})[source]=fit_linear(rs,4,gamma)
        save_json(OUT/'fit_bundle.json',bundle)
    log('Diagnostics complete: '+str(gates))

if __name__=='__main__':main()
