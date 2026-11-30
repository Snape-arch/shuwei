"""Build a curated bibliography from individually checked registration and primary records."""
from __future__ import annotations
import hashlib
import html
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
WORKSPACE = ROOT.parents[1]
DATE = '2026-11-21'
CORE = ['problem','kalman','sde','sarkka','student','scoring','forecast','trajectory',
        'pomdp','howard','mandi','randomsearch','bo','pinedo','dynamic','saa','cpsat','bootstrap']
ROLES = {
 'problem': ('三问：题目、数据与实验协议', '赛题和正式补充文件是任务约束的直接依据；中文译稿仅作阅读辅助。', '不把本队自行补充的留出种子写成组委会测试种子。'),
 'kalman': ('第一问：预测与观测融合', '线性递推滤波与均方误差意义下的估计基础。', '最优性需要相应模型假设；不能据此宣布本题固定参数方案普遍最优。'),
 'sde': ('第一问：速度衰减与精确离散化', '第6章线性随机微分方程统计量可支撑矩阵指数转移及过程噪声积分。', '速度衰减结构与gamma=4是否合适仍由本题比较和灵敏度实验决定。'),
 'sarkka': ('第一问：状态空间与贝叶斯滤波', '支撑状态转移、预测—更新、协方差传播及滤波理论背景。', '不能把固定六维线性KF写成已实现的非线性或Student-t滤波。'),
 'student': ('第一问：重尾未来记录密度', '说明t分布处理重尾误差的统计动机。', '本文只在KF均值之外拟合预测误差密度；自由度4来自实验选择，不来自该文定理。'),
 'scoring': ('第一问及第三问：概率预测评价', '用适当评分规则解释为何同时检查NLL、覆盖和区域大小。', '评分改善不等于潜在物理位置真值更准确，也不自动推出覆盖保证。'),
 'forecast': ('三问：因果评价与数据划分', '预测评估、基线公平性及信息泄漏的研究依据。', '跨环境划分和在线信息限制需以本题协议和代码核算落实。'),
 'trajectory': ('第一、二问：路径覆盖', '区分逐时刻覆盖和整个离散预测路径的同时覆盖。', '本项目经验区域未复现该文完整算法及条件，不宣称具有其有限样本保证。'),
 'pomdp': ('第二问：部分可观测与决策状态', '支持基于可用历史信息进行信念状态决策的理论框架。', '当前求解的是期望矩摘要下的有限时域代理DP，不是连续信念空间精确POMDP。'),
 'howard': ('第二、三问：信息价值', '以信息能改变的行动后果衡量价值；免费可忽略信息和付费信息应区别处理。', '复核占用时间和预算，净收益可为负；文献不保证本题复核有效。'),
 'mandi': ('第二问：行动价值修正动机', '说明预测目标和下游行动排序之间可能有差别。', '本项目使用配对行动差回归，并未实现该文的端到端排序损失训练。'),
 'randomsearch': ('第二问：同预算搜索对照', '随机搜索作为超参数优化比较基线。', '只支撑实验方法来源，不支撑本题随机搜索必胜或搜索得到全局最优。'),
 'bo': ('第二问：GP-EI搜索对照', '高斯过程贝叶斯优化的经典方法依据。', '本项目只用固定核GP-EI，不声称实现该文全部采样、并行和成本感知方法。'),
 'pinedo': ('第三问：单机调度约束与规则', '支撑释放时刻、交期、单机排序和随机加工时间的通用调度背景。', '含移动、复核和分级前缀的信息结构是本题具体设定，不能直接套用标准单机最优性。'),
 'dynamic': ('第三问：事件驱动重规划', '说明随机完成反馈下静态计划需要持续修订的动机。', '在线提前获知未披露信息不属于合法重规划。'),
 'saa': ('第三问：情景样本平均行动评价', '以共同随机情景的样本均值近似期望目标。', '本项目用启发式续策比较首行动；不满足原文全局求解结论的全部前提，不能直接移植其收敛或最优性保证。'),
 'cpsat': ('第三问：CP-SAT实现及版本', '按Google官方CP-SAT引用说明列作者，并锁定本地实际版本9.15.6755。', '软件求解状态仅针对当前确定性整数代理；不证明完整随机调度全局最优。'),
 'bootstrap': ('第三问：配对比较的不确定性', 'Bootstrap重抽样的原始方法出处。', '实际按同一种子整组保留五种映射相关性；这不是把所有trial视作独立样本，也不是一般时间序列块Bootstrap定理。'),
 'durbin': ('第一问备选：状态空间专著', '与Särkkä专著可择一补充，适合深入说明状态空间建模。', '若正文没有新增相关论述，不必与多本同类专著重复堆引。'),
 'little': ('第一问备选：缺失机制', '用于说明人工缺失与自然缺失不可不加区分。', '未实施多重插补，不写成采用了书中的插补方法。'),
 'rubin': ('第一问备选：缺失可忽略性', '缺失机制与推断关系的原始文献。', '质量标记本身不能证明MAR或MCAR成立。'),
 'herroelen': ('第三问备选：不确定项目调度背景', '项目不确定性与反应式、稳健式调度研究脉络。', '第三问是单设备任务调度，不能将其无条件等同于完整RCPSP。'),
 'repairable': ('第三问备选：预测与调度研究比较', '对加工时间不确定、排程修复及决策导向学习提供相关研究。', '本项目没有实现该文的可微随机平滑学习。'),
 'windows': ('第三问备选：不确定排程比较', '目标时间窗与多阶段情景计划的相关研究。', '未实现目标时间窗算法，不将该文实验结果归入本项目。'),
 'zemzami': ('第三问备选：信息价值研究边界', '单机局部执行/等待决策中的信息价值；可用于讨论行动相关的信息收益。', '仅局部二元决策，目标也不同，不能直接当作本题多级复核完整策略的证明或性能上界。'),
 'rcpsp50': ('第三问备选：调度研究综述', '广义资源受限项目调度研究背景。', '正式卷期为2026，非DOI字符串中出现的2025；与本题单机模型的差异要写清。'),
 'imperfect': ('第二、三问备选：付费不完美信息', '信息评价与获取的相关研究。', '本项目未使用该文的最坏概率关系和max-min-min稳健双层模型。'),
 'decision50': ('三问备选：决策分析综述', '可支撑不确定性评估、敏感性和信息获取的背景综述。', '正式卷期为2026；若篇幅紧张，可由Howard原始文献替代。'),
 'ridge': ('第二问备选：岭惩罚', '对样条基系数使用二次惩罚的标准回归方法依据。', '岭惩罚不自动保证跨环境稳健，也不是Ledoit–Wolf协方差估计。'),
 'cpsatpaper': ('第三问备选：CP-SAT求解器说明', '官方推荐的CP-SAT-LP求解器会议邀请报告。', '是两页邀请报告摘要；DOI由DataCite登记，不能因Crossref返回404就认定不存在。'),
 'consistency': ('第一问备选：滤波一致性诊断', 'NIS等创新统计及在线一致性诊断背景。', '保留创新分布检验的假设，不能用NIS通过代替真实预测误差检验。'),
 'outliers': ('第一问备选：抗离群估计综述', '自适应和鲁棒候选的研究背景。', '固定KF是最终基座，不写成已采用该综述所有鲁棒技术。'),
 'active': ('第二问备选：主动感知综述', '主动信息采集与决策论规划的研究脉络。', '本文没有实现通用主动感知规划器；应和Kaelbling综述按论述需要选引。'),
 'primer': ('第二问备选：POMDP入门', '信念状态和部分观测决策的入门参考。', '不是本项目代理DP的严格等价性证明。'),
 'adaptive': ('第一问备选：创新协方差匹配', '1985年化学分析领域的自适应KF原始论文。', '不将化学案例的效果推定到本题；此文只说明候选改造动机。'),
 'sequentialvoi': ('第二、三问备选：序贯信息价值', '维护管理中检查、持续监测与系统调度的VOI建模。', '其维护管理目标与本题不同，不能直接沿用最优策略结论。'),
 'zaffran': ('第一、二问备选：时间序列共形', '时序依赖下自适应区间研究背景。', '未实现AgACI，不声称本项目经验区域继承其结论。'),
 'conformalrisk': ('第二问备选：共形风险研究', '单调损失的期望风险校准研究。', '本项目没有实现该文风险控制算法，不能借引用声称达到理论风险界。'),
 'fpp': ('三问备选：滚动起点评价', '作者在线教材第5.10节说明预测只使用当时已有信息。', '不能把跨环境留出与滚动起点评价混为同一种划分。'),
 'stanfordthesis': ('第一问旧链接纠正', '斯坦福官方目录证实该博士论文及其相机跟踪研究存在。', '旧稿将一段附录名称当作独立论文名。此次只核实整篇论文元数据，没有逐页核验26MB全文中的附录标题；优先用专著替代。'),
}

