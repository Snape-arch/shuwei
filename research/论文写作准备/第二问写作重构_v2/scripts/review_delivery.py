"""Bundled PDF Python: render revised pages, audit unchanged inputs, seal writing patch."""
from pathlib import Path
import json,re,subprocess,shutil,hashlib,csv,zipfile
from pypdf import PdfReader,PdfWriter
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[3];WORK=ROOT/'论文写作准备/第二问写作重构_v2';PAPER=ROOT/'论文写作准备/第一二问_中文重构稿_v2';QA=PAPER/'build/QA_v2';QA.mkdir(exist_ok=True)
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
def render():
    reader=PdfReader(PAPER/'main.pdf');texts=[p.extract_text() or '' for p in reader.pages];norm=[re.sub(r'\s+','',t) for t in texts]
    start=next(i for i,t in enumerate(norm) if '第四章已经给出手部状态后验及未来预测' in t)
    stop=next(i for i,t in enumerate(norm) if i>start and '本章尚待求解' in t and '问题三' in t)
    append=next(i for i,t in enumerate(norm) if i>stop and '先在一维推导' in t and '衰减状态方程' in t)
    proof=next(i for i,t in enumerate(norm) if i>append and '第二问数学论证与搜索边界' in t and '下述结论' in t)
    for filename,indices in [('第五章_中文重构阅读版.pdf',range(start,stop)),('第二问_数学论证附录.pdf',range(proof,len(reader.pages)))]:
        w=PdfWriter()
        for i in indices:w.add_page(reader.pages[i])
        with (WORK/filename).open('wb') as f:w.write(f)
    pages=sorted(set([0,1,2]+list(range(start,stop))+list(range(proof,len(reader.pages)))))
    for i in pages:subprocess.run([shutil.which('pdftoppm'),'-f',str(i+1),'-l',str(i+1),'-scale-to','1500','-singlefile','-png',str(PAPER/'main.pdf'),str(QA/f'page_{i+1:02}')],check=True,capture_output=True)
    sheets=[]
    for offset in range(0,len(pages),4):
        canvas=Image.new('RGB',(1100,1580),'#e8edf1');draw=ImageDraw.Draw(canvas)
        for j,i in enumerate(pages[offset:offset+4]):
            im=Image.open(QA/f'page_{i+1:02}.png').convert('RGB');im.thumbnail((525,745));x=10+(j%2)*550+(525-im.width)//2;y=25+(j//2)*790;canvas.paste(im,(x,y));draw.text((10+(j%2)*550,6+(j//2)*790),f'Page {i+1}',fill='#153449')
        p=QA/f'contact_{offset//4+1}.png';canvas.save(p);sheets.append(str(p))
    log=(PAPER/'build/main.log').read_text(encoding='utf-8',errors='replace');warn=[line for line in log.splitlines() if 'Overfull' in line or 'undefined' in line]
    report=dict(total_pages=len(reader.pages),chapter5_pages=list(range(start+1,stop+1)),chapter5_page_count=stop-start,nonappendix_pages=append,appendix_start=append+1,math_appendix_pages=list(range(proof+1,len(reader.pages)+1)),body_under_25_now=append<=25,third_question_still_placeholder=True,Chinese_working_version_not_English_submission=True,overfull_or_undefined=warn,rendered_pages=[i+1 for i in pages],contact_sheets=sheets)
    save(WORK/'audit/重构稿排版与篇幅.json',report);save(QA/'page_texts.json',{str(i+1):t for i,t in enumerate(texts)});print(json.dumps(report,ensure_ascii=False),flush=True)
