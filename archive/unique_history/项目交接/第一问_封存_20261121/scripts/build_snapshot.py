"""Build and verify an immutable local Q1 handoff, preserving original layout.

Original experiment/paper files are read only. Raw 5.8GB data is indexed and
hashed separately, not copied. AI-assisted OpenAI Codex 2026-11-21.
"""
from pathlib import Path
import csv,datetime,hashlib,importlib.metadata,io,json,os,platform,shutil,subprocess,sys,tempfile,time,zipfile

sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[3];BASE=Path(__file__).resolve().parents[1]
ARCHIVE=BASE/'第一问完整资料快照_20261121.zip'
PREFIX='数维杯第一问_20261121'


def log(msg):print(time.strftime('[%H:%M:%S] ')+msg,flush=True)
def read_json(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write_json(p,d):Path(p).write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for chunk in iter(lambda:f.read(4*1024*1024),b''):h.update(chunk)
    return h.hexdigest()


def environment():
    versions={n:importlib.metadata.version(n) for n in ['numpy','pandas','scipy','pyarrow','matplotlib','scikit-learn']}
    commands={}
    for name in ['python','xelatex','pdflatex','latexmk','pdftoppm']:
        path=shutil.which(name);commands[name]=path
    commands['clang']='C:/Program Files/LLVM/bin/clang.exe'
    write_json(BASE/'运行环境.json',dict(date='2026-11-21',python=platform.python_version(),executable=sys.executable,
        platform=platform.platform(),machine=platform.machine(),versions=versions,tools=commands,
        compiler_note='LLVM clang 22.1.8 with D:/mingw64 import/runtime libraries; absolute compile paths remain in historical source',
        dependency_file='第一问/requirements.txt',dependencies_sha256=sha(ROOT/'第一问/requirements.txt'),
        paper_build='TeX Live 2025 XeLaTeX, Windows Times New Roman/SimSun, isolated temporary build',
        third_party_installations_bundled=False,secrets_or_environment_dump_included=False))


def raw_inventory():
    original=read_json(ROOT/'C题数据处理/integrity.json');records=[]
    for r in original:
        if not r['file'].startswith('C题数据处理'):continue
        p=ROOT/r['file'];assert p.stat().st_size==r['bytes'];h=sha(p);assert h==r['sha256'],str(p)
        records.append(dict(relative_path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=h,
            matches_original_integrity=True,sha256_recomputed_this_handoff=True,included_in_zip=False))
        log('Raw archive checked: '+p.name)
    copies=[]
    for p in sorted((ROOT/'C_Problem_Data').rglob('*.zip')):
        copies.append(dict(relative_path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,
            status='other download/extraction copy; located only, not rehashed in this handoff'))
    write_json(BASE/'原始数据定位与校验.json',dict(canonical_archives=records,canonical_total_bytes=sum(r['bytes'] for r in records),
        explanation='Canonical three data archives preserved at original paths and rehashed; not duplicated in portable ZIP. Needed only for source extraction/round-trip rerun.',
        other_download_archive_locations=copies,official_published_hash_available=False))


def group(path):
    top=path.parts[0]
    if top=='第一问':
        if len(path.parts)>1 and path.parts[1]=='定稿包':return '精选结论表图'
        if len(path.parts)>1 and path.parts[1]=='第三轮':return '第三轮实验与最终接口'
        if len(path.parts)>1 and path.parts[1]=='升级研究':return '第二轮实验与模型基座'
        return '第一轮实验与公共代码'
    return {'C题数据处理':'处理数据与数据审计','论文写作准备':'论文源码与写作记录','备赛研究':'往届论文与备赛研究',
        '项目交接':'交接与封存记录','第二问':'第二问启动材料','第三问':'第三问启动材料'}.get(top,'赛题模板与项目入口')


def role(path):
    s=path.as_posix()
    if '归档/' in s or '原始论文/' in s:return 'historical_or_reference'
    if '/offline_labels/' in s or '/results/' in s:return 'offline_results_or_labels_not_policy_input'
    if '/processed/' in s:return 'processed_observations_preserve_split_and_availability'
    if path.suffix in ['.py','.c','.cpp','.dll','.ps1']:return 'code_or_native_backend'
    if path.suffix in ['.tex','.cls','.cfg','.pdf']:return 'paper_template_or_pdf'
    return 'documentation_configuration_or_audit'


def selected_files():
    roots=['第一问','论文写作准备','备赛研究','第二问','第三问']
    roots += [p.name for p in ROOT.iterdir() if p.is_dir() and p.name.startswith('2026') and p.name.endswith('赛题')]
    files=[]
    for name in roots:
        files += [p for p in (ROOT/name).rglob('*') if p.is_file()]
    data=ROOT/'C题数据处理'
    files += [p for p in data.rglob('*') if p.is_file() and 'source' not in p.relative_to(data).parts]
    files += [ROOT/'开始这里.md',ROOT/'数维杯2026C题_第一问_建模论证与实验设计.md']
    omitted={'压缩包核验.json','封存摘要.json','移位接口核验_输出.json'}
    files += [p for p in BASE.rglob('*') if p.is_file() and p.suffix in ['.md','.json','.py','.ps1','.txt'] and p.name not in omitted]
    files=[p for p in files if '__pycache__' not in p.parts and p.suffix!='.pyc' and '.git' not in p.parts]
    return sorted(set(files))


def inventory(files):
    rows=[]
    for p in files:
        st=p.stat();rel=p.relative_to(ROOT)
        rows.append(dict(group=group(rel),role=role(rel),relative_path=str(rel),bytes=st.st_size,
            sha256=sha(p),mtime_ns=st.st_mtime_ns,included_in_zip=True))
    out=BASE/'资料文件清单.csv'
    with out.open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    return rows


def write_archive(rows):
    with zipfile.ZipFile(ARCHIVE,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=3,allowZip64=True) as z:
        for i,r in enumerate(rows):
            p=ROOT/r['relative_path'];info=zipfile.ZipInfo.from_file(p,PREFIX+'/'+p.relative_to(ROOT).as_posix())
            info.compress_type=zipfile.ZIP_DEFLATED;info._compresslevel=3;h=hashlib.sha256()
            with p.open('rb') as f,z.open(info,'w',force_zip64=True) as out:
                for chunk in iter(lambda:f.read(4*1024*1024),b''):
                    h.update(chunk);out.write(chunk)
            assert h.hexdigest()==r['sha256'],'Source changed while sealing: '+str(p)
            if (i+1)%200==0:log(f'Archived {i+1}/{len(rows)} files')
        p=BASE/'资料文件清单.csv';z.write(p,PREFIX+'/'+p.relative_to(ROOT).as_posix())


def verify_archive(rows):
    expected={PREFIX+'/'+Path(r['relative_path']).as_posix():r for r in rows}
    index=BASE/'资料文件清单.csv';index_name=PREFIX+'/'+index.relative_to(ROOT).as_posix()
    with zipfile.ZipFile(ARCHIVE) as z:
        assert set(z.namelist())==set(expected)|{index_name}
        for name,r in expected.items():
            h=hashlib.sha256();size=0
            with z.open(name) as f:
                for b in iter(lambda:f.read(4*1024*1024),b''):h.update(b);size+=len(b)
            assert h.hexdigest()==r['sha256'] and size==r['bytes'],name
        assert hashlib.sha256(z.read(index_name)).hexdigest()==sha(index)
    log('Every ZIP member matched SHA256, length and CRC.')


def relocation_smoke(rows):
    needed=set()
    for name in ['第一问/results/frozen_manifest.json','第一问/升级研究/results/v2_frozen_manifest.json','第一问/第三轮/results/frozen_manifest.json','论文写作准备/结构重写_v2_交付清单.json']:
        needed.add(name);needed.update(read_json(ROOT/name)['files'])
    for r in rows:
        if Path(r['relative_path']).suffix in ['.py','.json','.dll','.c','.cpp','.ps1']:
            needed.add(r['relative_path'])
    wanted={Path(p).as_posix() for p in needed}
    # Sandboxed Windows TEMP may be too long for historical metadata paths.
    short_temp=ROOT/'tmp';short_temp.mkdir(exist_ok=True)
    stage=Path(tempfile.mkdtemp(prefix='q1_reloc_',dir=short_temp)).resolve()
    assert stage.is_relative_to(short_temp.resolve())
    extracted=stage/PREFIX;count=0
    with zipfile.ZipFile(ARCHIVE) as z:
        for r in rows:
            rel=Path(r['relative_path'])
            if rel.as_posix() not in wanted:continue
            member=PREFIX+'/'+rel.as_posix();dest=(stage/member).resolve()
            assert dest.is_relative_to(stage)
            z.extract(member,stage);os.utime(dest,ns=(int(r['mtime_ns']),int(r['mtime_ns'])));count+=1
    verifier=extracted/'项目交接/第一问_封存_20261121/scripts/verify_handoff.py'
    env=os.environ.copy();env['PYTHONDONTWRITEBYTECODE']='1'
    p=subprocess.run([sys.executable,'-X','utf8',str(verifier),'--model-smoke'],cwd=extracted,env=env,capture_output=True)
    (BASE/'移位接口核验_输出.json').write_bytes(p.stdout)
    assert p.returncode==0,p.stderr.decode('utf-8',errors='replace')
    d=json.loads(p.stdout.decode('utf-8'));assert d['passed'] and d['synthetic_interface']['passed']
    return dict(passed=True,extracted_dependency_files=count,temporary_root=str(extracted),
        same_machine_different_root=True,different_machine_tested=False,synthetic_only=True,
        processed_or_raw_dataset_scoring=False,stage_retained_for_audit=True)


def main():
    if ARCHIVE.exists():raise RuntimeError('Snapshot already exists; create a new version instead of overwriting a sealed ZIP.')
    environment();raw_inventory()
    p=subprocess.run([sys.executable,'-X','utf8',str(BASE/'scripts/verify_handoff.py'),'--model-smoke'],capture_output=True)
    assert p.returncode==0,p.stderr.decode('utf-8',errors='replace')
    (BASE/'封存核验.json').write_bytes(p.stdout)
    rows=inventory(selected_files());log(f'Inventory ready: {len(rows)} files, {sum(r["bytes"] for r in rows)/1048576:.1f} MiB')
    write_archive(rows);verify_archive(rows);moved=relocation_smoke(rows)
    report=dict(passed=True,version='q1-handoff-20261121',archive=ARCHIVE.name,
        archive_bytes=ARCHIVE.stat().st_size,archive_sha256=sha(ARCHIVE),indexed_files=len(rows),
        zip_entries=len(rows)+1,indexed_source_bytes=sum(r['bytes'] for r in rows),
        every_member_sha256_size_and_CRC_verified=True,source_files_unchanged_while_sealing=True,
        original_experiment_and_paper_manifests_passed=True,relocation_interface_check=moved,
        original_data_archives_external=True,raw_archives_rehashed=3,model_training_or_dataset_scoring=False,
        index_sha256=sha(BASE/'资料文件清单.csv'))
    write_json(BASE/'压缩包核验.json',report)
    totals={}
    for r in rows:
        t=totals.setdefault(r['group'],dict(files=0,bytes=0));t['files']+=1;t['bytes']+=r['bytes']
    write_json(BASE/'封存摘要.json',dict(date='2026-11-21',snapshot=report,groups=totals,
        current_model='P0 Damped6 gamma4 + Student4 predictive density + empirical regions',
        current_paper='Chinese structure rewrite v2, 22 pages; Q1 chapter 4.1-4.9',
        next='Second-question replay engine and baselines; proposed protocol not frozen',
        outside_zip_audit_outputs=['压缩包核验.json','封存摘要.json','移位接口核验_输出.json'],
        history='Previous frozen and delivery manifests kept unchanged; this is a new dated handoff.'))
    log(f'Sealed and checked: {ARCHIVE.name}, {ARCHIVE.stat().st_size/1048576:.1f} MiB')


if __name__=='__main__':main()
