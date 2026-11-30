from pathlib import Path
import hashlib,json,os,re,shutil,subprocess,sys,tempfile,zipfile

W=Path(r'C:/Users/34712/Desktop/数维杯').resolve();D=W/'最终工作目录';P=D/'语言精修工作区'
R=D/'修订记录/语言精修_20261123';B=R/'修订前';STAGE=R/'交付校验';STAGE.mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
lang=json.loads((R/'语言修订不变量核验.json').read_text(encoding='utf-8'))
layout=json.loads((R/'排版核验/final_checks.json').read_text(encoding='utf-8'))
assert lang['passed'] and layout['passed'] and not layout['visual_review_pending']
assert layout['main_pages']<=25 and layout['summary_one_page'] and not layout['issues']
with zipfile.ZipFile(B/'CSWBMCM2635565.zip') as old:original={n:old.read(n) for n in old.namelist()}
changed=set(lang['modified_files'])
assert all((P/n).read_bytes()==raw for n,raw in original.items() if n not in changed), 'Unexpected change outside language scope'
def pdf_text(pdf,first=None,last=None):
    args=['pdftotext','-layout']
    if first:args+=['-f',str(first),'-l',str(last)]
    return subprocess.check_output(args+[str(pdf),'-'])
old_ai=pdf_text(B/'CSWBMCM2635565.pdf',26,27)
new_ai=pdf_text(P/'main.pdf',26,27)
assert old_ai==new_ai,'AI report pages changed'

claims=[
 ('状态与动力学','六维候选、固定衰减与3D/9D比较、噪声解释及失效运动均保留。'),
 ('概率模型','Student-t密度与经验覆盖分开、Gaussian比较同均值同区域、欠覆盖和P3验收失败均保留。'),
 ('第一问优势','J从3.9223降至3.3040、NLL改善0.7694、Brier及局部灵敏性结果原样保留。'),
 ('观测规划','捕获／返回时钟、评分先于请求、预算和在途约束、代理Bellman而非原随机问题的最优性范围均保留。'),
 ('第二问结果','14.90%与6.75%的对照基线、三分之四环境和跨零区间、相对协方差DP测试差0.45%均保留。'),
 ('时长与反馈','披露前缀、独立来源抽样、截断似然、后验均值代入、试验重置和删失规则均保留。'),
 ('预留与证明','最小预留的目标和策略类、额外等待预算条件、200动作上限证明及形式数学条件均保留。'),
 ('自适应采样','1.5SE经验规则与独立统计控制、固定M界的范围和全Bayes规划差别均保留。'),
 ('第三问结果','83.984%、0.385个百分点及区间、同反馈51.5%评价量节省、72.13/99.48及59.54毫秒计时解释均保留。'),
 ('失败与泛化','时长模型不胜简单先验、尾部未提升、负向候选、测试复用和同源池新种子的局限均保留。'),
 ('作者陈述','仅在P0取舍、BO收益不足与反馈结果解读三处加入轻微作者判断；没有补写惊讶、经历或新解释猜测。'),
 ('论文结构','所有标题、段落顺序和边界、表图内容及位置指令、公式定义和引用关系保持原样。'),
]
(R/'语义反向复核.md').write_text('# 语义反向复核\n\n以用户在最终工作目录提供的ZIP为源稿，逐项核对修改未超出语言、语法范围。\n\n'+ '\n'.join(f'- **{a}**：{b}' for a,b in claims)+'\n\n摘要和正文的全部精确数值均未改写。AI报告源文件和PDF第26—27页文字与原稿一致。\n',encoding='utf-8')

release=dict(edition='Language-only revision, 2026-11-23',language=lang,layout=layout,
             ai_report_source_sha256=hashlib.sha256(original['AI_Tool_Usage_Report.tex']).hexdigest(),
             ai_report_pdf_text_unchanged=True,detector_test_performed=False,detector_score_claimed=False,
             model_code_and_figure_artwork_changed=False)
(P/'QA/language_polish_checks.json').write_text(json.dumps(release,ensure_ascii=False,indent=2),encoding='utf-8')
(P/'README_LANGUAGE_POLISH.md').write_text('''# Language-only edition — 2026-11-23

This edition edits grammar and wording within the original paragraphs. Headings,
section order, paragraph boundaries, tables, figure artwork and placement commands,
displayed and inline mathematics, all exact numerical values, references and
citation order are preserved. The user-edited AI report and existing disclosures
are unchanged. Earlier QA and revision notes describe their respective earlier
passes; QA/language_polish_checks.json records this language-only edition.

The text uses more direct sentences and familiar verbs. Three brief author
judgments refer to documented model-selection decisions and results. No personal
experience, additional experiment or detector score is invented. Technical terms
needed for definitions and proofs remain in place.

Compile main.tex with XeLaTeX. The main paper has 25 pages, followed by a two-page
AI report and 13 technical appendix pages. No external Python execution is needed
for Overleaf compilation; fonts and vector figures are supplied.
''',encoding='utf-8')

