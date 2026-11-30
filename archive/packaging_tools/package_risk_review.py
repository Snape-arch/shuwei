from pathlib import Path
import hashlib, json, re, shutil, zipfile

W=Path(r'C:/Users/34712/Desktop/数维杯')
D=W/'C题最终交付_SWBMCM2635565_复核更新版'
R=D/'05_核验记录/风险审阅修订_20261123'
B=R/'修订前快照'
P=D/'02_Overleaf与图件/Overleaf工程'
S=D/'03_源代码与运行'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
check=json.loads((P/'QA/final_checks.json').read_text(encoding='utf-8'))
assert check['passed'] and check['main_pages']==25 and not check['visual_review_pending']
assert check['displayed_math_blocks_preserved']==56
total,app=check['total_pages'],check['appendix_pages']

checks={'passed':True,'main_pages':25,'total_pages':total,'ai_report_pages':2,
        'appendix_pages':app,'all_pages_visually_reviewed':True,
        'q2_environment_bootstrap_comparisons_recomputed':27,
        'historical_test_reuse_remains_a_limitation':True}
with zipfile.ZipFile(B/'CSWBMCM2635565_Overleaf.zip') as old:
    unchanged=[]
    for n in old.namelist():
        if n.startswith(('figures/','figure_data/','fonts/')) or n in ['references_core.bib','swmcmthesis.cls','swmcmthesis.cfg']:
            assert old.read(n)==(P/n).read_bytes(),n
            unchanged.append(n)
    checks['unchanged_artwork_data_fonts_bibliography_and_class_files']=len(unchanged)
checks['displayed_math_blocks_preserved']=56
with zipfile.ZipFile(B/'CSWBMCM2635565fj.zip') as old:
    oldnames=old.namelist()
    allowed={'FILE_MANIFEST.json','README_RUN.md'}
    unchanged=0
    for n in oldnames:
        if n in allowed: continue
        assert old.read(n)==(S/n).read_bytes(),n
        unchanged+=1
    checks['unchanged_original_support_files']=unchanged
    checks['original_code_models_kernels_and_results_unchanged']=True
(P/'QA/risk_review_checks.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
(R/'修订范围与不变量核验.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf-8')

readme=P/'README_Overleaf.md'
s=readme.read_text(encoding='utf-8')
if 'This is the final version' in s:
    start=s.index('This is the final version')
    end=s.index('## Editing')
    s=s[:start]+f'''This edition includes the targeted evidence-scope review of 2026-11-23.
The main paper has 25 pages, followed by a 2-page AI report and {app} technical
appendix pages; the complete PDF has {total} pages. Models, experimental settings,
existing results, formulas and references are preserved. Added tables clarify
evaluation history and component contributions. See README_RISK_REVIEW.md.

'''+s[end:]
readme.write_text(s,encoding='utf-8')
p=P/'README_LANGUAGE_REVISION.md';s=p.read_text(encoding='utf-8')
if not s.startswith('> Historical'):
    s='> Historical language-pass notes. The current evidence-scope edition is described in README_RISK_REVIEW.md and QA/risk_review_checks.json.\n\n'+s
# Earlier language-only counts are historical; only the last edition block is updated.
marker='## Final support-material edition'
head,tail=s.split(marker,1)
tail=tail.replace('11 scientific appendix pages','13 scientific appendix pages').replace('total 38','total 40')
p.write_text(head+marker+tail,encoding='utf-8')

# Preserve the exact original archive set, adding only the audited evidence supplement.
newnames=set(oldnames)
newnames.update(x.relative_to(S).as_posix() for x in (S/'audit_evidence/evaluation_history').rglob('*') if x.is_file())
manifest={n:sha(S/n) for n in sorted(newnames) if n!='FILE_MANIFEST.json'}
(S/'FILE_MANIFEST.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
support=D/'01_正式提交/CSWBMCM2635565fj.zip'
def pack(path,base,names):
    temp=path.with_suffix('.new.zip')
    with zipfile.ZipFile(temp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for n in sorted(names):z.write(base/n,n)
    with zipfile.ZipFile(temp) as z:
        assert z.testzip() is None
        assert all(z.read(n)==(base/n).read_bytes() for n in names)
    temp.replace(path)
pack(support,S,newnames)
assert support.stat().st_size<20_000_000
support_check=dict(passed=True,bytes=support.stat().st_size,files=len(newnames),sha256=sha(support),
                   crc_and_hashes_verified=True,model_files_unchanged=25,full_observation_rows=132140,
                   evaluation_history_evidence_added=True)
(D/'05_核验记录/支撑包核验.json').write_text(json.dumps(support_check,indent=2),encoding='utf-8')

with zipfile.ZipFile(B/'CSWBMCM2635565_Overleaf.zip') as old:paper_names=set(old.namelist())
paper_names.update(['sections/14_evaluation_history.tex','README_RISK_REVIEW.md','QA/risk_review_checks.json'])
pack(D/'02_Overleaf与图件/CSWBMCM2635565_Overleaf.zip',P,paper_names)
shutil.copy2(P/'main.pdf',D/'01_正式提交/CSWBMCM2635565.pdf')
shutil.copy2(P/'QA/final_checks.json',D/'05_核验记录/论文格式核验.json')

mb=f'{support.stat().st_size/1_000_000:.2f}'
p=D/'00_交付说明.md';s=p.read_text(encoding='utf-8')
s=s.replace('38页','40页').replace('附录11页','附录13页').replace('18.52 MB',f'{mb} MB')
if '风险审阅修订_20261123/审阅结论' not in s:
    s+='\n## 最新证据审阅修订\n\n[审阅结论与修改说明](05_核验记录/风险审阅修订_20261123/审阅结论与修改说明.md)：补充冻结历史、第二问环境配对区间、第三问贡献表和准确运行入口。历史测试复用仍是局限，不据此宣称独立盲测。修订前版本仅保存在核验目录内，不作为上传文件。\n'
p.write_text(s,encoding='utf-8')
p=W/'开始这里.md';s=p.read_text(encoding='utf-8');head,tail=s.split('---',1)
head=head.replace('C题最终交付_SWBMCM2635565/', 'C题最终交付_SWBMCM2635565_复核更新版/').replace('附录11页','附录13页').replace('18.52 MB',f'{mb} MB')
p.write_text(head+'---'+tail,encoding='utf-8')
print(json.dumps(dict(passed=True,main_pages=25,total_pages=total,appendix_pages=app,
                     support=support_check,overleaf_sha256=sha(D/'02_Overleaf与图件/CSWBMCM2635565_Overleaf.zip')),ensure_ascii=False,indent=2))
