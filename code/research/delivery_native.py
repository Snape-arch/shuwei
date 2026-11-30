"""Portable loading/building of the supplied numerical kernels.

AI-assisted packaging: OpenAI Codex, OpenAI, 2026-11-23.
Model: GPT-6.1 Sol (gpt-6.1-sol), confirmed by the team.
Model release date: 2026-09-29 (OpenAI official system card).
Only loading/build paths are handled here; kernel equations are unchanged.
"""
from pathlib import Path
import hashlib, json, os, platform, shutil, subprocess

ROOT=Path(__file__).resolve().parent

def ensure_native(source, destination):
    source=Path(source);destination=Path(destination)
    if destination.is_file() and platform.system()=='Windows':
        expected=json.loads((ROOT/'NATIVE_MANIFEST.json').read_text(encoding='utf-8'))
        key=destination.relative_to(ROOT).as_posix()
        if hashlib.sha256(destination.read_bytes()).hexdigest()!=expected[key]:
            raise RuntimeError(f'Native library checksum mismatch: {key}')
        return destination
    # Prebuilt artifacts are Windows x64 DLLs. Other platforms must compile.
    cc=os.environ.get('CC') or shutil.which('gcc') or shutil.which('clang')
    if not cc:raise RuntimeError('Missing Windows x64 library or C compiler. See README_RUN.md.')
    destination.parent.mkdir(exist_ok=True,parents=True)
    cmd=[cc,'-x','c','-std=c11','-O3','-shared']
    if platform.system()!='Windows':cmd+=['-fPIC']
    elif 'gcc' in Path(cc).name.lower():cmd+=['-static-libgcc']
    cmd += [str(source),'-o',str(destination),'-lm']
    subprocess.run(cmd,check=True)
    return destination