PRIMARY = {
 'sarkka':'https://www.cambridge.org/core/books/bayesian-filtering-and-smoothing/F88740E8D25010CF3119A5CA379FA37A',
 'sde':'https://www.cambridge.org/core/books/applied-stochastic-differential-equations/6BB1B8B0819F8C12616E4A0C78C29EAA',
 'durbin':'https://academic.oup.com/book/16563',
 'little':'https://onlinelibrary.wiley.com/doi/book/10.1002/9781119482260',
 'scoring':'https://sites.stat.washington.edu/raftery/Research/PDF/Gneiting2007jasa.pdf',
 'student':'https://escholarship.org/uc/item/27s1d3h7',
 'howard':'https://ieeexplore.ieee.org/abstract/document/4082064/authors',
 'pinedo':'https://link.springer.com/book/10.1007/978-3-031-05921-6',
 'dynamic':'https://link.springer.com/article/10.1007/s10951-008-0090-8',
 'saa':'https://epubs.siam.org/doi/10.1137/S1052623499363220',
 'repairable':'https://link.springer.com/chapter/10.1007/978-3-031-60599-4_15',
 'zemzami':'https://www.aimspress.com/article/doi/10.3934/jimo.2026169',
 'imperfect':'https://www.aimspress.com/article/doi/10.3934/math.2023224',
 'rcpsp50':'https://biblio.ugent.be/publication/01KGFBXBA8Y76KTRCX9AAESNQD',
 'decision50':'https://iris.unibocconi.it/handle/11565/4078653',
 'forecast':'https://pmc.ncbi.nlm.nih.gov/articles/PMC9718476/',
 'adaptive':'https://nvlpubs.nist.gov/nistpubs/jres/090/jresv90n6p403_a1b.pdf',
 'active':'https://jrenoux.github.io/publication/veiga-2023-from/veiga-2023-from.pdf',
 'consistency':'https://onlinelibrary.wiley.com/doi/abs/10.1002/acs.2571',
 'outliers':'https://www.tandfonline.com/doi/abs/10.1080/21642583.2025.2474471',
 'primer':'https://besjournals.onlinelibrary.wiley.com/doi/10.1111/2041-210X.13692',
}

