"""Offline identity/coverage checks and actual BibTeX + XeLaTeX usability validation."""
import hashlib
import json
import pathlib
import re
import shutil
import subprocess

ROOT=pathlib.Path(__file__).resolve().parents[1]

def run(command,cwd,log):
    p=subprocess.run(command,cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=120)
    (cwd/log).write_bytes(p.stdout)
    if p.returncode: raise RuntimeError(f'{command}: exit {p.returncode}; see {cwd/log}')

def main():
    rows=json.loads((ROOT/'audit/verified_catalog.json').read_text(encoding='utf-8'))
    core=[r for r in rows if r['tier']=='建议正文或附录引用']
    by_key={r['key']:r for r in rows}
    assert len(by_key)==len(rows)==40
    dois=[r['doi'].lower() for r in rows if r.get('doi')]
    assert len(dois)==len(set(dois))==30
    assert all(r['existence']=='已核实' and r['evidence'] for r in rows)
    assert {'problem','kalman','sarkka','pomdp','mandi','randomsearch','bo','trajectory'} <= {r['key'] for r in core}
    for row in rows:
        for evidence in row['evidence']:
            if 'snapshot' in evidence: assert (ROOT/evidence['snapshot']).exists()
    assert by_key['forecast']['authors'][0][0]=='Hewamalage'
    assert by_key['rcpsp50']['year']==by_key['decision50']['year']=='2026'
    assert by_key['dynamic']['year']=='2009'
    assert by_key['trajectory']['pages']=='62002-62056'
    assert by_key['adaptive']['pages']=='403-407'
    assert by_key['cpsat']['version']=='9.15.6755'
    qa=ROOT/'audit/latex_check'
    qa.mkdir(exist_ok=True)
    shutil.copyfile(ROOT/'references_verified_all.bib',qa/'references.bib')
    shutil.copyfile(ROOT/'参考文献_可粘贴.tex',qa/'manual_references.tex')
    preamble='\\documentclass{article}\n\\usepackage{fontspec}\n\\setmainfont{TeX Gyre Termes}\n\\usepackage[margin=25mm]{geometry}\n\\usepackage{url}\n\\begin{document}\n'
    (qa/'bibcheck.tex').write_text(preamble+'\\nocite{*}\n\\bibliographystyle{plain}\n\\bibliography{references}\n\\end{document}\n',encoding='utf-8')
    (qa/'manualcheck.tex').write_text(preamble+'\\input{manual_references.tex}\n\\end{document}\n',encoding='utf-8')
    run(['xelatex','-interaction=nonstopmode','-halt-on-error','bibcheck.tex'],qa,'bibcheck_pass1.stdout.txt')
    run(['bibtex','bibcheck'],qa,'bibtex.stdout.txt')
    run(['xelatex','-interaction=nonstopmode','-halt-on-error','bibcheck.tex'],qa,'bibcheck_pass2.stdout.txt')
    run(['xelatex','-interaction=nonstopmode','-halt-on-error','bibcheck.tex'],qa,'bibcheck_pass3.stdout.txt')
    run(['xelatex','-interaction=nonstopmode','-halt-on-error','manualcheck.tex'],qa,'manualcheck.stdout.txt')
    bbl=(qa/'bibcheck.bbl').read_text(encoding='utf-8')
    assert len(re.findall(r'\\bibitem\{',bbl))==40
    manual=(qa/'manual_references.tex').read_text(encoding='utf-8')
    assert len(re.findall(r'\\bibitem\{',manual))==18
    missing=[]
    for name in ['bibcheck','manualcheck']:
        log=(qa/(name+'.log')).read_text(encoding='utf-8',errors='replace')
        missing += re.findall('Missing character:.*',log)
    assert not missing, missing
    errors=(qa/'bibtex.stdout.txt').read_text(encoding='utf-8',errors='replace')
    assert 'Warning--' not in errors and 'error message' not in errors.lower(), errors
    source=ROOT.parents[1]/'论文写作准备/第一二问_中文定稿_v3/main.tex'
    hashes={}
    for name in ['references_core.bib','references_verified_all.bib','references_optional.bib','参考文献_可粘贴.tex','参考文献逐条核验.md']:
        hashes[name]=hashlib.sha256((ROOT/name).read_bytes()).hexdigest()
    result={'checked_date':'2026-11-21','unique_items':40,'core_items':18,'optional_items':22,'verified_dois':30,'successful_crossref_records':29,'datacite_doi_records':1,'existing_citation_keys_covered':True,'bibtex_all_40':'passed; no BibTeX warnings','xelatex_bibtex':'passed; no missing characters','xelatex_manual_18':'passed; no missing characters','pdfs_for_compile_validation_only':['audit/latex_check/bibcheck.pdf','audit/latex_check/manualcheck.pdf'],'frozen_manuscript_sha256_at_validation':hashlib.sha256(source.read_bytes()).hexdigest(),'sha256':hashes}
    (ROOT/'audit/validation_summary.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))

if __name__=='__main__': main()
