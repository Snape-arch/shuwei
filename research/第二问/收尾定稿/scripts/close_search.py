"""Re-evaluate archived search and inspect a fixed full-horizon training grid.

All outputs stay in 收尾定稿. Frozen policy, held-out evaluation and archives
remain inputs. The extra grid is a closing diagnostic, not a new BO race.
"""
from pathlib import Path
import sys,json,hashlib,time,itertools
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[3]
BASE=ROOT/'第二问/收尾定稿'
OUT=BASE/'results';OUT.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(ROOT/'第二问/完成研究/scripts'))
import run_completion as old

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')

def experiment():
    res=ROOT/'第二问/完成研究/results'
    frozen=json.loads((res/'final_freeze.json').read_text(encoding='utf-8'))
    protected={p:sha(ROOT/p) for p in frozen['files']}
    protected.update({str((res/n).relative_to(ROOT)):sha(res/n) for n in ['parameter_search.csv','candidate_selection.json','evaluation_summary.csv','final_audit.json']})
    s=pd.read_csv(res/'parameter_search.csv');spec=json.loads((res/'final_policy.json').read_text(encoding='utf-8'));par=spec['parameters']
    assert len(s)==108
    for (method,seed),g in s.groupby(['strategy','seed']):
        assert list(g.step)==list(range(1,13))
        assert np.allclose(np.minimum.accumulate(g.score),g.best_so_far,atol=1e-12,rtol=0)
        assert np.all((g[['rho','kappa']].to_numpy()>=0)&(g[['rho','kappa']].to_numpy()<=1))
        assert g.horizon.between(.5,1).all()
    for seed,g in s.groupby('seed'):
        init=[a.sort_values('step').iloc[:4][['rho','kappa','horizon','score']].to_numpy() for _,a in g.groupby('strategy')]
        assert all(np.array_equal(init[0],x) for x in init[1:])
    checked=[];start=time.perf_counter()
    for j,r in s.iterrows():
        value,folds=old.objective([r.rho,r.kappa,r.horizon],r.family)
        checked.append(dict(strategy=r.strategy,seed=int(r.seed),step=int(r.step),archived_score=r.score,replayed_score=value,absolute_error=abs(value-r.score)))
        if (j+1)%24==0:print(f'replayed search {j+1}/108; {time.perf_counter()-start:.1f}s',flush=True)
    check=pd.DataFrame(checked);assert check.absolute_error.max()<1e-11
    check.to_csv(OUT/'原搜索逐候选复算.csv',index=False,encoding='utf-8-sig')
    terminals=s[s.step==12].groupby('strategy').best_so_far.agg(['median','min','max']).reset_index()
    terminals.to_csv(OUT/'搜索终点汇总.csv',index=False,encoding='utf-8-sig')
    med=terminals.set_index('strategy')['median'];bo_gain=1-med['BO']/min(med['grid'],med['random'])
    assert abs(bo_gain-spec['BO_median_improvement_vs_best_alternative'])<1e-12
    rows=[]
    # Fixed, declared lattice; no adaptive expansion or held-out objective.
    grid=list(itertools.product(np.linspace(0,1,11),np.linspace(0,1,5)))
    for j,(rho,kappa) in enumerate(grid):
        value,folds=old.objective([rho,kappa,1.],'gam')
        rows.append(dict(rho=float(rho),kappa=float(kappa),horizon=1.,mse=value,**{f'fold_{k}':v for k,v in folds.items()}))
        if (j+1)%20==0:print(f'full-horizon grid {j+1}/55; {time.perf_counter()-start:.1f}s',flush=True)
    grid=pd.DataFrame(rows);grid.to_csv(OUT/'完整时域_强度门控网格.csv',index=False,encoding='utf-8-sig')
    original,folds=old.objective([par['rho'],par['kappa'],par['horizon']],'gam')
    full,fullfolds=old.objective([par['rho'],par['kappa'],1.],'gam')
    assert abs(original-full)<1e-12
    horizons=[]
    for r in [.5,.6,.7,.75,.8,.85,.88,.89,.9,par['horizon'],1.]:
        val,ff=old.objective([par['rho'],par['kappa'],r],'gam')
        signature=tuple(int(np.ceil(r*m-1e-9)) for m in range(1,10))
        horizons.append(dict(horizon=r,mse=val,planning_lengths=';'.join(map(str,signature)),**{f'fold_{k}':v for k,v in ff.items()}))
    pd.DataFrame(horizons).to_csv(OUT/'前瞻比例_等价区间.csv',index=False,encoding='utf-8-sig')
    best=grid.loc[grid.mse.idxmin()].to_dict();delta=original/best['mse']-1
    for p,h in protected.items():assert sha(ROOT/p)==h,p
    report=dict(passed=True,scope='training-only search closure; no held-out retuning',archived_calls=108,archived_unique_parameters=int(s.drop_duplicates(['family','rho','kappa','horizon']).shape[0]),runs=9,shared_initial_points=4,replay_max_error=float(check.absolute_error.max()),BO_median_gain_percent=float(100*bo_gain),dense_grid_points=len(grid),dense_grid_best=best,frozen_parameters=par,frozen_cv_mse=original,full_horizon_cv_mse=full,frozen_gap_to_grid_best_percent=100*delta,frozen_within_one_percent=bool(delta<=.01),horizon_diagnostic_points=len(horizons),frozen_and_full_horizon_equal=True,training_environments=12,held_out_used=False,protected_files=protected,seconds=time.perf_counter()-start)
    save(OUT/'搜索收尾核验.json',report)
    print(json.dumps({k:report[k] for k in ['passed','replay_max_error','BO_median_gain_percent','dense_grid_best','frozen_cv_mse','frozen_gap_to_grid_best_percent','frozen_within_one_percent','seconds']},ensure_ascii=False),flush=True)

if __name__=='__main__':experiment()
