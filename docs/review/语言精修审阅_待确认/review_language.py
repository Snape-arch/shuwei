"""Sentence-level editorial proposals only. Never writes the manuscript."""
from pathlib import Path
from collections import Counter
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parent / '英文终稿'
CHINESE = ROOT.parent / '论文'
ITEMS = []

def add(file, old, new, kinds, problem, advice, reason, priority='建议修改'):
    ITEMS.append(dict(file=file, original=old, revised=new, categories=kinds,
                      problem=problem, advice=advice, reason=reason, priority=priority))

M='main.tex'
I='sections/01_introduction.tex'
A='sections/02_assumptions.tex'
Q1='sections/04_problem_one.tex'
Q2='sections/05_problem_two.tex'
Q3='sections/06_problem_three.tex'
D='sections/07_discussion.tex'
P1='sections/09_q1_proofs.tex'
P2='sections/10_q2_proofs.tex'
P3='sections/11_additional_proofs.tex'
S='sections/12_search_and_details.tex'
C='sections/13_common_evidence.tex'

add(M,
'Using human operation records from EgoDemo, EgoPro and EgoStandard, we develop a framework progressing from state estimation to active observation and feedback scheduling, evaluated through baseline comparisons, ablations and replay experiments.',
'We use human operation records from EgoDemo, EgoPro and EgoStandard to study state estimation, active observation and feedback scheduling in sequence. Baseline comparisons, ablations and replay experiments assess the methods.',
['长句与修饰堆叠','模板化表达'],
'句首分词、progressing from和句末evaluated through把数据、研究顺序与评价压在一句中；末尾分词的修饰对象也不够明确。',
'将研究内容与评价方法分成两句，明确we和comparisons等主语。',
'保留三个来源、三问先后关系及三种评价方式，不把框架顺序扩写为第三问直接调用第二问。')
add(M,
'Time alignment and quality checks yield 69 records from 24 environments.',
'After time alignment and quality checks, the dataset contains 69 records from 24 environments.',
['模板化表达'], 'yield在此用抽象过程作主语，数据集本身反而没有出现。',
'直接交代处理后的数据规模。','69条记录、24个环境及处理环节均保留。', '可选微调')
add(M,
'Difference-noise analysis and future-displacement projections identify finite velocity memory, motivating a Kalman filter with velocity damping.',
'Difference-noise analysis and future-displacement projections identify finite velocity memory. We therefore use a Kalman filter with velocity damping.',
['长句与修饰堆叠'], '句末motivating把经验分析与建模选择压成单一分词链。',
'先交代分析，再单独说明模型选择。','保留原有经验判断的强度与建模动机，不新增动力学结论。')
add(M,
'Relative to a random-walk baseline, validation mean distance error, normalized by source scale and macro-averaged across environments, decreases from 3.9223 to 3.3040.',
'Validation mean distance error is normalized by source scale and macro-averaged across environments. It decreases from 3.9223 for the random-walk baseline to 3.3040 for the damped filter.',
['长句与修饰堆叠'], '主语与谓语之间插入两项评分限定，比较关系读到句末才完整。',
'分开评分定义和对照结果。','归一化、环境宏平均、验证集及两项数值全部保留；damped filter指前句已定义的速度衰减KF。')
add(M,
'Under request budgets and return delays, a finite-horizon dynamic program uses an approximate belief state containing the state posterior, information age, remaining budget and in-transit requests.',
'To plan under request budgets and return delays, we use a finite-horizon dynamic program. Its approximate belief state contains the state posterior, information age, remaining budget and in-transit requests.',
['长句与修饰堆叠'], '资源约束、算法及四项状态在一句中连续修饰。',
'先点明规划方法，再列状态内容。','approximate这一近似限定和全部状态成分不变；不将该方法改称完整POMDP。')
add(M,
'Service durations returned after task completion update task-family shifts through a truncated-likelihood posterior.',
'After each task completes, we use its returned service duration to update the posterior of the task-family shift under the truncated likelihood.',
['翻译腔','抽象名词堆叠'], 'durations update shifts through a posterior把数据、参数和后验的关系压缩得生硬。',
'明确使用返回时长更新何种后验。','保留完成后才能使用反馈、任务族偏移与截断似然三个条件。')
add(M,
'Under the studied data and scenarios, the framework improves state estimation and active observation decisions, while natural completion feedback improves scheduling returns.',
'In the available datasets and scheduling scenarios, the methods improve state estimation and active observation decisions, while feedback returned at task completion improves scheduling returns.',
['模板化表达','翻译腔'], 'under the studied data搭配较生硬；natural completion feedback不清楚是在说自然完成还是自然返回反馈。',
'直接说明数据和场景范围，并明确反馈来自任务完成后的返回时长。','三类收益与现有数据/场景限定保留；不改变摘要末段逻辑层次。')
add(M,
'Prediction errors and generalization across environments delimit its applicability.',
'Prediction errors and limited generalization across environments restrict these conclusions.',
['模板化表达','翻译腔'], 'delimit its applicability较抽象，且generalization本身不是局限，局限是跨环境泛化能力有限。',
'明确限制的是结论适用范围，补全原中文已说明的泛化局限。','对照中文“预测误差与跨环境适用性的局限”；保留两种限制，不将结果推广到任意环境。')

