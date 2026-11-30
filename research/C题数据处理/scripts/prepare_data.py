"""Lossless normalization and auditable QC. No interpolation, smoothing or model fitting.

AI-assisted implementation: OpenAI Codex, 2026-11-20. The exact model identifier
is not exposed to this script; record the UI identifier in the submission AI log.
"""
from __future__ import annotations
from pathlib import Path
import io,json,zipfile,hashlib,platform,re,collections,sys
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'C题数据处理'
RAW=OUT/'source/Restocking_Problem_and_Data_EN/Raw_Data'
META=OUT/'metadata/Restocking_Problem_and_Data_EN/Restocking_Tasks_and_Constraints'
DATA=OUT/'processed'
AUDIT=OUT/'audit'
for p in [DATA,AUDIT,DATA/'joints',DATA/'poses',DATA/'camera',DATA/'splits',DATA/'offline_labels']:
    p.mkdir(parents=True,exist_ok=True)

SPLITS=pd.read_csv(META/'record_split.csv')
SOURCES=pd.read_csv(META/'source_segment_index.csv',keep_default_na=False)
SPLIT_MAP=SPLITS.set_index('episode_uuid').to_dict('index')
SCHEMAS={}; ISSUES=[]; RECORDS=[]; HANDS=[]; SEGMENTS=[]; INTERVALS=[]; CHANNELS=[]

def issue(code,record,detail,severity='warning'):
    ISSUES.append(dict(code=code,episode_uuid=record,detail=str(detail),severity=severity))

def frame(path:Path,df:pd.DataFrame):
    path.parent.mkdir(parents=True,exist_ok=True)
    df.to_parquet(path,index=False,compression='zstd')

def read_csv(z,name):
    raw=z.read(name)
    df=pd.read_csv(io.BytesIO(raw))
    schema=SCHEMAS.setdefault(name.split('/')[-1],dict(columns=[],dtype_variants={},files_observed=0))
    schema['columns']=list(dict.fromkeys(schema['columns']+list(df.columns)))
    schema['files_observed']+=1
    for c,t in df.dtypes.items():
        schema['dtype_variants'][c]=sorted(set(schema['dtype_variants'].get(c,[])+[str(t)]))
    return df

def matrix(values,shape):
    return np.stack([np.asarray(v.tolist() if hasattr(v,'tolist') else v,dtype=np.float64).reshape(shape) for v in values])

def csv_poses(df,count):
    p=np.stack([df[[f'transforms[{j}].pos.{a}' for a in 'xyz']].to_numpy(float) for j in range(count)],axis=1)
    q=np.stack([df[[f'transforms[{j}].quat.{a}' for a in ['w','x','y','z']]].to_numpy(float) for j in range(count)],axis=1)
    return p,q

def canonical_rows(df,record,channel):
    key='_log_time_ns'
    if df[key].isna().any(): raise ValueError(f'Missing timestamp {record}/{channel}')
    if not np.issubdtype(df[key].dtype,np.integer): raise ValueError(f'Timestamp lost integer precision {record}/{channel}')
    exact=df.duplicated(keep='first')
    if exact.any(): issue('exact_duplicate_rows',record,f'{channel}: {int(exact.sum())} exact duplicates removed')
    df=df.loc[~exact].copy()
    if df[key].duplicated().any():
        issue('conflicting_timestamp',record,channel,'error')
        raise ValueError(f'Conflicting timestamps in {record}/{channel}')
    if (np.diff(df[key].to_numpy(np.int64))<0).any(): issue('source_time_reordered',record,channel)
    return df.sort_values(key,kind='stable')

def relative_times(df,origin_ns):
    # Integer subtraction precedes float conversion to avoid epoch rounding.
    return (df['_log_time_ns'].to_numpy(np.int64)-np.int64(origin_ns)).astype(float)/1e9

def segment_rows(record,ds,sample,items):
    result=[]
    for j,item in enumerate(items):
        result.append(dict(episode_uuid=record,dataset=ds,sample=sample,source_segment_index=j,
                           start_s=float(item['start_s']),end_s=float(item['end_s']),
                           duration_s=float(item['end_s'])-float(item['start_s']),
                           description=str(item.get('description','')),label_access='offline_only'))
    return result

