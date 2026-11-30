from pathlib import Path
import csv,json,hashlib,zipfile,sys,datetime,shutil
from organize_research import ROOT,OUT,CODE,list_files,category
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write_json(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
def own_files():
    result=[]
    for p in OUT.rglob('*'):
        if not p.is_file() or any(x in p.parts for x in ['__pycache__','.deps']) or p.suffix in ['.zip','.aux','.out','.blg']:continue
        if p.name in ['package.log','整合交付核验.json','最终文件索引.csv']:continue
        if '排版核查' in p.parts and p.suffix=='.png' and not p.name.startswith('contact_'):continue
        result.append(p)
    return result
def make_zip(target,entries,checksums=True):
    assert len(entries)==len(set(entries))
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=4) as z:
        for k,(name,p) in enumerate(entries.items(),1):
            z.write(p,name)
            if k%1500==0:print('PACKING',target.name,k,len(entries),flush=True)
    with zipfile.ZipFile(target) as z:
        assert z.testzip() is None;assert len(z.namelist())==len(set(z.namelist()))
        if checksums:
            for name,p in entries.items():assert hashlib.sha256(z.read(name)).hexdigest()==sha(p)
    return dict(path=target.name,bytes=target.stat().st_size,sha256=sha(target),files=len(entries),CRC_passed=True)
