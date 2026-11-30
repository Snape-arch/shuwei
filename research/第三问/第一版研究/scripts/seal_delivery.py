"""Seal the complete first-version research artifact without vendor binaries."""
from q3_data import *
from pathlib import Path
import zipfile,csv,io,importlib.metadata as metadata
def main():
    audit=read(OUT/'final_integrity_audit.json');assert audit['passed'] and audit['trials']==27000;frozen=read(OUT/'policy_freeze.json');assert all(sha(ROOT/p)==h for p,h in frozen['files'].items())
    protocol=read(OUT/'protocol_verification.json');assert protocol['passed'] and protocol['hidden_future_cases']==12
    assert read(OUT/'posterior_simulation_audit.json')['passed'];assert len(pd.read_csv(OUT/'reservation_coupling_validation.csv'))==900 and len(pd.read_csv(OUT/'reservation_coupling_test.csv'))==900
    figures=read(BASE/'figures/figure_manifest.json');assert len(figures)==7
    for g in figures:
        for ext in ['pdf','svg','png']:assert (BASE/f'figures/{g["stem"]}.{ext}').exists()
    rec=read(OUT/'budget_aligned_recommendation.json');assert rec['recommended']=='SAA_rolling_M64'
    profile=dict(label='SAA_rolling_M64',method='SAA_rolling',M=64,topk=3,margin=.5,reserve_s=.2,duration_model=read(OUT/'duration_selection.json')['selected'],model_pickle='duration_selected.pkl',selection_source='fixed-budget supplementary validation audit',original_pretest_freeze='policy_freeze.json',original_pretest_policy_preserved=True,test_results_not_used_for_selection=True)
    save(OUT/'recommended_policy.json',profile)
    save(BASE/'实验登记_交付版.json',dict(original_registered_settings=27,supplementary_fixed_budget_settings=3,total_settings=30,duration_candidates=12,validation_trials=13500,self_defined_test_trials=13500,original_registry=read(OUT/'scheduling_registry.json'),supplementary_registry=read(OUT/'matched_budget_registry.json'),additional_diagnostics=dict(solver_states=120,posterior_draws=40000,reservation_coupled_trajectories=1800,actual_review_counterfactuals=24)))
    requirements=[f'{n}=={metadata.version(n)}' for n in ['numpy','pandas','scipy','scikit-learn','pyarrow','matplotlib']]+['ortools==9.15.6755']
    (BASE/'requirements.txt').write_text('\n'.join(requirements)+'\n',encoding='utf-8')
    history=BASE/'资料/工程预检';history.mkdir(exist_ok=True)
    if (OUT/'pilot_validation.csv').exists():shutil.copy2(OUT/'pilot_validation.csv',history/'pilot_validation_工程预检.csv')
    (history/'说明.md').write_text('工程预检用于检查求解流程和协议实现，先于最终时长选型；不参与正式成绩或模型取舍。正式结果以scheduling_trials与matched_trials文件为准。\n',encoding='utf-8')
    sources=['scheduling_trials_validation.csv','scheduling_trials_test.csv','matched_trials_validation.csv','matched_trials_test.csv','duration_summary_all.csv','final_policy.json','policy_freeze.json','budget_aligned_recommendation.json','actual_review_counterfactuals.csv','reservation_coupling_validation.csv','reservation_coupling_test.csv','final_integrity_audit.json']
    save(BASE/'交付核验.json',dict(passed=True,trials=27000,events=audit['events'],official_validation_seeds=30,self_defined_test_seeds=30,original_questions_preserved=True,frozen_policy_preserved=True,seven_figure_groups_visually_reviewed=True,source_results={n:sha(OUT/n) for n in sources},models_unchanged_after_test=True,readme=sha(BASE/'README.md')))
    files=[]
    for p in BASE.rglob('*'):
        if not p.is_file():continue
        rel=p.relative_to(BASE)
        if 'vendor' in rel.parts or '__pycache__' in rel.parts or p.suffix=='.log':continue
        if 'build' in rel.parts and p.name!='q3_native.dll':continue
        if p.name.startswith('progress_') or p.name in ['pilot_validation.csv','交付索引.csv']:continue
        files.append(p)
    files.extend([ROOT/'第三问/README.md',ROOT/'开始这里.md'])
    # Preserve the expected metadata location for replaying from derived caches.
    files.extend(META/n for n in ['common_conditions.json','tasks.csv','service_zones.csv','job_families.csv','source_segment_index.csv','record_split.csv','Problem_3_Requirements.pdf'])
    index=[dict(path=p.relative_to(ROOT).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in files]
    with (BASE/'交付索引.csv').open('w',encoding='utf-8-sig',newline='') as fp:w=csv.DictWriter(fp,fieldnames=['path','bytes','sha256']);w.writeheader();w.writerows(index)
    files.append(BASE/'交付索引.csv');dest=ROOT/'项目交接/第三问_第一版_完整实验交付.zip'
    intro='''# 第三问第一版完整研究交付

从`第三问/第一版研究/README.md`和`报告/第一版_实验结论与模型取舍.md`开始。
包含程序、全部正式逐次/逐事件结果、模型、派生前缀缓存、官方元数据、数学推导、中文初稿及七组矢量图。
额外30个测试种子为用户授权固定的自定义留出种子，不是官方另发种子。
原27设置的测试前冻结候选保留；同粒子预算对齐后的简约建议另列，未覆盖原冻结文件。
解压时保留本目录结构。使用派生缓存重放调度不需要原始大数据；重新抽取特征需要原项目中的joints、poses和split文件。
OR-Tools按requirements安装；当前Windows x64原生DLL随附，源码与编译路径见q3_policy.py。独立核验前两问冻结状态需要原工程。
该包是中文研究交付；三问整篇论文与英文排版另行合稿。
'''
    with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        z.writestr('00_交付说明.md',intro)
        for p in files:z.write(p,p.relative_to(ROOT).as_posix())
    with zipfile.ZipFile(dest) as z:
        assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
        for p in files:assert hashlib.sha256(z.read(p.relative_to(ROOT).as_posix())).hexdigest()==sha(p)
    save(ROOT/'项目交接/第三问_第一版_交付核验.json',dict(passed=True,path=str(dest),files=len(files)+1,bytes=dest.stat().st_size,sha256=sha(dest),trials=27000,events=audit['events']))
    print('SEALED',dest,dest.stat().st_size,'bytes;',len(files)+1,'files',flush=True)
if __name__=='__main__':main()
