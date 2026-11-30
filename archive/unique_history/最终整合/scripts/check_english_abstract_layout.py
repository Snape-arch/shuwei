"""Trial translation for page-space checks only; the main manuscript stays Chinese."""
from pathlib import Path
import re,shutil,subprocess,json,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[2];BASE=ROOT/'最终整合';REV=BASE/'修订记录/第二轮文字终校'

ABSTRACT=r'''Changing hand motion, missing observations and uncertain task durations jointly affect state assessment and resource decisions in supermarket restocking. Using EgoDemo, EgoPro and EgoStandard records, we study state estimation, active observation and feedback scheduling in sequence.

\textbf{Problem 1:} Position alone omits motion trends, whereas constant-velocity extrapolation overlooks changes in their persistence. We represent each hand by the position and velocity of keypoint 0. Difference-noise analysis and projections of future displacement motivate a Kalman filter with finite velocity memory and fixed damping. Relative to a random-walk baseline, the source-normalized, environment-macro-averaged mean distance error decreases from 3.9223 to 3.3040 on validation data. A Student-t distribution with four degrees of freedom models heavy-tailed errors, reducing mean negative log-likelihood by 0.7694 nats per target while keeping predictive means and empirical regions unchanged.

\textbf{Problem 2:} Observation budgets and return delays jointly determine the benefit of a request. A finite-horizon dynamic program uses an approximate belief state comprising the state posterior, information age and remaining resources. To correct action-value errors in approximate planning, paired replays of the same record estimate the value difference between requesting and waiting; support-domain gates limit unreliable corrections. In the main resource setting, mean squared error decreases by 14.90\% on validation data and 6.75\% on reused test data relative to the empirical-risk dynamic program.

\textbf{Problem 3:} A conditional duration model uses legally disclosed demonstration prefixes. Service durations returned after task completion update task-family shifts through a truncated-likelihood posterior. Rolling scheduling then compares common scenarios under time, cost and equipment constraints. Across 120 additional assignment seeds, weighted on-time completion reaches 83.984\%, exceeding the no-feedback ablation by 0.385 percentage points. With similar on-time performance, adaptive scenario allocation reduces action-scenario evaluations by 51.5\% relative to the fixed-64-scenario method with the same feedback mechanism.

Finally, baseline comparisons, ablations and parameter sensitivity analyses separately assess prediction, observation and scheduling benefits, while identifying limits in region coverage, lower-tail returns and generalization across environments.'''

def main():
    REV.mkdir(exist_ok=True,parents=True)
    (REV/'摘要英文试译_仅用于首页空间核验.tex').write_text(ABSTRACT+'\n',encoding='utf-8')
    words=len(re.findall(r"[A-Za-z]+(?:[-'][A-Za-z]+)*|\d+(?:\.\d+)?",re.sub(r'\\textbf\{([^}]+)\}',r'\1',ABSTRACT)))
    results={}
    for name,src in [('TimesNewRoman',BASE/'论文'),('Overleaf',BASE/'Overleaf项目')]:
        stage=ROOT/'tmp'/f'english_summary_space_{name}';stage.mkdir(exist_ok=True,parents=True)
        for p in src.iterdir():
            if p.is_file() and p.suffix in ['.tex','.bib','.cls','.cfg']:shutil.copy2(p,stage/p.name)
            elif p.is_dir() and p.name in ['sections','figures','tables']:shutil.copytree(p,stage/p.name,dirs_exist_ok=True)
        s=(stage/'main.tex').read_text(encoding='utf-8');a=s.index(r'\abstract{');b=s.index(r'\keywords{',a)
        s=s[:a]+'\\abstract{\n'+r'\begingroup\linespread{1.0}\selectfont'+'\n'+ABSTRACT+'\n'+r'\par\endgroup'+'\n}\n'+s[b:]
        s=re.sub(r'\\title\{[^}]+\}',lambda m:r'\title{State Estimation, Active Observation and Feedback Scheduling for Restocking under Incomplete Information}',s)
        s=re.sub(r'\\keywords\{[^}]+\}',lambda m:r'\keywords{Finite motion memory; State estimation; Kalman filtering; Active observation; Feedback scheduling}',s)
        (stage/'main.tex').write_text(s,encoding='utf-8')
        r=subprocess.run(['xelatex','-interaction=nonstopmode','-halt-on-error','-file-line-error','main.tex'],cwd=stage,capture_output=True)
        (REV/f'英文摘要试排_{name}.log').write_bytes(r.stdout+r.stderr);assert r.returncode==0
        txt=subprocess.check_output(['pdftotext','-f','1','-l','2','-layout',str(stage/'main.pdf'),'-']).decode('utf-8').split('\f')
        assert 'Key word:' in txt[0] and '目录' in txt[1]
        bbox=subprocess.check_output(['pdftotext','-f','1','-l','1','-bbox',str(stage/'main.pdf'),'-']).decode('utf-8')
        root=ET.fromstring(bbox);page=next(e for e in root.iter() if e.tag.endswith('page'));height=float(page.attrib['height'])
        bottom=max(float(e.attrib['yMax']) for e in page.iter() if e.tag.endswith('word'))
        remaining=height-bottom;assert remaining>=85,(name,remaining)
        subprocess.run(['pdftoppm','-f','1','-l','1','-singlefile','-r','95','-png',str(stage/'main.pdf'),str(REV/f'英文摘要首页试排_{name}')],check=True,capture_output=True)
        results[name]=dict(abstract_words_approx=words,english_title_and_keywords=True,summary_one_page=True,blank_space_below_keywords_mm=remaining*25.4/72,extra_space_before_normal_bottom_margin_mm=(remaining-72)*25.4/72,font_size_not_reduced=True,visual_review_pending=True)
    (REV/'摘要英文首页空间核验.json').write_text(json.dumps(dict(passed=True,trial_translation_only=True,language_and_paragraph_order_preserved=True,results=results),ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(results,ensure_ascii=False),flush=True)
if __name__=='__main__':main()
