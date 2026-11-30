from pathlib import Path
from collections import Counter
import hashlib,json,re,shutil,subprocess,sys,tempfile,zipfile

W=Path(r'C:/Users/34712/Desktop/数维杯').resolve();D=W/'最终工作目录';R=D/'最终格式核对_20261124';P=R/'Overleaf工程';Q=R/'格式核验'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
with zipfile.ZipFile(R/'收到版/received.zip') as z:original={n:z.read(n) for n in z.namelist()}
name='sections/06_problem_three.tex'
old=original[name].decode('utf-8').replace('\r\n','\n');new=(P/name).read_text(encoding='utf-8')
expected=old.replace(r'\begin{table}[H]\centering\small\setlength{\tabcolsep}{5pt}',r'\begin{table}[!htbp]\centering\small\setlength{\tabcolsep}{5pt}',1)
expected=expected.replace(r'\subsection{Sensitivity, Failure Modes and Scope}', '\\FloatBarrier\n'+r'\subsection{Sensitivity, Failure Modes and Scope}',1)
expected=expected.replace(r'\cite{howard2021}and',r'\cite{howard2021} and',1)
assert new==expected, 'Unexpected content edit'
assert Counter(re.findall(r'\d+(?:[.,]\d+)*',old))==Counter(re.findall(r'\d+(?:[.,]\d+)*',new))
assert all((P/n).read_bytes()==b for n,b in original.items() if n!=name),'Another original file changed'
layout=json.loads((Q/'final_checks.json').read_text(encoding='utf-8'))
assert layout['passed'] and layout['main_pages']==25 and layout['total_pages']==40 and not layout['issues']
layout.update(visual_review_pending=False,all_pages_visually_reviewed=True,section_6_7_gap_adjusted=True,
              section_6_7_floats_kept_before_6_8=True,citation_spacing_fixed=True)
(Q/'final_checks.json').write_text(json.dumps(layout,ensure_ascii=False,indent=2),encoding='utf-8')

pdf=P/'main.pdf'
def text(pdf,first=None,last=None):
    args=['pdftotext','-layout']
    if first is not None:args+=['-f',str(first),'-l',str(last)]
    return subprocess.check_output(args+[str(pdf),'-']).decode('utf-8')
body=text(pdf);pages=[x for x in body.split('\f') if x.strip()]
assert not re.search(r'\?\?|SWBMCM26XXXXX|TODO|FIXME|PLACEHOLDER',body,re.I)
assert set(re.findall(r'SWBMCM\d+',body))=={'SWBMCM2635565'}
assert text(R/'收到版/received.pdf',26,27)==text(pdf,26,27),'AI report text changed'
assert not re.search(r'\\(?:cite|ref|eqref)\{[^}]*\}[A-Za-z]',new)
aux=(P/'main.aux').read_text(encoding='utf-8')
label=lambda name:int(re.search(r'\\newlabel\{'+re.escape(name)+r'\}\{\{[^}]*\}\{(\d+)\}',aux)[1])
assert label('tab:q3main')==22
assert label('fig:q3trace')<=label('tab:q3attribution')
info=subprocess.check_output(['pdfinfo',str(pdf)]).decode('utf-8',errors='replace')
author=re.search(r'^Author:[ \t]*(.*)$',info,re.M);assert not author or not author[1].strip()

report=dict(passed=True,date='2026-11-24',input_source_zip_sha256=sha(R/'收到版/received.zip'),
    input_pdf_sha256=sha(R/'收到版/received.pdf'),layout=layout,
    team='SWBMCM2635565',problem='C',submission_pdf_name='CSWBMCM2635565.pdf',
    metadata_author_blank=True,no_placeholders_or_unresolved_refs=True,
    all_received_files_unchanged_except_one_layout_source=True,
    prose_formulas_numbers_tables_and_artwork_preserved=True,ai_report_source_and_pdf_text_unchanged=True,
    formatting_changes=['Table 6.1: [H] -> [!htbp]','FloatBarrier before subsection 6.8','Space after citation [11]'],
    input_download_files_not_modified=True)
