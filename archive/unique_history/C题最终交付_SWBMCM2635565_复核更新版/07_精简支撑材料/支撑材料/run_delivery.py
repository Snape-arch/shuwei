# AI-assisted packaging: OpenAI Codex / GPT-6.1 Sol (gpt-6.1-sol), OpenAI.
# Model release: 2026-09-29. Reorganization only; numerical source unchanged.
from pathlib import Path
import subprocess,sys
if __name__=='__main__':
    root=Path(__file__).resolve().parent
    entry=root/'03_可运行程序/run_delivery.py'
    args=sys.argv[1:]
    if '--output' not in args:args+=['--output',str(root/'generated')]
    raise SystemExit(subprocess.call([sys.executable,'-X','utf8',str(entry),*args],cwd=entry.parent))