add(I,
'Reaching, picking, placing and arranging generate changing hand motion, while shelf edges, limbs and moving carts can obscure observations.',
'Hand motion changes during reaching, picking, placing and arranging. Shelf edges, limbs and moving carts can also obscure observations.',
['翻译腔'], 'generate changing hand motion表达不自然；while容易让两类困难读成对比关系。',
'以hand motion和遮挡物分别作主语。','保留四类动作和三类遮挡来源，不新增因果解释。')
add(I,
'We use these human records for state inference and observation replay, and transfer duration uncertainty to the prescribed scheduling scenarios\\cite{problem}.',
'We use these human records for state inference and observation replay. Their operation durations and duration uncertainty also inform the prescribed scheduling scenarios\\cite{problem}.',
['翻译腔'], 'transfer duration uncertainty过度压缩了操作记录与调度时长之间的联系。',
'把前两问用途与时长在第三问中的用途分开。','对照中文“将操作时长及其不确定性表征引入既定场景”；原引用仍附在调度场景句，信息接口不变。')
add(I,
'We assess point error, predictive density and coverage separately; then assess request value and resource use; and finally assess completion, punctuality, tardiness, cost and occupancy.',
'For state prediction, we assess point error, predictive density and coverage separately. Observation policies are compared by request value and resource use. Scheduling is assessed by completion, punctuality, tardiness, cost and occupancy.',
['长句与修饰堆叠','句式过度对称'], '三段assess及then/finally串成机械的三项递进，所有指标堆入一句。',
'按预测、观测策略和调度的实际评价对象分句。','所有指标及分别评价的含义完整保留；三个问题的划分与顺序不变。')
add(I,
'Each solution follows the same chain: structural limitation, model construction, computation, controlled comparison and scope of validity.',
'Each solution explains the limitation that motivates the model, describes its construction and computation, and uses controlled comparisons to assess its performance and scope of validity.',
['抽象名词堆叠','翻译腔'], 'same chain加五个抽象名词更像写作提纲，缺少研究动作。',
'将限制、建模、求解和对比写成具体动作。','保留五个逻辑环节；受控比较用于评估而非证明普遍有效性。', '可选微调')
add(A,
'A request changes when a recorded observation becomes available, without changing the operator\'s subsequent motion.',
'A request changes the time at which a recorded observation becomes available. It does not change the operator\'s subsequent motion.',
['长句与修饰堆叠'], '时间关系与回放假设由without短语连接，关键假设容易被略过。',
'将不改变轨迹这一回放假设单独成句。','保留请求仅改变信息可用时刻的假设，不把回放解释为真实闭环控制。', '可选微调')

