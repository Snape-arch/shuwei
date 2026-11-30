"""Train-only exploratory figures and a source-linked preprocessing report."""
from pathlib import Path
import json,collections,platform,zipfile
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pyarrow

ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'processed'; A=ROOT/'audit'; F=ROOT/'figures'
F.mkdir(exist_ok=True)
s=json.loads((A/'summary.json').read_text(encoding='utf-8'))
integrity=json.loads((ROOT/'integrity.json').read_text(encoding='utf-8'))
verified=json.loads((A/'verification.json').read_text(encoding='utf-8'))
assert all(x['passed'] for x in integrity) and verified['passed']
records=pd.read_csv(P/'record_index_generated.csv')
quality=pd.read_csv(A/'quality_summary.csv')
train=pd.read_parquet(P/'splits/train_hand_observations.parquet')
alignment=pd.read_csv(A/'channel_alignment.csv')

# Preserve semantics of native keypoint index zero. It is not asserted to be an object pose.
datasets=['EgoDemo','EgoPro','EgoStandard']
fig,axes=plt.subplots(3,2,figsize=(13,11),constrained_layout=True)
selected=[]
for row,ds in enumerate(datasets):
    candidates=records.loc[(records.dataset==ds)&(records['split']=='train')].copy()
    candidates['bad_total']=candidates.left_bad_frames+candidates.right_bad_frames
    rec=candidates.sort_values(['bad_total','episode_uuid'],ascending=[False,True]).iloc[0]
    selected.append({'dataset':ds,'episode_uuid':rec.episode_uuid,'sample':rec['sample'],'split':'train'})
    g=train.loc[train.episode_uuid==rec.episode_uuid]
    for side,color in [('left','#2563eb'),('right','#ea580c')]:
        h=g.loc[g.hand==side]
        axes[row,0].plot(h.x_source,h.y_source,color=color,lw=.9,alpha=.8,label=side)
        bad=h.loc[h.is_bad_source]
        axes[row,0].scatter(bad.x_source,bad.y_source,color=color,s=12,marker='x')
        axes[row,1].plot(h.timestamp_s,h.speed_backward_source_per_s,color=color,lw=.8,label=side)
        axes[row,1].scatter(bad.timestamp_s,bad.speed_backward_source_per_s,color=color,s=12,marker='x')
    axes[row,0].set(title=f'{ds}: native XY trajectory, index 0',xlabel='X (native unit)',ylabel='Y (native unit)')
    axes[row,0].axis('equal')
    axes[row,1].set(title='Backward-difference speed; crosses = source low quality',xlabel='Time (s)',ylabel='Speed (native unit/s)')
    for ax in axes[row]: ax.grid(alpha=.2); ax.legend(fontsize=8)
fig.suptitle('Training records only: trajectories and source quality flags',fontsize=15)
fig.savefig(F/'training_trajectory_quality.png',dpi=150)
plt.close(fig)
(A/'figure_records.json').write_text(json.dumps(selected,ensure_ascii=False,indent=2),encoding='utf-8')

fig,axes=plt.subplots(1,3,figsize=(14,4.3),constrained_layout=True)
records.groupby(['dataset','split']).size().unstack(fill_value=0).reindex(datasets).plot.bar(ax=axes[0],rot=15,color=['#64748b','#2563eb','#f59e0b'])
axes[0].set(title='Official record split',ylabel='Records',xlabel='')
tq=train.groupby(['dataset','hand']).is_bad_source.mean().mul(100).unstack().reindex(datasets)
tq.plot.bar(ax=axes[1],rot=15,color=['#2563eb','#ea580c'])
axes[1].set(title='Training source low-quality rate',ylabel='Hand observations (%)',xlabel='')
for ds,color in zip(datasets,['#2563eb','#ea580c','#059669']):
    r=records.loc[(records.dataset==ds)&(records['split']=='train')]
    axes[2].scatter(np.full(len(r),datasets.index(ds)),r.duration_observed_s,color=color,s=20,alpha=.7)
axes[2].set(xticks=range(3),xticklabels=datasets,title='Training recording durations',ylabel='Observed duration (s)')
for ax in axes: ax.grid(axis='y',alpha=.2)
fig.savefig(F/'data_overview.png',dpi=150)
plt.close(fig)

