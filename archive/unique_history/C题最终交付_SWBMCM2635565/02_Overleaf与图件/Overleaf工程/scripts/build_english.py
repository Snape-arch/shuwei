# AI-assisted: OpenAI Codex / GPT-6.1 Sol (gpt-6.1-sol), OpenAI.
# Model release date: 2026-09-29; source: https://deploymentsafety.openai.com/gpt-6-1-sol
# Documented use: 2026-11-20--2026-11-23.
from pathlib import Path
import subprocess,shutil,json,re
P=Path(__file__).resolve().parents[1];BUILD=P/'QA/build';BUILD.mkdir(parents=True,exist_ok=True)
def main():
    for i,cmd in enumerate([['xelatex','-interaction=nonstopmode','-halt-on-error','-file-line-error','main.tex'],['bibtex','main']]+[['xelatex','-interaction=nonstopmode','-halt-on-error','-file-line-error','main.tex']]*2):
        r=subprocess.run(cmd,cwd=P,capture_output=True);(BUILD/f'pass{i+1}.log').write_bytes(r.stdout+r.stderr)
        if r.returncode:raise RuntimeError(r.stdout.decode('utf-8',errors='replace')[-2300:])
    log=(P/'main.log').read_text(encoding='utf-8',errors='replace');issues=[s for s in log.splitlines() if any(x in s for x in ['Overfull','Missing character','undefined','multiply defined'])]
    aux=(P/'main.aux').read_text(encoding='utf-8');n=int(re.search(r'\\newlabel\{end:main\}\{\{[^}]*\}\{(\d+)\}',aux)[1])
    report=dict(compiled=True,main_pages=n,issues=issues);(P/'QA/build_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