add(Q1,
'A joint position--velocity state permits recursive estimation, with three- and nine-dimensional alternatives testing whether additional states are useful.',
'A joint position--velocity state permits recursive estimation. We compare it with three- and nine-dimensional alternatives to test whether the additional states are useful.',
['长句与修饰堆叠'], 'with...testing让候选比较附着于状态定义，研究动作不够明确。',
'分开状态表示和候选检验。','三维与九维候选仍用于比较，不预先断言六维最优。')
add(Q1,
'CRC checks and acquisition-identifier deduplication yield 69 records in 24 environments, containing 66,070 source timestamps and 132,140 single-hand observations.',
'After CRC checks and deduplication by acquisition identifier, the dataset contains 69 records in 24 environments. These records contain 66,070 source timestamps and 132,140 single-hand observations.',
['长句与修饰堆叠','模板化表达'], '处理方法和四项数据规模挤在一句，containing的先行项不够清楚。',
'用数据集和记录分别承接两层规模。','CRC、去重依据和四项数字全部保留。')
add(Q1,
'We check monotonicity, paired hand channels and quality correspondence, retaining irregular intervals.',
'We check timestamp monotonicity, the pairing of hand channels and the correspondence of quality flags. Irregular sampling intervals are retained.',
['翻译腔','长句与修饰堆叠'], 'monotonicity和quality correspondence缺少具体对象；retaining附在核验列表后。',
'补全原文已有对象，并独立交代实际间隔保留。','对照中文时间单调性、双手配对、质量标记对应和保留实际间隔；不新增筛选条件。')
add(Q1,
'Natural degradation without an independent reference supports missingness and recovery analysis, not true-position error.',
'When natural degradation has no independent reference, we analyze missingness and recovery but do not calculate true-position error.',
['翻译腔'], 'degradation supports...error将分析资格和误差指标拼成不对称宾语。',
'写清有何参考条件、开展什么分析和不计算什么误差。','缺少独立参考这一限定及误差不可评分的边界保持不变。')
add(Q1,
'Fitting scales use the corresponding fitting subset; common evaluation scales retain the earlier convention locked on official training data.',
'We estimate fitting scales from the corresponding fitting subset. Common evaluation scales follow the earlier convention locked on official training data.',
['翻译腔'], 'scales use a subset把估计关系写成了尺度自行使用数据。',
'明确尺度的估计来源，并单列锁定评价尺度。','两个尺度来源及评价约定锁定状态不变，未改为用验证或测试数据估计。')
add(Q1,
'In an ideal differentiable, continuously and noiselessly observed path, velocity is the time derivative of position.',
'For an ideal differentiable path observed continuously without noise, velocity is the time derivative of position.',
['翻译腔'], 'in a path与continuously and noiselessly observed的嵌套不自然。',
'用for引出理想条件，使observed修饰路径更直接。','可微、连续观测和无噪声三个条件全部保留。')
add(Q1,
'This motivates finite predictive memory, while remaining conditional on the velocity estimate used in the diagnostic.',
'This diagnostic motivates finite predictive memory, but its interpretation depends on the velocity estimate used.',
['翻译腔','长句与修饰堆叠'], 'remaining conditional的逻辑主语模糊，看起来像memory本身有条件。',
'明确依赖速度估计的是诊断解释。','保留经验动机及其对所用速度估计的依赖，不将诊断升级为独立物理测量。')
add(Q1,
'Combining this deterministic retention with random forcing yields',
'We combine this deterministic retention with random forcing to obtain',
['模板化表达'], 'Combining...yields可写为直接的建模动作；原句后接公式。',
'改为we作主语，原有后接公式保留。','只调整公式引导语；不改随机驱动或状态方程。', '可选微调')
add(Q1,
'Under the stated second-moment and unbiasedness conditions, the Kalman gain minimizes covariance within linear fusion; with a correct linear Gaussian model it also gives the conditional mean\\cite{kalman}.',
'Under the stated second-moment and unbiasedness conditions, the Kalman gain minimizes covariance within the class of linear fusion estimators. If the linear Gaussian model is correct, it also gives the conditional mean\\cite{kalman}.',
['长句与修饰堆叠'], '两类不同假设下的结论共用一句；within linear fusion略显压缩。',
'分开线性无偏融合类结论与正确线性高斯模型下的结论。','保留二阶矩、无偏性、估计类限制、正确高斯模型条件及kalman引用。')
add(Q1,
'The estimate conditions only on the current flag.',
'The estimate is conditional only on the current flag.',
['翻译腔'], 'conditions on用于estimate作主语不如is conditional on自然。',
'保留条件概率术语，调整谓语搭配。','仅以当前标记为条件的设定不变。', '可选微调')
add(Q1,
'The source/lead temperature $T_{d,h}$ minimizes weighted calibration NLL, with shrinkage toward the pooled value at that lead.',
'We fit the source/lead temperature $T_{d,h}$ by minimizing weighted calibration NLL, then shrink it toward the pooled value at that lead.',
['翻译腔','抽象名词堆叠'], 'minimizes...with shrinkage容易使读者将收缩后值理解成独立NLL精确最优值，附录已经区分两个步骤。',
'明确先拟合、后收缩的既有计算顺序。','对照中文校准估计与同一时距汇总值收缩；符号、目标、来源/时距及收缩目标均保留，与附录一致。')
add(Q1,
'The main score $J$ averages source-normalized mean distance error (MDE) over environments, then equally over leads 0.2, 0.5 and 1 second.',
'To calculate the main score $J$, we first average source-normalized mean distance error (MDE) over environments. We then average equally over leads of 0.2, 0.5 and 1 second.',
['长句与修饰堆叠'], '两层平均由score averages抽象主语压缩，读者需要自行解析顺序。',
'用两句说明环境平均与时距等权平均。','J、来源归一化、环境宏平均、三个时距及其等权方式不变。')
add(Q1,
'Conditional parameter intervals use 100 whole-environment resamples per source, given the selected model, damping and scales; they omit model-selection uncertainty.',
'For each source, we calculate conditional parameter intervals from 100 whole-environment resamples. These intervals condition on the selected model, damping and scales, and exclude model-selection uncertainty.',
['长句与修饰堆叠'], '重采样单位、数量、条件及排除项堆在一个分号句。',
'先交代估计方式，再交代条件区间的解释。','每来源100次整环境重采样及未计入选择不确定性的限制均保留。')
add(Q1,
'Nominal 95\\% regions nevertheless cover only 91.99\\%, 91.65\\% and 92.29\\% at the three main leads.',
'At the three main leads, regions with nominal 95\\% coverage achieve empirical coverage of only 91.99\\%, 91.65\\% and 92.29\\%.',
['翻译腔'], 'regions cover百分比缺少被覆盖对象，名义水平与实际覆盖的区别稍显压缩。',
'明确两组百分比的统计角色。','所有数值、对应时距次序及欠覆盖含义保持不变。', '可选微调')
add(Q1,
'It fails joint acceptance.',
'P3 therefore fails the joint acceptance criteria.',
['翻译腔'], 'joint acceptance搭配生硬，it在模型结果段的指代可更明确。',
'直接点名P3及联合验收标准。','不增加新的拒绝理由，仍承接上一句的半径和覆盖表现。', '可选微调')
add(Q1,
'The interface to Problem 2 therefore supplies the six-dimensional posterior, capture time and forecast functions from returned history only; observation budgets and delays must determine when that information should be refreshed.',
'The interface to Problem 2 supplies the six-dimensional posterior, capture time and forecast functions using returned history only. The observation policy determines when to refresh this information under observation budgets and delays.',
['长句与修饰堆叠','翻译腔'], '接口内容、信息边界和下一问任务在一句中叠加，budgets and delays must determine也较生硬。',
'先说明接口传递内容，再说明第二问的决策任务。','六维后验、采集时刻、预测函数、仅已返回历史及预算/延迟约束全部保留。')