def clean(s):
    return re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]*>', '', str(s)))).strip()

def crossref_records():
    rows = []
    for path in sorted((ROOT/'audit/crossref').glob('*.json')):
        if path.stem.endswith('_rejected_candidate') or path.stem == 'cpsatpaper':
            continue
        raw = json.loads(path.read_text(encoding='utf-8'))
        assert raw.get('http_status') == 200, (path, raw.get('error'))
        m = raw['response']['message']
        year = (m.get('published-print') or m.get('published') or m.get('published-online'))['date-parts'][0][0]
        authors = [(a.get('family',''), a.get('given','')) for a in m.get('author',[]) if a.get('family')]
        title = clean(m['title'][0])
        if m.get('subtitle'):
            title += ': ' + clean(m['subtitle'][0])
        row = dict(key=path.stem, type='book' if m['type'] in ['book','monograph','edited-book'] else 'inproceedings' if path.stem=='repairable' else 'article',
                   authors=authors, title=title, year=str(year), doi=m['DOI'], url='https://doi.org/'+m['DOI'],
                   publisher=m.get('publisher',''), evidence=[{'kind':'Crossref registration','url':raw['url'],'snapshot':path.relative_to(ROOT).as_posix()}])
        for source,target in [('volume','volume'),('issue','number'),('page','pages'),('article-number','eid'),('edition-number','edition')]:
            if m.get(source): row[target] = clean(m[source])
        containers = m.get('container-title',[])
        if containers: row['journal' if row['type']=='article' else 'booktitle'] = clean(containers[-1])
        if path.stem in PRIMARY:
            row['evidence'].append({'kind':'Publisher/author official source','url':PRIMARY[path.stem]})
        if row['type']=='book':
            row.pop('booktitle',None)
        rows.append(row)
    return rows