inventory=json.loads((ROOT/'package_inventory.json').read_text(encoding='utf-8'))
allpaths=[x['path'] for x in inventory]
for ds in datasets:
    allpaths.extend(x['path'] for x in json.loads((ROOT/(ds+'_inventory.json')).read_text(encoding='utf-8')))
expected=['file_manifest.csv','Data_Documentation/record_index.csv','Data_Documentation/record_split.csv',
          'Data_Documentation/attachment_guide.md','Data_Documentation/missing_observation_experiments.md',
          'Restocking_Tasks_and_Constraints/tasks_and_evaluation.md']
gaps=[x for x in expected if not any(n.endswith(x) for n in allpaths)]
(A/'documentation_gaps.json').write_text(json.dumps({'absent_from_supplied_archives':gaps,
     'available_protocol':'metadata/Restocking_Problem_and_Data_EN/Restocking_Tasks_and_Constraints/Problem_3_Requirements.pdf',
     'generated_manifest_is_not_official':True},ensure_ascii=False,indent=2),encoding='utf-8')

counts=records.groupby(['dataset','split']).agg(records=('episode_uuid','size'),timestamps=('timestamps','sum')).reset_index()
counts.to_csv(A/'source_split_counts.csv',index=False,encoding='utf-8-sig')
qr=quality.groupby('dataset')[['observations','bad_frames','reference_candidates']].sum().reindex(datasets)
operator_overlap=s['overlaps']['operator_id']['train__test']
speed_flags=int(quality.speed_diagnostic_flags.sum())
processed_bytes=sum(p.stat().st_size for p in P.rglob('*') if p.is_file())
dictionary={
 'timestamp_s':'记录内部源时间秒。CSV来源先对int64纳秒做减法再转秒；EgoDemo保留原浮点秒。未重采样。',
 'frame_index':'源帧号或消息header.count；不凭文件夹名称推测episode_uuid。',
 'episode_uuid':'从源元数据读取并与官方划分交叉核验。仅溯源和分组，不作在线策略输入。',
 'sample':'包内存储文件夹标识，可能与episode_uuid不同。',
 'environment_id / split':'官方环境划分；不作为默认预测特征。',
 'x_source,y_source,z_source':'原始关键点索引0的位置，不改变值、坐标轴或尺度。长度单位尚待独立确认。',
 'qw_source,qx_source,qy_source,qz_source':'按源列名或EgoDemo声明的分量次序保存；未归一化或平滑。',
 'representative_index':'初步统一保存索引0供观察；CSV来源的解剖名称尚未确认，最终代表点需队员确定。',
 'reference_candidate':'21个位置均有限、质量标记可解释且该手未被标坏。只是记录参考候选，不是物理真值。',
 'fit_observation_candidate':'21个位置均有限。是否纳入低质量拟合及如何加权，由后续模型方案决定。',
 'is_bad_source / quality_reason':'从原始质量标记按左右手解析；未用速度异常替代来源标签。',
 'quality_known':'质量标签能否明确解释到该手。当前全部为真；不表示坐标没有误差。',
 'quality_class':'qualified_reference、flagged_low_quality、missing_position或unknown_quality。',
 'dt_s / gap_before':'后向时间差；超过3个标称采样周期记长间断，不插值跨越。',
 'vx_backward_source_per_s等':'当前与上一帧的后向差分；首帧和长间断处保留NaN。第二问遮蔽时必须从当时可见数据重新计算。',
 'velocity_pair_qualified':'当前和上一观测均为参考候选且未跨长间断；仅为后续使用提示。',
 'speed_diagnostic_flag':'仅以训练集参考差分计算median+8*1.4826*MAD，标记但不删除。',
 'quaternion_norm_ok':'模长距1不超过0.001的检查；模长合格不能证明分量顺序或真实朝向正确。',
 'offline_labels/':'完整语义、起止时刻、时长，供离线解释与评价，不能整体喂入第二/三问在线策略。',
 'quality_intervals.csv':'连续质量类别区间；observed_span_s是末首观测时刻之差，单帧为0，不冒充完整遮挡时长。',
 'joints/':'保留全部21点位置与旋转，按来源、原始样本分区；非只保留代表点。',
 'poses/ / camera/':'保存头部、左右头部相机位姿与可用标定序列。没有补造手腕世界外参。'
}
(ROOT/'字段说明.json').write_text(json.dumps(dictionary,ensure_ascii=False,indent=2),encoding='utf-8')