def notes():
    d=read(WORK/'audit/官方更新文件核对.json');a,b=d['new_files'];assert d['all_existing_copies_byte_identical'];assert all(x['folder_present'] for x in b['archive_folder_checks']);assert a['split_mismatches']==0 and a['environment_id_mismatches']==0 and b['sample_UUID_mismatches']==0
    text=f'''# 两个官方文件的核对与影响

本轮仅按用户放入根目录的文件及截图说明核对，不假定文件名相同就代表内容未变。

|文件|内容|核对结果|
|---|---|---|
|`record_split.csv`|69条记录，episode_uuid、来源、环境、场景、操作者、split|与原附件及metadata副本字节一致；训练/验证/测试为55/7/7条，环境16/4/4|
|`source_segment_index.csv`|349个源片段，含dataset/sample、起止时间、资格等|与原附件及metadata副本字节一致；可用{b['eligible_segments']}，排除{b['rows']-b['eligible_segments']}|

`record_split.csv`本身没有sample列，正确主键是来源与episode_uuid；`source_segment_index.csv`通过dataset/sample对应压缩包内记录目录，并用episode_uuid连到划分表。本轮{len(b['archive_folder_checks'])}个来源—记录目录均存在，样本UUID映射和现有处理数据的split、环境均无冲突。

因此不更换划分、不重处理原始数据、不重跑第一、二问实验。两个根目录新副本已另存本轮资料，原附件和原metadata不覆盖。

这次说明确认的是索引与分组路径，未提供`missing_observation_experiments.md`，没有新增1秒窗口、2次预算、100ms延迟的官方规则。这些仍是团队声明的共同场景。
源片段索引主要服务第三问任务与前缀映射，不能把其未来end_s或完整片段时长暴露给第二问在线策略，也不能把它直接当第二问遮蔽窗口。

SHA-256：

- record_split：`{a['sha256']}`
- source_segment_index：`{b['sha256']}`

逐字段、原副本与压缩包目录检查见 `audit/官方更新文件核对.json`。
'''
    (WORK/'官方文件核对与影响.md').write_text(text,encoding='utf-8')
    qa=read(WORK/'audit/重构稿排版与篇幅.json')
    review=f'''# 第五章写作重构：采纳、修正与结果

## 本轮定位

本轮是写作、数学论证与附件核对，不是新一轮性能实验。冻结策略、数据划分、全部实验成绩及前次交付包均保持不变。
第五章由原8页改为{qa['chapter5_page_count']}页，推导和完整诊断保留数学附录及原附录F。新版本位于 `../第一二问_中文重构稿_v2`，旧版不覆盖。

## 已落实

1. 按“观测时机矛盾—风险代理局限—预算规划—行动收益失配—校正与退回—实证边界”连续组织，不在段首堆模块名。
2. 新增一幅TikZ总框架图和一幅采集/到达时间线，BO仅作离线旁路；主结果按同预算效果、机制、迁移、可靠性排列。
3. 5.6拆分离线选参、门控/等价参数、资源回退；主要表同时保留MSE/MDE及未保留迭代版，不追选旧测试赢家。
4. 完整补齐记录方差、迟到Joseph更新、协方差时序性质、风险偏差—方差恒等式、代理Bellman归纳、未来速度二阶矩、配对标签、条件性行动误差界、路径膨胀、EI与搜索等价区域。
5. 保留验证14.90%、旧测6.75%的相对经验风险DP收益、旧测相对协方差DP略差0.45%、中等容忍度验证9.50%超限，以及区域覆盖/半径代价。

## 对建议稿作出的必要修正

- **两层回退不同**：资源条件未验收时走协方差DP；已启用校正的场景中，支持域/分歧门控未通过时保留原经验风险DP动作。代码并非所有失败都转协方差DP。
- **日志Q值的口径**：实际导出两分支省略共享的当期评分，正文已采用同一写法；行动差不受该常数影响。
- **晚返回不自动违法**：实现只限制预算、在途和最终检查点；来不及影响窗口的包仍计费。基础DP弱支配/平局等待，不能写成事后删除或一律非法。
- **分歧的尺度**：定义残差修正器分歧为sigma_g，门槛为kappa*rho*sigma_g，与实现相符；未把它解释为真实误差上界。
- **匹配而非复现排名方法**：Mandi等论文用于说明预测与决策排序的区别，没有将其排名损失写成本轮已实现方法。
- **资料中的更新不等于数据内容变化**：新CSV与现用文件完全一致，不据此改动实验。

## 搜索优化结论

不重做BO，也不以新的搜索器替换已验证的有限行动树。当前剩余空间在行动价值估计、边界附近误判和续行分布变化，而非宣称DP未搜索充分。
主场景的前瞻比例存在行为等价，增加连续搜索精度未必改变决策。附录说明了整数规划长度去重、续行敏感性及简单符号/排序学习作为后续方向；均未伪装成新增实验。

## 篇幅与官方规则

已核对[本届官方格式规范](https://www.nmmcm.org.cn/News/213.html)（2026-11-21访问）：最终英文、12号Times New Roman，含摘要目录的非附录部分不超过25页，附录不限；表题在上、图题在下，最终图表文字亦应英文。
当前新稿总{qa['total_pages']}页，其中非附录{qa['nonappendix_pages']}页、附录从第{qa['appendix_start']}页开始，不能把总页数直接当正文页数。
当前仍是中文逻辑稿且第三问只有占位，因此即使此阶段非附录页数不超限，也不代表最终三问英文论文已经完成。建议合稿预算：摘要1、目录1、背景/假设/符号2、第一问7、第二问5、第三问6、讨论/结论/参考文献3，共25页；压缩靠移动推导与详表，不靠缩小正文字体。
上轮38MB是本地研究快照，官网建议附件小于20MB，后续比赛支撑包须另精简；本轮写作补丁不替代全套源程序交付。
'''
    (WORK/'写作重构说明与篇幅计划.md').write_text(review,encoding='utf-8')