def extra_records():
    manifest = {r['key']:r for r in json.loads((ROOT/'audit/primary_pages/manifest.json').read_text(encoding='utf-8'))}
    def rec(key, typ, authors, title, year, **fields):
        evidence_key = 'cpsat_citation' if key=='cpsat' else 'cpsat_datacite' if key=='cpsatpaper' else key
        record=manifest[evidence_key]
        assert record.get('http_status')==200, evidence_key
        return dict(key=key,type=typ,authors=authors,title=title,year=str(year),evidence=[{'kind':'Official proceedings/software/author page' if key!='cpsatpaper' else 'DataCite registration + official proceedings', 'url':record['requested_url'],'snapshot':record['snapshot']}],**fields)
    ml='Proceedings of Machine Learning Research'
    return [
      rec('mandi','inproceedings',[('Mandi','Jayanta'),('Bucarey','Víctor'),('Tchomba','Maxime Mulamba Ke'),('Guns','Tias')], 'Decision-Focused Learning: Through the Lens of Learning to Rank',2022,booktitle='Proceedings of the 39th International Conference on Machine Learning',volume='162',series=ml,pages='14935-14947',publisher='PMLR',url=manifest['mandi']['requested_url']),
      rec('trajectory','inproceedings',[('Zhou','Yanfei'),('Lindemann','Lars'),('Sesia','Matteo')], 'Conformalized Adaptive Forecasting of Heterogeneous Trajectories',2024,booktitle='Proceedings of the 41st International Conference on Machine Learning',volume='235',series=ml,pages='62002-62056',publisher='PMLR',url=manifest['trajectory']['requested_url']),
      rec('randomsearch','article',[('Bergstra','James'),('Bengio','Yoshua')], 'Random Search for Hyper-Parameter Optimization',2012,journal='Journal of Machine Learning Research',volume='13',number='10',pages='281-305',url=manifest['randomsearch']['requested_url']),
      rec('bo','inproceedings',[('Snoek','Jasper'),('Larochelle','Hugo'),('Adams','Ryan P.')], 'Practical Bayesian Optimization of Machine Learning Algorithms',2012,booktitle='Advances in Neural Information Processing Systems',volume='25',publisher='Curran Associates, Inc.',url=manifest['bo']['requested_url']),
      rec('cpsat','misc',[('Perron','Laurent'),('Didier','Frédéric')], 'OR-Tools CP-SAT',2026,version='9.15.6755',howpublished='Google software, version 9.15.6755',url='https://github.com/google/or-tools/releases/tag/v9.15',note='Released 2026-01-12; accessed 2026-11-21'),
      rec('cpsatpaper','inproceedings',[('Perron','Laurent'),('Didier','Frédéric'),('Gay','Steven')], 'The CP-SAT-LP Solver (Invited Talk)',2023,booktitle='29th International Conference on Principles and Practice of Constraint Programming (CP 2023)',series='Leibniz International Proceedings in Informatics',volume='280',pages='3:1-3:2',publisher='Schloss Dagstuhl -- Leibniz-Zentrum für Informatik',doi='10.4230/LIPIcs.CP.2023.3',url='https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.CP.2023.3'),
      rec('zaffran','inproceedings',[('Zaffran','Margaux'),('Feron','Olivier'),('Goude','Yannig'),('Josse','Julie'),('Dieuleveut','Aymeric')], 'Adaptive Conformal Predictions for Time Series',2022,booktitle='Proceedings of the 39th International Conference on Machine Learning',volume='162',series=ml,pages='25834-25866',publisher='PMLR',url=manifest['zaffran']['requested_url']),
      rec('conformalrisk','inproceedings',[('Angelopoulos','Anastasios'),('Bates','Stephen'),('Fisch','Adam'),('Lei','Lihua'),('Schuster','Tal')], 'Conformal Risk Control',2024,booktitle='International Conference on Learning Representations',url=manifest['conformalrisk']['requested_url']),
      rec('fpp','misc',[('Hyndman','Rob J.'),('Athanasopoulos','George')], 'Forecasting: Principles and Practice, 3rd ed.: Time series cross-validation',2026,howpublished='OTexts, online textbook, Section 5.10',url=manifest['fpp']['requested_url'],note='Online edition accessed 2026-11-21; year denotes consulted online version'),
      rec('stanfordthesis','phdthesis',[('Chen','Xing')], 'Design of Many-Camera Tracking Systems for Scalability and Efficient Resource Allocation',2002,school='Stanford University',url=manifest['stanfordthesis']['requested_url']),
    ]

