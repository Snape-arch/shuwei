"""Read-only semantic comparison of newly supplied official CSV copies."""
from pathlib import Path
import pandas as pd,json,hashlib
ROOT=Path(__file__).resolve().parents[3];OUT=ROOT/'论文写作准备/第二问写作重构_v2/audit'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
results=[]
for name in ['record_split.csv','source_segment_index.csv']:
    new=ROOT/name;a=pd.read_csv(new);copies=[]
    for p in ROOT.rglob(name):
        if p==new or '第二问写作重构_v2' in p.parts or '项目交接' in p.parts or 'tmp' in p.parts:continue
        b=pd.read_csv(p);common=list(a.columns.intersection(b.columns));keys=[x for x in ['dataset','sample','segment_id','source_segment_id','episode_uuid','record_id'] if x in common]
        if not keys:keys=common
        same_columns=set(a.columns)==set(b.columns)
        aa=a.sort_values(common).reset_index(drop=True)[common].fillna('<NA>').astype(str)
        bb=b.sort_values(common).reset_index(drop=True)[common].fillna('<NA>').astype(str)
        same_shared=aa.equals(bb);copies.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size,rows=len(b),columns=b.columns.tolist(),byte_identical=sha(new)==sha(p),same_columns=same_columns,all_common_cells_equal=same_shared))
        if not same_shared:
            aa.to_csv(OUT/(name+'_new_sorted.csv'),index=False,encoding='utf-8-sig');bb.to_csv(OUT/(name+'_old_sorted.csv'),index=False,encoding='utf-8-sig')
    item=dict(name=name,sha256=sha(new),bytes=new.stat().st_size,rows=len(a),columns=a.columns.tolist(),duplicates_full_rows=int(a.duplicated().sum()),original_copies=copies)
    if name=='record_split.csv':
        item['split_counts']=a['split'].value_counts().to_dict();item['environment_split_conflicts']=int((a.groupby('environment_id')['split'].nunique()>1).sum());item['environment_counts']=a.groupby('split')['environment_id'].nunique().to_dict()
        processed=pd.read_csv(ROOT/'C题数据处理/processed/record_index_generated.csv');key=['dataset','episode_uuid'];joined=a.merge(processed,on=key,suffixes=('_official','_used'),how='outer',indicator=True,validate='one_to_one')
        item['processed_join_counts']=joined['_merge'].value_counts().to_dict()
        for c in ['split','environment_id','episode_uuid']:
            if c+'_official' in joined and c+'_used' in joined:item[c+'_mismatches']=int((joined[c+'_official'].fillna('<NA>')!=joined[c+'_used'].fillna('<NA>')).sum())
    else:
        split=pd.read_csv(ROOT/'record_split.csv');joined=a.merge(split,on=['dataset','episode_uuid'],how='left',suffixes=('_segment','_split'),indicator=True,validate='many_to_one');item['segment_record_join']=joined['_merge'].value_counts().to_dict()
        item['source_records']=int(a[['dataset','sample']].drop_duplicates().shape[0])
        item['eligible_segments']=int(a.eligible.sum())
        generated=pd.read_csv(ROOT/'C题数据处理/processed/record_index_generated.csv');mapping=a.merge(generated[['dataset','sample','episode_uuid','source_archive']],on=['dataset','sample'],suffixes=('_index','_used'),how='left',validate='many_to_one')
        item['sample_UUID_mismatches']=int((mapping.episode_uuid_index!=mapping.episode_uuid_used).sum())
        import zipfile
        folder_checks=[]
        for archive,gg in mapping.groupby('source_archive'):
            with zipfile.ZipFile(archive) as z:names=z.namelist()
            for (dataset,sample),rr in gg.groupby(['dataset','sample']):folder_checks.append(dict(dataset=dataset,sample=sample,folder_present=any(n.startswith(dataset+'/'+sample+'/') for n in names)))
        item['archive_folder_checks']=folder_checks
        for c in ['split','environment_id','episode_uuid']:
            if c+'_segment' in joined and c+'_split' in joined:item[c+'_internal_mismatches']=int((joined[c+'_segment'].fillna('<NA>')!=joined[c+'_split'].fillna('<NA>')).sum())
    results.append(item)
report=dict(new_files=results,all_existing_copies_byte_identical=all(c['byte_identical'] for x in results for c in x['original_copies']),no_recorded_rule_file_supplied=True)
(OUT/'官方更新文件核对.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
for item in results:print(item['name'],item['rows'],'rows',item['columns'],[(c['path'],c['byte_identical'],c['all_common_cells_equal']) for c in item['original_copies']])
