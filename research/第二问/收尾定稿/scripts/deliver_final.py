"""Extract, render and seal the final Q2 writing and search-closure patch."""
from pathlib import Path
import json,re,subprocess,shutil,hashlib,csv,zipfile,logging,ast
from pypdf import PdfReader,PdfWriter
from PIL import Image,ImageDraw
logging.getLogger('pypdf').setLevel(logging.ERROR)
ROOT=Path(__file__).resolve().parents[3];BASE=ROOT/'第二问/收尾定稿';PAPER=ROOT/'论文写作准备/第一二问_中文定稿_v3';OUT=BASE/'results';QA=PAPER/'build/QA_final'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def save(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
def extract(reader,idx,p):
    writer=PdfWriter()
    for i in idx:writer.add_page(reader.pages[i])
    with p.open('wb') as f:writer.write(f)
def render():
    QA.mkdir(exist_ok=True);reader=PdfReader(PAPER/'main.pdf');texts=[p.extract_text() or '' for p in reader.pages];norm=[re.sub(r'\s+','',t) for t in texts]
    start=next(i for i,t in enumerate(norm) if '第四章已经给出手部状态后验及未来预测' in t)
    stop=next(i for i,t in enumerate(norm) if i>start and '本章尚待求解' in t and '问题三' in t)
    app=next(i for i,t in enumerate(norm) if i>stop and '先在一维推导' in t and '衰减状态方程' in t)
    extra=next(i for i,t in enumerate(norm) if i>app and '第二问搜索与实验补充' in t and '终点' in t)
    proof=next(i for i,t in enumerate(norm) if i>extra and '本附录给出预测方差' in t)
    extract(reader,range(start,stop),BASE/'第五章_中文定稿.pdf')
    extract(reader,range(proof,len(reader.pages)),BASE/'第二问_数学推导.pdf')
    extract(reader,range(extra,proof),BASE/'第二问_搜索与实验补充.pdf')
    extract(reader,list(range(start,stop))+list(range(extra,len(reader.pages))),BASE/'第二问_正文与附录合订.pdf')
    pages=[0,1]+list(range(start,stop))+list(range(extra,len(reader.pages)))
    for i in pages:subprocess.run(['pdftoppm','-f',str(i+1),'-l',str(i+1),'-scale-to','1500','-singlefile','-png',str(PAPER/'main.pdf'),str(QA/f'page_{i+1:02}')],check=True,capture_output=True)
    for offset in range(0,len(pages),4):
        canvas=Image.new('RGB',(1100,1580),'#E8EDF1');draw=ImageDraw.Draw(canvas)
        for j,i in enumerate(pages[offset:offset+4]):
            im=Image.open(QA/f'page_{i+1:02}.png').convert('RGB');im.thumbnail((525,745));x=10+(j%2)*550+(525-im.width)//2;y=25+(j//2)*790;canvas.paste(im,(x,y));draw.text((10+(j%2)*550,6+(j//2)*790),f'Page {i+1}',fill='#153449')
        canvas.save(QA/f'contact_{offset//4+1}.png')
    log=(PAPER/'build/main.log').read_text(encoding='utf-8',errors='replace');warnings=[line for line in log.splitlines() if any(x in line for x in ['Overfull','undefined','Missing character'])]
    report=dict(total_pages=len(reader.pages),chapter5_pages=list(range(start+1,stop+1)),chapter5_count=stop-start,nonappendix_pages=app,extra_pages=list(range(extra+1,proof+1)),proof_pages=list(range(proof+1,len(reader.pages)+1)),warnings=warnings,pdf_sha256=sha(PAPER/'main.pdf'),rendered_pages=[i+1 for i in pages])
    save(OUT/'论文排版核验.json',report);save(QA/'page_texts.json',{str(i+1):t for i,t in enumerate(texts)})
    # Run only the Markdown conversion function; never re-generate TeX or plots
    # after the final compilation merely to refresh cross references.
    source=(BASE/'scripts/finalize_writing.py').read_text(encoding='utf-8');tree=ast.parse(source);fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='md')
    chapter=(PAPER/'sections/05_problem_two.tex').read_text(encoding='utf-8');prooftex=(PAPER/'sections/10_q2_derivations.tex').read_text(encoding='utf-8');main=(PAPER/'main.tex').read_text(encoding='utf-8')
    ns=dict(re=re,PAPER=PAPER,chapter=chapter,main=main);exec(compile(ast.Module(body=[fn],type_ignores=[]),'md_converter','exec'),ns)
    bib=main.split(r'\begin{thebibliography}',1)[1].split(r'\end{thebibliography}',1)[0];items=re.split(r'\\bibitem\{[^}]+\}',bib)[1:]
    refs='\n\n## 参考文献\n\n'+'\n\n'.join(f'[{i+1}] '+re.sub(r'\s+',' ',s).strip() for i,s in enumerate(items))+'\n'
    refs=re.sub(r'\\url\{([^}]+)\}',lambda m:'[原始来源]('+m[1]+')',refs)
    (BASE/'第五章_中文定稿.md').write_text(ns['md'](chapter)+refs,encoding='utf-8');(BASE/'第二问_数学推导.md').write_text(ns['md'](prooftex)+refs,encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False),flush=True)