def tex(s):
    s=str(s).replace('&',r'\&').replace('_',r'\_')
    for a,b in {'ä':r'{\"a}','ö':r'{\"o}','ü':r'{\"u}','é':r"{\'e}",'è':r'{\`e}','í':r"{\'i}",'è':r'{\`e}','ç':r'{\c c}'}.items():
        s=s.replace(a,b)
    return s

def author_bib(row):
    return ' and '.join(tex(family)+', '+tex(given) for family,given in row['authors']) if row.get('authors') else '{'+row['corporate_author']+'}'

def bib(row):
    fields = {'author':author_bib(row),'title':'{'+tex(row['title'])+'}','year':row['year']}
    for key in ['journal','booktitle','series','volume','number','pages','eid','edition','publisher','school','version','howpublished','doi','url','note']:
        if key in row:
            value = row[key]
            if key=='pages': value=value.replace('-','--')
            fields[key]=str(value) if key in ['url','doi'] else tex(value)
    fields['urldate']=DATE
    return '@'+row['type']+'{'+row['key']+',\n'+',\n'.join('  '+k+' = {'+v+'}' for k,v in fields.items())+'\n}\n'

def bibliographic(row):
    authors='; '.join((g+' '+f).strip() for f,g in row.get('authors',[])) or row.get('corporate_author','')
    s=f"{authors}. {row['title']}. "
    if row['type']=='article':
        s+=row.get('journal','')+', '+row['year']
        if row.get('volume'): s+=', '+row['volume']
        if row.get('number'): s+='('+row['number']+')'
        if row.get('eid'): s+=': article '+row['eid']
        elif row.get('pages'): s+=': '+row['pages']
    elif row['type']=='inproceedings':
        s+=row.get('booktitle','')+', '+row['year']
        if row.get('volume'): s+=', vol. '+row['volume']
        if row.get('pages'): s+=', pp. '+row['pages']
    elif row['type']=='book':
        if row.get('edition'): s+={'1':'1st','2':'2nd','3':'3rd'}.get(row['edition'],row['edition']+'th')+' ed. '
        s+=row.get('publisher','')+', '+row['year']
    else: s+=row.get('school',row.get('howpublished',''))+', '+row['year']
    return s+'.'

