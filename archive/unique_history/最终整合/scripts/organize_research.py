from pathlib import Path
import json,hashlib,shutil,csv,sys,subprocess,os
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'最终整合';CODE=OUT/'代码与模型'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def roots():return [ROOT/n for n in ['第一问','第二问','第三问','论文写作准备','C题数据处理/scripts','C题数据处理/metadata','C题数据处理/audit','C题数据处理/processed','备赛研究','项目交接']]
def list_files():
    files=[]
    for r in roots():
        for p in r.rglob('*'):
            if not p.is_file() or any(x in p.parts for x in ['__pycache__','.git','vendor','.deps']):continue
            if p.suffix=='.zip' or p.name.endswith('_banks.pkl'):continue
            if r.name=='备赛研究' and p.suffix not in ['.md','.json','.csv','.bib','.txt']:continue
            if any('QA' in x or '版面核查' in x for x in p.parts) and p.suffix=='.png' and 'contact' not in p.name:continue
            files.append(p)
    official=ROOT/'2026年第十二届数维杯全国大学生数学建模挑战赛（秋季赛）赛题'
    files += [p for p in official.rglob('*') if p.is_file() and ('C题' in p.parts or '格式规范' in p.name or '提交流程' in p.name)]
    files += [p for p in ROOT.iterdir() if p.is_file() and p.suffix in ['.md','.csv','.json']]
    return sorted(set(files))
def category(p):
    if 'scripts' in p.parts or p.suffix in ['.py','.c','.cpp','.h','.inc']:return '自编代码'
    if p.suffix in ['.tex','.bib','.cls','.cfg','.pdf'] and '论文写作准备' in p.parts:return '论文与模板'
    if 'results' in p.parts or 'audit' in p.parts:return '实验记录与结果'
    if 'processed' in p.parts:return '派生数据'
    return '说明与资料'
