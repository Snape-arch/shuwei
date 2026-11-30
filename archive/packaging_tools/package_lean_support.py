from pathlib import Path
import hashlib,json,os,shutil,subprocess,sys,tempfile,zipfile

W=Path(r'C:/Users/34712/Desktop/数维杯').resolve();D=W/'C题最终交付_SWBMCM2635565_复核更新版'
OUT=D/'07_精简支撑材料';S=OUT/'支撑材料';R=S/'03_可运行程序'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
proof=OUT/'运行核验';proof.mkdir(exist_ok=True)
all_run=json.loads((S/'generated/ALL_PASSED.json').read_text(encoding='utf-8'))
assert all_run['passed'] and all_run['figures_rebuilt'] and all_run['mode']=='all'

# Keep only one installer entry; the original annotated installer is in the program directory.
p=S/'INSTALL_AND_RUN.cmd'
if p.exists():assert p.resolve().is_relative_to(S.resolve());p.unlink()
p=S/'README.md';s=p.read_text(encoding='utf-8').replace('也可双击根目录INSTALL_AND_RUN.cmd','也可双击03_可运行程序目录中的INSTALL_AND_RUN.cmd');p.write_text(s,encoding='utf-8')
mutable={'research/接口核验.json','research/第三问/第三轮研究/results/protocol_checks.json'}
for n in mutable:
    p=R/n
    if p.exists():shutil.copy2(p,proof/p.name);assert p.resolve().is_relative_to(R.resolve());p.unlink()

def is_input(p):
    rel=p.relative_to(S)
    return not any(x in rel.parts for x in ['__pycache__','.venv','generated']) and not (str(rel).replace('\\','/').startswith('03_可运行程序/figure_project/figures/'))

manifest={p.relative_to(R).as_posix():sha(p) for p in sorted(R.rglob('*')) if p.is_file() and is_input(p) and p.name!='FILE_MANIFEST.json'}
(R/'FILE_MANIFEST.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
bundle={p.relative_to(S).as_posix():sha(p) for p in sorted(S.rglob('*')) if p.is_file() and is_input(p) and p.name!='BUNDLE_MANIFEST.json'}
(S/'BUNDLE_MANIFEST.json').write_text(json.dumps(bundle,ensure_ascii=False,indent=2),encoding='utf-8')

source=D/'01_正式提交/CSWBMCM2635565fj.zip'
with zipfile.ZipFile(source) as z:
    original_ai=z.read('CSWBMCM2635565fj/AI_TOOL_USAGE.md')
    assert (S/'02_AI说明/AI_TOOL_USAGE.md').read_bytes()==original_ai
    preserved=0
    for n in manifest:
        assert (R/n).read_bytes()==z.read('CSWBMCM2635565fj/'+n),n
        preserved+=1

zip_path=OUT/'CSWBMCM2635565fj.zip'
with zipfile.ZipFile(zip_path,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for n in sorted(set(bundle)|{'BUNDLE_MANIFEST.json'}):z.write(S/n,n)
with zipfile.ZipFile(zip_path) as z:
    assert z.testzip() is None
    assert all(hashlib.sha256(z.read(n)).hexdigest()==h for n,h in bundle.items())
    assert z.read('02_AI说明/AI_TOOL_USAGE.md')==original_ai
    count=len(z.namelist())
assert zip_path.stat().st_size<20_000_000

fresh=Path(tempfile.mkdtemp(prefix='lean support check_',dir=W/'tmp'))
with zipfile.ZipFile(zip_path) as z:z.extractall(fresh)
env=os.environ.copy();win=env.get('SYSTEMROOT','C:/Windows');py=W/'tmp/final_delivery_venv/Scripts/python.exe'
env['PYTHONPATH']='';env['PYTHONNOUSERSITE']='1';env['PATH']=os.pathsep.join([str(py.parent),str(Path(sys.executable).parent),str(Path(win)/'System32'),win])
run=subprocess.run([str(py),'-X','utf8',str(fresh/'run_delivery.py'),'--mode','verify','--output',str(proof/'全新压缩包接口核验')],cwd=fresh,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
(proof/'全新解压运行.log').write_bytes(run.stdout);assert run.returncode==0,run.stdout.decode('utf-8',errors='replace')[-3000:]
protected=json.loads((OUT/'受保护文件_整理前.json').read_text(encoding='utf-8'))
assert all(sha(D/n)==h for n,h in protected.items()),'A protected user file changed; do not overwrite it.'
result=dict(passed=True,source_zip_unchanged=True,paper_and_ai_declaration_files_unchanged=True,
    protected_files_verified=len(protected),latest_ai_declaration_preserved_byte_for_byte=True,
    ai_declaration_sha256=hashlib.sha256(original_ai).hexdigest(),
    original_runtime_input_files_preserved=preserved,
    staging_full_run=all_run,fresh_zip_interface_check=True,fresh_path_contains_spaces=True,
    pythonpath_empty=True,original_workspace_paths_not_required=True,
    archive_bytes=zip_path.stat().st_size,archive_files=count,archive_sha256=sha(zip_path),
    crc_and_all_file_hashes_verified=True)
(OUT/'精简包核验通过.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')

# Move generated artifacts out of the submission tree. Keep them as verification evidence.
for src,name in [(S/'generated','完整运行输出'),(R/'figure_project/figures','重建图件'),(R/'generated','绘图库缓存')]:
    if src.exists():
        assert src.resolve().is_relative_to(S.resolve());dst=proof/name;assert not dst.exists();shutil.move(str(src),str(dst))
for p in list(S.rglob('__pycache__')):
    if p.is_dir():assert p.resolve().is_relative_to(S.resolve());shutil.rmtree(p)

mb=zip_path.stat().st_size/1_000_000
(OUT/'精简说明.md').write_text(f'''# 精简支撑包

- 上传候选：[CSWBMCM2635565fj.zip](CSWBMCM2635565fj.zip)，{mb:.2f} MB，{count}个文件。根目录只有三类材料、运行转接入口、README和完整性清单。
- [解压阅读入口](支撑材料/README.md)。
- [运行及保护核验](精简包核验通过.json)。

保留：实际用户请求摘录与产物索引、队伍当前AI说明原字节副本、三问程序及必要模块、模型参数、无损输入缓存、主要结果对照、图件源码与输入，以及论文引用的少量冻结历史。

移除：.venv、__pycache__、重复交接包、旧论文写作工程、旧成品图、过程日志、大体量逐步事件／观测审计、语义分组明细和多份旧AI说明。完整历史仍在原目录，未删除。

精简目录已执行完整all模式：第一问、第二问7,110次窗口评分、第三问2,250次调度试验及10组图重建均通过，结果与冻结值一致。压缩包全新解压后又通过接口核验；输入逐文件哈希核对通过。没有把接口检查冒充全部模型重训。

队伍修改后的论文、AI声明及原上传ZIP共{len(protected)}个受保护文件逐一核对哈希，全部保持原样。当前01_正式提交中的旧ZIP没有被覆盖；本目录提供新的精简上传候选。

交互记录是可核对的代表性请求摘录和产物索引，不是完整原始聊天导出。AI说明以02_AI说明/AI_TOOL_USAGE.md为准；本轮未修改其文字。
''',encoding='utf-8')
print(json.dumps(result,ensure_ascii=False,indent=2))