def main():
    qa=json.loads((OUT/'核验/整稿排版核验.json').read_text(encoding='utf-8'));assert qa['passed'] and not qa.get('visual_review_pending',True)
    for name in ['数学独立数值核对.json','第二问本次递推与因果复核.json','旧模型与结果保持核验.json','论文关键数值与题面核对.json','集中代码接口核验.json']:
        assert json.loads((OUT/'核验'/name).read_text(encoding='utf-8'))['passed'],name
    frozen=json.loads((OUT/'核验/整合前冻结基线.json').read_text(encoding='utf-8'));assert all(sha(ROOT/p)==h for p,h in frozen['files'].items())
    copied=json.loads((OUT/'研究导航/代码副本清单.json').read_text(encoding='utf-8'));assert all(sha(ROOT/p)==sha(CODE/p) for p in copied['files']);write_json(OUT/'核验/代码副本核对.json',dict(passed=True,files=len(copied['files']),all_original_hashes_equal=True,final_interfaces_smoke_checked=True,dependencies='Pinned Python packages; OR-Tools import dependency tested via existing local vendor; vendor binaries installed externally'))
    old=OUT/'研究导航/整合前_开始这里.md'
    if not old.exists():shutil.copy2(ROOT/'开始这里.md',old)
    entry=f'''# 数维杯C题：三问中文整合交付

更新：2026-11-22。当前权威阅读版本为本目录的中文版总稿。三问最终模型和参数维持冻结，本次集中整理、证明复核、叙事重写与图件更新；旧论文、讨论和实验均保留作历史材料。

## 直接打开

1. [中文版总稿PDF](论文/中文版总稿.pdf)：官方LaTeX类，主文含摘要、目录和参考文献{qa['main_pages_including_summary_toc_references']}页，附录{qa['appendix_pages']}页，共{qa['total_pages']}页。
2. [LaTeX主源](论文/main.tex)与`论文/sections/`：1.1背景、1.2三问重述、1.3总体分析，随后假设、统一符号、三问求解和总体评价。
3. [三问模型、接口与结果导航](研究导航/三问模型与资料总览.md)、[最终版本注册表](研究导航/三问最终版本注册表.json)。
4. [集中代码与模型](代码与模型/README.md)：自编源程序、依赖、冻结配置、小型模型及汇总表，已通过三问接口核验。
5. [数学证明复核](核验/数学证明复核与修订.md)、[官方要求逐项对照](资料/官方要求与三问完成对照.md)。
6. [总叙事和图件说明](研究导航/总稿叙事与图件安排.md)、[图件数据来源](核验/统一图件来源.json)。
7. [全部研究资料索引](研究导航/全资料索引.csv)：以原项目相对路径检索代码、逐窗/逐动作记录、旧稿和失败候选；记录包含未来标签，只供评价。

## 集中的结论

- 第一问：编号0每手位置--速度6维，γ=4固定衰减KF，质量转移旁支，Student4未来密度与经验区域。六维不是已证明全局最优；覆盖与密度评分分开评价。
- 第二问：有限时域矩转移代理DP、固定续行配对行动差样条、资源条件切换和在线支持域门控。BO只作未达采用门槛的离线搜索对照，不是最终核心。
- 第三问：合法前缀时长分布、逐试验清空的族后验更新、自适应共同情景滚动，最小预留0.2秒。固定120新增分配中83.565%→83.984%，配对提升0.419个百分点，区间[0.040,0.742]。

第一问到第二问有实际后验接口；第三问复用信息约束和决策思想，另建源时长模型。正文把这一关系画为实线与虚线，避免算法拼接式叙事。

数学复核补充可观测性、Joseph半正定和有限步Bellman证明，明确预留弱支配的动作预算条件、截断后验的非共轭性质及启发式收益边界。35组OU积分/矩阵指数、120组协方差、18组DP枚举、9组独立接口配对及36组未来隔离检查通过，原127项冻结输入未改变。

## 两个包的用途

- `数维杯C题_三问精简代码与模型包.zip`：全部自编代码、冻结配置、小型模型、主结果和当前论文材料；先安装依赖，官方原始数据不重复附入。用于代码核查和小型接口复现，文件体积单独核验。
- `数维杯C题_三问完整研究归档.zip`：统一保存三问各轮代码、完整逐次记录、失败候选、处理后数据、论文与参考文献核验记录，保留原项目目录结构。用于本地研究留存，不把大型研究包当作建议上传尺寸内的小附件。

没有删除原项目历史目录；完整归档不重复约5.8GB原始数据包、旧ZIP、第三方vendor、Python字节码、可再生成训练银行和单页渲染图。原始包定位与校验沿用原封存记录。第三方依赖按requirements安装，Windows x64原生库与源码同时保留。

当前为中文整合稿。后续统一英译、实际队号及提交命名需另行完成；第二问条件策略分区和三维响应景观可按图件计划继续精修，现有正文图均来自真实结果。
'''
    (OUT/'00_当前交付.md').write_text(entry,encoding='utf-8')
    (ROOT/'开始这里.md').write_text('''# 数维杯C题：统一阅读入口

更新：2026-11-22。三问中文总稿、集中代码、完整研究记录及数学复核统一放在[最终整合](最终整合/00_当前交付.md)。

1. [中文版总稿PDF](最终整合/论文/中文版总稿.pdf)
2. [三问代码、模型与结果导航](最终整合/研究导航/三问模型与资料总览.md)
3. [数学证明复核与修订](最终整合/核验/数学证明复核与修订.md)
4. [官方要求逐项核对](最终整合/资料/官方要求与三问完成对照.md)
5. [集中代码副本](最终整合/代码与模型/README.md)

全部记录与源程序见最终整合目录中的完整研究归档，精简代码与模型包单独提供。第一、二、三问历史目录和项目交接包保留，不再把旧稿作为当前论文入口；[整合前导航](最终整合/研究导航/整合前_开始这里.md)仍可追溯。

当前论文是中文工作稿，模型参数及原有结论未因写作重新挑选。后续统一英文、实际队号和最终提交格式再处理。
''',encoding='utf-8')
    # Refresh the research index after the canonical root entry has changed.
    files=list_files();rows=[dict(path=p.relative_to(ROOT).as_posix(),category=category(p),bytes=p.stat().st_size,sha256=sha(p)) for p in files]
    with (OUT/'研究导航/全资料索引.csv').open('w',encoding='utf-8-sig',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=['path','category','bytes','sha256']);w.writeheader();w.writerows(rows)
    # Preserve the same central folder and working code-root as the tested copy.
    omitted=[p for p in own_files() if '代码与模型' in p.parts and 'processed' in p.parts and 'splits' in p.parts and p.suffix=='.parquet']
    support={p.relative_to(ROOT).as_posix():p for p in own_files() if p not in omitted};support['开始这里.md']=ROOT/'开始这里.md'
    write_json(OUT/'研究导航/精简包省略数据.json',dict(reason='Official-data-derived large split trajectories remain in complete research archive; reproduce preprocessing for full training/replay',files=[p.relative_to(ROOT).as_posix() for p in omitted]))
    support['最终整合/研究导航/精简包省略数据.json']=OUT/'研究导航/精简包省略数据.json'
    info=make_zip(OUT/'数维杯C题_三问精简代码与模型包.zip',support);assert info['bytes']<20_000_000,info;print('SUPPORT VERIFIED',info,flush=True)
    extras=own_files();allpaths=sorted(set(files+extras));full={p.relative_to(ROOT).as_posix():p for p in allpaths}
    index=[dict(path=name,bytes=p.stat().st_size,sha256=sha(p)) for name,p in full.items()]
    with (OUT/'最终文件索引.csv').open('w',encoding='utf-8-sig',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=['path','bytes','sha256']);w.writeheader();w.writerows(index)
    full['最终整合/最终文件索引.csv']=OUT/'最终文件索引.csv'
    archive=make_zip(OUT/'数维杯C题_三问完整研究归档.zip',full,checksums=False)
    with zipfile.ZipFile(OUT/archive['path']) as z:
        # Recheck key numerical inputs and every new integration file against live hashes.
        for rel,h in frozen['files'].items():assert hashlib.sha256(z.read(rel.replace('\\','/'))).hexdigest()==h
        for p in extras:assert hashlib.sha256(z.read(p.relative_to(ROOT).as_posix())).hexdigest()==sha(p)
    result=dict(passed=True,manuscript=qa,support=info,research_archive=archive,research_index_files=len(rows),central_code_files=len(copied['files']),frozen_original_inputs_unchanged=len(frozen['files']),full_archive_CRC=True,all_support_files_hash_checked=True,all_new_integrated_files_hash_checked=True,core_numerical_inputs_in_archive_hash_checked=True)
    write_json(OUT/'整合交付核验.json',result);print('INTEGRATED DELIVERY COMPLETE',json.dumps(result,ensure_ascii=False),flush=True)
if __name__=='__main__':main()