def main():
    rows=crossref_records()+extra_records()
    fixes={
      'pinedo':{'edition':'6','title':'Scheduling: Theory, Algorithms, and Systems','publisher':'Springer'},
      'durbin':{'edition':'2','publisher':'Oxford University Press'},
      'little':{'edition':'3','title':'Statistical Analysis with Missing Data','publisher':'Wiley','authors':[('Little','Roderick J. A.'),('Rubin','Donald B.')]},
      'sarkka':{'edition':'2','publisher':'Cambridge University Press'},
      'sde':{'publisher':'Cambridge University Press'},
      'adaptive':{'authors':[('Brown','Steven D.'),('Rutan','Sarah C.')],'pages':'403-407'},
      'howard':{'authors':[('Howard','Ronald A.')]},
      'bootstrap':{'authors':[('Efron','Bradley')]},
      'active':{'eid':'280'},
      'repairable':{'volume':'14743','series':'Lecture Notes in Computer Science','booktitle':'Integration of Constraint Programming, Artificial Intelligence, and Operations Research (CPAIOR 2024)','publisher':'Springer'},
    }
    for row in rows:
        row.update(fixes.get(row['key'],{}))
        if row['key']=='active':
            row.pop('pages',None)
            row['evidence'].append({'kind':'Author university institutional publication index (indexed record confirms article 280)','url':'https://oru.diva-portal.org/smash/person.jsf?faces-redirect=true&language=no&pid=authority-person%3A38927&searchType=SIMPLE'})
    problem_path=WORKSPACE/'2026年第十二届数维杯全国大学生数学建模挑战赛（秋季赛）赛题/C题/2026_“ShuWei Cup”C_Problem.pdf'
    assert problem_path.exists(), problem_path
    problem_hash=hashlib.sha256(problem_path.read_bytes()).hexdigest()
    rows.append(dict(key='problem',type='misc',corporate_author='2026 ShuWei Cup',title='2026 ShuWei Cup: Problem C',year='2026',howpublished='Competition problem statement and supplied official supplementary evaluation protocols',note='Original English statement and official supplementary files supplied with the competition',evidence=[{'kind':'Local original competition PDF','path':str(problem_path),'sha256':problem_hash}]))
    by_key={r['key']:r for r in rows}
    assert len(by_key)==len(rows)
    assert set(by_key)==set(ROLES), (set(by_key)-set(ROLES),set(ROLES)-set(by_key))
    order=CORE+sorted(set(by_key)-set(CORE))
    for i,key in enumerate(order,1):
        row=by_key[key]
        row.update(id=f'R{i:02}',tier='建议正文或附录引用' if key in CORE else '备选／旧建议核查',checked_date=DATE,existence='已核实',placement=ROLES[key][0],support=ROLES[key][1],boundary=ROLES[key][2])
    catalog=[by_key[key] for key in order]
    (ROOT/'audit/verified_catalog.json').write_text(json.dumps(catalog,ensure_ascii=False,indent=2),encoding='utf-8')
    for filename,keys in [('references_core.bib',CORE),('references_verified_all.bib',order),('references_optional.bib',[k for k in order if k not in CORE])]:
        (ROOT/filename).write_text('% Verified '+DATE+'. No unverified DOI is inferred.\n\n'+'\n'.join(bib(by_key[key]) for key in keys),encoding='utf-8')
    md=['# 三问参考文献逐条核验',f'\n核验日期：{DATE}。共{len(catalog)}项独立条目；建议引用{len(CORE)}项，其余{len(catalog)-len(CORE)}项保留为备选和旧建议核查记录。建议项包括学术文献、软件及赛题资料，并非全部都是期刊论文。',
        '\n核验分两层：①存在性与书目身份，核对题名、作者、年份、出处、卷期页码或文章号及DOI；②引用适配，核对它能支撑本项目的哪类论述。Crossref/DataCite记录可证明注册身份，官方摘要、目录或公开原文用于判断主题范围。没有将订阅论文的摘要核查写成逐页精读全文。',
        '\n所有进入BibTeX库的条目均有逐项核验来源。没有DOI的正式会议论文保留官方论文集URL，不补造DOI。赛题是本地原始资料，软件有官方版本页，两者与学术论文区别著录。',
        '\n## 建议引用的精简主库\n','|编号|引用键|年份|作用|','|---|---|---:|---|']
    md += [f"|{by_key[k]['id']}|`{k}`|{by_key[k]['year']}|{by_key[k]['placement']}|" for k in CORE]
    md.append('\n## 一篇篇的核验结果\n')
    for row in catalog:
        md.extend([f"### {row['id']} · `{row['key']}` · {row['tier']}", '\n'+bibliographic(row),f"\n- 存在性：**已核实**。"+(f" DOI：[{' '.join([row['doi']])}](https://doi.org/{row['doi']})。" if row.get('doi') else ' 未填写未经核实的DOI。'),f"- 用在：{row['placement']}。",f"- 可支撑：{row['support']}",f"- 引用边界：{row['boundary']}"])
        for evidence in row['evidence']:
            if 'url' in evidence: md.append(f"- 核验来源（{evidence['kind']}）：[{evidence['url']}]({evidence['url']})。"+(f" 本地证据：`{evidence['snapshot']}`。" if 'snapshot' in evidence else ''))
            else: md.append(f"- 核验来源：本地官方英文赛题 `{evidence['path']}`；SHA-256：`{evidence['sha256']}`。")
        md.append('')
    (ROOT/'参考文献逐条核验.md').write_text('\n'.join(md),encoding='utf-8')
    lines=[r'\begin{thebibliography}{99}']
    for key in CORE:
        row=by_key[key]
        lines += [r'\bibitem{'+key+'}', tex(bibliographic(row))]
        if row.get('doi'): lines.append(r'\url{https://doi.org/'+row['doi']+'}.')
        elif row.get('url'): lines.append(r'\url{'+row['url']+'}.')
    lines.append(r'\end{thebibliography}')
    (ROOT/'参考文献_可粘贴.tex').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps({'total':len(catalog),'core':len(CORE),'optional':len(catalog)-len(CORE),'doi_records':sum(bool(r.get('doi')) for r in catalog),'keys':order},ensure_ascii=False))

if __name__=='__main__':
    main()
