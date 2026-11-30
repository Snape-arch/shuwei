"""Build the official-class draft in an isolated temporary working folder.

Only source inputs are staged; auxiliary files stay out of the authoring folder.
Font defaults inherited from newtxtext are reset in main.tex, not in the class.
"""
from pathlib import Path
import hashlib,json,shutil,subprocess,tempfile

HERE=Path(__file__).resolve().parent


def main():
    build=HERE/'build';build.mkdir(exist_ok=True)
    stage=Path(tempfile.mkdtemp(prefix='swmcm_q1_latex_'))
    for p in HERE.iterdir():
        if p.is_file() and p.suffix in ['.tex','.cls','.cfg']:
            shutil.copy2(p,stage/p.name)
        elif p.is_dir() and p.name in ['sections','tables','figures']:
            shutil.copytree(p,stage/p.name)
    logs=[]
    try:
        for i in range(3):
            result=subprocess.run(['xelatex','-interaction=nonstopmode','-halt-on-error','-file-line-error','main.tex'],
                cwd=stage,capture_output=True)
            logs.append(result.stdout+result.stderr)
            (build/'compile_console.log').write_bytes(b'\n'.join(logs))
            if result.returncode:
                if (stage/'main.log').exists():shutil.copy2(stage/'main.log',build/'main.log')
                raise RuntimeError(f'XeLaTeX pass {i+1} failed; see build/compile_console.log')
        shutil.copy2(stage/'main.pdf',HERE/'main.pdf')
        for p in stage.glob('main.*'):
            if p.suffix not in ['.tex','.pdf']:shutil.copy2(p,build/p.name)
        pdf=HERE/'main.pdf'
        (build/'build_record.json').write_text(json.dumps(dict(success=True,engine='XeLaTeX / TeX Live 2025',
            passes=3,temporary_ASCII_staging=True,staging_directory=str(stage),
            pdf_sha256=hashlib.sha256(pdf.read_bytes()).hexdigest(),
            official_class_sha256=hashlib.sha256((HERE/'swmcmthesis.cls').read_bytes()).hexdigest()),indent=2),encoding='utf-8')
        print('Compiled main.pdf successfully (3 passes).')
    finally:
        # Staging is a unique tempfile owned by this build; leave it for audit.
        pass


if __name__=='__main__':main()
