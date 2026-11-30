from policy_v3 import *
import subprocess,shutil
from PIL import Image,ImageDraw
paper=R/'论文';target=paper/'版面核查';target.mkdir(exist_ok=True);stem='第三问_第三轮中文章节预览';pdf=paper/f'{stem}.pdf'
for old in target.glob('page-*.png'):
    assert old.resolve().is_relative_to(R.resolve());old.unlink()
subprocess.run([shutil.which('pdftoppm'),'-r','100','-png',str(pdf),str(target/'page')],check=True,capture_output=True)
subprocess.run([shutil.which('pdftotext'),'-layout','-enc','UTF-8',str(pdf),str(target/'全文提取.txt')],check=True,capture_output=True)
pages=sorted(target.glob('page-*.png'));sheet=Image.new('RGB',(320*3,465*((len(pages)+2)//3)),'#DDE2E6')
for i,path in enumerate(pages):
    im=Image.open(path).convert('RGB');im.thumbnail((300,430));x=(i%3)*320;y=(i//3)*465;sheet.paste(im,(x+(320-im.width)//2,y+25));ImageDraw.Draw(sheet).text((x+10,y+7),f'Page {i+1}',fill='black')
sheet.save(target/'contact_sheet.png');log=(paper/f'{stem}.log').read_text(encoding='utf-8',errors='replace');assert all(s not in log for s in ['Overfull','Missing character','undefined']);text=(target/'全文提取.txt').read_text(encoding='utf-8');assert '83.984' in text and '83.565' in text and '0.419' in text
save(RES/'pdf_checks.json',dict(pages=len(pages),all_pages_rendered=True,overfull_boxes=False,undefined_citations=False,missing_characters=False,main_results_extracted=True,visual_review_pending=True));print('PDF CHECKS',len(pages),flush=True)
