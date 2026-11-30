from policy_v3 import *
import datetime
if __name__=='__main__':
    p=read(R/'实验协议_v3.json');extra=[]
    for depth in [1,2,3]:
        for scale in [.25,.5,1.]:extra.append(dict(label=f'V_L{depth}_s{scale:g}',M=64,policies=[0],value=True,depth=depth,value_scale=scale))
    for scale in [.5,1.]:
        extra.append(dict(label=f'adaptiveL_V_s{scale:g}',M=64,policies=[0],value=True,adaptive_depth=True,value_scale=scale))
        extra.append(dict(label=f'dual_empirical_s{scale:g}',M=64,policies=[0],value=True,adaptive_depth=True,value_scale=scale,empirical=True))
    extra += [dict(label='dual_certified',M=64,policies=[0],value=True,adaptive_depth=True,value_scale=.5,confidence=True),dict(label='rule5_adaptive',M=64,policies=[5],empirical=True),dict(label='affine_calibrated',M=64,policies=[0],calibrated=True),dict(label='cvar10',M=64,policies=[0],cvar=.1),dict(label='cvar25',M=64,policies=[0],cvar=.25)]
    existing={s['label'] for s in p['specs']};p['specs'] += [s for s in extra if s['label'] not in existing]
    p['component_registration']=dict(at=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_full_validation=True,duration_model_admission=read(RES/'duration_affine.json')['admitted'],terminal_admission=read(RES/'terminal_fit.json')['admitted'],terminal_scales=[.25,.5,1.],lookahead_depths=[1,2,3],same_root_draw_pool='64 generated common scenarios; only M evaluated per continuation; work equals actual continuation-action-scenario triples',high_budget_excluded=True,confidence_scope='finite 3 looks and all action pairs at one decision, 95% under fitted simulator; at budget limit may remain uncertified')
    save(R/'实验协议_v3.json',p);print('registered',len(p['specs']),'full-validation settings')