def main():
    CODE.mkdir(exist_ok=True);files=list_files();rows=[]
    for p in files:rows.append(dict(path=p.relative_to(ROOT).as_posix(),category=category(p),bytes=p.stat().st_size,sha256=sha(p)))
    with (OUT/'研究导航/全资料索引.csv').open('w',encoding='utf-8-sig',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=['path','category','bytes','sha256']);w.writeheader();w.writerows(rows)
    code=[]
    for p in files:
        rel=p.relative_to(ROOT);numeric=rel.parts[0] in ['第一问','第二问','第三问'];include=False
        if numeric:
            include=p.suffix in ['.py','.c','.cpp','.h','.inc','.dll','.json','.yaml','.yml','.toml']
            include |= p.suffix=='.pkl' and p.stat().st_size<2_000_000
            include |= p.name.startswith('prefix_units_') and p.suffix=='.parquet'
            include |= p.suffix=='.csv' and p.stat().st_size<500_000
        if str(rel).startswith('C题数据处理'):
            include='scripts' in rel.parts or 'metadata' in rel.parts or 'audit' in rel.parts or p.name=='record_index_generated.csv'
        if p.suffix in ['.py','.cpp','.c','.h','.inc','.ps1']:include=True
        if include:code.append(p)
    baseline=json.loads((OUT/'核验/整合前冻结基线.json').read_text(encoding='utf-8'));code+= [ROOT/p for p in baseline['files']];code=sorted(set(code))
    for p in code:
        dest=CODE/p.relative_to(ROOT);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest)
    specs={
      'q1':dict(model='six-dimensional keypoint-0 position/velocity; gamma=4; fixed Q/R; Student4 future density; empirical regions',api='第一问/第三轮/scripts/final_predictor.py:FinalPredictor',configuration='第一问/第三轮/results/final_decision.json',history=['第一问/results','第一问/升级研究/results','第一问/第三轮/results']),
      'q2':dict(model='finite-horizon deterministic moment surrogate DP + paired action-gap spline + two separate guards',api='第二问/完成研究/scripts/final_policy.py:FrozenObservationPolicy',configuration='第二问/完成研究/results/final_policy.json',BO_role='offline diagnostic; not adopted as core',history=['第二问/results','第二问/完成研究/results','第二问/收尾定稿/results']),
      'q3':dict(model='prefix duration + trial-reset Bayesian family shift + adaptive common-scenario rolling',api='第三问/第三轮研究/scripts/policy_v3.py:Policy3',configuration='第三问/第三轮研究/results/final_policy_v3.json',history=['第三问/第一版研究/results','第三问/第二轮研究/results','第三问/第三轮研究/results'])}
    (OUT/'研究导航/三问最终版本注册表.json').write_text(json.dumps(specs,ensure_ascii=False,indent=2),encoding='utf-8')
    (CODE/'README.md').write_text('''# 三问代码与模型的集中副本

此目录保留原项目的相对层级，三个最终接口、共同依赖、全部自编历史源程序、冻结配置、小型模型与汇总表已集中复制；复制不改写原始研究文件。先安装requirements_frozen.txt，历史模块导入还需要OR-Tools，最终反馈滚动不调用其CP-SAT求解器。

当前接口以../研究导航/三问最终版本注册表.json为准。历史源程序中的当时进度说明属于旧记录，不代表当前状态。

代码、模型及汇总表核对见../核验/代码副本核对.json。直接在本目录运行`python -X utf8 smoke_interfaces.py`可做三问最终接口与第一二问适配的有限输入核验。

完整逐窗口、逐动作与失败记录放入“完整研究归档.zip”，按原层级解压即可。官方约5.8GB原始包不重复复制；需要从头处理时，先将其按C题数据处理/scripts的既有目录约定放置并运行原预处理，再执行各轮复现。自编C/C++源码与Windows x64库均保留，其他平台须重新编译。

精简代码包不含大体积训练银行和全部轨迹，不能直接把完整历史重训练视为一键完成。每个训练/评价脚本会写原约定输出位置，重跑应先解压到新目录，避免覆盖冻结历史。
''',encoding='utf-8')
    # Smoke tests run in subprocesses so each legacy module owns its intended root.
    smoke=r'''from pathlib import Path
import subprocess,sys,json,os
R=Path(__file__).resolve().parent
env=dict(os.environ)
if '--dependency-dir' in sys.argv:
    dep=sys.argv[sys.argv.index('--dependency-dir')+1];env['PYTHONPATH']=dep+os.pathsep+env.get('PYTHONPATH','')
programs=[('q1',"import sys,numpy as np;sys.path.insert(0,'第一问/第三轮/scripts');from final_predictor import FinalPredictor;t=np.linspace(0,1,26);z=np.c_[t,np.zeros((len(t),2))];p=FinalPredictor('EgoDemo').predict(t,z,np.zeros(len(t),int),t,1.,.2);assert p['physical_state_dimension']==6 and np.isfinite(p['mean_source']).all();print('Q1 causal interface OK')"),('q2',"import sys;sys.path.insert(0,'第二问/完成研究/scripts');from final_policy import FrozenObservationPolicy;p=FrozenObservationPolicy();a=p.act('EgoDemo',[i/10 for i in range(11)],1,[0,0,0,1,0,0],[[.001,0],[0,1]],0,2,False,0,{'L':1,'B':2,'d':.1},0,0,1);assert a['legal'];print('Q2 state-only interface OK')"),('q3',"import sys;sys.path.insert(0,'第三问/第三轮研究/scripts');import run_v3 as r;r.verify();s=next(s for s in r.P['specs'] if s['label']=='feedback_adaptive');row,_=r.one(s,'S1',2026111700,1.,.5);assert row['invalid_actions']==0 and row['valid_protocol'];print('Q3 legal trial OK')")]
checks=[]
for name,code in programs:
    p=subprocess.run([sys.executable,'-X','utf8','-c',code],cwd=R,capture_output=True,text=True,encoding='utf-8',env=env);checks.append(dict(interface=name,passed=p.returncode==0,output=p.stdout,error=p.stderr));print(name,p.returncode,p.stdout,p.stderr)
report=json.dumps(dict(passed=all(x['passed'] for x in checks),checks=checks),ensure_ascii=False,indent=2)
(R/'接口核验.json').write_text(report,encoding='utf-8')
if R.name=='代码与模型' and (R.parent/'核验').is_dir():(R.parent/'核验/集中代码接口核验.json').write_text(report,encoding='utf-8')
assert all(x['passed'] for x in checks)
'''
    compile(smoke,'smoke_interfaces.py','exec');(CODE/'smoke_interfaces.py').write_text(smoke,encoding='utf-8')
    versions=['numpy','pandas','scipy','scikit-learn','pyarrow','matplotlib','pillow'];import importlib.metadata
    (CODE/'requirements_frozen.txt').write_text('\n'.join(f'{x}=={importlib.metadata.version(x)}' for x in versions)+'\nortools==9.15.6755\n',encoding='utf-8');(OUT/'研究导航/代码副本清单.json').write_text(json.dumps(dict(files=[p.relative_to(ROOT).as_posix() for p in code],copied_original_bytes=sum(p.stat().st_size for p in code),full_index_files=len(rows),full_index_bytes=sum(r['bytes'] for r in rows)),ensure_ascii=False,indent=2),encoding='utf-8');print('ORGANIZED',len(rows),'research files;',len(code),'code/model inputs',flush=True)
if __name__=='__main__':main()