def seal():
    checks=[]
    for rel in ['第一问/results/frozen_manifest.json','第一问/升级研究/results/v2_frozen_manifest.json','第一问/第三轮/results/frozen_manifest.json','论文写作准备/结构重写_v2_交付清单.json','第二问/完成研究/results/final_freeze.json']:
        m=read(ROOT/rel);assert all(sha(ROOT/p)==h for p,h in m['files'].items()),rel;checks.append(dict(manifest=rel,files=len(m['files']),unchanged=True))
    source=read(WORK/'audit/写作来源与不变项.json');assert source['Q1_body_unchanged'];assert all(sha(ROOT/p)==h for p,h in source['source_results'].items())
    qa=read(WORK/'audit/重构稿排版与篇幅.json');assert not qa['overfull_or_undefined']
    save(WORK/'audit/最终写作核验.json',dict(passed=True,unchanged=checks,results_unchanged=True,Q1_chapter_unchanged=True,PDF_rendered_and_visually_reviewed=True,official_CSV_identical=True,chapter5_pages=qa['chapter5_page_count'],nonappendix_pages=qa['nonappendix_pages'],new_performance_experiments=False))
    files=[p for folder in [WORK,PAPER] for p in folder.rglob('*') if p.is_file() and 'build' not in p.relative_to(folder).parts and '__pycache__' not in p.parts and p.suffix!='.log' and p.name!='写作交付索引.csv']
    index=[dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)) for p in files if p.name!='写作交付索引.csv']
    with (WORK/'audit/写作交付索引.csv').open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=['path','bytes','sha256']);w.writeheader();w.writerows(index)
    zip_path=ROOT/'项目交接/第二问_写作重构与官方文件核对_v2.zip'
    with zipfile.ZipFile(zip_path,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for p in files+[WORK/'audit/写作交付索引.csv']:z.write(p,str(p.relative_to(ROOT)))
    with zipfile.ZipFile(zip_path) as z:
        assert z.testzip() is None
        for info in z.infolist():assert hashlib.sha256(z.read(info.filename)).hexdigest()==sha(ROOT/info.filename)
    save(ROOT/'项目交接/第二问_写作重构_v2_核验.json',dict(passed=True,zip=str(zip_path),bytes=zip_path.stat().st_size,sha256=sha(zip_path),files=len(files)+1))
    print('writing delivery sealed',zip_path,zip_path.stat().st_size,flush=True)
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--stage',choices=['render','notes','seal'],required=True);a=p.parse_args();globals()[a.stage]()
