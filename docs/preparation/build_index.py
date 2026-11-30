import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent
records = json.loads((ROOT/'论文来源清单.json').read_text(encoding='utf-8'))
by_name = {x['file']:x for x in records}
tags = {
    'P2025':'ASHUWEICUP2541783.pdf', 'PC2':'C202011211782.pdf',
    'PA1':'A20201007807.pdf','PA2':'A202011252167.pdf',
    'PB1':'B20201008820.pdf','PB2':'B202010231013.pdf',
    'PD2':'D202011252151.pdf','P19A':'A201906014.pdf',
    'P19B':'B201906725.pdf','P19C':'C201909752.pdf',
    'PC1':'C20200926755.pdf','PD1':'D20201017902.pdf',
}
report_path=ROOT/'数维杯秋季赛_论文剖析与备赛经验.md'
report=report_path.read_text(encoding='utf-8')
for tag,name in tags.items():
    report=report.replace('{'+tag+'}',f"[{name}]({by_name[name]['github_url']})")
report_path.write_text(report,encoding='utf-8')

info = {
 'ASHUWEICUP2541783.pdf':('2025 A','离心执行器主动抑振',56,'1、12、15—23、25、55—56','作者仓库自述 Finalist；未与官方终稿名单交叉验证','重点'),
 'C202011211782.pdf':('2020 C','除雪资源与优先级',35,'12—14、19—23','公开优秀论文合集；具体奖级未核实','重点'),
 'A20201007807.pdf':('2020 A','螺纹钢需求，回归及时序',30,'5、14—20','公开优秀论文合集；具体奖级未核实','重点'),
 'A202011252167.pdf':('2020 A','螺纹钢组合预测',33,'16—20','公开优秀论文合集；具体奖级未核实','重点'),
 'B20201008820.pdf':('2020 B','股票 BP 预测与反转',25,'12—16、19','公开优秀论文合集；具体奖级未核实','重点'),
 'B202010231013.pdf':('2020 B','股票 LSTM 与特征比较',29,'17—22','公开优秀论文合集；具体奖级未核实','重点'),
 'D202011252151.pdf':('2020 D','动态疫情与复工情景',26,'5—8、17—18、25','公开优秀论文合集；具体奖级未核实','重点'),
 'A201906014.pdf':('2019 A','医疗需求与排队',23,'1—2','第三方国际赛论文合集；具体奖级未核实','结构浏览'),
 'B201906725.pdf':('2019 B','无人机摄影、跟踪与避障',21,'1—2、17—18','第三方国际赛论文合集；具体奖级未核实','结构浏览'),
 'C201909752.pdf':('2019 C','猪肉价格与供给策略',35,'1—3、21—22','第三方国际赛论文合集；具体奖级未核实','结构浏览'),
 'C20200926755.pdf':('2020 C','路网除雪与车辆路线',53,'1—2、24—26','公开优秀论文合集；具体奖级未核实','结构浏览及结果抽查'),
 'D20201017902.pdf':('2020 D','保供、生产与复工优化',28,'1—2','公开优秀论文合集；具体奖级未核实','结构浏览'),
}
lines=['# 往届论文阅读索引','', '核验：2026-11-19。页码为 PDF 物理页码。12 篇论文合计 394 页，另有 5 页的 2025 A 原题。没有复现作者数值结果；不要把合集名当成官方奖级证明。','',
       '## 推荐先读','', '1. 2025 A：问题之间的衔接、信息约束、对照与表达缺陷。',
       '2. 2020 C（202011211782）：效率、公平、资源和优先级的权衡。',
       '3. 2020 A（20201007807）：残差、时序与样本外验证意识。',
       '4. 2020 B（202010231013）：特征消融与指标口径。','',
       '## 已获取的论文','', '| 年份题号 | 主题 | 篇幅 | 本地文件 | 公开来源 | 建议物理页码 | 证据状态 | 本次阅读 |',
       '|---|---|---:|---|---|---|---|---|']
for name,meta in info.items():
    year,topic,pages,read,status,depth=meta
    local=(ROOT/'原始论文'/name).as_posix()
    lines.append(f"| {year} | {topic} | {pages} | [{name}](<{local}>) | [GitHub]({by_name[name]['github_url']}) | {read} | {status} | {depth} |")
prompt=next(x for x in records if x['file'].startswith('Problem A'))
lines += ['', '## 原始题目与作者材料','',
          f"- 2025 A 原题：[本地 PDF](<{(ROOT/'原始论文'/prompt['file']).as_posix()}>)；[公开仓库原文件]({prompt['github_url']})。", 
          f"- 作者项目说明：[本地文件](<{(ROOT/'原始论文'/'2025_作者说明.md').as_posix()}>)；[仓库]({by_name['2025_作者说明.md']['github_url']})。", 
          '- 2025 A 的题目正文可核对信息受限条件；其 Excel 附件和程序本次未下载或执行。',
          '', '## 官方资料入口','',
          '- [2026 参赛规则与评阅原则](https://www.nmmcm.org.cn/News/212.html)',
          '- [2026 论文格式](https://www.nmmcm.org.cn/News/213.html)',
          '- [2026 AI 规定](https://www.nmmcm.org.cn/News/220.html)',
          '- [论文模板发布页](https://www.nmmcm.org.cn/News/218.html)',
          '- [提交流程](https://www.nmmcm.org.cn/News/222.html)',
          '- [2025 春季真题和优秀论文入口](https://www.nmmcm.org.cn/Awards/176.html)：属于另一赛季，未混入秋季样本。',
          '', '## 已知缺口','',
          '2023、2024 秋季优秀论文未取得可核验全文；没有声称完成这些年份的逐篇研究。2025 样本具体获奖情况仍需官方终稿名单核验。所有旧论文仅用于训练，现行规则以 2026 官方文件为准。','']
(ROOT/'论文阅读索引.md').write_text('\n'.join(lines),encoding='utf-8')
print('Generated report links and reading index:',len(info),'papers;',sum(x[2] for x in info.values()),'pages')
