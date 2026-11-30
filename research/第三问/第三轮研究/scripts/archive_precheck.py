from policy_v3 import *
import shutil
if __name__=='__main__':
    specs=read(R/'实验协议_v3.json')['specs']
    for spec in specs:
        if not(spec.get('confidence') or spec.get('empirical')):continue
        for role in ['screen','validation']:
            source=(RES/f'runs_{role}'/spec['label']).resolve();dest=(R/f'资料/工程预检/候选筛查修正前/{role}'/spec['label']).resolve()
            assert source.is_relative_to(R.resolve()) and dest.is_relative_to(R.resolve())
            if source.exists():dest.parent.mkdir(parents=True,exist_ok=True);shutil.move(str(source),str(dest))
    save(RES/'engineering_corrections.json',dict(frontier_features='Budget/horizon guard depends only on frontier state, not simulated final state; initial precheck archived',active_candidates='Leader must be selected within surviving candidates; stale eliminated estimates must never empty the active set; affected exploratory results archived',frozen_first_second_rounds_untouched=True))
    print('adaptive exploratory files archived; unaffected full-rollout results preserved')
