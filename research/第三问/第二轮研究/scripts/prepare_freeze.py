from run_round import *
import shutil
if __name__=='__main__':
    assert len(list((RESULT/'benchmark_validation/CP_mean64').glob('*_trials.parquet')))==15
    source=(RESULT/'benchmark_validation/CP_mean64').resolve();target=(RESULT/'runs_validation/CP_mean64').resolve();workspace=ROUND.parents[1].resolve()
    assert source.is_relative_to(workspace) and target.is_relative_to(workspace)
    if not target.exists():shutil.move(str(source),str(target))
    p=read(ROUND/'实验协议_v2.json')
    if not any(s['label']=='CP_mean64' for s in p['specs']):p['specs'].append(dict(label='CP_mean64',M=64,cp=True))
    p['new_seed_methods']=['rolling16','rolling32','rolling64','prior64','mean64','static64','static_compute','old_screen64','all_voi64','adaptive_base','CP_mean64','option2']
    p['pre_new_seed_amendment']=dict(at=datetime.datetime.now(datetime.timezone.utc).isoformat(),classical_comparator='Unchanged CP-SAT baseline restored as supplementary comparator; not a new fitted candidate',evaluation_scope='All 20 policies evaluated on validation; 12 prespecified confirmation/comparator policies evaluated on new assignment seeds; expensive calibration combinations rejected by validation and not retuned on new seeds',new_seed_results_obtained=False)
    save(ROUND/'实验协议_v2.json',p)
    aggregate('validation');print('READY: 20 validation, 12 supplemental evaluation policies',flush=True)
