"""Run dependent stages sequentially and fail immediately on errors."""
from pathlib import Path
import subprocess,sys

scripts=Path(__file__).resolve().parent
root=scripts.parents[1]
steps=['inspect_package.py','extract_raw.py']
if '--full-integrity' in sys.argv or not (scripts.parent/'integrity.json').exists():
    steps.append('audit_archives.py')
steps+=['prepare_data.py','verify_data.py','observe_and_report.py']
for step in steps:
    print('RUN',step,flush=True)
    subprocess.run([sys.executable,str(scripts/step)],cwd=root,check=True)
print('All selected stages completed.')
