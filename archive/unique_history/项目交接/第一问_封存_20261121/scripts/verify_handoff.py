"""Read-only handoff verification; optional synthetic inference, never dataset scoring.

AI-assisted OpenAI Codex, 2026-11-21.
"""
from pathlib import Path
import argparse,csv,hashlib,json,sys

sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[3]
BASE=Path(__file__).resolve().parents[1]


def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda:f.read(4*1024*1024),b''):h.update(chunk)
    return h.hexdigest()


def read_json(path):return json.loads(Path(path).read_text(encoding='utf-8'))


def verify_manifest(rel):
    m=read_json(ROOT/rel);bad=[]
    for p,h in m['files'].items():
        q=ROOT/p
        if not q.is_file() or sha(q)!=h:bad.append(p)
    if bad:raise AssertionError({'manifest':rel,'mismatches':bad})
    return dict(files=len(m['files']),all_match=True)


def smoke():
    import numpy as np
    sys.path.insert(0,str(ROOT/'第一问/第三轮/scripts'))
    from final_predictor import FinalPredictor
    times=np.arange(90,dtype=float)/30;cut=60;now=float(times[cut]);checks=[]
    for source in ['EgoDemo','EgoPro','EgoStandard']:
        pos=np.c_[.03*times,.01*np.sin(times),.02*np.cos(times)]
        bad=np.zeros(len(times),np.int32);available=times.copy();available[cut+1:]=np.inf
        pred=FinalPredictor(source);a=pred.predict(times,pos,bad,available,now,.5)
        hidden=pos.copy();hidden[cut+1:]=np.nan
        b=pred.predict(times,hidden,bad,available,now,.5)
        np.testing.assert_array_equal(a['mean_source'],b['mean_source'])
        np.testing.assert_array_equal(a['covariance_source'],b['covariance_source'])
        late=available.copy();late[cut]=now+.1
        c=pred.predict(times,hidden,bad,late,now,.5)
        assert c['visible_observations']==a['visible_observations']-1
        assert c['effective_prediction_lead_s']>a['effective_prediction_lead_s']
        assert np.linalg.eigvalsh(np.asarray(a['covariance_source'])).min()>0
        assert len(a['posterior_state_mean_at_last_capture_source'])==6
        assert a['Student_df']==4 and not a['coverage_guarantee']
        checks.append(dict(source=source,synthetic_payload_only=True,future_payload_invariant=True,
            delayed_payload_excluded=True,positive_covariance=True,physical_state_dimension=6))
    return dict(passed=True,dataset_performance_evaluation=False,checks=checks)


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--all-files',action='store_true');ap.add_argument('--raw',action='store_true')
    ap.add_argument('--model-smoke',action='store_true');a=ap.parse_args()
    frozen={p:verify_manifest(p) for p in [
        '第一问/results/frozen_manifest.json','第一问/升级研究/results/v2_frozen_manifest.json','第一问/第三轮/results/frozen_manifest.json']}
    paper=verify_manifest('论文写作准备/结构重写_v2_交付清单.json')
    decision=read_json(ROOT/'第一问/第三轮/results/final_decision.json')
    assert decision['final_probability_model']=='P0' and not decision['accepted']
    layout=read_json(ROOT/'论文写作准备/排版核验.json')
    assert layout['pages']==22 and sha(ROOT/'论文写作准备/LaTeX中文工作稿/main.pdf')==layout['pdf_sha256']
    result=dict(passed=True,read_only_original_artifacts=True,frozen_manifests=frozen,
        experiment_frozen_files=sum(v['files'] for v in frozen.values()),current_paper=paper,main_model='P0',
        current_paper_pages=22,old_delivery_manifests_treated_as_historical=True,
        no_training_or_validation_test_scoring=True)
    if a.all_files:
        with (BASE/'资料文件清单.csv').open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
        mismatches=[r['relative_path'] for r in rows if not (ROOT/r['relative_path']).is_file()
            or sha(ROOT/r['relative_path'])!=r['sha256']]
        assert not mismatches,mismatches;result['all_files']=dict(count=len(rows),all_match=True)
    if a.raw:
        m=read_json(BASE/'原始数据定位与校验.json');checks=[]
        for r in m['canonical_archives']:
            p=ROOT/r['relative_path'];ok=p.is_file() and p.stat().st_size==r['bytes'] and sha(p)==r['sha256']
            assert ok,str(p);checks.append(dict(path=r['relative_path'],matched=True))
        result['raw_archives']=checks
    if a.model_smoke:result['synthetic_interface']=smoke()
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__=='__main__':main()
