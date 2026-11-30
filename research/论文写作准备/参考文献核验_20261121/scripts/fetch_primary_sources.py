"""Archive public primary bibliographic/source pages, not paywalled full text."""
import datetime
import hashlib
import json
import pathlib
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
SOURCES = {
    'mandi': 'https://proceedings.mlr.press/v162/mandi22a.html',
    'trajectory': 'https://proceedings.mlr.press/v235/zhou24l.html',
    'randomsearch': 'https://jmlr.org/papers/v13/bergstra12a.html',
    'bo': 'https://papers.neurips.cc/paper_files/paper/2012/hash/05311655a15b75fab86956663e1819cd-Abstract.html',
    'bo_bib': 'https://papers.neurips.cc/paper_files/paper/2012/file/05311655a15b75fab86956663e1819cd-Bibtex.bib',
    'cpsat_citation': 'https://developers.google.com/optimization/support/cite',
    'cpsat_release': 'https://api.github.com/repos/google/or-tools/releases/tags/v9.15',
    'cpsat_scheduling': 'https://raw.githubusercontent.com/google/or-tools/v9.15/ortools/sat/docs/scheduling.md',
    'cpsat_example': 'https://raw.githubusercontent.com/google/or-tools/v9.15/examples/python/single_machine_scheduling_with_setup_release_due_dates_sat.py',
    'cpsatpaper': 'https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.CP.2023.3',
    'cpsat_datacite': 'https://api.datacite.org/dois/10.4230/LIPIcs.CP.2023.3',
    'zaffran': 'https://proceedings.mlr.press/v162/zaffran22a.html',
    'conformalrisk': 'https://proceedings.iclr.cc/paper_files/paper/2024/hash/f3549ef9b5ff520a7e41ff3cc306ab2b-Abstract-Conference.html',
    'fpp': 'https://otexts.com/fpp3/tscv.html',
    'stanfordthesis': 'https://graphics.stanford.edu/papers/xcchen_thesis/',
}

if __name__ == '__main__':
    target = ROOT / 'audit' / 'primary_pages'
    target.mkdir(parents=True, exist_ok=True)
    records = []
    manifest_path = target / 'manifest.json'
    previous = {r['key']: r for r in json.loads(manifest_path.read_text(encoding='utf-8'))} if manifest_path.exists() else {}
    for key, url in SOURCES.items():
        if key in previous and previous[key].get('http_status') == 200:
            records.append(previous[key])
            continue
        record = {'key': key, 'requested_url': url, 'checked_at_utc': datetime.datetime.now(datetime.timezone.utc).isoformat()}
        try:
            request = urllib.request.Request(url, headers={'User-Agent': 'ShuWei-reference-audit/1.0'})
            with urllib.request.urlopen(request, timeout=25) as response:
                data = response.read()
                record.update(http_status=response.status, final_url=response.url, content_type=response.headers.get('Content-Type'), sha256=hashlib.sha256(data).hexdigest())
                suffix = '.json' if key.endswith(('release', 'datacite')) else '.bib' if key.endswith('_bib') else '.txt' if key.endswith(('scheduling', 'example')) else '.html'
                path = target / (key + suffix)
                path.write_bytes(data)
                record['snapshot'] = path.relative_to(ROOT).as_posix()
        except Exception as exc:
            record['error'] = str(exc)
        records.append(record)
        print(key, record.get('http_status', record.get('error')), flush=True)
    (target / 'manifest.json').write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding='utf-8')