def common_output(record,ds,sample,times,frame_ids,hands,quality,poses,segments,meta,archive_paths):
    if record not in SPLIT_MAP: raise ValueError(f'UUID absent from official split: {record}')
    split=SPLIT_MAP[record]
    if split['dataset']!=ds: raise ValueError('Dataset mismatch')
    for k in ['environment_id','scene_id','operator_id']:
        if k in meta and meta[k]!=split[k]: issue('metadata_split_conflict',record,f'{k}: {meta[k]} != {split[k]}','error')
    n=len(times)
    if n==0 or not np.isfinite(times).all(): raise ValueError('Invalid timeline')
    dt=np.r_[np.nan,np.diff(times)]
    if np.any(dt[1:]<=0): raise ValueError('Timeline not strictly increasing')
    fps=float(meta.get('fps',30.0))
    gap=np.isfinite(dt)&(dt>(3.0/fps+1e-6))
    context=dict(dataset=ds,sample=sample,episode_uuid=record,split=split['split'],environment_id=split['environment_id'])
    # Keep raw annotations separate from model-input observations.
    segs=segment_rows(record,ds,sample,segments)
    SEGMENTS.extend(segs)
    pose_frames=[]
    for name,(p,q) in poses.items():
        if len(p)!=n: raise ValueError(f'Pose timeline mismatch {name}')
        pose=pd.DataFrame(dict(**context,timestamp_s=times,frame_index=frame_ids,object=name,
                               x_source=p[:,0],y_source=p[:,1],z_source=p[:,2],
                               qw_source=q[:,0],qx_source=q[:,1],qy_source=q[:,2],qz_source=q[:,3]))
        pose_frames.append(pose)
    if pose_frames: frame(DATA/'poses'/ds/(sample+'.parquet'),pd.concat(pose_frames,ignore_index=True))
    record_bad={}
    joint_frames=[]
    for side,(p,q,names) in hands.items():
        finite_joint=np.isfinite(p).all(axis=2)
        finite_all=finite_joint.all(axis=1)
        representative_ok=finite_joint[:,0]
        bad=np.asarray(quality[side]['bad'],dtype=bool)
        known=np.asarray(quality[side]['known'],dtype=bool)
        reason=np.asarray(quality[side]['reason'],dtype=str)
        if not all(len(x)==n for x in [p,q,bad,known,reason]): raise ValueError(f'Unaligned hand data {record}/{side}: timeline={n}, lengths={[len(x) for x in [p,q,bad,known,reason]]}')
        clean_reference=finite_all&known&~bad
        cls=np.where(~representative_ok,'missing_position',np.where(~known,'unknown_quality',np.where(bad,'flagged_low_quality','qualified_reference')))
        pos=p[:,0,:]
        prev=np.vstack([np.full((1,3),np.nan),pos[:-1]])
        vel=np.divide(pos-prev,dt[:,None],out=np.full_like(pos,np.nan),where=(dt[:,None]>0))
        vel[gap]=np.nan
        speed=np.linalg.norm(vel,axis=1)
        prev_ref=np.r_[False,clean_reference[:-1]]
        d=dict(**context,timestamp_s=times,frame_index=frame_ids,hand=side,
               dt_s=dt,gap_before=gap,reference_candidate=clean_reference,
               fit_observation_candidate=finite_all,low_quality_analysis=bad&known,
               quality_known=known,is_bad_source=bad,quality_reason=reason,quality_class=cls,
               all_21_positions_finite=finite_all,representative_position_finite=representative_ok,
               missing_keypoints=(~finite_joint).sum(axis=1),
               x_source=pos[:,0],y_source=pos[:,1],z_source=pos[:,2],
               qw_source=q[:,0,0],qx_source=q[:,0,1],qy_source=q[:,0,2],qz_source=q[:,0,3],
               representative_index=0,representative_name=names[0],
               vx_backward_source_per_s=vel[:,0],vy_backward_source_per_s=vel[:,1],vz_backward_source_per_s=vel[:,2],
               speed_backward_source_per_s=speed,velocity_pair_qualified=clean_reference&prev_ref&~gap,
               coordinate_frame='world_from_feature_name' if ds=='EgoDemo' else 'native_pose_frame_pending_dictionary',
               position_unit='native_length_unit_not_independently_verified')
        h=pd.DataFrame(d)
        qnorm=np.linalg.norm(q[:,0,:],axis=1)
        h['quaternion_norm_source']=qnorm
        h['quaternion_norm_ok']=np.isfinite(qnorm)&(np.abs(qnorm-1)<=1e-3)
        HANDS.append(h)
        # Full joint numeric values preserved, with original indices and declared names.
        jdict=dict(dataset=ds,sample=sample,episode_uuid=record,split=split['split'],
                   timestamp_s=np.repeat(times,21),frame_index=np.repeat(frame_ids,21),hand=side,
                   joint_index=np.tile(np.arange(21),n),joint_name=np.tile(names,n))
        for k,a in enumerate('xyz'): jdict[a+'_source']=p[:,:,k].reshape(-1)
        for k,a in enumerate(['qw','qx','qy','qz']): jdict[a+'_source']=q[:,:,k].reshape(-1)
        jdict['position_finite']=finite_joint.reshape(-1)
        joint_frames.append(pd.DataFrame(jdict))
        record_bad[side]=dict(bad=int(bad.sum()),known=int(known.sum()),qualified=int(clean_reference.sum()),finite=int(finite_all.sum()))
        # Contiguous runs include missingness and are split at timeline gaps.
        starts=np.r_[0,np.flatnonzero((cls[1:]!=cls[:-1])|gap[1:])+1]
        ends=np.r_[starts[1:],n]
        for a,b in zip(starts,ends):
            INTERVALS.append(dict(**context,hand=side,start_s=float(times[a]),last_observation_s=float(times[b-1]),
                                  observed_span_s=float(times[b-1]-times[a]),frames=int(b-a),
                                  quality_class=cls[a],starts_at_record_boundary=bool(a==0),
                                  ends_at_record_boundary=bool(b==n)))
    frame(DATA/'joints'/ds/(sample+'.parquet'),pd.concat(joint_frames,ignore_index=True))
    RECORDS.append(dict(**context,scene_id=split['scene_id'],operator_id=split['operator_id'],
                        timestamps=n,duration_observed_s=float(times[-1]-times[0]),nominal_fps=fps,
                        median_dt_s=float(np.median(dt[1:])) if n>1 else np.nan,
                        gap_count=int(gap.sum()),max_dt_s=float(np.max(dt[1:])) if n>1 else np.nan,
                        time_start_s=float(times[0]),time_end_s=float(times[-1]),
                        semantic_segments=len(segs),task_name=meta.get('task_name',''),
                        collection_paradigm=meta.get('collection_paradigm','not_declared'),
                        left_bad_frames=record_bad['left']['bad'],right_bad_frames=record_bad['right']['bad'],
                        left_reference_frames=record_bad['left']['qualified'],right_reference_frames=record_bad['right']['qualified'],
                        source_archive=str(RAW/(ds+'.zip')),source_paths=json.dumps(archive_paths,ensure_ascii=False)))
    print(ds,sample,record[:8],split['split'],'timestamps',n,'bad L/R',record_bad['left']['bad'],record_bad['right']['bad'],flush=True)

