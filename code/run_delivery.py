"""Reproduce the three frozen models and rebuild figures from supplied inputs.

AI-assisted implementation: OpenAI Codex / GPT-6.1 Sol (gpt-6.1-sol).
Developer: OpenAI. Model release date: 2026-09-29.
Release source: https://deploymentsafety.openai.com/gpt-6-1-sol
Use: 2026-11-23. Algorithm coefficients and numerical kernels are unchanged.
"""
from pathlib import Path
import argparse,os,sys,json,subprocess,time,hashlib,platform
from concurrent.futures import ProcessPoolExecutor,as_completed

BASE=Path(__file__).resolve().parent;RESEARCH=BASE/'research'
for key in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ[key]='1'
os.environ.setdefault('MPLCONFIGDIR',str(BASE/'generated/.mplconfig'))

def save(path,data):
    path=Path(path);path.parent.mkdir(exist_ok=True,parents=True)
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')

def part_q1(out):
    sys.path.insert(0,str(RESEARCH/'第一问/第三轮/scripts'))
    from v3_common import load_raw,forecast_records,rescale
    from v3_heads import apply_head,evaluate
    from v2_data import score
    from v2_experiments import summary
    from v2_models import state_forecast,evaluate as eval_gaussian
    import pandas as pd,numpy as np
    mean=json.loads((RESEARCH/'第一问/第三轮/results/final_mean.json').read_text(encoding='utf-8'))
    cals=json.loads((RESEARCH/'第一问/第三轮/results/final_calibrators.json').read_text(encoding='utf-8'))
    fit=json.loads((RESEARCH/'第一问/升级研究/results/fit_bundle.json').read_text(encoding='utf-8'))
    rows=[];checks=[]
    for split in ['validation','test']:
        raw=load_raw(split,allow_test=split=='test');base=forecast_records(raw,mean)
        frames=[]
        for name,df in [('P0',4.),('Gaussian_cal',None)]:
            fc=apply_head(base,{'family':'P0'});fc.df=df;d=evaluate(fc,cals[name]);d['method']=name;frames.append(d)
        d=pd.concat(frames,ignore_index=True);overall,_=summary(d)
        role='reused_test' if split=='test' else split
        expected=pd.read_csv(RESEARCH/f'第一问/第三轮/results/{role}_by_horizon.csv')
        for row in overall.to_dict('records'):
            e=expected[(expected.method==row['method'])&np.isclose(expected.horizon_s,row['horizon_s'])].iloc[0]
            for col in ['distance_normalized','nll','covered95','radius95']:
                assert abs(float(row[col])-float(e[col]))<1e-9,(split,row['method'],col,row[col],e[col])
            rows.append(dict(split=split,**row))
        J=score(d[d.method=='P0'])
        rw=[]
        for r in rescale(raw,fit['scales']):
            par=fit['linear']['RW3'][r.dataset]
            rw.append(eval_gaussian(state_forecast(r,par,par['model'],par['gamma'])))
        rwJ=score(pd.concat(rw,ignore_index=True))
        primary=overall[overall.horizon_s.isin([.2,.5,1.])]
        gain=float(primary[primary.method=='Gaussian_cal'].nll.mean()-primary[primary.method=='P0'].nll.mean())
        if split=='validation':assert round(J,4)==3.3040 and round(rwJ,4)==3.9223 and round(gain,4)==.7694
        checks.append(dict(split=split,single_hand_records=len(raw),J=J,RW3_J=rwJ,student_nll_gain=gain))
        print('Q1',split,checks[-1],flush=True)
    pd.DataFrame(rows).to_csv(out/'q1_by_horizon.csv',index=False,encoding='utf-8-sig')
    save(out/'q1.json',dict(passed=True,checks=checks,fitted=False,reference_role='noisy records'))

