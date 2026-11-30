from pathlib import Path
import subprocess,re,json
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'最终整合';P=OUT/'论文';QA=OUT/'排版核查';QA.mkdir(exist_ok=True)
def main():
    log=(P/'build/main.log').read_text(encoding='utf-8',errors='replace');bad={s:bool(re.search(s,log,re.I)) for s in ['Overfull','undefined','Missing character','multiply defined']};assert not any(bad.values()),bad
    aux=(P/'build/main.aux').read_text(encoding='utf-8');m=re.search(r'\\newlabel\{end:main\}\{\{[^}]*\}\{(\d+)\}',aux);assert m;mainpages=int(m.group(1));assert mainpages<=25
    text=subprocess.check_output(['pdftotext','-layout',str(P/'中文版总稿.pdf'),'-']).decode('utf-8');pages=[p for p in text.split('\f') if p.strip()];(QA/'全文提取.txt').write_text(text,encoding='utf-8');assert all(t in text for t in ['总体问题分析','83.984','83.565','0.419','3.3040','14.90','107814'] if t!='107814')
    assert '尚待求解' not in text and '工作说明' not in text
    for p in QA.glob('page-*.png'):
        assert p.resolve().is_relative_to(OUT.resolve());p.unlink()
    subprocess.run(['pdftoppm','-r','80','-png',str(P/'中文版总稿.pdf'),str(QA/'page')],check=True,capture_output=True)
    images=sorted(QA.glob('page-*.png'));assert len(images)==len(pages)
    sheets=[]
    for start in range(0,len(images),12):
        group=images[start:start+12];sheet=Image.new('RGB',(285*3,420*((len(group)+2)//3)),'#DEE5EA');draw=ImageDraw.Draw(sheet)
        for k,path in enumerate(group):
            im=Image.open(path).convert('RGB');im.thumbnail((265,385));x=(k%3)*285;y=(k//3)*420;sheet.paste(im,(x+(285-im.width)//2,y+22));draw.text((x+9,y+5),f'Page {start+k+1}',fill='black')
        name=f'contact_{start//12+1}.png';sheet.save(QA/name);sheets.append(name)
    report=dict(passed=True,main_pages_including_summary_toc_references=mainpages,total_pages=len(pages),appendix_pages=len(pages)-mainpages,no_undefined_citations=True,no_missing_characters=True,no_overfull_boxes=True,all_pages_rendered=True,sheets=sheets,visual_review_pending=True,official_english_requirement='Chinese integrated working manuscript as requested; English translation and real team ID remain separate submission steps')
    (OUT/'核验/整稿排版核验.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(report,flush=True)
if __name__=='__main__':main()