lines=[
 'C题数据确认与预处理报告',
 '日期：2026-11-20',
 '',
 '一、结论',
 '已完成三套原始包的完整性检查、全部69条记录的读取与对齐、官方划分核验、数值标准化存储、质量标记解析和初步观察。',
 '已保存可复现脚本。原始下载包保留，未覆盖观测值；没有执行模型训练、测试集模型评价、插值或平滑。',
 '三套原始压缩包总大小与题面一致，但提供包的说明附件目录与英文题面不完全一致，详见第四部分。',
 '',
 '二、数量与完整性',
 f"记录：{s['records']}；环境：{s['environments']}；源时间戳：{s['unique_timestamps']:,}。",
 f"按双手展开：{s['hand_observations']:,}条观测；按21关键点展开：{s['joint_observations']:,}条观测。",
 '来源 | 记录数 | 时间戳 | 双手观测 | 来源低质量标记',
]
for ds in datasets:
    d=s['dataset_counts'][ds]
    lines.append(f"{ds} | {d['records']} | {d['timestamps']:,} | {int(qr.loc[ds,'observations']):,} | {int(qr.loc[ds,'bad_frames'])}")
lines += ['', '三套原始包共5,834,008,305字节。外层与已解出的内部ZIP通过CRC对应检查，三个原始包全部成员CRC读取通过。',
          '这些检查证明内部传输与解包一致性，不是组委会公开SHA256认证；当前未提供官方散列清单。',
          '自生成SHA256清单：archive_manifest_generated.csv；校验明细：integrity.json。',
          '', '划分 | 记录数 | 环境数 | 源时间戳']
for split in ['train','validation','test']:
    c=s['split_counts'][split]
    lines.append(f"{split} | {c['records']} | {c['environments']} | {c['timestamps']:,}")
lines += ['',
 '环境和scene没有跨集合重叠。训练与测试有3个operator_id重叠，符合题面已提示的限制，不能称为完全未见人员验证。',
 f"共有{s['segments']}个原始语义区间，{s['eligible_segments']}个符合共同抽样的时长条件；全部区间起止时间及文字与官方源索引相符。",
 '共同任务表共36个任务，S1/S2/S3分别8/12/16个，前置任务引用核对通过。',
 '', '三、初步观察与处理',
 f"1. 手部位置字段均可解析且数值有限；但仍有{s['bad_hand_observations']:,}个时间戳×单手观测有原始低质量标记，占{s['bad_hand_observations']/s['hand_observations']:.4%}。",
 '   低质量原因包括occlusion和near edge。它们全部保留，未通过补值把它们伪装为合格观测。',
 f"   当前参考候选共{s['reference_candidate_observations']:,}条，是质量标记下的含噪记录参考，不是手或商品物理真值。",
 '2. 不需要因为数据包体积较大就先训练视觉模型。实际包中EgoPro/EgoStandard已导出CSV数值表，EgoDemo为Parquet。',
 '   原始包内没有MCAP容器；MP4视频仍保留在原ZIP中，本次CRC全检但没有完整解码所有视频。',
 '3. 使用原始时间；CSV来源先做整数纳秒减法，再换算相对秒。没有统一成固定30Hz网格，部分记录约25Hz。',
 f"   超过3个标称周期的时间间断为{s['gap_hand_observations']}个双手展开观测；首帧差分保留NaN。",
 '   核对过EgoPro/EgoStandard轨迹、质量、相机与视频帧索引时间轴；语义事件为稀疏时间，不能要求每帧一条。',
 f"4. 训练参考差分产生的速度诊断阈值为{s['speed_diagnostic']['threshold']:.9f}原始长度单位/秒，标记{speed_flags}条观测。",
 '   只作为检查线索，不作为错误标签，没有据此删数据或重新选择测试集。',
 '5. 保留全部21关键点和旋转，同时提供索引0的紧凑观察表。该选择可替换，尚不作为队伍最终状态定义。',
 '   仅EgoDemo元数据提供完整解剖点名；CSV来源仅有索引，暂用keypoint_00等名称，未伪造对应关系。',
 '6. 质量事件稀少，仅报告高准确率容易产生误导。训练集图示用于观察，不用测试表现反复调模型。',
 '', '四、已确认的附件和解释边界',
 '当前提供包未包含以下题面所列文件：']
