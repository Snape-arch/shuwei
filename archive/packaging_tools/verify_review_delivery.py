from pathlib import Path
import argparse, hashlib, json, os, re, shutil, subprocess, sys, tempfile, time, zipfile

W=Path(r'C:/Users/34712/Desktop/数维杯')
D=W/'C题最终交付_SWBMCM2635565_复核更新版'
R=D/'05_核验记录/风险审阅修订_20261123'
kind=argparse.ArgumentParser();kind.add_argument('kind',choices=['support','paper']);args=kind.parse_args()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

if args.kind=='support':
    zpath=D/'01_正式提交/CSWBMCM2635565fj.zip'
    fresh=Path(tempfile.mkdtemp(prefix='review_support_',dir=W/'tmp'))
    with zipfile.ZipFile(zpath) as z:assert z.testzip() is None;z.extractall(fresh)
    out=R/'最终压缩包独立运行';out.mkdir(exist_ok=True)
    py=W/'tmp/final_delivery_venv/Scripts/python.exe'
    env=os.environ.copy();win=env.get('SYSTEMROOT','C:/Windows')
    env['PATH']=os.pathsep.join([str(py.parent),str(Path(sys.executable).parent),str(Path(win)/'System32'),win])
    env['PYTHONPATH']='';env['PYTHONNOUSERSITE']='1'
    start=time.perf_counter()
    run=subprocess.run([str(py),'-X','utf8',str(fresh/'run_delivery.py'),'--mode','all','--output',str(out)],cwd=fresh,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    (out/'complete_execution.log').write_bytes(run.stdout)
    assert run.returncode==0,run.stdout.decode('utf-8',errors='replace')[-3000:]
    proof=json.loads((out/'ALL_PASSED.json').read_text(encoding='utf-8'))
    assert proof['passed']
    proof.update(fresh_zip_extract=True,isolated_virtual_environment=True,pythonpath_empty=True,
                 path_excludes_original_workspace_and_compilers=True,seconds_total=time.perf_counter()-start,
                 zip_sha256=sha(zpath),output_directory=out.relative_to(D).as_posix())
    name='最终压缩包运行通过.json'
else:
    zpath=D/'02_Overleaf与图件/CSWBMCM2635565_Overleaf.zip'
    fresh=Path(tempfile.mkdtemp(prefix='review_paper_',dir=W/'tmp'))
    with zipfile.ZipFile(zpath) as z:assert z.testzip() is None;z.extractall(fresh)
    run=subprocess.run([sys.executable,'-X','utf8','scripts/build_english.py'],cwd=fresh,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    (R/'论文独立编译.log').write_bytes(run.stdout)
    assert run.returncode==0,run.stdout.decode('utf-8',errors='replace')[-2000:]
    build=json.loads((fresh/'QA/build_report.json').read_text(encoding='utf-8'))
    assert build['main_pages']==25 and not build['issues']
    aux=(fresh/'main.aux').read_text(encoding='utf-8')
    get=lambda label:int(re.search(r'\\newlabel\{'+label+r'\}\{\{[^}]*\}\{(\d+)\}',aux)[1])
    official=D/'01_正式提交/CSWBMCM2635565.pdf'
    text=lambda p:subprocess.check_output(['pdftotext','-layout',str(p),'-'])
    assert text(fresh/'main.pdf')==text(official)
    info=subprocess.check_output(['pdfinfo',str(fresh/'main.pdf')]).decode('utf-8',errors='replace')
    total=int(re.search(r'Pages:\s+(\d+)',info)[1]);ai=get('end:ai')-get('start:ai')+1
    proof=dict(passed=True,main_pages=25,ai_report_pages=ai,appendix_pages=total-25-ai,total_pages=total,
               standalone_source_zip=True,text_identical=True,zip_sha256=sha(zpath),online_overleaf_account_used=False)
    name='Overleaf独立编译.json'

target=D/'05_核验记录'/name
backup=R/'修订前快照'/name
if target.exists() and not backup.exists():shutil.copy2(target,backup)
for target in [target,R/name]:target.write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(proof,ensure_ascii=False,indent=2),flush=True)
