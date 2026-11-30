from pathlib import Path
import shutil,json,hashlib,zipfile,subprocess

P=Path(__file__).resolve().parents[1];BASE=P.parent;ROOT=BASE.parent;QA=P/'QA';STAGE=QA/'support_stage';TEAM='SWBMCM2635565';STEM='C'+TEAM
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write_zip(dest,files):
    entries={str(name).replace('\\','/'):p for p,name in files};assert len(entries)==len(files)
    with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for name,p in sorted(entries.items()):z.write(p,name)
    with zipfile.ZipFile(dest) as z:
        assert z.testzip() is None
        for name,p in entries.items():assert hashlib.sha256(z.read(name)).hexdigest()==sha(p),name
    return dict(file=dest.name,bytes=dest.stat().st_size,files=len(files),sha256=sha(dest),crc_and_all_content_hashes_verified=True)
def main():
    checks=json.loads((QA/'final_checks.json').read_text(encoding='utf-8'));assert checks['passed'] and not checks['issues'] and checks['main_pages']<=25
    smoke=json.loads((STAGE/'research/接口核验.json').read_text(encoding='utf-8'));assert smoke['passed']
    (STAGE/'README_REPRODUCE.md').write_text('''# Team SWBMCM2635565 — Supporting Material

This archive accompanies CSWBMCM2635565.pdf. It contains authored research code,
frozen models/configurations, trial-level outputs, selected complete event logs,
and the self-contained vector-figure project. No model was retrained for English
translation or figure redesign.

## Environment and quick verification

The recorded environment is Windows 11 x64, Python 3.14.2. Install the exact
versions in research/requirements_frozen.txt in a clean environment. OR-Tools
9.15.6755 is required by legacy module imports even though the final feedback
rolling policy does not invoke its CP-SAT solver. Existing Windows native
libraries and their C/C++ sources are included. Other platforms need recompilation.

```text
python -m pip install -r research/requirements_frozen.txt
cd research
python -X utf8 smoke_interfaces.py
```

The quick check exercises the Q1 causal predictor, Q2 state-only decision
interface and one legal Q3 trial. It does not rerun every historical experiment.
The delivered copy passed these checks using the declared OR-Tools dependency.

## Frozen interfaces

- Q1: FinalPredictor, six-dimensional keypoint-0 state per hand, gamma=4,
  fixed source Q/R, Student4 density and empirical regions.
- Q2: FrozenObservationPolicy, finite-horizon moment-surrogate DP, paired
  action-gap splines, resource selection and action-level support gates.
- Q3: feedback_adaptive, prefix duration model, per-trial family-shift posterior
  and adaptive 16/32/64 common-scenario rolling decisions.

Exact module and configuration paths are listed in research/MODEL_REGISTRY.json.
Original research directory names are preserved to keep imports and relative
model paths valid; historical alternatives do not override this registry.

## Evidence

audit_evidence/ contains the original Q2 primary checkpoint traces; all four Q3
trial-level datasets (validation, transfer, initial confirmation and precision);
complete official-validation event logs for the seven principal Q3 methods;
complete precision event logs for the final policy; and frozen audit/summary files.
Source identities in these logs are retrospective audit evidence, not policy inputs.

All common task metrics, including violating or censored outcomes, are retained
in the trial tables. Test re-evaluation and locally fixed additional seeds remain
distinct from organizer-issued final tests or entirely new environments.

The original roughly 5.8 GB competition archives are intentionally not repeated.
Full preprocessing/retraining requires those supplied archives and regenerated
caches using the included processing/research scripts. This compact archive
does not contain every historical training bank or every failed candidate's
complete event history. Those remain in the separate complete research archive.
Use a fresh extracted directory when rerunning scripts because historical
scripts write to their original output locations.

## Figures and paper

From figure_project/, run python scripts/make_figures.py to regenerate all ten
figure groups from the bundled frozen tables. PDF/SVG/PNG outputs are supplied.
The selection rules for illustrative examples are recorded in QA manifests.
For LaTeX editing/compilation use the separate CSWBMCM2635565_Overleaf.zip;
its root main.tex and fonts/ directory are ready for XeLaTeX.
''',encoding='utf-8')
    shutil.copy2(BASE/'研究导航/三问最终版本注册表.json',STAGE/'research/MODEL_REGISTRY.json')
    shutil.copy2(QA/'support_smoke.log',STAGE/'INTERFACE_CHECK.log')
    audit=STAGE/'audit_evidence';audit.mkdir(exist_ok=True)
    originals=[]
    def copy(src,rel):
        dest=audit/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dest);originals.append(dict(delivered=dest.relative_to(STAGE).as_posix(),original=src.relative_to(ROOT).as_posix(),sha256=sha(src)))
    copy(ROOT/'第二问/完成研究/results/primary_traces.parquet','q2/primary_traces.parquet')
    r=ROOT/'第三问/第三轮研究/results'
    for src in r.glob('trials_*.parquet'):copy(src,'q3/'+src.name)
    for pattern in ['summary_*.csv','effects_vs_clean.csv','matched_timing_summary.csv','integrity_audit*.json','precision_registration.json','feedback_prior.json','runtime_environment.json']:
        for src in r.glob(pattern):copy(src,'q3/'+src.name)
    for m in ['v2_adaptive','adaptive_clean','base64','base128','feedback_point_s1','feedback_adaptive','affine_calibrated']:
        for src in (r/'runs_validation'/m).glob('*events.parquet'):copy(src,'q3/validation_events/'+m+'/'+src.name)
    for src in (r/'runs_precision/feedback_adaptive').glob('*events.parquet'):copy(src,'q3/precision_final_events/'+src.name)
    (audit/'SOURCE_HASHES.json').write_text(json.dumps(originals,ensure_ascii=False,indent=2),encoding='utf-8')
    fp=STAGE/'figure_project';(fp/'scripts').mkdir(exist_ok=True,parents=True);(fp/'QA').mkdir(exist_ok=True)
    shutil.copy2(P/'scripts/make_figures.py',fp/'scripts/make_figures.py');shutil.copy2(P/'requirements_figures.txt',fp/'requirements.txt')
    for folder in ['figure_data','figures']:shutil.copytree(P/folder,fp/folder,dirs_exist_ok=True)
    for name in ['figure_manifest.json','figure_source_manifest.json','visual_design_references.md']:shutil.copy2(QA/name,fp/'QA'/name)
    shutil.copy2(P/'main.pdf',BASE/(STEM+'.pdf'))
    reports=[]
    source=[]
    for name in ['main.tex','swmcmthesis.cls','swmcmthesis.cfg','references_core.bib','latexmkrc','README_Overleaf.md','requirements_figures.txt']:source.append((P/name,name))
    for folder in ['sections','tables','figures','fonts','figure_data','scripts']:
        for path in (P/folder).rglob('*'):
            if path.is_file() and '__pycache__' not in path.parts:source.append((path,path.relative_to(P).as_posix()))
    for name in ['chinese_math_blocks.json','chinese_source_manifest.json','figure_manifest.json','figure_source_manifest.json','final_checks.json','visual_design_references.md']:source.append((QA/name,'QA/'+name))
    reports.append(write_zip(BASE/(STEM+'_Overleaf.zip'),source))
    figures=[(p,p.relative_to(P).as_posix()) for folder in ['figures','figure_data'] for p in (P/folder).rglob('*') if p.is_file()]
    figures += [(P/'scripts/make_figures.py','scripts/make_figures.py'),(QA/'figure_source_manifest.json','QA/figure_source_manifest.json'),(QA/'visual_design_references.md','README_design.md')]
    reports.append(write_zip(BASE/(STEM+'_EditableFigures.zip'),figures))
    support=[(p,p.relative_to(STAGE).as_posix()) for p in STAGE.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc']
    result=write_zip(BASE/(STEM+'fj.zip'),support);reports.append(result);assert result['bytes']<20_000_000,('Support package exceeds suggested limit',result)
    # A single vector booklet makes the individual figures easy to inspect.
    paths=sorted((P/'figures').glob('*.pdf'));merge=QA/'figure_merge';merge.mkdir(exist_ok=True)
    inputs=[]
    for i,path in enumerate(paths):
        name=f'figure_{i+1:02d}.pdf';shutil.copy2(path,merge/name);inputs.append(name)
    result=subprocess.run(['pdfunite',*inputs,'Figures.pdf'],cwd=merge,capture_output=True)
    if result.returncode:raise RuntimeError(result.stderr.decode('utf-8',errors='replace'))
    shutil.copy2(merge/'Figures.pdf',BASE/(STEM+'_Figures.pdf'))
    out=dict(passed=True,paper=str(BASE/(STEM+'.pdf')),paper_bytes=(BASE/(STEM+'.pdf')).stat().st_size,paper_sha256=sha(BASE/(STEM+'.pdf')),main_pages=checks['main_pages'],appendix_pages=checks['appendix_pages'],bundles=reports,support_interfaces_passed=True)
    (QA/'delivery_manifest.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(out,ensure_ascii=False),flush=True)
if __name__=='__main__':main()