def demo(z):
    roots=sorted(set('/'.join(n.split('/')[:2]) for n in z.namelist() if n.endswith('/annotation.json')))
    for root in roots:
        sample=root.split('/')[-1]
        info=json.loads(z.read(root+'/meta/info.json'))
        ep=pd.read_parquet(io.BytesIO(z.read(root+'/meta/episodes/chunk-000/file-000.parquet'))).iloc[0]
        record=str(ep['episode_uuid'])
        df=pd.read_parquet(io.BytesIO(z.read(root+'/data/chunk-000/file-000.parquet')))
        SCHEMAS.setdefault('EgoDemo_parquet',dict(columns=list(df.columns),features=info['features']))
        exact=df['frame_index'].duplicated()
        if exact.any(): raise ValueError('Duplicate EgoDemo frame index; investigate first')
        df=df.sort_values('timestamp',kind='stable')
        times=df.timestamp.to_numpy(float)
        ids=df.frame_index.to_numpy(np.int64)
        if info['total_frames']!=len(df) or int(ep['length'])!=len(df): issue('declared_length_mismatch',record,len(df),'error')
        badinfo=json.loads(z.read(root+'/bad_frame_ratio.json'))
        badmap={int(x['frame']):x for x in badinfo.get('hand_bad_frame_details',[])}
        if len(badmap)!=len(badinfo.get('hand_bad_frame_details',[])): issue('duplicate_quality_frame',record,'bad_frame_ratio.json','error')
        if badinfo.get('total_frames')!=len(df): issue('quality_length_mismatch',record,badinfo.get('total_frames'),'error')
        extra=set(badmap)-set(ids)
        if extra: issue('quality_frame_not_found',record,sorted(extra),'error')
        hands={}; quality={}
        for side in ['left','right']:
            key=f'observation.state.hand_{side}_world'
            p=matrix(df[key],(21,3)); q=matrix(df[key+'_rotation'],(21,4))
            names=info['features'][key]['names'][0]
            if len(names)!=21: raise ValueError('Unexpected joint count')
            hands[side]=(p,q,names)
            reasons=[badmap.get(int(i),{}).get(side+'_bad_reason') or '' for i in ids]
            quality[side]=dict(bad=np.array([bool(x) for x in reasons]),known=np.ones(len(df),bool),reason=reasons)
        poses={}
        for name,key in [('head','head_world'),('head_left_camera','head_left_camera_position'),('head_right_camera','head_right_camera_position')]:
            prefix='observation.state.'
            rot=key+'_rotation' if key=='head_world' else key.replace('_position','_rotation')
            poses[name]=(matrix(df[prefix+key],(3,)),matrix(df[prefix+rot],(4,)))
        ann=json.loads(z.read(root+'/annotation.json'))
        segs=[dict(start_s=x['start_time'],end_s=x['end_time'],description=x['description']) for x in ann.get('subtask_annotations',[])]
        cams=[]
        for key in ep.index:
            if key.startswith('camera_intrinsics/'):
                val=np.asarray(ep[key]).astype(float).reshape(-1)
                cams.append(dict(episode_uuid=record,dataset='EgoDemo',sample=sample,camera=key.split('/')[-1],
                                 original_field=key,values_source=json.dumps(val.tolist()),
                                 interpretation='ordered vector; semantic order requires dictionary'))
        frame(DATA/'camera'/'intrinsics'/('EgoDemo_'+sample+'.parquet'),pd.DataFrame(cams))
        meta={k:str(ep[k]) for k in ['environment_id','scene_id','operator_id']}
        meta.update(fps=info['fps'],task_name=str(ep['tasks'][0]) if len(ep['tasks']) else '')
        common_output(record,'EgoDemo',sample,times,ids,hands,quality,poses,segs,meta,
                      [root+'/data/chunk-000/file-000.parquet',root+'/bad_frame_ratio.json',root+'/annotation.json'])

