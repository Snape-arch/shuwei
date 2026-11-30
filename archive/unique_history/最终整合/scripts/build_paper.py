from pathlib import Path
import subprocess,shutil,json,hashlib
ROOT=Path(__file__).resolve().parents[2];PAPER=ROOT/'最终整合/论文';BUILD=PAPER/'build';BUILD.mkdir(exist_ok=True)
def main():
    stage=ROOT/'tmp/integrated_latex_stage';stage.mkdir(parents=True,exist_ok=True)
    for p in PAPER.iterdir():
        if p.is_file() and p.suffix in ['.tex','.bib','.cls','.cfg']:shutil.copy2(p,stage/p.name)
        elif p.is_dir() and p.name in ['sections','figures','tables']:shutil.copytree(p,stage/p.name,dirs_exist_ok=True)
    steps=[['xelatex','-interaction=nonstopmode','-halt-on-error','-file-line-error','main.tex'],['bibtex','main']]+[['xelatex','-interaction=nonstopmode','-halt-on-error','-file-line-error','main.tex']]*2
    for i,cmd in enumerate(steps):
        r=subprocess.run(cmd,cwd=stage,capture_output=True);(BUILD/f'pass{i+1}.log').write_bytes(r.stdout+r.stderr)
        if r.returncode:raise RuntimeError(f'build pass {i+1} failed: '+r.stdout.decode('utf-8',errors='replace')[-2500:])
    shutil.copy2(stage/'main.pdf',PAPER/'中文版总稿.pdf')
    for name in ['main.log','main.aux','main.toc','main.bbl']:shutil.copy2(stage/name,BUILD/name)
    (BUILD/'build_record.json').write_text(json.dumps(dict(passed=True,engine='XeLaTeX',passes=3,bibliography='BibTeX unsrt; citation order',class_sha256=hashlib.sha256((PAPER/'swmcmthesis.cls').read_bytes()).hexdigest(),pdf_sha256=hashlib.sha256((PAPER/'中文版总稿.pdf').read_bytes()).hexdigest()),indent=2),encoding='utf-8');print('PAPER BUILT',flush=True)
if __name__=='__main__':main()
