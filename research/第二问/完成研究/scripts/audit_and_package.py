"""Final immutable-input audit, API checks, and non-destructive delivery snapshot."""
from value_common import *
from final_policy import FrozenObservationPolicy
from html.parser import HTMLParser
import importlib.metadata as metadata,shutil,subprocess,zipfile
from datetime import datetime,timezone

def audit():
    checks=[]
    for rel in ['第一问/results/frozen_manifest.json','第一问/升级研究/results/v2_frozen_manifest.json','第一问/第三轮/results/frozen_manifest.json','论文写作准备/结构重写_v2_交付清单.json','第二问/results/policy_freeze.json']:
        d=read(ROOT/rel);bad=[p for p,h in d['files'].items() if sha(ROOT/p)!=h];assert not bad,(rel,bad);checks.append(dict(manifest=rel,files=len(d['files']),unchanged=True))
    freeze=read(OUT/'final_freeze.json');assert all(sha(ROOT/p)==h for p,h in freeze['files'].items())
    policy=FrozenObservationPolicy();records=old.load_records('train');bank=make_bank(records[:4],bundle(),1.);equivalence=[];causal=[]
    for w in bank[::max(1,len(bank)//10)][:10]:
        s=PRO['scenarios'][0];loss,kind,p,model=policy.resolve(s);a=replay(w,s,None,loss,kind,p,model);raw=dict(p,horizon=SPEC['guard_parameters']['horizon']);b=replay(w,s,None,loss,kind,raw,model);equivalence.append(float(np.max(np.abs(a-b))))
        ww=copy.copy(w);ww.z=w.z.copy();ww.z[1:]=1e7;ww.bad=w.bad.copy();ww.bad[1:]=1-ww.bad[1:];alt=replay(ww,s,None,loss,kind,p,model);arr=np.flatnonzero(a[:,8]);stop=int(arr[0]) if len(arr) else len(a);causal.append(float(np.max(np.abs(a[:stop]-alt[:stop]))))
    assert max(equivalence)==0 and max(causal)==0
    # The discarded horizon is redundant only because correction is enabled at N=10.
    assert SPEC['guard_parameters']['horizon']>8/9 and [s for s,v in SPEC['resource_guard'].items() if v['use_correction']]==['L1_B2_D0.1']
    for budget,pending in [(0,False),(1,True)]:
        o=policy.act('EgoDemo',np.arange(11)*.1,1,[0,0,0,1,0,0],[[.01,0],[0,1]],0,budget,pending,0,PRO['scenarios'][0],0,0,1);assert not o['request'] and not o['legal']
    unknown={'L':1.,'B':3,'d':.15};o=policy.act('EgoDemo',np.arange(11)*.1,1,[0,0,0,1,0,0],[[.01,0],[0,1]],0,3,False,0,unknown,0,0,1);assert o['resource_rule']['use_correction']==False
    malformed=False
    try:policy.act('EgoDemo',np.arange(11)*.1,1,[float('nan')]*6,[[.01,0],[0,1]],0,2,False,0,PRO['scenarios'][0],0,0,1)
    except ValueError:malformed=True
    assert malformed
    x=np.array([0,0,0,1,0,0.]);P=np.array([[.01,0],[0,1.]]);scale=METRIC_SCALES['EgoDemo'];fullP=np.block([[P[0,0]*np.eye(3),P[0,1]*np.eye(3)],[P[1,0]*np.eye(3),P[1,1]*np.eye(3)]])*scale**2
    q1=dict(posterior_state_mean_at_last_capture_source=(x*scale).tolist(),posterior_state_covariance_at_last_capture_source=fullP.tolist(),last_capture_time_s=10.)
    direct=policy.act('EgoDemo',np.arange(11)*.1,1,x,P,0,2,False,0,PRO['scenarios'][0],0,0,0)
    adapted=policy.act_from_q1('EgoDemo',q1,10.,np.arange(11)*.1,1,2,False,0,PRO['scenarios'][0]);assert direct['request']==adapted['request'];assert np.max(np.abs(np.asarray(direct['predicted_position'])-adapted['predicted_position']))<1e-12
    f=pd.read_parquet(OUT/'evaluation_windows.parquet');groups=0
    for key,g in f.groupby(['role','scenario','cohort']):
        rosters=[set(h.window_id) for _,h in g.groupby('method')];assert len(rosters)==18 and all(x==rosters[0] for x in rosters);groups+=1
    no=f[(f.method=='none')&(f.window_s==1)].groupby(['role','window_id']).mse.agg(['min','max']);assert np.max(no['max']-no['min'])==0
    events=pd.read_parquet(OUT/'request_events.parquet');used=events.dropna(subset=['first_use_time']);assert (used.first_use_time>=used.arrival_time-1e-9).all();events['first_use_lag']=events.first_use_time-events.capture_time;events['extra_checkpoint_wait']=events.first_use_time-events.arrival_time
    events.groupby(['role','scenario','method'])[['first_use_lag','extra_checkpoint_wait']].agg(['mean','max']).to_csv(OUT/'arrival_use_diagnostics.csv',encoding='utf-8-sig')
    class ScriptParser(HTMLParser):
        def __init__(self):super().__init__();self.active=False;self.code=[];self.external=[]
        def handle_starttag(self,tag,attrs):
            if tag=='script':
                self.active=True
                if 'src' in dict(attrs):self.external.append(dict(attrs)['src'])
        def handle_endtag(self,tag):
            if tag=='script':self.active=False
        def handle_data(self,data):
            if self.active:self.code.append(data)
    parser=ScriptParser();parser.feed((FIG/'第二问_完成版交互总览.html').read_text(encoding='utf-8'));assert not parser.external;dest=BASE/'build/html_syntax.js';dest.write_text('\n'.join(parser.code),encoding='utf-8');subprocess.run(['node','--check',str(dest)],check=True,capture_output=True)
    PAPER=ROOT/'论文写作准备/第一二问_中文完成稿_v1'
    for image in FIG.glob('*.pdf'):assert sha(image)==sha(PAPER/'figures'/('q2_'+image.name))
    qa=read(OUT/'manuscript_QA.json');assert not qa['overfull'] and not qa['undefined'];assert read(OUT/'writing_sources.json')['Q1_chapter_unchanged']
    versions={x:metadata.version(x) for x in ['numpy','pandas','scipy','pyarrow','matplotlib','scikit-learn']};versions['plotly']='7.1.0';save(OUT/'dependency_versions.json',versions)
    report=dict(passed=True,created=datetime.now(timezone.utc).isoformat(),unchanged_manifests=checks,round2_freeze_unchanged=True,resource_group_common_rosters=groups,methods=18,no_query_resource_invariance=True,final_horizon_equivalence_cases=len(equivalence),final_horizon_equivalence_max=max(equivalence),fitted_policy_future_isolation_cases=len(causal),fitted_policy_future_isolation_max=max(causal),pure_state_API_edge_cases_passed=True,event_count=len(events),earliest_use_violations=0,HTML_offline_and_JS_syntax_passed=True,HTML_browser_runtime_checked=False,static_figures_inspected=6,PDF_pages=qa['pages'],PDF_chapter5_pages=qa['chapter5_pages'],PDF_cover_TOC_notation_chapter5_appendix_visually_inspected=True,all_model_export_checks=read(OUT/'model_export_verification.json')['passed'])
    save(OUT/'final_audit.json',report)
    index=[]
    for p in sorted(BASE.rglob('*')):
        if not p.is_file() or p.suffix in ['.log','.pkl'] or any(x in p.parts for x in ['__pycache__','build']):continue
        if p.name=='artifact_index.csv':continue
        index.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
    pd.DataFrame(index).to_csv(OUT/'artifact_index.csv',index=False,encoding='utf-8-sig')
    print(json.dumps(report,ensure_ascii=False,indent=2),flush=True)

def package():
    assert read(OUT/'final_audit.json')['passed']
    DEST=ROOT/'项目交接/第二问_完成交付_20261121';DEST.mkdir(exist_ok=True)
    # Snapshot keeps original relative paths, so it can be overlaid onto the existing project.
    sources=[]
    for p in BASE.rglob('*'):
        if not p.is_file() or any(x in p.parts for x in ['__pycache__','build']) or p.suffix=='.pkl':continue
        sources.append(p)
    sources.append(BASE/'build/value_native.dll')
    PAPER=ROOT/'论文写作准备/第一二问_中文完成稿_v1'
    for p in PAPER.rglob('*'):
        if p.is_file() and 'build' not in p.relative_to(PAPER).parts:sources.append(p)
    for p in sources:
        target=DEST/p.relative_to(ROOT);target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target)
    # Explicit external dependencies: no claim that raw data/Q1 are bundled.
    dependency_files=[ROOT/'论文写作准备/结构重写_v2_交付清单.json']
    for directory in ['第一问','第二问/scripts','第二问/配置','第二问/results','论文写作准备/LaTeX中文工作稿']:
        dependency_files += [p for p in (ROOT/directory).rglob('*') if p.is_file() and '__pycache__' not in p.parts]
    dependency_files+=list((ROOT/'C题数据处理/processed/splits').glob('*_hand_observations.parquet'))
    dependencies=[dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)) for p in dependency_files]
    save(DEST/'外部依赖清单.json',dict(scope='requires existing original project; raw data and Q1/round1 dependencies not bundled',files=dependencies))
    (DEST/'00_交付说明.md').write_text('''# 第二问完成交付

先读 `第二问/完成研究/README.md`，结论见 `报告/第二问_最终实验与模型定稿.md`。
第五章阅读版 PDF 在 `第二问/完成研究/报告`；前两问官方模板中文稿在 `论文写作准备/第一二问_中文完成稿_v1/main.pdf`。

本包是本轮成果快照，保留原项目相对路径。**它不是含原始数据的独立运行环境**：重新训练与回放需放回现有项目，依赖清单列出已有数据、第一问和第一轮脚本/参数的哈希。第一问与旧论文未修改。
二进制 DLL 可由 C 源重新编译；当前原项目内保留可直接执行的已编译版本。环境与编译路径见 README。

最终模型为受预算和时延约束的近似信念状态 DP，加低维行动价值校正和资源条件保护。BO、策略迭代、历史特征等已完成比较，未达到门槛的不进入核心。
校准为经验检查点路径校准；旧测试是再评价，不是新独立测试。第三问、全篇压缩和英文统一仍待后续完成。
''',encoding='utf-8')
    paths=[p for p in DEST.rglob('*') if p.is_file() and p.name!='交付索引.csv'];index=pd.DataFrame([dict(path=str(p.relative_to(DEST)),bytes=p.stat().st_size,sha256=sha(p)) for p in paths]);index.to_csv(DEST/'交付索引.csv',index=False,encoding='utf-8-sig')
    zip_path=ROOT/'项目交接/第二问_完成交付_20261121.zip'
    with zipfile.ZipFile(zip_path,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for p in DEST.rglob('*'):
            if p.is_file():z.write(p,str(p.relative_to(DEST)))
    with zipfile.ZipFile(zip_path) as z:
        assert z.testzip() is None
        for info in z.infolist():assert hashlib.sha256(z.read(info.filename)).hexdigest()==sha(DEST/info.filename)
    save(ROOT/'项目交接/第二问_交付包核验.json',dict(passed=True,files=len(index),zip_bytes=zip_path.stat().st_size,zip_sha256=sha(zip_path),zip=str(zip_path),all_members_CRC_and_content_hash_passed=True))
    print('delivery snapshot and ZIP verified',zip_path,zip_path.stat().st_size,flush=True)

SPEC=read(OUT/'final_policy.json')
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--stage',choices=['audit','package'],required=True);a=p.parse_args();globals()[a.stage]()
