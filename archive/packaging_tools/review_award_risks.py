from pathlib import Path
import csv, hashlib, json, shutil
import numpy as np

W = Path(r'C:/Users/34712/Desktop/数维杯')
D = W / 'C题最终交付_SWBMCM2635565'
R = D / '05_核验记录/风险审阅修订_20261123'
R.mkdir(parents=True, exist_ok=True)
B = R / '修订前快照'
B.mkdir(exist_ok=True)
P = D / '02_Overleaf与图件/Overleaf工程'
for f in [D/'01_正式提交/CSWBMCM2635565.pdf', D/'01_正式提交/CSWBMCM2635565fj.zip',
          D/'02_Overleaf与图件/CSWBMCM2635565_Overleaf.zip']:
    if not (B/f.name).exists(): shutil.copy2(f, B/f.name)
for f in [P/'main.tex', *list((P/'sections').glob('*.tex'))]:
    target=B/'source'/f.relative_to(P)
    if not target.exists():
        target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(f,target)

def rows(path):
    with (W/path).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def read(path):return json.loads((W/path).read_text(encoding='utf-8'))
env=rows('第二问/完成研究/results/environment_summary.csv')
pairs=rows('第二问/完成研究/results/paired_effects.csv')
seed=read('第二问/完成研究/实验协议_v2.json')['seed']
rng=np.random.default_rng(seed)
q2=[]
for role in ['calibration','validation','test']:
    ids=sorted({x['environment_id'] for x in env if x['role']==role})
    get=lambda method:np.array([float(next(x['mse'] for x in env if x['role']==role and x['environment_id']==e and x['method']==method)) for e in ids])
    for base in ['uniform','cov_dp','risk_dp']:
        for method in ['corrected','iteration','final']:
            a,b=get(method),get(base)
            ix=rng.integers(0,len(ids),(20000,len(ids)))
            boot=100*(1-a[ix].mean(axis=1)/b[ix].mean(axis=1))
            old=next(x for x in pairs if x['role']==role and x['base']==base and x['method']==method)
            result=dict(role=role,method=method,base=base,gain_percent=float(100*(1-a.mean()/b.mean())),wins=int((a<b).sum()),environments=len(ids),lo=float(np.quantile(boot,.025)),hi=float(np.quantile(boot,.975)))
            for k in ['gain_percent','lo','hi']:assert abs(result[k]-float(old[k]))<1e-10
            assert result['wins']==int(old['wins'])
            if method=='final':q2.append(result)
precision=rows('第三问/第三轮研究/results/summary_precision.csv')
clean=rows('第三问/第三轮研究/results/effects_vs_clean.csv')
f=next(x for x in precision if x['method']=='feedback_adaptive')
base=next(x for x in precision if x['method']=='feedback_point_s1')
cl=next(x for x in clean if x['role']=='precision' and x['method']=='feedback_adaptive')
timing=rows('第三问/第三轮研究/results/matched_timing_summary.csv')
q3=dict(feedback_gain_pp=100*float(cl['gain']),feedback_ci_pp=[100*float(cl['ci_low']),100*float(cl['ci_high'])],
        adaptive_rate=100*float(f['rate']),fixed64_rate=100*float(base['rate']),
        action_scenario_savings_percent=100*(1-float(f['work'])/float(base['work'])),
        matched_runtime_ms={x['method']:float(x['mean_ms']) for x in timing},
        runtime_scope='3 cases x 4 confirmation seeds x 3 repetitions, nominal mapping; sequential rotated method order; policy time excluding simulator stepping')
sources=[
 '第一问/results/frozen_manifest.json','第一问/results/test_evaluation_manifest.json',
 '第一问/升级研究/results/v2_frozen_manifest.json','第一问/升级研究/results/reused_test_manifest.json',
 '第一问/第三轮/results/frozen_manifest.json','第一问/第三轮/results/reused_test_manifest.json','第一问/第三轮/results/final_decision.json',
 '第二问/results/policy_freeze.json','第二问/完成研究/results/final_freeze.json','第二问/完成研究/results/paired_effects.csv','第二问/完成研究/results/environment_summary.csv',
 '第三问/第一版研究/results/policy_freeze.json','第三问/第二轮研究/results/policy_freeze_v2.json',
 '第三问/第三轮研究/results/freeze_v3.json','第三问/第三轮研究/results/precision_registration.json',
 '第三问/第三轮研究/results/summary_precision.csv','第三问/第三轮研究/results/effects_vs_clean.csv',
 '第三问/第三轮研究/results/matched_timing_summary.csv','第三问/第三轮研究/scripts/timing_v3.py',
 '第一问/升级研究/阶段记录与AI辅助说明.md','第一问/第三轮/第三轮实验_结果与最终取舍.md',
]
archive=D/'03_源代码与运行/audit_evidence/evaluation_history'
archive.mkdir(parents=True,exist_ok=True)
hashes={}
for name in sources:
    src=W/name;dst=archive/name;dst.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(src,dst);hashes[name]=hashlib.sha256(src.read_bytes()).hexdigest()
result=dict(passed=True,q2_environment_bootstrap_recomputed=True,q2=q2,q3=q3,
    historical_scope='Retained manifests establish recorded within-round freezes; they do not establish a complete history of human inspection or restore unseen-test status.',
    source_hashes=hashes)
for target in [R/'证据与数字复核.json',archive/'REVIEW_CHECKS.json']:
    target.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k!='source_hashes'},ensure_ascii=False,indent=2))