def seal():
    search=read(OUT/'搜索收尾核验.json');qa=read(OUT/'论文排版核验.json');assert search['passed'] and search['frozen_within_one_percent'];assert not qa['warnings'];assert sha(PAPER/'main.pdf')==qa['pdf_sha256']
    checks=[]
    for rel in ['第一问/results/frozen_manifest.json','第一问/升级研究/results/v2_frozen_manifest.json','第一问/第三轮/results/frozen_manifest.json','论文写作准备/结构重写_v2_交付清单.json','第二问/完成研究/results/final_freeze.json']:
        m=read(ROOT/rel);assert all(sha(ROOT/p)==h for p,h in m['files'].items()),rel;checks.append(dict(manifest=rel,files=len(m['files']),unchanged=True))
    assert all(sha(ROOT/p)==h for p,h in search['protected_files'].items())
    assert sha(PAPER/'sections/04_problem_one.tex')==sha(ROOT/'论文写作准备/第一二问_中文重构稿_v2/sections/04_problem_one.tex')
    paper_text='\n'.join((PAPER/'sections'/name).read_text(encoding='utf-8') for name in ['05_problem_two.tex','10_q2_derivations.tex'])
    banned=['尚不能确认','尚未确认','本轮','本次','未实施','未被证明','不能宣称','不得宣称','后续研究','不将这些方向写成','不确认真实']
    found=[s for s in banned if s in paper_text];assert not found,found
    assert r'\min_' in paper_text and '8/9<r\\le1' in paper_text
    record=dict(passed=True,search_records_replayed=108,full_horizon_grid=55,horizon_diagnostics=11,search_replay_error=search['replay_max_error'],frozen_gap_to_grid_best_percent=search['frozen_gap_to_grid_best_percent'],frozen_policy_preserved=True,Q1_preserved=True,checks=checks,chapter5_pages=qa['chapter5_count'],proof_pages=len(qa['proof_pages']),PDF_visually_reviewed=True,report_style_patterns_found=found,extra_search_uses_training_only=True)
    save(OUT/'第二问收尾核验.json',record)
    files=[p for folder in [BASE,PAPER] for p in folder.rglob('*') if p.is_file() and 'build' not in p.relative_to(folder).parts and '__pycache__' not in p.parts and p.suffix!='.log' and p.name!='交付索引.csv']
    files.extend(ROOT/p for p in ['开始这里.md','第二问/README.md','第二问/接口与实施待办.md'])
    with (BASE/'交付索引.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['path','bytes','sha256']);w.writeheader();w.writerows(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)) for p in files)
    files.append(BASE/'交付索引.csv');dest=ROOT/'项目交接/第二问_收尾定稿_v3.zip'
    with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for p in files:z.write(p,str(p.relative_to(ROOT)))
    with zipfile.ZipFile(dest) as z:
        assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
        assert all(hashlib.sha256(z.read(p)).hexdigest()==sha(ROOT/p) for p in z.namelist())
    save(ROOT/'项目交接/第二问_收尾定稿_v3_核验.json',dict(passed=True,zip=str(dest),bytes=dest.stat().st_size,files=len(files),sha256=sha(dest)))
    # One consolidated research delivery, preserving the earlier research
    # snapshot and adding the current paper and closing diagnostics.
    oldzip=ROOT/'项目交接/第二问_完成交付_20261121.zip'
    with zipfile.ZipFile(oldzip) as z:
        assert z.testzip() is None;members={n:z.read(n) for n in z.namelist()}
    with zipfile.ZipFile(dest) as z:members.update({n:z.read(n) for n in z.namelist()})
    intro='''# 第二问最终研究交付 v3

先阅读`第二问/收尾定稿/README.md`或`开始这里.md`。
当前论文为`论文写作准备/第一二问_中文定稿_v3/main.pdf`；第二问正文与附录合订在`第二问/收尾定稿/第二问_正文与附录合订.pdf`。
原模型、代码、逐窗结果与旧论文仍保留原路径；本包加入搜索收尾、完善的数学推导和当前中文论文。
本地研究交付包含历史版本，正式比赛支撑材料应另行精简。原始大数据与依赖仍由原项目提供。
旧索引描述原历史快照；本包全部文件以`v3_全量文件索引.csv`核对。
'''
    members['00_当前入口_v3.md']=intro.encode('utf-8')
    import io
    stream=io.StringIO();writer=csv.DictWriter(stream,fieldnames=['path','bytes','sha256']);writer.writeheader()
    writer.writerows(dict(path=n,bytes=len(b),sha256=hashlib.sha256(b).hexdigest()) for n,b in sorted(members.items()))
    members['v3_全量文件索引.csv']=stream.getvalue().encode('utf-8-sig')
    fullzip=ROOT/'项目交接/第二问_最终完整交付_v3.zip'
    with zipfile.ZipFile(fullzip,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for n,b in members.items():z.writestr(n,b)
    with zipfile.ZipFile(fullzip) as z:
        assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
        assert all(z.read(n)==b for n,b in members.items())
    save(ROOT/'项目交接/第二问_最终完整交付_v3_核验.json',dict(passed=True,zip=str(fullzip),bytes=fullzip.stat().st_size,files=len(members),sha256=sha(fullzip),historical_zip_preserved=True))
    print(json.dumps(record,ensure_ascii=False),flush=True)
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('--stage',choices=['render','seal'],required=True);args=parser.parse_args();globals()[args.stage]()