def tables(z,ds):
    roots=sorted('/'.join(n.split('/')[:2]) for n in z.namelist() if n.endswith('/session_metadata.csv'))
    for root in roots:
        sample=root.split('/')[-1]
        session=read_csv(z,root+'/session_metadata.csv')
        md=dict(zip(session.field,session.value))
        record=str(md['task_info.episode_uuid'])
        meta={k:str(md['task_info.'+k]) for k in ['environment_id','scene_id','operator_id'] if 'task_info.'+k in md}
        meta.update(task_name=str(md.get('task_info.task_name','')),fps=float(md.get('devices[0].fps',30)),
                    collection_paradigm=str(md.get('operator.collection_method.paradigm','not_declared')))
        names={n.split('/')[-1]:n for n in z.namelist() if n.startswith(root+'/tables/')}
        channels={k:canonical_rows(read_csv(z,n),record,k) for k,n in names.items()}
        base=channels['pose_head.csv']
        origin=int(md['header.ts'])
        timeline=base['_log_time_ns'].to_numpy(np.int64)
        ids=base['header.count'].to_numpy(np.int64)
        times=relative_times(base,origin)
        hands={}; quality={}; poses={}
        bad=channels['annotation_bad_frame_pose_hand.csv'].set_index('_log_time_ns')
        if set(bad.index)!=set(timeline): issue('quality_timeline_mismatch',record,'quality will align exactly; unmatched rows remain unknown')
        b=bad.reindex(timeline)
        reason_cols=[c for c in b if re.fullmatch(r'problem_type\[\d+\]',c)]
        all_reasons=([[str(v) for v in row if pd.notna(v) and str(v)] for row in b[reason_cols].itertuples(index=False,name=None)]
                     if reason_cols else [[] for _ in range(len(b))])
        is_bad=b['is_bad'].map(lambda v: v if isinstance(v,(bool,np.bool_)) else (str(v).lower()=='true' if pd.notna(v) else None))
        for side in ['left','right']:
            d=channels[f'pose_{side}_hand.csv']
            if not np.array_equal(d['_log_time_ns'].to_numpy(np.int64),timeline):
                issue('hand_timeline_mismatch',record,side)
                d=d.set_index('_log_time_ns').reindex(timeline).reset_index()
            if d['transforms.length'].dropna().ne(21).any(): issue('hand_joint_count_mismatch',record,side,'error')
            p,q=csv_poses(d,21)
            hands[side]=(p,q,[f'keypoint_{j:02d}' for j in range(21)])
            side_reasons=[]; known=[]
            for event,flag in zip(all_reasons,is_bad):
                matched=[s.split(':',1)[1] for s in event if s.startswith(side+':')]
                unknown=any(not(s.startswith('left:') or s.startswith('right:')) for s in event)
                sufficient=(flag is not None) and (not bool(flag) or (len(event)>0 and not unknown))
                side_reasons.append('|'.join(matched)); known.append(sufficient)
            quality[side]=dict(reason=side_reasons,bad=np.array([bool(x) for x in side_reasons]),known=np.array(known))
        for obj,name in [('head','pose_head.csv'),('head_left_camera','pose_headcam.csv'),('head_right_camera','pose_right_eye_cam.csv')]:
            d=channels[name]
            if not np.array_equal(d['_log_time_ns'].to_numpy(np.int64),timeline):
                issue('body_timeline_mismatch',record,obj)
                d=d.set_index('_log_time_ns').reindex(timeline).reset_index()
            p,q=csv_poses(d,1); poses[obj]=(p[:,0,:],q[:,0,:])
        a=channels['annotation_semantic_segments.csv']
        segs=[dict(start_s=x['segment.start_time'],end_s=x['segment.end_time'],description=x['segment.subtask_description']) for _,x in a.iterrows()]
        for filename,d in channels.items():
            CHANNELS.append(dict(episode_uuid=record,dataset=ds,channel=filename,rows=len(d),
                                 exact_head_timeline=bool(np.array_equal(d['_log_time_ns'].to_numpy(np.int64),timeline)),
                                 median_log_publish_difference_ns=float((d['_log_time_ns']-d['_publish_time_ns']).median()) if '_publish_time_ns' in d else np.nan))
            if 'intrinsic' in filename or 'extrinsic' in filename:
                d=d.copy(); d['timestamp_s']=relative_times(d,origin)
                # Preserve every calibration row; no assumed static calibration or quaternion conversion.
                frame(DATA/'camera'/ds/(sample+'_'+filename.replace('.csv','.parquet')),d)
        for name in [n for n in z.namelist() if n.startswith(root+'/videos/') and n.endswith('_frames.csv')]:
            d=read_csv(z,name)
            CHANNELS.append(dict(episode_uuid=record,dataset=ds,channel='video/'+name.split('/')[-1],rows=len(d),
                                 exact_head_timeline=bool(np.array_equal(d['_log_time_ns'].to_numpy(np.int64),timeline)),
                                 median_log_publish_difference_ns=float((d['_log_time_ns']-d['video_timestamp_ns']).median())))
        common_output(record,ds,sample,times,ids,hands,quality,poses,segs,meta,
                      [names[k] for k in ['pose_left_hand.csv','pose_right_hand.csv','annotation_bad_frame_pose_hand.csv','annotation_semantic_segments.csv']])