exec(compile((ROOT/'proposals_two_three.py').read_text(encoding='utf-8'), 'proposals_two_three.py', 'exec'))
exec(compile((ROOT/'proposals_discussion_appendices.py').read_text(encoding='utf-8'), 'proposals_discussion_appendices.py', 'exec'))

# The user asked to retain sentences that already read well. Minor alternatives
# are deliberately not offered for adoption or included in the proposed patch.
KEEP_CLEAR_STARTS=(
    'Difference-noise analysis and future-displacement projections identify',
    'Under request budgets and return delays, a finite-horizon dynamic program',
    'A joint position--velocity state permits recursive estimation',
    'The main score $J$ averages',
    'Requests change information arrival, not the underlying recorded motion',
    'Location shifts, a finite grid and posterior-mean substitution',
    'A positive weighted residual gives positive second derivative',
)
for item in ITEMS:
    if item['original'].startswith(KEEP_CLEAR_STARTS):
        item['priority']='可选微调'
RETAINED_ALTERNATIVES = [x for x in ITEMS if x['priority']=='可选微调']
ITEMS = [x for x in ITEMS if x['priority']!='可选微调']

SECTION_ORDER=[I,A,'sections/03_notation.tex',Q1,Q2,Q3,D,P1,P2,S,C,P3]
FILES = ['main.tex'] + SECTION_ORDER + [str(p.relative_to(PROJECT)).replace('\\','/') for p in sorted((PROJECT/'tables').glob('*.tex'))]
SOURCES = {f:(PROJECT/f).read_text(encoding='utf-8') for f in FILES}
NAMES = {'main.tex':'摘要',I:'第一章：背景、问题重述与总体分析',A:'第二章：模型假设',
         'sections/03_notation.tex':'第三章：符号说明',Q1:'第四章：问题一',Q2:'第五章：问题二',
         Q3:'第六章：问题三',D:'第七章：总体评价',P1:'附录A—D：第一问证明',
         P2:'附录E：第二问推导',S:'附录F：搜索与参数诊断',C:'附录G：共同证据',
         P3:'附录H—J：证明、统计与软件说明',
         'tables/mean_models.tex':'第一问状态对照表','tables/parameters.tex':'参数区间表',
         'tables/sensitivity.tex':'局部灵敏度表'}

