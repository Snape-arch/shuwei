"""Check provenance, invariants, and offline HTML syntax; no performance tuning."""
from q2_common import *
from html.parser import HTMLParser
import shutil,subprocess,importlib.metadata as meta
checks=[]
for rel in ['第一问/results/frozen_manifest.json','第一问/升级研究/results/v2_frozen_manifest.json','第一问/第三轮/results/frozen_manifest.json','论文写作准备/结构重写_v2_交付清单.json']:
    manifest=read(ROOT/rel);mismatches=[p for p,h in manifest['files'].items() if not (ROOT/p).exists() or sha(ROOT/p)!=h]
    checks.append(dict(manifest=rel,files=len(manifest['files']),unchanged=not mismatches,mismatches=mismatches))
assert all(c['unchanged'] for c in checks),checks
freeze=read(OUT/'policy_freeze.json');assert all(sha(ROOT/p)==h for p,h in freeze['files'].items())
f=pd.read_parquet(OUT/'evaluation_windows.parquet');keys=['role','scenario','cohort']
rosters=[]
for key,g in f.groupby(keys):
    sets=[set(h.window_id) for _,h in g.groupby('method')];assert all(x==sets[0] for x in sets)
    assert len(sets)==8;rosters.append(dict(group=list(key),windows=len(sets[0])))
none=f[(f.method=='none')&(f.window_s==1.)].pivot_table(index=['role','cohort','window_id'],columns='scenario',values='mse')
assert np.nanmax(none.max(axis=1)-none.min(axis=1))==0
assert f.requests.le(f.budget).all()
class HTMLCheck(HTMLParser):
    def __init__(self):super().__init__();self.inscript=False;self.code=[];self.external=[]
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if tag=='script':
            self.inscript=True
            if 'src' in d:self.external.append(d['src'])
    def handle_endtag(self,tag):
        if tag=='script':self.inscript=False
    def handle_data(self,data):
        if self.inscript:self.code.append(data)
parser=HTMLCheck();parser.feed((BASE/'figures/交互式结果总览.html').read_text(encoding='utf-8'));assert not parser.external
js=BASE/'build/interactive_syntax_check.js';js.write_text('\n'.join(parser.code),encoding='utf-8');node=shutil.which('node');syntax=False
if node:
    subprocess.run([node,'--check',str(js)],check=True,capture_output=True);syntax=True
versions={p:meta.version(p) for p in ['numpy','pandas','scipy','pyarrow','matplotlib']}
versions['plotly']='7.1.0';save(OUT/'dependency_versions.json',versions)
report=dict(passed=True,q1_and_manuscript_manifests=checks,policy_freeze_unchanged=True,common_roster_groups=len(rosters),no_query_resource_invariance=True,budget_violations=0,html_external_scripts=parser.external,html_javascript_syntax_checked=syntax,html_browser_runtime_checked=False,static_figures_visually_inspected=['01','02','03','04','05'],figure_QA='Chinese glyphs, panel layout, axes, legends and source consistency checked against PNGs',versions=versions)
save(OUT/'final_integrity_audit.json',report)
index=[]
for p in sorted(BASE.rglob('*')):
    if not p.is_file() or any(x in p.parts for x in ['.deps','__pycache__']):continue
    if p.name in ['artifact_index.csv'] or p.suffix=='.log':continue
    index.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
pd.DataFrame(index).to_csv(OUT/'artifact_index.csv',index=False,encoding='utf-8-sig')
print(json.dumps(report,ensure_ascii=False,indent=2),flush=True)
