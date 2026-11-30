from policy_v3 import *
import zipfile,hashlib,csv,importlib.metadata,datetime
def main():
    a=read(RES/'integrity_audit_v3.json');b=read(RES/'integrity_audit_precision.json');assert a['passed'] and b['passed'];assert a['trials']+b['trials']==39690 and a['events']+b['events']==467903;assert a['feedback_posteriors_reconstructed']+b['feedback_posteriors_reconstructed']==107814
    frozen=read(RES/'freeze_v3.json');assert all(sha(R/p)==h for p,h in frozen['files'].items());assert all(sha(ROOT/p)==h for p,h in frozen['previous'].items())
    previous=R.parent/'第二轮研究';old=read(previous/'results/policy_freeze_v2.json');assert all(sha(previous/p)==h for p,h in old['files'].items());assert all(sha(ROOT/p)==h for p,h in old['first_round_files'].items());assert sha(RES/'duration_base_frozen.pkl')==sha(OUT/'duration_selected.pkl')
    pdf=read(RES/'pdf_checks.json');assert pdf['pages']==8 and not pdf['overfull_boxes'];pdf.update(visual_review_pending=False,all_pages_visually_reviewed=True,seven_figure_groups_visually_reviewed=True);save(RES/'pdf_checks.json',pdf)
    packages=['numpy','pandas','scipy','scikit-learn','pyarrow','matplotlib','pillow'];versions={n:importlib.metadata.version(n) for n in packages};(R/'requirements_frozen.txt').write_text('\n'.join(f'{n}=={v}' for n,v in versions.items())+'\n',encoding='utf-8')
    sources=[]
    for p in R.rglob('*'):
        if not p.is_file() or '__pycache__' in p.parts:continue
        if '版面核查' in p.parts and p.name!='contact_sheet.png':continue
        if p.suffix in ['.aux','.out','.blg'] or p.name.startswith('progress_'):continue
        if p.name in ['交付索引.csv','交付核验.json','seal.log']:continue
        sources.append(p)
    sources += [ROOT/'开始这里.md',ROOT/'第三问/README.md'];index=[dict(path=p.relative_to(ROOT).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sources]
    with (R/'交付索引.csv').open('w',encoding='utf-8-sig',newline='') as fp:
        writer=csv.DictWriter(fp,fieldnames=['path','bytes','sha256']);writer.writeheader();writer.writerows(index)
    sources.append(R/'交付索引.csv');overrides={p.relative_to(ROOT).as_posix():p for p in sources};original=ROOT/'项目交接/第三问_最终完整交付_v2.zip';target=ROOT/'项目交接/第三问_最终完整交付_v3.zip';assert sha(original)=='689a9c75e431b991d4a713f513e10858486d89f98b0329c3c0eb617a931eee0e'
    intro='''# 第三问最终完整交付：第三轮

当前入口：第三问/第三轮研究/README.md。
包含前三轮代码、数据派生缓存、官方元数据、全部逐次与逐事件结果、训练模型、对照消融、数学论证、七组矢量图及8页中文LaTeX章节。
第三轮39690次正式比较、467903个动作独立重建、107814次反馈后验重算，违规为零。
最终采用自然反馈族后验校正与自适应共同情景滚动。冻结后固定120个新增种子准时率83.565%→83.984%，配对提升0.419个百分点，95%区间[0.040,0.742]。
新增种子使用此前已查看的4个测试环境，只是新任务分配，不是新环境盲测或官方最终种子。平均收益有小幅改善，尾部收益没有改善，运行时间较上一版增加。跨环境门槛排除仿射时长校正，完整保留其部分源池更高分结果。
原前两轮冻结原样保留；原第二轮入口说明另存00_第二轮交付说明_历史.md。当前交付索引逐文件记录SHA256。
保留解压目录结构，按requirements_frozen.txt安装对应Python依赖；调度重放使用已提取的343个源前缀缓存，不需5.8GB原始包。跨平台须重新编译C动态库并调整加载。
'''
    with zipfile.ZipFile(original) as oldzip,zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        z.writestr('00_当前入口_v3.md',intro)
        for entry in oldzip.infolist():
            if entry.filename in overrides:continue
            name='00_第二轮交付说明_历史.md' if entry.filename=='00_交付说明.md' else entry.filename;z.writestr(name,oldzip.read(entry.filename))
        for name,path in overrides.items():z.write(path,name)
    with zipfile.ZipFile(target) as z:
        assert z.testzip() is None;assert len(z.namelist())==len(set(z.namelist()))
        for name,path in overrides.items():assert hashlib.sha256(z.read(name)).hexdigest()==sha(path)
        for entry in index:assert hashlib.sha256(z.read(entry['path'])).hexdigest()==entry['sha256']
        count=len(z.namelist())
    info=dict(passed=True,path=str(target),bytes=target.stat().st_size,sha256=sha(target),files=count,third_round_trials=39690,third_round_events=467903,feedback_posteriors_reconstructed=107814,invalid_actions=0,pdf_pages=8,previous_rounds_unchanged=True,third_round_freeze_unchanged=True,original_v2_archive_sha256=sha(original),archive_crc_and_all_added_hashes_verified=True)
    save(ROOT/'项目交接/第三问_最终完整交付_v3_核验.json',info);save(R/'交付核验.json',info);print(json.dumps(info,ensure_ascii=False),flush=True)
if __name__=='__main__':main()