def math_tokens(s):
    return re.findall(r'(?<!\\)\$(?:\\.|[^$])*?(?<!\\)\$|\\\(.*?\\\)',s,re.S)

def citations(s):
    return re.findall(r'\\(?:cite\w*|ref|eqref|autoref)\*?(?:\[[^\]]*\])?\{[^}]*\}',s)

def numeric_tokens(s):
    return re.findall(r'\d+(?:[.,]\d+)*',s)

checks=[]
for n,item in enumerate(ITEMS,1):
    item['id']=f'L{n:03d}'
    source=SOURCES[item['file']]
    assert source.count(item['original'])==1, (item['id'],item['file'],item['original'], source.count(item['original']))
    start=source.index(item['original'])
    item['line']=source[:start].count('\n')+1
    item['end_line']=item['line']+item['original'].count('\n')
    item['source_sha256']=hashlib.sha256((PROJECT/item['file']).read_bytes()).hexdigest()
    item['chinese_source']=str((CHINESE/item['file']).resolve())
    # Check exact inline math and citation order; numbers may change punctuation
    # around a list but retain their exact values and multiplicity.
    c=dict(id=item['id'], exact_original_match=True,
           inline_math_identical=math_tokens(item['original'])==math_tokens(item['revised']),
           numeric_tokens_identical=Counter(numeric_tokens(item['original']))==Counter(numeric_tokens(item['revised'])),
           citation_and_reference_order_identical=citations(item['original'])==citations(item['revised']))
    assert all(v for k,v in c.items() if k!='id'), (item['id'],c)
    item['preflight']=c
    checks.append(c)

# A literal dry run checks the entire candidate source in memory. This is not a
# revised paragraph file, and is never written to the paper or a delivery ZIP.
dry_sources=dict(SOURCES)
for item in ITEMS:
    dry_sources[item['file']]=dry_sources[item['file']].replace(item['original'],item['revised'],1)
for f in FILES:
    assert math_tokens(SOURCES[f])==math_tokens(dry_sources[f]), f
    assert citations(SOURCES[f])==citations(dry_sources[f]), f
    assert Counter(numeric_tokens(SOURCES[f]))==Counter(numeric_tokens(dry_sources[f])),f
    a=re.findall(r'\\begin\{(equation\*?|align\*?|gather\*?|multline\*?)\}.*?\\end\{\1\}|\\\[.*?\\\]', SOURCES[f], re.S)
    # Compare all display math using whole matched spans, not only env names.
    pattern=r'\\begin\{(?P<env>equation\*?|align\*?|gather\*?|multline\*?)\}.*?\\end\{(?P=env)\}|\\\[.*?\\\]'
    assert [m.group(0) for m in re.finditer(pattern,SOURCES[f],re.S)]==[m.group(0) for m in re.finditer(pattern,dry_sources[f],re.S)],f

def brace_arg(line, command):
    m=re.search(r'\\'+command+r'(?:\[[^\]]*\])?\{',line)
    if not m:return None
    depth=1; i=m.end(); start=i
    while i<len(line):
        if line[i]=='{' and (i==0 or line[i-1]!='\\'):depth+=1
        elif line[i]=='}' and (i==0 or line[i-1]!='\\'):
            depth-=1
            if depth==0:return line[start:i]
        i+=1
    return None