def finish():
    records=pd.DataFrame(RECORDS)
    if records.episode_uuid.duplicated().any(): raise ValueError('Duplicate UUIDs across sources')
    if set(records.episode_uuid)!=set(SPLITS.episode_uuid): raise ValueError('Missing or extra UUIDs')
    for col in ['environment_id','scene_id']:
        counts=records.groupby(col)['split'].nunique()
        if (counts>1).any(): issue('cross_split_'+col,'',counts[counts>1].to_dict(),'error')
    states=pd.concat(HANDS,ignore_index=True).sort_values(['episode_uuid','hand','timestamp_s'],kind='stable')
    # Diagnostic speed threshold fitted ONLY to qualified training differences, never used to delete rows.
    speed=states.loc[(states['split']=='train')&states.velocity_pair_qualified,'speed_backward_source_per_s'].dropna()
    med=float(speed.median()); mad=float((speed-med).abs().median()); threshold=med+8*1.4826*mad
    states['speed_diagnostic_flag']=states.speed_backward_source_per_s>threshold
    for split in ['train','validation','test']:
        part=states.loc[states['split']==split]
        frame(DATA/'splits'/(split+'_hand_observations.parquet'),part)
    # Compact CSV exports are convenient; full joint arrays remain in partitioned Parquet.
    states.to_csv(DATA/'hand_observations.csv.gz',index=False,compression='gzip')
    records.to_csv(DATA/'record_index_generated.csv',index=False,encoding='utf-8-sig')
    segments=pd.DataFrame(SEGMENTS)
    segments.to_csv(DATA/'offline_labels'/'semantic_segments_from_raw.csv',index=False,encoding='utf-8-sig')
    intervals=pd.DataFrame(INTERVALS)
    intervals.to_csv(DATA/'quality_intervals.csv',index=False,encoding='utf-8-sig')
    pd.DataFrame(CHANNELS).to_csv(AUDIT/'channel_alignment.csv',index=False,encoding='utf-8-sig')
    checks=SOURCES.merge(segments,on=['episode_uuid','source_segment_index'],how='outer',suffixes=('_official','_raw'),indicator=True)
    checks['time_match']=(checks.start_s_official-checks.start_s_raw).abs().le(1e-6)&(checks.end_s_official-checks.end_s_raw).abs().le(1e-6)
    checks['description_match']=checks.description_official.fillna('').eq(checks.description_raw.fillna(''))
    checks.to_csv(AUDIT/'semantic_crosscheck.csv',index=False,encoding='utf-8-sig')
    if not (checks['_merge'].eq('both')&checks.time_match).all(): issue('semantic_index_mismatch','',checks.loc[~checks.time_match,['episode_uuid','source_segment_index']].to_dict('records'),'error')
    if not checks.description_match.all(): issue('semantic_description_difference','',int((~checks.description_match).sum()))
    grouped=states.groupby(['dataset','split','hand'],observed=True).agg(
        observations=('timestamp_s','size'),finite_positions=('all_21_positions_finite','sum'),
        bad_frames=('is_bad_source','sum'),known_quality=('quality_known','sum'),
        reference_candidates=('reference_candidate','sum'),speed_diagnostic_flags=('speed_diagnostic_flag','sum'))
    grouped.reset_index().to_csv(AUDIT/'quality_summary.csv',index=False,encoding='utf-8-sig')
    for ds,g in records.groupby('dataset'):
        expected={'EgoDemo':(31,16414),'EgoPro':(14,17642),'EgoStandard':(24,32014)}[ds]
        if (len(g),int(g.timestamps.sum()))!=expected: issue('statement_counts_mismatch','',f'{ds}: {(len(g),int(g.timestamps.sum()))} != {expected}','error')
    bysplit=records.groupby('split').agg(records=('episode_uuid','size'),environments=('environment_id','nunique'),timestamps=('timestamps','sum')).to_dict('index')
    for split,n in [('train',16),('validation',4),('test',4)]:
        if bysplit[split]['environments']!=n: issue('split_environment_count','',split,'error')
    overlaps={}
    for key in ['environment_id','scene_id','operator_id']:
        sets={s:set(records.loc[records['split']==s,key]) for s in ['train','validation','test']}
        overlaps[key]={a+'__'+b:sorted(sets[a]&sets[b]) for a,b in [('train','validation'),('train','test'),('validation','test')]}
    summary=dict(records=len(records),environments=int(records.environment_id.nunique()),
                 unique_timestamps=int(records.timestamps.sum()),hand_observations=len(states),
                 joint_observations=int(len(states)*21),segments=len(segments),eligible_segments=int(pd.to_numeric(SOURCES.eligible).sum()),
                 split_counts=bysplit,dataset_counts=records.groupby('dataset').agg(records=('episode_uuid','size'),timestamps=('timestamps','sum')).to_dict('index'),
                 bad_hand_observations=int(states.is_bad_source.sum()),unknown_quality=int((~states.quality_known).sum()),
                 nonfinite_hand_observations=int((~states.all_21_positions_finite).sum()),
                 reference_candidate_observations=int(states.reference_candidate.sum()),
                 gap_hand_observations=int(states.gap_before.sum()),
                 speed_diagnostic=dict(training_median=med,training_mad=mad,threshold=threshold,formula='median + 8*1.4826*MAD; flag only; native_length_unit/s'),
                 quaternion_norm_flags=int((~states.quaternion_norm_ok).sum()),
                 semantic_time_matches=int(checks.time_match.sum()),overlaps=overlaps,
                 errors=sum(x['severity']=='error' for x in ISSUES),warnings=sum(x['severity']=='warning' for x in ISSUES),
                 units_verified=False,anatomical_joint_mapping_verified_for_csv_sources=False,
                 interpolation=False,smoothing=False,statistical_outlier_deletion=False,
                 test_model_evaluation=False,python=platform.python_version(),pandas=pd.__version__,numpy=np.__version__)
    summary['package_limitations']=[
        'Data_Documentation/, file_manifest.csv, tasks_and_evaluation.md are absent from the supplied archives; original Problem_3_Requirements.pdf is available.',
        'EgoPro/EgoStandard numerical data are supplied as decoded CSV tables; no MCAP containers are present.',
        'Coordinate units and anatomical names for CSV joint indices need external confirmation; raw values and indices are preserved.',
        'Three operator IDs occur in both training and test; environment and scene splits do not overlap.'
    ]
    (AUDIT/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
    (AUDIT/'issues.json').write_text(json.dumps(ISSUES,ensure_ascii=False,indent=2),encoding='utf-8')
    (AUDIT/'source_schema_inventory.json').write_text(json.dumps(SCHEMAS,ensure_ascii=False,indent=2),encoding='utf-8')
    (AUDIT/'preprocessing_config.json').write_text(json.dumps(dict(
        version='2026-11-20-v1',gap_threshold='3/nominal_fps seconds plus 1e-6 tolerance',
        representative='source keypoint index 0; anatomical name only when explicitly declared',
        timestamp_rule='integer nanosecond subtraction before converting to seconds; EgoDemo native seconds retained',
        quaternion_rule='source scalar field names retained; no normalization or sign flipping',
        reference_candidate_rule='all 21 xyz finite AND known hand quality AND no source bad flag',
        model_feature_exclusions=['UUIDs','sample names','environment identifiers','future segment endpoints','full semantic descriptions','offline label tables'],
        speed_threshold_fit_split='train only; diagnostic, never auto-delete',
        missing_values='preserve; no interpolation, backfill or future smoothing',
        stage_labels='offline only; not merged into hand-observation inputs',
        information_replay='mask raw inputs first and recompute backward derived features; precomputed full-record features must not bypass masking',
        ai_assistance='OpenAI Codex used for preprocessing scripts; user must verify and disclose actual use'),ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in summary.items() if k!='overlaps'},ensure_ascii=False,indent=2),flush=True)
    if summary['errors']: raise ValueError('Audit found errors; see issues.json')

if __name__=='__main__':
    for ds in ['EgoDemo','EgoPro','EgoStandard']:
        with zipfile.ZipFile(RAW/(ds+'.zip')) as z:
            if ds=='EgoDemo': demo(z)
            else: tables(z,ds)
    finish()
