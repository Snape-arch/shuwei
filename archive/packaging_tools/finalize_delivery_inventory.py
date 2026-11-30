from pathlib import Path
import hashlib
import json
import shutil
import zipfile

workspace = Path(r'C:/Users/34712/Desktop/数维杯').resolve()
root = (workspace / 'C题最终交付_SWBMCM2635565').resolve()
assert root.is_dir() and root.parent == workspace
audit = root / '05_核验记录'
paper = root / '02_Overleaf与图件' / 'Overleaf工程'
qa_archive = audit / '论文排版核验'
qa_archive.mkdir(exist_ok=True)

def safe(path):
    resolved = path.resolve()
    assert resolved.is_relative_to(root) and resolved != root
    return resolved

for name in ['build', 'render']:
    src = paper / 'QA' / name
    dst = qa_archive / name
    if src.exists() and not dst.exists():
        shutil.move(str(safe(src)), str(safe(dst)))
for p in list(paper.iterdir()):
    if p.name.startswith('AI_Report_Standalone.') or (
        p.stem == 'main' and p.suffix in {'.aux', '.log', '.bbl', '.blg', '.toc', '.out', '.pdf'}
    ):
        dst = qa_archive / p.name
        if not dst.exists():
            shutil.move(str(safe(p)), str(safe(dst)))
for base in [paper, root / '03_源代码与运行']:
    for p in list(base.rglob('__pycache__')):
        if p.is_dir():
            shutil.rmtree(safe(p))

runtime = json.loads((audit / '最终压缩包运行通过.json').read_text(encoding='utf-8'))
compile_check = json.loads((audit / 'Overleaf独立编译.json').read_text(encoding='utf-8'))
assert runtime['passed'] and runtime['figures_rebuilt']
assert compile_check['passed'] and compile_check['text_identical']

files = []
for subdir in ['01_正式提交', '02_Overleaf与图件', '04_AI使用说明']:
    for p in sorted((root / subdir).iterdir()):
        if not p.is_file() or p.suffix.lower() not in {'.zip', '.pdf'}:
            continue
        item = dict(path=p.relative_to(root).as_posix(), bytes=p.stat().st_size,
                    sha256=hashlib.sha256(p.read_bytes()).hexdigest())
        if p.suffix.lower() == '.zip':
            with zipfile.ZipFile(p) as z:
                assert z.testzip() is None, p
                item['zip_entries'] = len(z.namelist())
                item['crc_passed'] = True
        files.append(item)
assert next(i for i in files if i['path'].endswith('fj.zip'))['bytes'] < 20_000_000
assert next(i for i in files if i['path'].endswith('_Overleaf.zip'))['sha256'] == compile_check['zip_sha256']
inventory = dict(team='SWBMCM2635565', date='2026-11-23', files=files,
                 isolated_support_zip_execution=runtime,
                 standalone_overleaf_compile=compile_check,
                 commitment_status='Official template supplied; signatures must be completed by team members.')
(audit / '最终交付清单.json').write_text(json.dumps(inventory, ensure_ascii=False, indent=2), encoding='utf-8')

entry = workspace / '开始这里.md'
old = entry.read_text(encoding='utf-8')
if not old.startswith('# 最终提交入口'):
    intro = '''# 最终提交入口：SWBMCM2635565

更新：2026-11-23。最终交付已单独整理至新目录，提交请使用以下入口。

- [最终交付说明](C题最终交付_SWBMCM2635565/00_交付说明.md)
- [最终论文PDF](C题最终交付_SWBMCM2635565/01_正式提交/CSWBMCM2635565.pdf)：正文25页＋AI报告2页＋附录11页。
- [可运行支撑材料](C题最终交付_SWBMCM2635565/01_正式提交/CSWBMCM2635565fj.zip)：18.52 MB，已在全新虚拟环境、全新解压目录中完整运行通过。
- [最终Overleaf编辑包](C题最终交付_SWBMCM2635565/02_Overleaf与图件/CSWBMCM2635565_Overleaf.zip)：XeLaTeX，主文件main.tex，已独立编译核验。
- [运行说明](C题最终交付_SWBMCM2635565/03_源代码与运行/README_RUN.md)与[最终核验清单](C题最终交付_SWBMCM2635565/05_核验记录/最终交付清单.json)。

承诺书官方模板在新目录的“06_官方要求与承诺书”，由队员填写签署后单独上传。

---

以下为历史入口，保留供研究过程追溯；其中“当前”“最终”等表述仅对应当时版本。

'''
    entry.write_text(intro + old, encoding='utf-8')
print(json.dumps({'passed': True, 'files': files}, ensure_ascii=False, indent=2))
