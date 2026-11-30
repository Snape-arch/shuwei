from pathlib import Path
import subprocess,shutil,json
from PIL import Image,ImageDraw
R=Path(__file__).resolve().parents[1];paper=R/'论文';target=paper/'版面核查';target.mkdir(exist_ok=True)
pdf=paper/'第三问_中文章节预览.pdf'
for old in target.glob('page-*.png'):
    assert old.resolve().is_relative_to(R.resolve())
    old.unlink()
subprocess.run([shutil.which('pdftoppm'),'-r','85','-png',str(pdf),str(target/'page')],check=True,capture_output=True)
subprocess.run([shutil.which('pdftotext'),'-layout','-enc','UTF-8',str(pdf),str(target/'全文提取.txt')],check=True,capture_output=True)
pages=sorted(target.glob('page-*.png'));thumbs=[]
for i,p in enumerate(pages,1):
    im=Image.open(p).convert('RGB');im.thumbnail((290,420));canvas=Image.new('RGB',(310,450),'#DDE2E6');canvas.paste(im,((310-im.width)//2,25));ImageDraw.Draw(canvas).text((10,7),f'Page {i}',fill='black');thumbs.append(canvas)
sheet=Image.new('RGB',(310*4,450*((len(pages)+3)//4)),'white')
for i,im in enumerate(thumbs):sheet.paste(im,((i%4)*310,(i//4)*450))
sheet.save(target/'contact_sheet.png')
log=(paper/'第三问_中文章节预览.log').read_text(encoding='utf-8',errors='replace')
assert 'undefined' not in log.lower() and 'Missing character' not in log and 'Overfull' not in log
(R/'results/pdf_checks.json').write_text(json.dumps(dict(pages=len(pages),latex_errors=False,undefined_citations=False,missing_characters=False,overfull_boxes=False,rendered_all_pages=True),indent=2),encoding='utf-8')
print('PDF pages rendered:',len(pages))
