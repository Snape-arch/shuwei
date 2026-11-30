"""Save Crossref registration metadata; HTTP errors remain errors, never evidence of absence."""
import concurrent.futures
import datetime
import json
import pathlib
import time
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
DOIS = {
    'kalman': '10.1115/1.3662552',
    'sarkka': '10.1017/9781108917407',
    'durbin': '10.1093/acprof:oso/9780199641178.001.0001',
    'little': '10.1002/9781119482260',
    'rubin': '10.1093/biomet/63.3.581',
    'scoring': '10.1198/016214506000001437',
    'pomdp': '10.1016/S0004-3702(98)00023-X',
    'howard': '10.1109/TSSC.1966.300074',
    'pinedo': '10.1007/978-3-031-05921-6',
    'dynamic': '10.1007/s10951-008-0090-8',
    'herroelen': '10.1016/j.ejor.2004.04.002',
    'repairable': '10.1007/978-3-031-60599-4_15',
    'windows': '10.1016/j.ejor.2023.10.027',
    'zemzami': '10.3934/jimo.2026169',
    'rcpsp50': '10.1016/j.ejor.2025.03.024',
    'imperfect': '10.3934/math.2023224',
    'decision50': '10.1016/j.ejor.2025.05.023',
    'saa': '10.1137/S1052623499363220',
    'bootstrap': '10.1214/aos/1176344552',
    'ridge': '10.1080/00401706.1970.10488634',
    'student': '10.1080/01621459.1989.10478852',
    'sde': '10.1017/9781108186735',
    'cpsatpaper': '10.4230/LIPIcs.CP.2023.3',
    'consistency': '10.1002/acs.2571',
    'outliers': '10.1080/21642583.2025.2474471',
    'active': '10.1145/3583068',
    'primer': '10.1111/2041-210X.13692',
    'forecast': '10.1007/s10618-022-00894-5',
    'adaptive': '10.6028/jres.090.032',
    'sequentialvoi': '10.1016/j.ress.2016.05.014',
}

def fetch(item):
    key, doi = item
    url = 'https://api.crossref.org/works/' + urllib.parse.quote(doi, safe='')
    out = {'key': key, 'requested_doi': doi, 'url': url,
           'checked_at_utc': datetime.datetime.now(datetime.timezone.utc).isoformat()}
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'ShuWei-reference-audit/1.0'})
        with urllib.request.urlopen(req, timeout=30) as response:
            out['http_status'] = response.status
            out['response'] = json.load(response)
    except Exception as exc:
        out['error'] = str(exc)
    return key, out

if __name__ == '__main__':
    target = ROOT / 'audit' / 'crossref'
    target.mkdir(parents=True, exist_ok=True)
    for key, doi in DOIS.items():
        if key == 'cpsatpaper':
            continue  # Registered through DataCite; see fetch_primary_sources.py.
        path = target / (key + '.json')
        if path.exists():
            prior = json.loads(path.read_text(encoding='utf-8'))
            if prior.get('http_status') == 200 and prior.get('requested_doi') == doi:
                continue
            if prior.get('http_status') == 200:
                path.replace(target / (key + '_rejected_candidate.json'))
        _, record = fetch((key, doi))
        path.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding='utf-8')
        msg = record.get('response', {}).get('message', {})
        print(key, record.get('http_status', record.get('error')), json.dumps({k: msg.get(k) for k in ['title', 'author', 'published-print', 'published-online', 'volume', 'issue', 'page', 'container-title']}, ensure_ascii=True), flush=True)
        time.sleep(1)
