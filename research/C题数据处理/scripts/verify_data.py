"""Independent round-trip and split checks for prepared observations."""
from pathlib import Path
import json,io,zipfile
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'processed'
raw=ROOT/'source/Restocking_Problem_and_Data_EN/Raw_Data'
records=pd.read_csv(P/'record_index_generated.csv')
official=pd.read_csv(ROOT/'metadata/Restocking_Problem_and_Data_EN/Restocking_Tasks_and_Constraints/record_split.csv')
checks=[]
positions=0; rotations=0
with_archives={ds:zipfile.ZipFile(raw/(ds+'.zip')) for ds in records.dataset.unique()}
for rec in records.itertuples():
    ds=rec.dataset; sample=rec.sample; z=with_archives[ds]
    prepared=pd.read_parquet(P/'joints'/ds/(sample+'.parquet'))
    if ds=='EgoDemo':
        source=pd.read_parquet(io.BytesIO(z.read(f'{ds}/{sample}/data/chunk-000/file-000.parquet'))).sort_values('timestamp',kind='stable')
    for side in ['left','right']:
        part=prepared.loc[prepared.hand==side]
        if ds=='EgoDemo':
            original=np.stack([np.stack(x.tolist()).astype(float) for x in source[f'observation.state.hand_{side}_world']])
            original_q=np.stack([np.stack(x.tolist()).astype(float) for x in source[f'observation.state.hand_{side}_world_rotation']])
        else:
            source=pd.read_csv(io.BytesIO(z.read(f'{ds}/{sample}/tables/pose_{side}_hand.csv'))).sort_values('_log_time_ns',kind='stable')
            original=source[[f'transforms[{j}].pos.{a}' for j in range(21) for a in 'xyz']].to_numpy(float).reshape(-1,21,3)
            original_q=source[[f'transforms[{j}].quat.{a}' for j in range(21) for a in ['w','x','y','z']]].to_numpy(float).reshape(-1,21,4)
        actual=part[['x_source','y_source','z_source']].to_numpy().reshape(-1,21,3)
        actual_q=part[['qw_source','qx_source','qy_source','qz_source']].to_numpy().reshape(-1,21,4)
        assert np.array_equal(original,actual,equal_nan=True),(rec.episode_uuid,side,'positions changed')
        assert np.array_equal(original_q,actual_q,equal_nan=True),(rec.episode_uuid,side,'rotations changed')
        positions+=original.size; rotations+=original_q.size
    checks.append(dict(episode_uuid=rec.episode_uuid,dataset=ds,position_roundtrip=True,rotation_roundtrip=True,rows=len(prepared)))

states=pd.concat([pd.read_parquet(P/'splits'/(s+'_hand_observations.parquet')) for s in ['train','validation','test']],ignore_index=True)
assert len(states)==2*records.timestamps.sum()==132140
assert records.timestamps.sum()==66070 and len(records)==69
assert not states.duplicated(['episode_uuid','hand','timestamp_s']).any()
assert set(states.episode_uuid)==set(official.episode_uuid)
assert (states.reference_candidate==(states.all_21_positions_finite&states.quality_known&~states.is_bad_source)).all()
assert states.groupby('environment_id')['split'].nunique().max()==1
assert records.groupby('scene_id')['split'].nunique().max()==1
assert states.groupby('episode_uuid')['split'].nunique().max()==1
assert states.is_bad_source.sum()==1000
assert all(states.groupby(['episode_uuid','hand']).timestamp_s.apply(lambda s:(np.diff(s)>0).all()))
for _,g in states.groupby(['episode_uuid','hand']):
    pos=g[['x_source','y_source','z_source']].to_numpy()
    dt=np.r_[np.nan,np.diff(g.timestamp_s)]
    expected=np.divide(np.vstack([np.full((1,3),np.nan),np.diff(pos,axis=0)]),dt[:,None],out=np.full_like(pos,np.nan),where=(dt[:,None]>0))
    expected[g.gap_before.to_numpy()]=np.nan
    got=g[['vx_backward_source_per_s','vy_backward_source_per_s','vz_backward_source_per_s']].to_numpy()
    assert np.allclose(expected,got,equal_nan=True)

segments=pd.read_csv(P/'offline_labels/semantic_segments_from_raw.csv')
cross=pd.read_csv(ROOT/'audit/semantic_crosscheck.csv')
assert len(segments)==349 and cross.time_match.all() and cross.description_match.all()
tasks=pd.read_csv(ROOT/'metadata/Restocking_Problem_and_Data_EN/Restocking_Tasks_and_Constraints/tasks.csv')
assert tasks.groupby('case_id').size().to_dict()=={'S1':8,'S2':12,'S3':16}
for row in tasks.fillna('').itertuples():
    predecessors=row.predecessors.split('|') if row.predecessors else []
    assert set(predecessors).issubset(set(tasks.loc[tasks.case_id==row.case_id,'job_id']))

pd.DataFrame(checks).to_csv(ROOT/'audit/roundtrip_verification.csv',index=False,encoding='utf-8-sig')
result=dict(passed=True,records_verified=len(checks),coordinate_values_compared=positions,quaternion_values_compared=rotations,
            hand_observations_verified=len(states),joint_observations_verified=sum(x['rows'] for x in checks),
            official_environment_split=True,source_value_roundtrip_exact=True,backward_differences_causal=True,
            semantic_intervals_verified=len(segments),task_graph_references_valid=True,
            no_interpolation=True,no_smoothing=True,no_model_test_evaluation=True)
(ROOT/'audit/verification.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