names=set(original)|{'QA/language_polish_checks.json','README_LANGUAGE_POLISH.md'}
zip_path=STAGE/'CSWBMCM2635565.zip'
with zipfile.ZipFile(zip_path,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for n in sorted(names):z.write(P/n,n)
with zipfile.ZipFile(zip_path) as z:
    assert z.testzip() is None
    assert all(z.read(n)==(P/n).read_bytes() for n in names)
    assert z.read('AI_Tool_Usage_Report.tex')==original['AI_Tool_Usage_Report.tex']
shutil.copy2(P/'main.pdf',STAGE/'CSWBMCM2635565.pdf')

fresh=Path(tempfile.mkdtemp(prefix='language_paper_',dir=W/'tmp'))
with zipfile.ZipFile(zip_path) as z:z.extractall(fresh)
run=subprocess.run([sys.executable,'-X','utf8','scripts/build_english.py'],cwd=fresh,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
(R/'源ZIP独立编译.log').write_bytes(run.stdout)
assert run.returncode==0,run.stdout.decode('utf-8',errors='replace')[-2500:]
build=json.loads((fresh/'QA/build_report.json').read_text(encoding='utf-8'))
assert build['main_pages']==layout['main_pages'] and not build['issues']
assert pdf_text(fresh/'main.pdf')==pdf_text(STAGE/'CSWBMCM2635565.pdf')

# Publish the matched PDF/ZIP pair in the requested final-working directory.
# If a viewer locks either original, keep both originals and publish a separate pair.
locked=[]
for name in ['CSWBMCM2635565.pdf','CSWBMCM2635565.zip']:
    try:
        with (D/name).open('r+b'):pass
    except PermissionError:locked.append(name)
target=D if not locked else D/'语言精修定稿'
target.mkdir(exist_ok=True)
for name in ['CSWBMCM2635565.pdf','CSWBMCM2635565.zip']:
    temp=target/(name+'.new');shutil.copy2(STAGE/name,temp)
    try:temp.replace(target/name)
    except PermissionError:
        fallback=D/'语言精修定稿';fallback.mkdir(exist_ok=True)
        for n in ['CSWBMCM2635565.pdf','CSWBMCM2635565.zip']:shutil.copy2(STAGE/n,fallback/n)
        target=fallback
        if temp.exists():assert temp.resolve().is_relative_to(D.resolve());temp.unlink()
        break
result=dict(passed=True,pdf=str(target/'CSWBMCM2635565.pdf'),zip=str(target/'CSWBMCM2635565.zip'),
            pdf_sha256=sha(target/'CSWBMCM2635565.pdf'),zip_sha256=sha(target/'CSWBMCM2635565.zip'),
            zip_files=len(names),zip_bytes=(target/'CSWBMCM2635565.zip').stat().st_size,
            main_pages=layout['main_pages'],ai_report_pages=layout['ai_report_pages'],
            appendix_pages=layout['appendix_pages'],total_pages=layout['total_pages'],
            fresh_zip_compile_passed=True,compiled_pdf_text_identical=True,
            mathematical_and_numerical_content_preserved=True,structure_preserved=True,
            ai_report_source_and_pdf_text_unchanged=True,detector_test_performed=False,
            locked_original_files=locked)
(R/'最终交付核验.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
rel_pdf=(target/'CSWBMCM2635565.pdf').relative_to(D).as_posix();rel_zip=(target/'CSWBMCM2635565.zip').relative_to(D).as_posix()
(D/'00_本轮语言精修交付说明.md').write_text(f'''# 本轮语言精修交付

- [最新论文PDF]({rel_pdf})
- [最新Overleaf ZIP]({rel_zip})，主文件main.tex，编译器XeLaTeX。
- [逐项语言修改清单](修订记录/语言精修_20261123/逐段语言精修清单.md)
- [语义反向复核](修订记录/语言精修_20261123/语义反向复核.md)
- [内容不变量核验](修订记录/语言精修_20261123/语言修订不变量核验.json)
- [编译与交付核验](修订记录/语言精修_20261123/最终交付核验.json)

本轮只改语言和语法：保持原章节、标题、段落顺序和边界、数学公式、全部数值、表图和引用。对重复限定、长句和翻译腔作段内精修，普通叙述使用更常见的本科竞赛表达；必要专业术语保留。三处轻微作者判断均来自既有实验取舍，没有新增研究经历、结果或解释猜测。

AI报告源文件及PDF第26—27页文字保持原样。正文{layout['main_pages']}页，AI报告{layout['ai_report_pages']}页，技术附录{layout['appendix_pages']}页，总计{layout['total_pages']}页。原始ZIP、PDF保存在修订记录/语言精修_20261123/修订前。

没有向第三方检测平台提交论文，也没有实测AIGC百分比或承诺检测阈值。\n''',encoding='utf-8')
print(json.dumps(result,ensure_ascii=False,indent=2),flush=True)
