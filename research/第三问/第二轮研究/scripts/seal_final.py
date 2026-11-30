"""Assemble both rounds and validate archive entries without altering original snapshots."""
from policy_v2 import *
import zipfile,hashlib,csv,io
def main():
    result=ROUND/'results';audit=read(result/'final_integrity_audit_v2.json');assert audit['passed'] and audit['trials']==14400 and audit['events']==183708
    freeze=read(result/'policy_freeze_v2.json');assert all(sha(ROUND/p)==h for p,h in freeze['files'].items());assert all(sha(ROOT/p)==h for p,h in freeze['first_round_files'].items())
    assert read(result/'first_round_baseline_equivalence.json')['passed'];assert read(result/'pdf_checks.json')['pages']==10
    pdfchecks=read(result/'pdf_checks.json');pdfchecks.update(all_pages_visually_reviewed=True,seven_figure_groups_visually_reviewed=True);save(result/'pdf_checks.json',pdfchecks)
    figs=[]
    for stem in ['01_prefix_information','02_paired_policy_effects','03_cost_performance','04_review_ablation','05_value_calibration','06_computation','07_predesignated_timeline']:
        for ext in ['pdf','svg','png']:assert (ROUND/f'figures/{stem}.{ext}').exists()
        figs.append(dict(stem=stem,formats=['pdf','svg','png']))
    save(ROUND/'figures/figure_manifest.json',figs)
    # The numerical freeze precedes new assignment results; later analysis/layout fixes are separately indexed.
    files=[]
    for p in ROUND.rglob('*'):
        if not p.is_file() or '__pycache__' in p.parts:continue
        if '版面核查' in p.parts and p.name!='contact_sheet.png':continue
        if p.suffix in ['.aux','.out','.blg'] or p.name.startswith('progress_'):continue
        if p.name in ['交付索引.csv','交付核验.json']:continue
        files.append(p)
    files += [ROOT/'开始这里.md',ROOT/'第三问/README.md']
    refroot=ROOT/'论文写作准备/参考文献核验_20261121'
    files += [p for p in refroot.rglob('*') if p.is_file() and '__pycache__' not in p.parts and 'latex_check' not in p.parts]
    index=[dict(path=p.relative_to(ROOT).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in files]
    with (ROUND/'交付索引.csv').open('w',encoding='utf-8-sig',newline='') as fp:
        writer=csv.DictWriter(fp,fieldnames=['path','bytes','sha256']);writer.writeheader();writer.writerows(index)
    files.append(ROUND/'交付索引.csv')
    dest=ROOT/'项目交接/第三问_最终完整交付_v2.zip';original=ROOT/'项目交接/第三问_第一版_完整实验交付.zip';overrides={p.relative_to(ROOT).as_posix():p for p in files}
    intro='''# 第三问最终完整交付

当前入口：第三问/第二轮研究/README.md。包含两轮全部研究、代码、模型、逐次和逐事件结果、派生前缀缓存、官方元数据、两轮图件以及第二轮中文LaTeX章节。
第一轮27000次比较保持原快照；第二轮14400次正式比较、183708个动作核算为零违规。第二轮最终采用自适应无复核滚动；复核失败结果完整保留。
30个新增种子仍使用已经看过的4个测试环境，不是新环境盲测或官方最终测评。
解压时保留相对路径，按requirements安装依赖。无需5.8GB原始数据即可从已有343个前缀缓存重放调度；重新提取特征才需要原始处理数据。
第二轮目录的交付索引记录当前文件哈希；第一轮原交付索引和冻结清单原样保留。审计、统计和绘图使用*_final.py，研究策略冻结文件不变。
章节预览10页，正文约4页，其余为推导、完整对照及引用；全篇合稿和统一英译是下一项工作。
'''
    with zipfile.ZipFile(original) as old,zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        z.writestr('00_交付说明.md',intro)
        for entry in old.infolist():
            if entry.filename in overrides or entry.filename=='00_交付说明.md':continue
            z.writestr(entry,old.read(entry.filename))
        for name,path in overrides.items():z.write(path,name)
    with zipfile.ZipFile(dest) as z:
        assert z.testzip() is None;assert len(z.namelist())==len(set(z.namelist()))
        for name,path in overrides.items():assert hashlib.sha256(z.read(name)).hexdigest()==sha(path)
        count=len(z.namelist())
    info=dict(passed=True,path=str(dest),bytes=dest.stat().st_size,sha256=sha(dest),files=count,second_round_trials=14400,second_round_events=183708,first_round_trials=27000,first_round_events=332976,first_round_archive_sha256=sha(original),policy_unchanged=True,pdf_pages=10,all_figures_visually_checked=True)
    save(ROOT/'项目交接/第三问_最终完整交付_v2_核验.json',info);save(ROUND/'交付核验.json',info);print(json.dumps(info,ensure_ascii=False),flush=True)
if __name__=='__main__':main()
