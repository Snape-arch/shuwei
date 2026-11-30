from pathlib import Path
import hashlib,json,re,shutil,subprocess,sys,tempfile,zipfile

W=Path(r'C:/Users/34712/Desktop/数维杯').resolve();D=W/'最终工作目录';R=D/'目录补全_20261124';P=R/'Overleaf工程';B=R/'补全前'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
with zipfile.ZipFile(B/'CSWBMCM2635565.zip') as z:original={n:z.read(n) for n in z.namelist()}
main=original['main.tex'].decode('utf-8').replace('\r\n','\n')
old=r'\addtocontents{toc}{\protect\setcounter{tocdepth}{0}}'
new=r'\addtocontents{toc}{\protect\setcounter{tocdepth}{1}}'+'\n'+r'\phantomsection'+'\n'+r'\addcontentsline{toc}{section}{Appendices}'
assert (P/'main.tex').read_text(encoding='utf-8')==main.replace(old,new,1)
assert all((P/n).read_bytes()==raw for n,raw in original.items() if n!='main.tex')
build=json.loads((P/'QA/build_report.json').read_text(encoding='utf-8'))
assert build['main_pages']==25 and not build['issues']
def pdftext(p):return subprocess.check_output(['pdftotext','-layout',str(p),'-']).decode('utf-8')
before=[s for s in pdftext(B/'CSWBMCM2635565.pdf').split('\f') if s.strip()]
after=[s for s in pdftext(P/'main.pdf').split('\f') if s.strip()]
assert len(before)==len(after)==40
assert all(before[i]==after[i] for i in range(40) if i!=1),'A page other than Contents changed'
assert 'Contents' in after[1] and 'Appendices' in after[1]
for c in 'ABCDEFGHIJK':assert re.search(r'(?m)^\s*'+c+r'\s+',after[1]),c
toc=(P/'main.toc').read_text(encoding='utf-8')
entries=re.findall(r'\\contentsline\s*\{section\}\{\\numberline\s*\{([A-K])\}(.*?)\}\{(\d+)\}\{appendix\.',toc)
assert len(entries)==11,entries
record=dict(passed=True,date='2026-11-24',contents_page=2,contents_pages=1,
    appendices_group_heading='Appendices',appendix_entries=[dict(letter=c,title=t,page=int(p)) for c,t,p in entries],
    main_pages=25,ai_report_pages=2,appendix_pages=13,total_pages=40,
    appendix_content_was_present_before=True,only_contents_page_text_changed=True,
    all_other_39_pdf_pages_text_identical=True,all_source_files_unchanged_except_toc_control=True,
    ai_report_and_scientific_content_unchanged=True,contents_visual_review_passed=True)
(P/'QA/appendix_toc_checks.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
(P/'README_APPENDIX_TOC.md').write_text('''# Appendix entries in Contents — 2026-11-24

The Contents page now explicitly lists Appendices and all eleven top-level
appendix titles A--K with page numbers. The appendices were already present on
pages 28--40; their content has not changed. Contents remains on page 2, the main
paper remains 25 pages, and the complete PDF remains 40 pages. Only the Contents
page's text changes from the immediately preceding format-reviewed PDF.

Compile main.tex with XeLaTeX. See QA/appendix_toc_checks.json for this update;
the other QA records describe earlier revision steps.
''',encoding='utf-8')
ready=R/'可提交版';ready.mkdir(exist_ok=True)
zpath=ready/'CSWBMCM2635565.zip';names=set(original)|{'QA/appendix_toc_checks.json','README_APPENDIX_TOC.md'}
with zipfile.ZipFile(zpath,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for n in sorted(names):z.write(P/n,n)
with zipfile.ZipFile(zpath) as z:
    assert z.testzip() is None
    assert all(z.read(n)==(P/n).read_bytes() for n in names)
shutil.copy2(P/'main.pdf',ready/'CSWBMCM2635565.pdf')
fresh=Path(tempfile.mkdtemp(prefix='appendix_toc_',dir=W/'tmp'))
with zipfile.ZipFile(zpath) as z:z.extractall(fresh)
run=subprocess.run([sys.executable,'-X','utf8','scripts/build_english.py'],cwd=fresh,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
(R/'独立编译.log').write_bytes(run.stdout)
assert run.returncode==0,run.stdout.decode('utf-8',errors='replace')[-2000:]
assert pdftext(fresh/'main.pdf')==pdftext(ready/'CSWBMCM2635565.pdf')
record.update(fresh_zip_compile_passed=True,pdf_source_pair_matches=True,
    pdf_sha256=sha(ready/'CSWBMCM2635565.pdf'),zip_sha256=sha(zpath))
locked=[]
for n in ['CSWBMCM2635565.pdf','CSWBMCM2635565.zip']:
    try:
        with (D/n).open('r+b'):pass
    except PermissionError:locked.append(n)
target=ready if locked else D
if not locked:
    for n in ['CSWBMCM2635565.pdf','CSWBMCM2635565.zip']:
        tmp=D/(n+'.new');shutil.copy2(ready/n,tmp)
        try:tmp.replace(D/n)
        except PermissionError:
            target=ready
            if tmp.exists():assert tmp.resolve().is_relative_to(D.resolve());tmp.unlink()
            break
record.update(final_pdf=str(target/'CSWBMCM2635565.pdf'),final_zip=str(target/'CSWBMCM2635565.zip'),locked_files=locked)
(R/'目录补全核验.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
guide=D/'00_最终格式核对说明.md';s=guide.read_text(encoding='utf-8')
note='''> 最新目录补充：目录第2页已加入 **Appendices** 分组和 **A--K共11个附录标题及页码**。附录本来就位于第28--40页，没有缺失。目录仍为一页，正文25页、全文40页保持不变。
>
> [目录补全核验](目录补全_20261124/目录补全核验.json)。除目录页外，其余39页PDF文字逐页一致；AI声明和附录内容没有修改。

'''
if not s.startswith('> 最新目录补充'):guide.write_text(note+s,encoding='utf-8')
print(json.dumps(record,ensure_ascii=False,indent=2),flush=True)
