from pathlib import Path
import re,json,hashlib,shutil,subprocess,zipfile
import pandas as pd
from PIL import Image,ImageDraw
from apply_polish_part2 import DISPLAY,original_blocks

ROOT=Path(__file__).resolve().parents[2];BASE=ROOT/'最终整合';P=BASE/'论文';REV=BASE/'修订记录/第二轮文字终校'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
def main():
    backup=json.loads((REV/'备份清单.json').read_text(encoding='utf-8'));frozen=json.loads((BASE/'核验/整合前冻结基线.json').read_text(encoding='utf-8'))['files']
    assert all(sha(P/p)==h for p,h in backup['protected'].items())
    assert all(sha(ROOT/p)==h for p,h in frozen.items())
    formula_counts={}
    for rel in backup['changed_before']:
        before=(REV/'修改前'/rel).read_text(encoding='utf-8');after=(P/rel).read_text(encoding='utf-8')
        a=[m[0] for m in DISPLAY.finditer(before)];b=[m[0] for m in DISPLAY.finditer(after)];assert a==b,rel;formula_counts[rel]=len(b)
        for kind in ['table','figure']:assert original_blocks(before,kind)==original_blocks(after,kind),(rel,kind)
    assumptions=(P/'sections/02_assumptions.tex').read_text(encoding='utf-8');assert r'\item' not in assumptions and 'enumerate' not in assumptions
    for p in (P/'sections').glob('*.tex'):
        s=p.read_text(encoding='utf-8');assert not any(x in s for x in ['保留原式','保持原样',r'\tag{','<text>','**','\u200b']),p
    for rel in ['main.tex','sections/01_introduction.tex','sections/05_problem_two.tex','sections/06_problem_three.tex','sections/07_discussion.tex']:
        assert not re.search(r'\[[3-9]\]',(P/rel).read_text(encoding='utf-8')),rel
    # Read-only checks of official metadata and frozen result tables.
    official=ROOT/'C题数据处理/metadata/Restocking_Problem_and_Data_EN/Restocking_Tasks_and_Constraints'
    for name in ['record_split.csv','source_segment_index.csv']:assert sha(ROOT/name)==sha(official/name)
    split=pd.read_csv(ROOT/'record_split.csv');assert len(split)==69 and split.environment_id.nunique()==24
    assert sorted(split.groupby('split').environment_id.nunique().tolist())==[4,4,16]
    index=pd.read_csv(official/'source_segment_index.csv');assert len(index)==349 and index.eligible.sum()==343
    val=pd.read_csv(ROOT/'第一问/定稿包/表格/validation_逐时距.csv');nll=val[val.horizon_s.isin([.2,.5,1.])].groupby('method').nll.mean();delta=float(nll.Gaussian_cal-nll.P0);assert abs(delta-.7694)<.0001
    q2=pd.read_csv(ROOT/'第二问/完成研究/results/evaluation_summary.csv');q2=q2[(q2.scenario=='L1_B2_D0.1')&(q2.cohort=='qualified')].set_index(['role','method'])
    gains={r:float(1-q2.loc[(r,'final'),'mse']/q2.loc[(r,'risk_dp'),'mse']) for r in ['validation','test']};assert abs(gains['validation']-.149)<.0001 and abs(gains['test']-.0675)<.0001
    q3=pd.read_csv(ROOT/'第三问/第三轮研究/results/summary_precision.csv').set_index('method');rate=float(100*q3.loc['feedback_adaptive','rate']);gain=float(100*(q3.loc['feedback_adaptive','rate']-q3.loc['adaptive_clean','rate']));work=float(100*(1-q3.loc['feedback_adaptive','work']/q3.loc['feedback_point_s1','work']))
    assert round(rate,3)==83.984 and round(gain,3)==.385 and round(work,1)==51.5
    timing=pd.read_csv(ROOT/'第三问/第三轮研究/results/matched_timing_summary.csv').set_index('method');assert [round(timing.loc[m,'mean_ms'],2) for m in ['v2_adaptive','feedback_adaptive','feedback_point_s1']]==[59.54,72.13,99.48]
    trials=pd.read_parquet(ROOT/'第三问/第三轮研究/results/trials_validation.parquet')
    common=['weighted_completion_rate','weighted_on_time_rate','weighted_tardiness_s','cost','observations','elapsed_s','observed_overrun_s','reserved_idle_s','censored_units','invalid_actions','valid_protocol']
    assert set(common).issubset(trials.columns);chosen=trials[trials.method=='feedback_adaptive'];assert len(chosen)==450
    assert chosen[['alpha','beta']].drop_duplicates().shape[0]==5 and chosen.case_id.nunique()==3
    assert chosen.invalid_actions.eq(0).all() and chosen.valid_protocol.all()
    checks=[]
    for name in ['数学独立数值核对.json','第二问本次递推与因果复核.json','旧模型与结果保持核验.json']:
        j=json.loads((BASE/'核验'/name).read_text(encoding='utf-8'));assert j['passed'];checks.append(name)
    tasks=pd.read_csv(ROOT/'第一问/第三轮/results/descriptive_task_comparison.csv');tasks=tasks[(tasks.method=='P0')&(tasks.horizon_s==.5)&(tasks.role=='validation')].set_index('task_name')
    assert round(tasks.loc['Bottled Water Placement','distance_normalized'],4)==4.3074 and round(tasks.loc['Adjust Shelf Labels','distance_normalized'],4)==2.5582
    sem=pd.read_csv(ROOT/'第一问/第三轮/results/validation_by_semantic_description.csv');sem=sem[(sem.method=='P0')&(sem.horizon_s==.5)].set_index('semantic_description')
    assert round(sem.loc['Place the mineral water on the shelf and organize it','distance_normalized'],4)==1.6348
    assert round(sem.loc['Continue to take the mineral water bottle out of the plastic bag and put it on the table','distance_normalized'],4)==5.5266
    low=pd.read_csv(ROOT/'C题数据处理/processed/quality_intervals.csv');low=low[low.quality_class=='flagged_low_quality'];stats=low.groupby('dataset').agg(segments=('frames','size'),frames=('frames','sum'),median_span_s=('observed_span_s','median'),p95_span_s=('observed_span_s',lambda s:s.quantile(.95)))
    assert stats.segments.tolist()==[26,85,75] and stats.frames.tolist()==[159,440,401]
    stats.to_csv(REV/'低质量连续段_终校引用.csv');tasks.to_csv(REV/'任务差异_终校引用.csv')
    save(REV/'论文数值与完整性核对.json',dict(passed=True,records=len(split),environments=24,source_intervals=349,eligible_intervals=343,q1_nll_improvement=delta,q2_mse_gains=gains,q3_on_time_percent=rate,q3_clean_gain_pp=gain,q3_work_reduction_percent=work,all_common_metrics_present=True,final_validation_trials=len(chosen),task_cases=3,duration_mappings=5,math_and_causal_checks=checks,frozen_research_files=len(frozen),all_frozen_hashes_unchanged=True))
    pageinfo={}
    for name,pdf,auxpath,logpath in [('中文版',P/'中文版总稿.pdf',P/'build/main.aux',P/'build/main.log'),('Overleaf版',BASE/'Overleaf版预览.pdf',ROOT/'tmp/overleaf_portable_compile/main.aux',ROOT/'tmp/overleaf_portable_compile/main.log')]:
        log=logpath.read_text(encoding='utf-8',errors='replace');assert not any(re.search(s,log,re.I) for s in ['Overfull','undefined','Missing character','multiply defined'])
        txt=subprocess.check_output(['pdftotext','-layout',str(pdf),'-']).decode('utf-8');pages=[p for p in txt.split('\f') if p.strip()]
        assert 'Key word:' in pages[0] and '目录' in pages[1]
        for chapter,total in [(4,13),(5,6),(6,8)]:
            for n in range(1,total+1):assert f'({chapter}.{n})' in txt,(name,chapter,n)
        a=auxpath.read_text(encoding='utf-8');n=int(re.search(r'\\newlabel\{end:main\}\{\{[^}]*\}\{(\d+)\}',a)[1]);assert n<=25
        pageinfo[name]=dict(main_pages_including_summary_toc_references=n,total_pages=len(pages),summary_one_page=True,toc_page=2,sha256=sha(pdf))
    qa=REV/'Overleaf排版核查';qa.mkdir(exist_ok=True)
    subprocess.run(['pdftoppm','-r','65','-png',str(BASE/'Overleaf版预览.pdf'),str(qa/'page')],check=True,capture_output=True)
    images=sorted(qa.glob('page-*.png'));assert len(images)==pageinfo['Overleaf版']['total_pages']
    for start in range(0,len(images),12):
        group=images[start:start+12];sheet=Image.new('RGB',(855,420*((len(group)+2)//3)),'#DEE5EA');draw=ImageDraw.Draw(sheet)
        for k,path in enumerate(group):
            im=Image.open(path).convert('RGB');im.thumbnail((265,385));x=k%3*285;y=k//3*420;sheet.paste(im,(x+(285-im.width)//2,y+22));draw.text((x+9,y+5),f'Page {start+k+1}',fill='black')
        sheet.save(qa/f'contact_{start//12+1}.png')
    english=json.loads((REV/'摘要英文首页空间核验.json').read_text(encoding='utf-8'));assert english['passed']
    dest=BASE/'数维杯C题_Overleaf中文版总稿_文字终校v3.zip';shutil.copy2(BASE/'数维杯C题_Overleaf中文版总稿.zip',dest)
    with zipfile.ZipFile(dest) as z:
        assert z.testzip() is None and 'main.tex' in z.namelist()
        for name in z.namelist():assert z.read(name)==(BASE/'Overleaf项目'/name).read_bytes()
        count=len(z.namelist())
    report=dict(passed=True,protected_manuscript_files=len(backup['protected']),frozen_research_files=len(frozen),all_protected_hashes_unchanged=True,all_displayed_formulas_byte_identical=True,formula_blocks_by_changed_file=formula_counts,tables_and_figures_byte_identical=True,assumption_numbers_removed=True,pages=pageinfo,english_abstract_layout_passed=True,zip=dict(path=str(dest),files=count,sha256=sha(dest),crc_passed=True),local_xelatex_compile_passed=True,online_overleaf_compile_tested=False,visual_review_pending=True)
    save(REV/'修订交付核验.json',report);print(json.dumps(report,ensure_ascii=False),flush=True)
if __name__=='__main__':main()
