from pathlib import Path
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