def review_units(f,source):
    """Narrative runs, captions, headings and preserved table blocks, with lines."""
    out=[]; lines=source.splitlines(); buf=[]; first=None; section=NAMES[f]; mode=None; table_start=None
    def flush():
        nonlocal buf,first
        if buf:
            out.append(dict(file=f,kind='文字段/公式间论述',section=section,start=first,end=first+len(buf)-1,text='\n'.join(buf)))
        buf=[];first=None
    active=f!='main.tex'
    for i,line in enumerate(lines,1):
        t=line.strip()
        if f=='main.tex':
            if t=='\\abstract{':active=True;continue
            if t.startswith('\\par\\endgroup}'):flush();active=False
            if not active:
                if t.startswith('\\title{') or t.startswith('\\keywords{'):
                    text=brace_arg(line,'title' if t.startswith('\\title') else 'keywords')
                    out.append(dict(file=f,kind='标题/关键词',section='摘要',start=i,end=i,text=text))
                continue
        if mode:
            if mode=='display' and (t==r'\]' or re.search(r'\\end\{(?:equation\*?|align\*?|gather\*?|multline\*?)\}',line)): mode=None
            elif mode=='verbatim' and r'\end{verbatim}' in line:mode=None
            elif mode=='table':
                cap=brace_arg(line,'caption')
                if cap is not None:out.append(dict(file=f,kind='表题',section=section,start=i,end=i,text=cap))
                if re.search(r'\\end\{(?:table|longtable)\}',line):
                    out.append(dict(file=f,kind='表格定义与数据',section=section,start=table_start,end=i,text='\n'.join(lines[table_start-1:i])))
                    mode=None;table_start=None
            continue
        heading=None
        for command in ['section','subsection','subsubsection','paragraph']:
            heading=brace_arg(line,command)
            if heading is not None:break
        if heading is not None:
            flush();section=heading
            out.append(dict(file=f,kind='节标题',section=section,start=i,end=i,text=heading));continue
        if re.search(r'\\begin\{(?:table|longtable)\}',line):
            flush();mode='table';table_start=i
            cap=brace_arg(line,'caption')
            if cap is not None:out.append(dict(file=f,kind='表题',section=section,start=i,end=i,text=cap))
            continue
        cap=brace_arg(line,'caption')
        if cap is not None:
            flush();out.append(dict(file=f,kind='图题',section=section,start=i,end=i,text=cap));continue
        if re.search(r'\\begin\{(?:equation\*?|align\*?|gather\*?|multline\*?)\}',line) or t==r'\[':
            flush()
            if not re.search(r'\\end\{(?:equation\*?|align\*?|gather\*?|multline\*?)\}',line):mode='display'
            continue
        if r'\begin{verbatim}' in line:flush();mode='verbatim';continue
        if not t or t.startswith('%'):
            flush();continue
        if re.match(r'^\\(?:begin|end)\{figure\}',t) or re.match(r'^\\(?:input|FloatBarrier|label|needspace|begingroup|par\\endgroup)',t):
            flush();continue
        if first is None:first=i
        buf.append(line)
    flush()
    for n,u in enumerate(out,1):
        u['id']=f'{FILES.index(f)+1:02d}-P{n:03d}'
        relevant=[x['id'] for x in ITEMS if x['file']==f and x['line']<=u['end'] and x['end_line']>=u['start']]
        u['proposals']=relevant
        u['status']='建议修改：'+', '.join(relevant) if relevant else '保留原文'
        if relevant:u['reason']='只处理所列句子的语言问题；本单元其余内容保留，完整段落待确认后统筹。'
        elif u['kind']=='表格定义与数据':u['reason']='表头、模型名、单位和数据对应清楚；保留表内定义、全部数值及原排版。'
        elif u['kind'] in ['节标题','标题/关键词']:u['reason']='标题或术语准确对应现有结构，无需为句式变化改名。'
        elif u['kind'] in ['图题','表题']:u['reason']='已具体说明对象、条件或统计含义；必要限定应保留。'
        elif f.endswith('03_notation.tex'):u['reason']='符号范围和对象明确，术语与后文一致。'
        elif f in [P1,P2,P3]:u['reason']='推导前提、论证步骤或范围限制清楚；数学写作中必要的条件句和并列不作机械拆分。'
        else:u['reason']='主语、动作及研究对象明确，未见需要修改的模板或歧义；保留必要术语和限定。'
    return out

UNITS=[u for f in FILES for u in review_units(f,SOURCES[f])]
for item in ITEMS:
    item['review_units']=[u['id'] for u in UNITS if item['id'] in u['proposals']]
    assert item['review_units'], (item['id'],item['file'],item['line'])
    # Display order follows the manuscript, rather than the order of editing.
ITEMS.sort(key=lambda x:(FILES.index(x['file']),x['line']))

protected=[]
for p in sorted(PROJECT.rglob('*')):
    rel=str(p.relative_to(PROJECT)).replace('\\','/')
    if p.is_file() and (p.parent==PROJECT and p.suffix in ['.tex','.bib','.cls','.cfg'] or rel.startswith(('sections/','tables/','figures/','figure_data/','fonts/'))):
        protected.append(dict(path=str(p.resolve()),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),bytes=p.stat().st_size))
