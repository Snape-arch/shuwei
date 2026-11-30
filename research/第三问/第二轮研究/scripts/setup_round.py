from pathlib import Path
import hashlib,json,shutil,datetime
R=Path(__file__).resolve().parents[1];W=R.parents[1];FIRST=W/'第三问/第一版研究'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
if __name__=='__main__':
    for name in ['results','资料','figures','报告','论文','build']:(R/name).mkdir(parents=True,exist_ok=True)
    source=Path('C:/Users/34712/Downloads/数维杯C题_第三问_第一轮实验复盘与创新升级方案.md')
    shutil.copy2(source,R/'资料/第一轮复盘与升级建议_收到版.md')
    old=json.loads((FIRST/'实验协议_v1.json').read_text(encoding='utf-8'))
    specs=[
      dict(label='rolling16',M=16),dict(label='rolling32',M=32),dict(label='rolling64',M=64),
      dict(label='prior64',M=64,prior=True),dict(label='mean64',M=64,mean=True),
      dict(label='static64',M=64,static=True),dict(label='static_compute',M=64,static=True,static_extra=True),
      dict(label='random_review64',M=64,naive='random_review'),dict(label='variance_review64',M=64,naive='variance_review'),dict(label='fixed_review64',M=64,naive='fixed_review'),
      dict(label='old_screen64',M=64,legacy=True),dict(label='all_voi64',M=64,legacy_all=True),
      dict(label='boundary1',M=64,review=True,depth=1),dict(label='option2',M=64,review=True,depth=2),
      dict(label='direct2',M=64,review=True,depth=2,calibration='direct'),
      dict(label='residual2',M=64,review=True,depth=2,calibration='residual'),
      dict(label='conservative2',M=64,review=True,depth=2,calibration='residual',kappa=1.),
      dict(label='adaptive_base',M=64,adaptive=True),
      dict(label='adaptive2',M=64,review=True,depth=2,calibration='residual',kappa=1.,adaptive=True),
    ]
    protocol=dict(version='q3-round2-20261121',registered_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),
      objective='lexicographic on-time weight, completion weight, negative tardiness, negative cost',
      selection_tolerance_absolute_rate=.005,selection_rule='validation mean; within absolute 0.005 prefer no review, lower particle budget and measured compute; complexity gains require positive paired direction and no increased-cost/no-benefit',
      specs=specs,mappings=old['mappings'],validation_seeds=old['official_validation_seeds'],
      new_seed_audit=list(range(2026112100,2026112130)),new_seed_status='New randomized assignments on the SAME four already inspected test environments; not new unseen environments and not organizer final seeds',
      calibration='training only; 2 environment-stratified duration crossfit folds, each containing one of the two L-family environments; legal paired replay labels; leave-fold-out calibration diagnostics',
      tree=dict(outer_branches=4,inner_particles=16,review_topk=2,depth2='same job optional next review; do not mandate purchase; compare to no further purchase',branch_decision='inner conditional SAA chooses action, independent outer realization scores it; outer duration never selects action'),
      adaptive=dict(stages=[16,32,64],empirical_z=1.5,no_coverage_guarantee=True,max_per_action=64),
      no_reuse_for_fitting=['validation source truths','old or new test source truths'],
      prior_files={str(p.relative_to(W)):sha(p) for p in [FIRST/'实验协议_v1.json',FIRST/'results/policy_freeze.json',FIRST/'results/final_integrity_audit.json']+list((FIRST/'scripts').glob('*.py'))+list((FIRST/'scripts').glob('*.c'))+list((FIRST/'results').glob('duration_*.pkl'))})
    (R/'实验协议_v2.json').write_text(json.dumps(protocol,ensure_ascii=False,indent=2),encoding='utf-8')
    print('registered',len(specs),'policies; first round retained')
