# AI-assisted: OpenAI Codex / GPT-6.1 Sol (gpt-6.1-sol), OpenAI.
# Model release date: 2026-09-29; source: https://deploymentsafety.openai.com/gpt-6-1-sol
# Documented use: 2026-11-20--2026-11-23.
from pathlib import Path
import re,json,hashlib,subprocess,xml.etree.ElementTree as ET
from PIL import Image,ImageDraw

P=Path(__file__).resolve().parents[1];ROOT=P.parents[1];QA=P/'QA';RENDER=QA/'render';RENDER.mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    report=json.loads((QA/'build_report.json').read_text(encoding='utf-8'));assert report['compiled'] and not report['issues'];assert report['main_pages']<=25
    pdf=P/'main.pdf';text=subprocess.check_output(['pdftotext','-layout',str(pdf),'-']).decode('utf-8');pages=[p for p in text.split('\f') if p.strip()]
    info=subprocess.check_output(['pdfinfo',str(pdf)]).decode('utf-8',errors='replace');(QA/'pdf_metadata.txt').write_text(info,encoding='utf-8');assert int(re.search(r'Pages:\s+(\d+)',info)[1])==len(pages)
    (QA/'paper_text.txt').write_text(text,encoding='utf-8')
    assert 'Summary' in pages[0] and 'Keywords:' in pages[0] and 'Contents' in pages[1]
    assert not re.search('[\u4e00-\u9fff]',text),'Chinese text in PDF';assert 'SWBMCM26XXXXX' not in text
    assert all('SWBMCM2635565' in p for i,p in enumerate(pages) if i!=1)
    allinfo=subprocess.check_output(['pdfinfo','-f','1','-l',str(len(pages)),'-box',str(pdf)]).decode('utf-8',errors='replace')
    sizes=re.findall(r'Page\s+\d+ size:\s+([\d.]+) x ([\d.]+)',allinfo);assert len(sizes)==len(pages)
    assert all(float(w)<=596 and float(h)<=843 for w,h in sizes)
    author=re.search(r'^Author:[ \t]*(.*)$',info,re.M);assert not author or not author[1].strip()
    for token in ['3.9223','3.3040','0.7694','14.90','6.75','83.984','0.385','0.419','0.040','0.742','0.008','0.709','51.5','59.54','72.13','99.48','0.2621','0.1200']:assert token in text,token
    for chapter,count in [(4,13),(5,6),(6,8)]:
        for n in range(1,count+1):assert f'({chapter}.{n})' in text,(chapter,n)
    fontlist=subprocess.check_output(['pdffonts',str(pdf)]).decode('utf-8',errors='replace');(QA/'embedded_fonts.txt').write_text(fontlist,encoding='utf-8');assert 'TimesNewRoman' in fontlist
    for line in fontlist.splitlines()[2:]:
        values=re.findall(r'\b(?:yes|no)\b',line);assert values and values[0]=='yes',line
    # Full displayed-equation parity, apart from translating the completion indicator.
    blocks=json.loads((QA/'chinese_math_blocks.json').read_text(encoding='utf-8'));formula_count=0
    pat=re.compile(r'\\begin\{(equation|align)\}.*?\\end\{\1\}|\\\[.*?\\\]',re.S)
    for name,original in blocks.items():
        if not original:continue
        expected=[s.replace(r'i\text{完成}',r'i\text{ completed}').replace(r'\ i\text{完成}',r'\ i\text{ completed}') for s in original]
        current=[m[0] for m in pat.finditer((P/'sections'/name).read_text(encoding='utf-8'))];assert expected==current,name;formula_count+=len(current)
    source_audit_available=(ROOT/'最终整合/核验/整合前冻结基线.json').is_file()
    frozen={}
    if source_audit_available:
        manifest=json.loads((QA/'chinese_source_manifest.json').read_text(encoding='utf-8'));assert all(sha(ROOT/'最终整合/论文'/k)==v for k,v in manifest.items())
        frozen=json.loads((ROOT/'最终整合/核验/整合前冻结基线.json').read_text(encoding='utf-8'))['files'];assert all(sha(ROOT/k)==v for k,v in frozen.items())
    figures=json.loads((QA/'figure_manifest.json').read_text(encoding='utf-8'));assert len(figures)==10
    for item in figures:
        f=P/'figures'/(item['figure']+'.pdf');ft=subprocess.check_output(['pdftotext',str(f),'-']).decode('utf-8');assert not re.search('[\u4e00-\u9fff]',ft),f
    for stale in RENDER.glob('page-*.png'):
        assert stale.resolve().is_relative_to(RENDER.resolve());stale.unlink()
    subprocess.run(['pdftoppm','-r','80','-png',str(pdf),str(RENDER/'page')],check=True,capture_output=True)
    images=sorted(RENDER.glob('page-*.png'));assert len(images)==len(pages)
    for start in range(0,len(images),12):
        group=images[start:start+12];sheet=Image.new('RGB',(855,420*((len(group)+2)//3)),'#E8EEF3');draw=ImageDraw.Draw(sheet)
        for k,path in enumerate(group):
            im=Image.open(path).convert('RGB');im.thumbnail((265,385));x=k%3*285;y=k//3*420;sheet.paste(im,(x+(285-im.width)//2,y+22));draw.text((x+9,y+5),f'Page {start+k+1}',fill='black')
        sheet.save(RENDER/f'contact_{start//12+1}.png')
    # Measure the first-page lower margin after the English keywords.
    bbox=subprocess.check_output(['pdftotext','-f','1','-l','1','-bbox',str(pdf),'-']).decode('utf-8');root=ET.fromstring(bbox);page=next(x for x in root.iter() if x.tag.endswith('page'));bottom=max(float(x.attrib['yMax']) for x in page.iter() if x.tag.endswith('word'));blank=(float(page.attrib['height'])-bottom)*25.4/72
    aux=(P/'main.aux').read_text(encoding='utf-8')
    ai_start=int(re.search(r'\\newlabel\{start:ai\}\{\{[^}]*\}\{(\d+)\}',aux)[1])
    ai_end=int(re.search(r'\\newlabel\{end:ai\}\{\{[^}]*\}\{(\d+)\}',aux)[1])
    ai_pages=ai_end-ai_start+1
    report.update(passed=True,total_pages=len(pages),ai_report_pages=ai_pages,appendix_pages=len(pages)-report['main_pages']-ai_pages,summary_one_page=True,contents_on_second_page=True,english_only_in_paper_and_figures=True,actual_times_new_roman_embedded=True,body_font_pt=12,A4=True,team='SWBMCM2635565',team_headers_checked=len(pages)-1,displayed_math_blocks_preserved=formula_count,chinese_working_copy_unchanged=True if source_audit_available else None,frozen_research_files_unchanged=len(frozen) if source_audit_available else None,vector_figure_groups=10,summary_blank_space_below_keywords_mm=blank,visual_review_pending=True)
    (QA/'final_checks.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