for name in ['CSWBMCM2635565.pdf','CSWBMCM2635565_Overleaf.zip','CSWBMCM2635565_EditableFigures.zip','CSWBMCM2635565fj.zip']:
    p=ROOT.parent/name
    protected.append(dict(path=str(p.resolve()),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),bytes=p.stat().st_size))
for p in sorted(CHINESE.rglob('*')):
    if p.is_file() and p.suffix in ['.tex','.bib']:
        protected.append(dict(path=str(p.resolve()),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),bytes=p.stat().st_size))
snapshot_path=ROOT/'源文件快照.json'
if snapshot_path.exists():
    baseline=json.loads(snapshot_path.read_text(encoding='utf-8'))
    for entry in baseline:
        assert hashlib.sha256(Path(entry['path']).read_bytes()).hexdigest()==entry['sha256'],entry['path']
else:
    snapshot_path.write_text(json.dumps(protected,ensure_ascii=False,indent=2),encoding='utf-8')

for name,data in [('审阅条目.json',ITEMS),('逐段覆盖.json',UNITS)]:
    (ROOT/name).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')

def plain(s):
    return s.replace(r'\%', '%').replace('--','–')

counts=Counter(x['file'] for x in ITEMS)
categories=Counter(c for x in ITEMS for c in x['categories'])
report=['# 英文论文逐句语言精修建议（待确认）','',
'日期：2026-11-23。审阅版本：`最终整合/英文终稿/`，对应当前35页英文PDF。',
'', '本轮完成用户流程的第一、二步：逐段识别问题并提供逐句方案。**没有替换任何论文源文件、图件或交付包，也没有生成整段修订稿。** 第三步完整段落整合、第四步整合后的反向核对，在用户确认后进行。',
'', '以中文定稿同节含义校对英文；正文、图表标题、模型假设、符号说明、证明和软件说明均纳入检查。参考文献条目及原引用关系保留。',
'',f'共检查{len(FILES)}个LaTeX文件、{len(UNITS)}个审阅单元（文字段、公式间论述、标题、图表题及表格块），提出{len(ITEMS)}条句级建议。每条可包含一句或同一局部的数句。{len(RETAINED_ALTERNATIVES)}处只有轻微风格差异的备选未列入修改清单，维持原文。',
'', '单元计数用于核对覆盖范围，不等于印刷段落数：公式两侧的文字、图注和表题分开列出。完整原文与保留理由见[逐段覆盖表](02_逐段审阅覆盖表.md)。',
'', '## 审阅判断', '',
'1. 主要问题是压缩过度与搭配生硬：摘要把数据、方法和评价塞进分词链；正文偶有省略主语的祈使句；部分总结用抽象名词串联模型模块。',
'2. 三问本身并没有全篇完全相同的句法；摘要保留Problem 1/2/3标签和必要平行结构。只调整局部反复的模板，不刻意让每段“长得不同”。',
'3. 数学证明中的if、let、then和必要的并列是准确论证的一部分。单纯字数多、使用被动语态或出现yield，不足以判定需要改写。',
'4. 当前英文比中文更压缩。建议以中文确定含义，但不把中文所有修饰语重新加回英文，也不改动中文定稿。',
'5. 这一轮以清楚、准确和忠实于研究为验收标准，不以检测工具的分数作为改写依据。',
'', '## 分布', '', '| 部分 | 建议条数 |', '| --- | ---: |']
for f in FILES:report.append(f'| {NAMES[f]} | {counts[f]} |')
report+=['','## 逐条建议','','数学符号按源LaTeX保留，防止显示转换造成乱码；原句可直接在源文件中定位。条目编号是稳定标识，按论文位置排列，不要求连续显示。']
last=None
for x in ITEMS:
    if x['file']!=last:
        report+=['',f'### {NAMES[x["file"]]}',''];last=x['file']
    uri=str((PROJECT/x['file']).resolve()).replace('\\','/')
    report += [f'#### {x["id"]} · {"、".join(x["categories"])}','',
               f'位置：[{x["file"]} 第{x["line"]}行]({uri}:{x["line"]})；审阅单元：{", ".join(x["review_units"])}。','',
               '**原句**','',f'> {x["original"]}','',
               f'**存在的问题：** {x["problem"]}','',
               f'**修改建议：** {x["advice"]}','',
               '**修改后的完整句子**','',f'> {x["revised"]}','',
               f'**修改理由与保真核对：** {x["reason"]}','']
