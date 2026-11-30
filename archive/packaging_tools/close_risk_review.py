from pathlib import Path
import hashlib,json,re,shutil,zipfile

W=Path(r'C:/Users/34712/Desktop/数维杯').resolve()
D=(W/'C题最终交付_SWBMCM2635565_复核更新版').resolve()
R=D/'05_核验记录/风险审阅修订_20261123'
P=D/'02_Overleaf与图件/Overleaf工程'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
run=json.loads((D/'05_核验记录/最终压缩包运行通过.json').read_text(encoding='utf-8'))
compile=json.loads((D/'05_核验记录/Overleaf独立编译.json').read_text(encoding='utf-8'))
assert run['passed'] and run['zip_sha256']==sha(D/'01_正式提交/CSWBMCM2635565fj.zip')
assert compile['passed'] and compile['zip_sha256']==sha(D/'02_Overleaf与图件/CSWBMCM2635565_Overleaf.zip')
assert compile['main_pages']==25 and compile['total_pages']==40 and compile['text_identical']

items=[]
for sub in ['01_正式提交','02_Overleaf与图件','04_AI使用说明']:
    for p in sorted((D/sub).iterdir()):
        if not p.is_file() or p.suffix.lower() not in {'.zip','.pdf'}:continue
        item=dict(path=p.relative_to(D).as_posix(),bytes=p.stat().st_size,sha256=sha(p))
        if p.suffix=='.zip':
            with zipfile.ZipFile(p) as z:
                assert z.testzip() is None
                item.update(zip_entries=len(z.namelist()),crc_passed=True)
                if p.name.endswith('fj.zip'):
                    manifest=json.loads(z.read('FILE_MANIFEST.json'))
                    assert all(hashlib.sha256(z.read(k)).hexdigest()==v for k,v in manifest.items())
                    item['all_manifest_hashes_passed']=True
        items.append(item)
inventory=dict(team='SWBMCM2635565',date='2026-11-23',edition='Reviewed evidence-scope edition',
    files=items,isolated_support_zip_execution=run,standalone_overleaf_compile=compile,
    scientific_models_parameters_and_original_results_changed=False,
    historical_test_reuse_remains_a_limitation=True,
    commitment_status='Official template supplied; signatures must be completed by team members.')
(D/'05_核验记录/最终交付清单.json').write_text(json.dumps(inventory,ensure_ascii=False,indent=2),encoding='utf-8')

def safe(p):
    p=p.resolve();assert p.is_relative_to(D) and p!=D;return p
archive=R/'论文排版核验';archive.mkdir(exist_ok=True)
for name in ['render','build']:
    src=P/'QA'/name
    if src.exists():
        dst=archive/name
        assert not dst.exists()
        shutil.move(str(safe(src)),str(safe(dst)))
for p in list(P.iterdir()):
    if p.stem=='main' and p.suffix in {'.pdf','.aux','.log','.bbl','.blg','.toc','.out'}:
        dst=archive/p.name;assert not dst.exists();shutil.move(str(safe(p)),str(safe(dst)))
for base in [P,D/'03_源代码与运行']:
    for p in list(base.rglob('__pycache__')):
        if p.is_dir():shutil.rmtree(safe(p))

# Separate the superseded layout evidence from current checks.
prior=D/'05_核验记录/论文排版核验'
if prior.exists():
    dst=R/'修订前快照/论文排版核验';assert not dst.exists()
    shutil.move(str(safe(prior)),str(safe(dst)))

old=W/'C题最终交付_SWBMCM2635565'
note='''> 本目录已被“C题最终交付_SWBMCM2635565_复核更新版”替代。旧PDF被外部程序占用，因此保留原文件；请勿从本目录上传论文或编辑包。
>
> 最新入口：[复核更新版交付说明](../C题最终交付_SWBMCM2635565_复核更新版/00_交付说明.md)。

'''
f=old/'00_交付说明.md';s=f.read_text(encoding='utf-8')
if not s.startswith('> 本目录已被'):f.write_text(note+s,encoding='utf-8')
(old/'01_正式提交/请改用复核更新版.txt').write_text('本目录不是最新上传入口。请使用同级目录 C题最终交付_SWBMCM2635565_复核更新版/01_正式提交 中的论文和支撑ZIP。',encoding='utf-8')
# The failed replacement left a temporary new PDF; it is now redundant.
temp=old/'01_正式提交/CSWBMCM2635565.new.pdf'
if temp.exists():
    assert temp.resolve().is_relative_to(old.resolve());temp.unlink()

guide=D/'00_交付说明.md'
for rel in re.findall(r'\]\(([^)]+)\)',guide.read_text(encoding='utf-8')):
    if '://' not in rel:assert (guide.parent/rel).exists(),rel
print(json.dumps(dict(passed=True,root=str(D),files=items),ensure_ascii=False,indent=2))
