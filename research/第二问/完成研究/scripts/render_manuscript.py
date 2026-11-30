"""Run with bundled PDF Python; render final pages and extract clean chapter 5."""
from pathlib import Path
import json,subprocess,shutil,re
from PIL import Image,ImageOps,ImageDraw
from pypdf import PdfReader,PdfWriter
ROOT=Path(__file__).resolve().parents[3];BASE=ROOT/'第二问/完成研究';PAPER=ROOT/'论文写作准备/第一二问_中文完成稿_v1';OUT=PAPER/'build/QA_final';OUT.mkdir(exist_ok=True)
pdf=PAPER/'main.pdf';reader=PdfReader(pdf);texts=[p.extract_text() or '' for p in reader.pages]
normalized=[re.sub(r'\s+','',t) for t in texts]
start=next(i for i,t in enumerate(normalized) if '第四章给出了含噪手部记录下的状态后验' in t)
stop=next(i for i,t in enumerate(normalized) if i>start and '本章尚待求解' in t and '问题三' in t)
writer=PdfWriter()
for p in reader.pages[start:stop]:writer.add_page(p)
with (BASE/'报告/第二问第五章_阅读版.pdf').open('wb') as f:writer.write(f)
exe=shutil.which('pdftoppm');assert exe
# At 100dpi, complete page layout can be inspected; chapter pages also get 140dpi.
appendix_start=next(i for i,t in enumerate(normalized) if i>stop and '第二问可选模块与可靠性补充' in t)
selected=sorted(set([0,1,2,3,4]+list(range(start,stop))+list(range(appendix_start,len(reader.pages)))))
for i in selected:
    subprocess.run([exe,'-f',str(i+1),'-l',str(i+1),'-scale-to','1400','-singlefile','-png',str(pdf),str(OUT/f'page_{i+1:02}')],check=True,capture_output=True)
images=[OUT/f'page_{i+1:02}.png' for i in selected];sheets=[]
for offset in range(0,len(images),4):
    chunk=images[offset:offset+4];canvas=Image.new('RGB',(1040,1510),'#e8edf1');draw=ImageDraw.Draw(canvas)
    for j,path in enumerate(chunk):
        im=Image.open(path).convert('RGB');im.thumbnail((500,710));x=10+(j%2)*520+(500-im.width)//2;y=26+(j//2)*750;canvas.paste(im,(x,y));draw.text((10+(j%2)*520,8+(j//2)*750),path.stem,fill='#20384c')
    dest=OUT/f'contact_{offset//4+1}.png';canvas.save(dest);sheets.append(str(dest))
(OUT/'page_texts.json').write_text(json.dumps({str(i+1):t for i,t in enumerate(texts)},ensure_ascii=False,indent=2),encoding='utf-8')
log=(PAPER/'build/main.log').read_text(encoding='utf-8',errors='replace')
report=dict(pages=len(reader.pages),chapter5_physical_pages=list(range(start+1,stop+1)),chapter5_pages=stop-start,extracted_pdf=str((BASE/'报告/第二问第五章_阅读版.pdf').relative_to(ROOT)),rendered_pages=[int(p.stem.split('_')[1]) for p in images],contact_sheets=sheets,overfull='Overfull' in log,undefined='undefined' in log,rendered_for_visual_review=True)
assert not report['overfull'] and not report['undefined'];(BASE/'results/manuscript_QA.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(report,ensure_ascii=False),flush=True)
