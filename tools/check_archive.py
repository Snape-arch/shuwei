"""Check the data-free archive without installing numerical dependencies.

AI-assisted archive tooling: OpenAI Codex, 2026-11-30.
This validates files and syntax; it does not rerun the scientific experiments.
"""
from pathlib import Path
import ast
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]


def main():
    manifest = json.loads((ROOT / 'ARCHIVE_MANIFEST.json').read_text(encoding='utf-8'))
    for name, digest in manifest.items():
        p = ROOT / name
        assert p.is_file(), f'Missing archive file: {name}'
        assert hashlib.sha256(p.read_bytes()).hexdigest() == digest, f'Changed archive file: {name}'
    sources = list((ROOT / 'code').rglob('*.py'))
    for p in sources:
        ast.parse(p.read_text(encoding='utf-8-sig'), filename=str(p))
    forbidden = []
    for p in ROOT.rglob('*'):
        if not p.is_file() or '.git' in p.parts:
            continue
        if p.name.endswith('_hand_observations.parquet') or p.name.startswith('prefix_units_') and p.suffix == '.parquet':
            forbidden.append(p.relative_to(ROOT).as_posix())
        if p.name.lower().endswith('cns.pdf'):
            forbidden.append(p.relative_to(ROOT).as_posix())
    assert not forbidden, f'Excluded source data/private files found: {forbidden}'
    print(json.dumps({'passed': True, 'hashed_files': len(manifest), 'python_sources_parsed': len(sources),
                      'raw_datasets_included': False, 'full_experiments_rerun': False}, ensure_ascii=False))


if __name__ == '__main__':
    main()