def part_q2(out):
    sys.path.insert(0,str(RESEARCH/'第二问/完成研究/scripts'))
    import value_common as v
    from final_policy import FrozenObservationPolicy
    from evaluate_final import variants
    import numpy as np,pandas as pd
    policy=FrozenObservationPolicy();scenario=v.PRO['scenarios'][0];rows=[]
    methods={'uniform','cov_dp','risk_dp','mde_dp','final','iteration'}
    for split in ['validation','test']:
        records=v.old.load_records(split,allow_test=split=='test');bank=v.make_bank(records,v.bundle(),1.)
        for name,loss,kind,pars,modelname in variants(policy):
            if name not in methods:continue
            model=v.pack(v.read(v.OUT/f'model_final_{modelname}.json')) if modelname else None
            if name=='final':loss,kind,pars,model=policy.resolve(scenario)
            for w in bank:
                if w.cohort!='qualified':continue
                result=v.replay(w,scenario,None,loss,kind,pars,model)
                rows.append(v.score(w,result,scenario,name,split))
        print('Q2',split,'windows',sum(w.cohort=='qualified' for w in bank),flush=True)
    f=pd.DataFrame(rows);s=v.summarize(f,['role','method'])
    expected=pd.read_csv(v.OUT/'evaluation_summary.csv');delta=[]
    for row in s.to_dict('records'):
        e=expected[(expected.role==row['role'])&(expected.method==row['method'])&(expected.scenario=='L1_B2_D0.1')&(expected.cohort=='qualified')].iloc[0]
        for k in ['mse','mde','requests']:delta.append(abs(float(e[k])-float(row[k])))
    assert max(delta)<1e-9,max(delta)
    path=[]
    factors=v.read(v.OUT/'path_calibration.json')['factors']
    for role,g in f[f.method=='final'].groupby('role'):
        w=v.weights(g);factor=factors['L1_B2_D0.1|final']
        path.append(dict(role=role,coverage=float(w@(g.path_score<=factor)),radius=float(w@g.mean_radius*np.sqrt(factor))))
    s.to_csv(out/'q2_main.csv',index=False,encoding='utf-8-sig')
    save(out/'q2.json',dict(passed=True,scored_windows=len(f),main_methods=sorted(methods),max_error_vs_frozen=max(delta),path_regions=path))

_Q3=None;_SPEC=None
def q3_init(role):
    global _Q3,_SPEC
    sys.path.insert(0,str(RESEARCH/'第三问/第三轮研究/scripts'))
    import run_v3
    _Q3=run_v3;_Q3.init(role)
    _SPEC=json.loads((RESEARCH/'第三问/第三轮研究/results/final_policy_v3.json').read_text(encoding='utf-8'))['specification']

def q3_batch(task):
    case,a,b,seeds=task;rows=[]
    for seed in seeds:
        row,_=_Q3.one(_SPEC,case,int(seed),float(a),float(b));rows.append(row)
    return rows

def part_q3(out,precision=False):
    import numpy as np,pandas as pd
    config=json.loads((RESEARCH/'第三问/第三轮研究/实验协议_v3.json').read_text(encoding='utf-8'))
    roles=[('validation','validation',config['validation_seeds'])]
    if precision:
        reg=json.loads((RESEARCH/'第三问/第三轮研究/results/precision_registration.json').read_text(encoding='utf-8'))
        roles.append(('precision','confirmation',reg['seeds']))
    reports=[]
    for role,init_role,seeds in roles:
        tasks=[(c,m['alpha'],m['beta'],seeds) for c in ['S1','S2','S3'] for m in config['mappings']]
        rows=[]
        with ProcessPoolExecutor(max_workers=3,initializer=q3_init,initargs=(init_role,)) as pool:
            for k,f in enumerate(as_completed([pool.submit(q3_batch,t) for t in tasks]),1):
                rows.extend(f.result());print('Q3',role,k,'/ 15',flush=True)
        f=pd.DataFrame(rows);e=pd.read_parquet(BASE/f'audit_evidence/q3/trials_{role}.parquet')
        e=e[e.method=='feedback_adaptive'];keys=['case_id','seed','alpha','beta']
        cols=['weighted_on_time_rate','weighted_completion_rate','weighted_tardiness_s','cost','action_scenarios','invalid_actions']
        z=f.merge(e,on=keys,suffixes=('_new','_old'),validate='one_to_one')
        assert len(z)==len(e)==len(f)
        errors={c:float(np.max(np.abs(z[c+'_new']-z[c+'_old']))) for c in cols}
        assert max(errors.values())<1e-9,errors
        assert f.invalid_actions.sum()==0 and f.valid_protocol.all()
        f.sort_values(keys).to_parquet(out/f'q3_{role}.parquet',index=False,compression='zstd')
        report=dict(role=role,trials=len(f),weighted_on_time_rate=float(f.weighted_on_time_rate.mean()),errors=errors,all_constraints_valid=True)
        if role=='precision':assert round(report['weighted_on_time_rate']*100,3)==83.984
        reports.append(report);print('Q3 matched frozen results',report,flush=True)
    save(out/'q3.json',dict(passed=True,roles=reports))