(P/'QA/final_format_checks_20261124.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
(P/'README_FINAL_FORMAT.md').write_text('''# Final format review — 2026-11-24

This edition starts from the team's latest supplied source ZIP. Only the placement
option for Table 6.1, a float barrier before Section 6.8 and a missing space after
citation [11] are changed. All prose, formulas, numbers, tables, figure assets and
the supplied AI report remain unchanged.

Compile main.tex with XeLaTeX. The main paper has 25 pages, the AI report 2 pages,
and the technical appendices 13 pages, for 40 pages in total. The latest checks are
in QA/final_format_checks_20261124.json; older QA files refer to earlier editions.
''',encoding='utf-8')
ready=R/'可提交版';ready.mkdir(exist_ok=True)
zip_path=ready/'CSWBMCM2635565.zip';names=set(original)|{'QA/final_format_checks_20261124.json','README_FINAL_FORMAT.md'}
with zipfile.ZipFile(zip_path,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for n in sorted(names):z.write(P/n,n)
with zipfile.ZipFile(zip_path) as z:
    assert z.testzip() is None
    assert all(z.read(n)==(P/n).read_bytes() for n in names)
shutil.copy2(pdf,ready/'CSWBMCM2635565.pdf')

fresh=Path(tempfile.mkdtemp(prefix='format_check_',dir=W/'tmp'))
with zipfile.ZipFile(zip_path) as z:z.extractall(fresh)
run=subprocess.run([sys.executable,'-X','utf8','scripts/build_english.py'],cwd=fresh,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
(R/'独立编译.log').write_bytes(run.stdout)
assert run.returncode==0,run.stdout.decode('utf-8',errors='replace')[-2500:]
check=json.loads((fresh/'QA/build_report.json').read_text(encoding='utf-8'))
assert check['main_pages']==25 and not check['issues']
assert text(fresh/'main.pdf')==text(ready/'CSWBMCM2635565.pdf')
report.update(fresh_zip_compile_passed=True,paired_pdf_and_source_text_match=True,
              output_pdf_sha256=sha(ready/'CSWBMCM2635565.pdf'),output_zip_sha256=sha(zip_path),source_zip_files=len(names))

backup=R/'替换前工作目录版';backup.mkdir(exist_ok=True)
locked=[]
for n in ['CSWBMCM2635565.pdf','CSWBMCM2635565.zip']:
    if (D/n).exists():
        if not (backup/n).exists():shutil.copy2(D/n,backup/n)
        try:
            with (D/n).open('r+b'):pass
        except PermissionError:locked.append(n)
target=D if not locked else ready
if not locked:
    for n in ['CSWBMCM2635565.pdf','CSWBMCM2635565.zip']:
        t=D/(n+'.new');shutil.copy2(ready/n,t)
        try:t.replace(D/n)
        except PermissionError:
            target=ready
            if t.exists():assert t.resolve().is_relative_to(D.resolve());t.unlink()
            break
report.update(final_pdf=str(target/'CSWBMCM2635565.pdf'),final_zip=str(target/'CSWBMCM2635565.zip'),locked_files=locked)
(R/'最终格式与信息核验.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
rel_pdf=(target/'CSWBMCM2635565.pdf').relative_to(D).as_posix();rel_zip=(target/'CSWBMCM2635565.zip').relative_to(D).as_posix()
(D/'00_最终格式核对说明.md').write_text(f'''# 最终格式核对 — 2026-11-24

本轮以新提供的Downloads ZIP/PDF为准，保留队伍刚完成的文字修改，不回退到此前稿件。

- [最终论文PDF]({rel_pdf})
- [同步Overleaf ZIP]({rel_zip})：main.tex，XeLaTeX。
- [完整核验记录](最终格式核对_20261124/最终格式与信息核验.json)

## 已确认

- 题号C、队号SWBMCM2635565，论文文件名CSWBMCM2635565.pdf。
- 摘要、题目、关键词在第一页，第二页为专用目录，第三页起为正文。
- 正文含摘要、目录和参考文献共25页；AI报告2页、技术附录13页另计，共40页。
- A4，正文12pt Times New Roman，字体嵌入；图中文字为英文，表题在上、图题在下。
- 正文队号和页码正常；PDF作者元数据为空，未发现答题人姓名、学校或占位符。
- 公式、表格、图片和引用均保留；编译无未解析引用、缺字或溢出警告。
- 关键指标及三问数据规模与上一版一致；本轮未调整数值、模型、结论或措辞。
- AI报告按本次提供版原样保留，源文件及PDF第26—27页文字核对一致；本轮不重写队伍的实际使用说明。
- 最新ZIP全新解压独立编译通过，与交付PDF文字逐项一致。

## 6.7局部排版

表6.1原为强制定位[H]，整表放不下时造成第21页留白。现允许表格自然浮动，结果说明填入原留白，表6.1仍在第22页顶部。6.8前加入浮动屏障，确保6.7的图表先排完，再开始6.8。没有缩小字号或改变页边距、全局行距。

另补上原来“[11]and”之间漏掉的空格。源稿仅这三处排版／空格调整，其余文件内容保持本次收到版原样。收到版及替换前的目录版均已备份，Downloads原文件未修改。
''',encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k!='layout'},ensure_ascii=False,indent=2),flush=True)
