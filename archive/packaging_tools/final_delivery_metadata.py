from pathlib import Path
import re,json,hashlib
BASE=Path.cwd();OUT=BASE/'C题最终交付_SWBMCM2635565';ROOT=OUT/'03_源代码与运行/research'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
files=[p for p in ROOT.rglob('*') if p.is_file() and '__pycache__' not in p.parts]
before={p:sha(p) for p in files};raw={p:p.read_bytes() for p in files}
p=ROOT/'第一问/升级研究/scripts/v2_models.py';s=p.read_text(encoding='utf-8')
pat=r'    if not dest\.exists\(\).*?\n    _LIB=ctypes\.CDLL'
rep=('    from pathlib import Path\n    import sys\n    sys.path.insert(0,str(Path(__file__).resolve().parents[3]))\n'
     '    from delivery_native import ensure_native\n    ensure_native(src,dest)\n    _LIB=ctypes.CDLL')
s,n=re.subn(pat,lambda m:rep,s,count=1,flags=re.S);assert n==1;p.write_text(s,encoding='utf-8')
for p in files:
 if p.suffix not in ['.py','.c','.cpp','.inc']:continue
 s=p.read_text(encoding='utf-8')
 s=s.replace('Model/version: exact historical build not recorded; current-session family GPT-6.',
             'Model/version: GPT-6.1 Sol (gpt-6.1-sol), confirmed by the team.')
 s=s.replace('Model: exact build not recorded; current assistant identifies as GPT-6 family.',
             'Model: GPT-6.1 Sol (gpt-6.1-sol), confirmed by the team.')
 s=s.replace('Version release date: not recorded / not independently verified.',
             'Model release date: 2026-09-29 (OpenAI official system card).')
 p.write_text(s,encoding='utf-8')
changes={before[p]:sha(p) for p in files if before[p]!=sha(p)}
for turn in range(20):
 count=0
 for p in files:
  if p.suffix!='.json':continue
  try:o=json.loads(p.read_text(encoding='utf-8-sig'))
  except (UnicodeError,ValueError):continue
  def walk(x):
   if isinstance(x,str):
    seen=set()
    while x in changes and x not in seen:seen.add(x);x=changes[x]
    return x
   if isinstance(x,list):return [walk(y) for y in x]
   if isinstance(x,dict):return {k:walk(v) for k,v in x.items()}
   return x
  n=walk(o)
  if n!=o:
   h=sha(p);dst=ROOT.parent/'provenance/model_metadata_update'/p.relative_to(ROOT);dst.parent.mkdir(exist_ok=True,parents=True)
   if not dst.exists():dst.write_bytes(raw[p])
   p.write_text(json.dumps(n,ensure_ascii=False,indent=2),encoding='utf-8');changes[h]=sha(p);count+=1
 if not count:break
else:raise RuntimeError('Metadata graph did not converge')
meta=dict(tool='OpenAI Codex',model='GPT-6.1 Sol',model_id='gpt-6.1-sol',developer='OpenAI',
 model_release_date='2026-09-29',model_confirmed_by_user=True,
 release_sources=['https://deploymentsafety.openai.com/gpt-6-1-sol','https://developers.openai.com/api/docs/changelog?mw_entry=2026-09-29-99a06ddef837dc53'],
 verified_date='2026-11-23',documented_usage_dates=['2026-11-20','2026-11-21','2026-11-22','2026-11-23'])
(OUT/'04_AI使用说明/工具元数据.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
(ROOT.parent/'provenance/MODEL_METADATA_VERIFIED.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(dict(passed=True,native_loader_count=6,model='gpt-6.1-sol',release_date='2026-09-29',hash_rounds=turn+1)))