def verify(out):
    from importlib import metadata
    required=['numpy','pandas','scipy','scikit-learn','pyarrow','matplotlib','pillow','ortools']
    versions={x:metadata.version(x) for x in required}
    manifest=BASE/'FILE_MANIFEST.json'
    checked=0
    if manifest.exists():
        for name,h in json.loads(manifest.read_text(encoding='utf-8')).items():
            assert hashlib.sha256((BASE/name).read_bytes()).hexdigest()==h,name;checked+=1
    result=subprocess.run([sys.executable,'-X','utf8',str(RESEARCH/'smoke_interfaces.py')],cwd=RESEARCH,capture_output=True,text=True,encoding='utf-8')
    (out/'interfaces.log').write_text(result.stdout+result.stderr,encoding='utf-8');assert result.returncode==0,result.stdout+result.stderr
    save(out/'verify.json',dict(passed=True,python=platform.python_version(),platform=platform.platform(),packages=versions,manifest_files=checked,external_vendor_used=False))

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--mode',choices=['verify','reproduce','all','q1','q2','q3','q3-full'],default='verify');ap.add_argument('--output',type=Path,default=BASE/'generated')
    args=ap.parse_args();out=args.output.resolve();out.mkdir(exist_ok=True,parents=True)
    required=[]
    if args.mode in ['q1','q2','reproduce','all']:
        required += [RESEARCH/f'C题数据处理/processed/splits/{s}_hand_observations.parquet' for s in ['train','validation','test']]
    if args.mode in ['verify','q3','q3-full','reproduce','all']:
        roles=['validation','test'] if args.mode in ['q3-full','all'] else ['validation']
        required += [RESEARCH/f'第三问/第一版研究/results/prefix_units_{s}.parquet' for s in roles]
    missing=[p.relative_to(BASE).as_posix() for p in required if not p.is_file()]
    if missing:
        ap.exit(2,'External data excluded from this GitHub archive. See docs/RUNNING.md.\nMissing inputs:\n'+'\n'.join(missing)+'\n')
    if args.mode=='verify':verify(out);return
    if args.mode=='q1':part_q1(out);return
    if args.mode=='q2':part_q2(out);return
    if args.mode in ['q3','q3-full']:part_q3(out,args.mode=='q3-full');return
    start=time.perf_counter();verify(out)
    for stage in ['q1','q2','q3-full' if args.mode=='all' else 'q3']:
        p=subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).resolve()),'--mode',stage,'--output',str(out)],cwd=BASE,capture_output=True,text=True,encoding='utf-8')
        (out/(stage+'.log')).write_text(p.stdout+p.stderr,encoding='utf-8');print(p.stdout,p.stderr,flush=True);assert p.returncode==0,stage
    if args.mode=='all':
        p=subprocess.run([sys.executable,'-X','utf8','scripts/make_figures.py'],cwd=BASE/'figure_project',capture_output=True,text=True,encoding='utf-8')
        (out/'figures.log').write_text(p.stdout+p.stderr,encoding='utf-8');assert p.returncode==0,p.stderr
        assert len(list((BASE/'figure_project/figures').glob('*.pdf')))==10
    save(out/'ALL_PASSED.json',dict(passed=True,mode=args.mode,seconds=time.perf_counter()-start,stages=['verify','q1','q2','q3-full' if args.mode=='all' else 'q3'],figures_rebuilt=args.mode=='all'))
    print('ALL REQUESTED CHECKS PASSED',flush=True)

if __name__=='__main__':main()