report+=['','## 确认后的处理顺序','',
'先确认本清单是否采用，可按编号剔除或补充意见。确认后先整合摘要、第一至三章，再依次整合三问、总体评价及附录。不会将各条机械拼接；会核对相邻句的指代、衔接、时态和we的频率。',
'', '整合后再逐项检查模型和算法名称、定义和公式、数据及置信区间、划分与对照设置、引用、限制和三问接口。最后重新编译并检查摘要单页与主文页数；目前的24页主文是原稿状态，不是修改后页数承诺。',
'', '## 明确保留的写法示例','',
'> Position alone omits motion trends, while raw differences amplify noise.',
'', '短句已明确说明两种状态估计困难，while的对比有实际内容，保留。',
'', '> The truncation normalizer depends on $\\theta$ and cannot be dropped.',
'', '主语、动作和数学必要性直接，无需同义替换。',
'', '> The 1.5-standard-error rule is empirical, not a confidence guarantee.',
'', '这是一条必要的方法边界，不因含有否定结构或与其他限制重复就删除。',
'', '> Both samples use new assignments from the existing four test environments, not unseen-environment blind tests.',
'', '新分配与新环境必须区分；保留完整限制。',
'', '## 预核对记录','',
f'{len(ITEMS)}条建议已验证原文唯一匹配、数学片段不变、数字词元不变及引用/交叉引用次序不变。全文件内存试替换也通过相同检查；没有写入修订段落。人工核对理由随各条提供。此预核对不代替确认后对完整段落的正式反向核对。',
'', '详见[内容保真预核对](03_内容保真预核对.json)。']
(ROOT/'01_逐句修改建议_待确认.md').write_text('\n'.join(report)+'\n',encoding='utf-8')

coverage=['# 逐段审阅覆盖表','',
'本表列出全部文字审阅单元，包括保留原文的部分。空行、节标题、公式和图表将文字分隔为单元，编号不等于PDF排版段号。独立公式不作语言改写，全部受原文及内存候选的逐字核验保护。',
'', '建议编号对应[逐句清单](01_逐句修改建议_待确认.md)。表格块保留原始数值和排版，部分表题另列以便审阅。','']
for f in FILES:
    us=[u for u in UNITS if u['file']==f]
    coverage += [f'## {NAMES[f]}','',f'文件：`{f}`；共{len(us)}个单元，{sum(bool(u["proposals"]) for u in us)}个单元有修改建议。','']
    for u in us:
        coverage += [f'### {u["id"]} · {u["kind"]} · 第{u["start"]}—{u["end"]}行','',f'状态：**{u["status"]}**。{u["reason"]}','',f'所在小节：{u["section"]}。','', '```latex',u['text'],'```','']
(ROOT/'02_逐段审阅覆盖表.md').write_text('\n'.join(coverage),encoding='utf-8')

phrases=['progressing from','evaluated through','yield','delimit its applicability','commonly used','in this regard','on this basis','it is worth noting that','under the studied settings','provide a comprehensive framework','Firstly','Furthermore','Moreover','Finally']
# Restrict phrase counts to audited text, avoiding translator scripts and QA logs.
full='\n'.join(u['text'] for u in UNITS if u['kind']!='表格定义与数据')
phrase_counts={p:len(re.findall(r'\b'+re.escape(p)+r'(?:s|ing|ed)?\b',full,re.I)) for p in phrases}
preflight=dict(date='2026-11-23',stage='用户流程第1、2步；逐句方案预核对；第3、4步等待确认',
               manuscript_changed=False, revised_paragraphs_written=False, files_reviewed=len(FILES),review_units=len(UNITS),
               proposals=len(ITEMS),minor_alternatives_retained=len(RETAINED_ALTERNATIVES),
               category_counts=categories,phrase_screen=phrase_counts,
               checks=checks,whole_source_dry_run_passed=True,source_snapshot_passed=True,
               immutable_files=len(protected),semantic_limits_reviewed=True,
               next_requires_user_confirmation=True,
               note='数字/数学/引用机械检查是保真辅助手段；句义和限定关系由逐条人工校对说明承担。')
(ROOT/'03_内容保真预核对.json').write_text(json.dumps(preflight,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(dict(proposals=len(ITEMS),review_units=len(UNITS),files=len(FILES),retained=len(RETAINED_ALTERNATIVES),checks_passed=True,phrase_screen=phrase_counts),ensure_ascii=False))
