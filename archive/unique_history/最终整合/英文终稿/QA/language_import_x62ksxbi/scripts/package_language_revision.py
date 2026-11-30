"""Publish the reviewed paper/source ZIP; keep research and figure archives frozen."""
from pathlib import Path
import hashlib,json,shutil
from package_delivery import write_zip

P=Path(__file__).resolve().parents[1]
BASE=P.parent
QA=P/'QA'
STEM='CSWBMCM2635565'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
 checks=json.loads((QA/'final_checks.json').read_text(encoding='utf-8'))
 assert checks['passed'] and not checks['issues'] and checks['main_pages']<=25
 assert not checks['visual_review_pending']
 lang=json.loads((QA/'language_review_checks.json').read_text(encoding='utf-8'))
 assert lang['passed'] and lang['adopted']==67 and not lang['model_or_experiment_changed']
 baseline=BASE/'修订记录/英文语言精修_20261123/修改前/delivery_manifest.json'
 old=json.loads((baseline if baseline.exists() else QA/'delivery_manifest.json').read_text(encoding='utf-8'))
 frozen=[]
 for bundle in old['bundles']:
  if bundle['file'].endswith('_Overleaf.zip'):continue
  target=BASE/bundle['file'];assert sha(target)==bundle['sha256'],bundle['file']
  frozen.append(bundle)
 source=[]
 for name in ['main.tex','swmcmthesis.cls','swmcmthesis.cfg','references_core.bib','latexmkrc','README_Overleaf.md','README_LANGUAGE_REVISION.md','requirements_figures.txt']:
  source.append((P/name,name))
 for folder in ['sections','tables','figures','fonts','figure_data','scripts']:
  for path in (P/folder).rglob('*'):
   if path.is_file() and '__pycache__' not in path.parts:source.append((path,path.relative_to(P).as_posix()))
 for name in ['chinese_math_blocks.json','chinese_source_manifest.json','figure_manifest.json','figure_source_manifest.json','final_checks.json','visual_design_references.md','language_review_checks.json']:
  source.append((QA/name,'QA/'+name))
 shutil.copy2(P/'main.pdf',BASE/(STEM+'.pdf'))
 bundle=write_zip(BASE/(STEM+'_Overleaf.zip'),source)
 out=dict(passed=True,paper=str(BASE/(STEM+'.pdf')),paper_bytes=(BASE/(STEM+'.pdf')).stat().st_size,
  paper_sha256=sha(BASE/(STEM+'.pdf')),main_pages=checks['main_pages'],appendix_pages=checks['appendix_pages'],
  bundles=[bundle,*frozen],support_interfaces_passed=old['support_interfaces_passed'],
  revision='author-reviewed language refinement 2026-11-23',
  figure_and_research_archives_unchanged=True,language_checks_passed=True)
 (QA/'delivery_manifest.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps(out,ensure_ascii=False),flush=True)

if __name__=='__main__':main()
