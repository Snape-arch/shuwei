import concurrent.futures, hashlib, json, pathlib, urllib.request, urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT / '原始论文'
OUT.mkdir(exist_ok=True)
old = json.loads((ROOT/'github_tree_math_model.json').read_text(encoding='utf-8'))['tree']
new = json.loads((ROOT/'github_tree_chen.json').read_text(encoding='utf-8'))['tree']
names = {'A202011252167.pdf','A20201007807.pdf','B20201008820.pdf','B202010231013.pdf',
         'C20200926755.pdf','C202011211782.pdf','D20201017902.pdf','D202011252151.pdf',
         'A201906014.pdf','B201906725.pdf','C201909752.pdf'}
jobs = []
for x in old:
    if '2-11' in x['path'] and '小美赛' in x['path'] and pathlib.PurePosixPath(x['path']).name in names:
        jobs.append(('HBdingdang/math-model','master',x['path']))
for x in new:
    p=x['path']
    if '数维' in p and (p.endswith('README.md') or '/论文/ASHUWEICUP2541783.pdf' in p or 'Problem A：Active' in p):
        jobs.append(('Chen-Jin-Han/Math-Modeling','main',p))

def fetch(job):
    repo, branch, path = job
    url = f'https://raw.githubusercontent.com/{repo}/{branch}/'+urllib.parse.quote(path)
    name = pathlib.PurePosixPath(path).name
    if name == 'README.md': name='2025_作者说明.md'
    target = OUT/name
    if not target.exists():
        with urllib.request.urlopen(url,timeout=55) as r: target.write_bytes(r.read())
    if target.read_bytes().startswith(b'version https://git-lfs.github.com/spec'):
        url = f'https://media.githubusercontent.com/media/{repo}/{branch}/'+urllib.parse.quote(path)
        with urllib.request.urlopen(url,timeout=55) as r: target.write_bytes(r.read())
    return {'file':name,'repository':repo,'path':path,'url':url,'github_url':f'https://github.com/{repo}/blob/{branch}/'+urllib.parse.quote(path),
            'bytes':target.stat().st_size,'sha256':hashlib.sha256(target.read_bytes()).hexdigest()}

records=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
    for job, future in zip(jobs,[pool.submit(fetch,j) for j in jobs]):
        try:
            record=future.result(); records.append(record); print(record['file'], record['bytes'],flush=True)
        except Exception as e: print('FAILED',job,repr(e),flush=True)
(ROOT/'论文来源清单.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