lines += ['- '+p for p in gaps]
lines += [
 '已提供Restocking_Tasks_and_Constraints/record_split.csv，可按官方划分继续处理；不要另造划分。',
 '已提供Problem_3_Requirements.pdf，包含详细协议，可用于核对第三问规则；没有将其擅自改名为官方缺失文件。',
 '实际数据包没有独立字段字典，坐标长度单位、CSV关键点的完整解剖映射仍需官方说明确认。',
 '因此位置字段保留_source后缀，未强行标成米，也未把不同记录世界原点拼成统一场地。',
 '本地数据包里的元数据、视频与CSV保留来源信息；未访问其他账户，也未向外部平台上传。',
 '', '五、已完成的验证',
 f"独立重新读取全部69条源记录，逐值比较{verified['coordinate_values_compared']:,}个坐标值及{verified['quaternion_values_compared']:,}个四元数分量，转换前后一致。",
 '核对双手与关键点行数、唯一键、时间顺序、参考候选条件、因果后向差分、官方环境划分、语义区间和任务前置关系。',
 '验证结果：audit/verification.json；逐记录明细：audit/roundtrip_verification.csv。',
 '该验证证明读取与转换一致，不证明原始观测无误或模型已经准确。',
 '', '六、主要输出及使用',
 'processed/splits/train_hand_observations.parquet：训练观测。',
 'processed/splits/validation_hand_observations.parquet：验证观测。',
 'processed/splits/test_hand_observations.parquet：测试观测；保留冻结后评价用途。',
 'processed/joints/：全部21点位置、旋转；69个分区文件。',
 'processed/poses/、processed/camera/：头部和相机位姿、原始标定数值序列。',
 'processed/hand_observations.csv.gz：紧凑双手观察表的压缩CSV。',
 'processed/record_index_generated.csv：自生成记录索引，含原始文件与官方划分映射。',
 'processed/offline_labels/：完整语义区间，单独保存以避免在线信息泄漏。',
 'processed/quality_intervals.csv：连续质量状态区间。',
 'audit/：结构、对齐、交叉核查、验证及摘要。',
 'figures/data_overview.png、figures/training_trajectory_quality.png：数据概览及训练片段轨迹图。',
 '字段说明.json：每列含义、单位状态及使用边界。',
 f'处理数据约{processed_bytes/1e6:.1f}MB，原始视频仍可从保留的ZIP按需读取。',
 '', '下一步可直接读取训练观测与全21点表，队伍自行确定最终代表点和状态定义，再实施第一问基线。',
 '第二问人工遮蔽时，必须同步隐藏相应派生特征并重新计算；不能直接使用全观测表中的速度。',
 '第三问策略输入必须排除完整源标识、语义描述、片段终点、总时长与未来数据，具体遵守原始协议。',
 '付费复核并不是打开本地完整文件读取未来；当前预处理结果并未授予策略额外信息。',
 '', '七、复现',
 '在项目根目录运行：python C题数据处理/scripts/run_pipeline.py',
 '重新执行全包CRC检查时加：--full-integrity',
 f'Python {platform.python_version()}；numpy {np.__version__}；pandas {pd.__version__}；pyarrow {pyarrow.__version__}；matplotlib {matplotlib.__version__}。',
 '依赖列于requirements.txt。脚本和报告含AI辅助实现，应在参赛实际使用时按规则核验、记录及披露。',
 '尚未确认的单位、点名和缺失说明文件，不通过猜测补齐。'
]
(ROOT/'数据确认与处理报告.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')
(ROOT/'requirements.txt').write_text(f'numpy=={np.__version__}\npandas=={pd.__version__}\npyarrow=={pyarrow.__version__}\nmatplotlib=={matplotlib.__version__}\n',encoding='utf-8')
print('Report and two figures saved; transformed data bytes:',processed_bytes)
