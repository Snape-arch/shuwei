from pathlib import Path
import json,hashlib,shutil,datetime
R=Path(__file__).resolve().parents[1];W=R.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
if __name__=='__main__':
    for d in ['results','build','资料','报告','figures','论文']:(R/d).mkdir(parents=True,exist_ok=True)
    shutil.copy2('C:/Users/34712/Downloads/数维杯C题_第三问_进一步优化建模与创新升级路线.md',R/'资料/进一步优化建议_收到版.md')
    old=json.loads((R.parent/'第二轮研究/实验协议_v2.json').read_text(encoding='utf-8'));files=list((R.parent/'第二轮研究/scripts').glob('*.py'))+[R.parent/'第二轮研究/results/policy_freeze_v2.json',R.parent/'第二轮研究/results/final_policy_v2.json']
    specs=[dict(label='v2_adaptive',M=64,legacy=True),dict(label='base64',M=64,policies=[0]),dict(label='certified64',M=64,policies=[0],confidence=True)]
    for h in range(1,6):specs.append(dict(label=f'continuation{h}_64',M=64,policies=[h]))
    for hs in [[0,1],[0,2],[0,3],[0,4],[0,5],[0,1,2,3],[0,1,3,5]]:specs.append(dict(label='portfolio'+''.join(map(str,hs)),M=64//len(hs),policies=hs))
    specs.append(dict(label='portfolio_high_budget',M=64,policies=[0,1,3,5]))
    p=dict(registered_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),version='q3-v3-20261122',mappings=old['mappings'],validation_seeds=old['validation_seeds'],specs=specs,screen_seeds=old['validation_seeds'][:6],new_assignment_seeds=list(range(2026112200,2026112230)),new_assignment_status='Same previously inspected four test environments; new assignments only, not new environmental blind test',primary='mean normalized weighted on-time rate',improvement_gate='positive paired mean validation gain; confirm on prespecified new assignment comparisons, report CIs and environment transfer separately',selection='highest validation primary among compliant registered settings, absolute 0.002 near-tie favors smaller measured work; high-budget comparator not eligible without explicit budget tradeoff',environment_validation='16 duration LOEO folds plus two scheduling environment folds each containing one L-family environment; not fabricated complete single-environment pools',risk='CVaR is an explicitly separate candidate objective, not an official fee',previous_files={str(p.relative_to(W)):sha(p) for p in files})
    (R/'实验协议_v3.json').write_text(json.dumps(p,ensure_ascii=False,indent=2),encoding='utf-8');print('registered',len(specs),'initial settings')
