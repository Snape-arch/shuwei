"""Apply the team's prose revision while keeping existing displayed mathematics intact."""
from pathlib import Path
import hashlib,json,re,shutil

ROOT=Path(__file__).resolve().parents[2];BASE=ROOT/'最终整合';P=BASE/'论文'
REV=BASE/'修订记录/第二轮文字终校';REV.mkdir(parents=True,exist_ok=True)
USER=Path('C:/Users/34712/Desktop/第二部分打磨.txt')
DISPLAY=re.compile(r'\\begin\{(equation\*?|align\*?|gather\*?|multline\*?)\}.*?\\end\{\1\}|\\\[.*?\\\]',re.S)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(rel):return (REV/'修改前'/rel).read_text(encoding='utf-8')
def original_blocks(text,kind):return re.findall(r'\\begin\{'+kind+r'\}.*?\\end\{'+kind+r'\}',text,re.S)
def tex(s):
    parts=re.split(r'(\\\[.*?\\\]|\\\(.*?\\\)|(?<!\\)\$.*?(?<!\\)\$)',s,flags=re.S)
    for i,t in enumerate(parts):
        if i%2==0:
            t=t.replace('%',r'\%').replace('&',r'\&').replace('_',r'\_')
            t=re.sub(r'\*\*(.*?)\*\*',lambda m:r'\textbf{'+m[1]+'}',t,flags=re.S)
            parts[i]=t
    return ''.join(parts).replace('\u200b','').strip()
def subsections(text):
    matches=list(re.finditer(r'\\subsection\{([^}]+)\}',text))
    return [(m[1],text[m.end():matches[i+1].start() if i+1<len(matches) else len(text)]) for i,m in enumerate(matches)]
def user_sections(s,chapter,end=None):
    if end:s=s.split(end,1)[0]
    pieces=re.split(r'(?m)^[ \t]*(?:#{1,3}[ \t]*)?'+str(chapter)+r'\.([1-9])[ \t]+[^\n]*\n',s)
    return {int(pieces[i]):pieces[i+1].strip() for i in range(1,len(pieces),2)}
def restore_displays(body,original,numbers):
    blocks=[m[0] for m in DISPLAY.finditer(original)]
    assert len(blocks)==len(numbers),(len(blocks),numbers)
    for number,block in zip(numbers,blocks):
        if number=='5.2':
            assert '（保留原式5.2）' in body;body=body.replace('（保留原式5.2）',block)
        elif number=='6.2--6.3':
            pat=r'\\\[.*?\\tag\{6\.2\}\s*\\\]\s*\\\[.*?\\tag\{6\.3\}\s*\\\]'
            body,count=re.subn(pat,lambda m:block,body,count=1,flags=re.S);assert count
        elif number=='5.5':
            pat=r'\\\[\s*U_k.*?\\tag\{5\.5\}\s*\\\]'
            body,count=re.subn(pat,lambda m:block,body,count=1,flags=re.S);assert count
        else:
            pat=r'\\\[(?:(?!\\\]).)*?\\tag\{'+re.escape(number)+r'\}\s*\\\]'
            body,count=re.subn(pat,lambda m:block,body,count=1,flags=re.S);assert count,number
    return body
def fix(body,old,new,reason,section,changes):
    assert old in body,(section,old)
    changes.append(dict(section=section,original=old,revised=new,reason=reason));return body.replace(old,new)

def main():
    changed=['main.tex','sections/01_introduction.tex','sections/02_assumptions.tex','sections/05_problem_two.tex','sections/06_problem_three.tex','sections/07_discussion.tex','sections/13_common_evidence.tex']
    if not (REV/'备份清单.json').exists():
        for rel in changed:
            dest=REV/'修改前'/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(P/rel,dest)
        shutil.copy2(P/'中文版总稿.pdf',REV/'修改前_中文版总稿.pdf')
        shutil.copy2(BASE/'数维杯C题_Overleaf中文版总稿.zip',REV/'修改前_Overleaf源码.zip')
        protected={p.relative_to(P).as_posix():sha(p) for p in P.rglob('*') if p.is_file() and p.suffix in ['.tex','.bib','.cls','.cfg','.pdf','.svg'] and p.relative_to(P).as_posix() not in changed and 'build' not in p.parts and p.name!='中文版总稿.pdf'}
        (REV/'备份清单.json').write_text(json.dumps(dict(changed_before={p:sha(P/p) for p in changed},protected=protected),ensure_ascii=False,indent=2),encoding='utf-8')
    shutil.copy2(USER,REV/'收到的文字稿_原样.txt');s=USER.read_text(encoding='utf-8-sig');changes=[]
    q2old=read('sections/05_problem_two.tex');q3old=read('sections/06_problem_three.tex')
    q2=user_sections(s,5,'6.1 问题分析与求解思路');q3=user_sections(s,6,'# 7 模型评价与总体结论');q7=user_sections(s,7)
    assert sorted(q2)==list(range(1,8)) and sorted(q3)==list(range(1,9)) and sorted(q7)==[1,2]
    q2[2]=fix(q2[2],'校准集、验证集和既有测试集分别包含841、413和772个合格单手窗口，评价时按环境、记录、手及窗口逐层等权。','校准集、验证集和既有测试集分别包含841、413和772个合格单手窗口，评价时按环境、记录、手及窗口逐层等权；自然降质窗口分别为30、20和26个。这些窗口、预算及延迟均为本文预先设定的共同实验条件。','保留原稿自然降质样本数，明确本地回放设定的来源','5.2',changes)
    q2[3]=fix(q2[3],'第一项仅在预测无偏且方差估计准确时对应精确风险；第二项反映协方差所描述的不确定性；第三项则利用最近一次观测以来的速度信息，补充协方差中未能体现的运动变化。',r'\(\widehat L_0\) 仅在预测无偏且方差估计准确时对应精确风险；\(\widehat L_1\) 则以常数、协方差及速度项共同描述预测损失。速度项给出最近一次观测以来的位移平方尺度，补充协方差中未能体现的运动信息。','消除两种代理与三个系数之间的指代混淆，不把速度特征称为已辨识的精确偏差','5.3',changes)
    q2[3]+=r'运动特征均由已返回历史估计，不使用尚未披露的语义阶段标签；任务及操作片段差异的描述性结果见附录\ref{app:common}。'
    q2[4]=fix(q2[4],r'\(\widetilde T_k\)',r'$\widetilde{\mathcal T}_k$','沿用原式的转移记号，不修改Bellman公式中的U记号','5.4',changes)
    q2[7]=q2[7].replace('现有结果尚不足以确认改进具有显著的环境层面统计优势。','环境层面的改进幅度仍有较大不确定性。')
    q3[7]=q3[7].replace('最终冻结方案在120个新种子上的准时率为83.984%，上一版为83.565%，','')
    q3[3]=fix(q3[3],'当目标为准时率，且动作数上限不限制策略执行时','当目标为准时率，且动作数预算足以容纳模仿所需的额外等待时','预留弱支配的条件约束模仿策略的额外等待，而非只检查原策略的动作数','6.3',changes)
    q3[4]=fix(q3[4],r'\(C_f(t)\)',r'$\mathcal C_f(t)$','反馈集合记号与原有后验公式一致','6.4.2',changes)
    q3[7]=fix(q3[7],'最终方案较上一版提升0.419个百分点，', '最终方案在120个新种子上的加权准时率为83.984%，上一版为83.565%，提升0.419个百分点，','修复引导段残留逗号并合并重复数值','6.7',changes)
    q7[2]=fix(q7[2],'第一问的校正并未在所有资源条件和保留环境中占优','第二问的校正并未在所有资源条件和保留环境中占优','资源条件下的行动价值校正属于第二问','7.2',changes)

    maps2={1:['5.1'],2:['5.2'],3:['5.3'],4:['5.4','5.5'],5:['5.6'],6:[],7:[]}
    maps3={1:['6.1'],2:['6.2--6.3'],3:[],4:['6.4','6.5','6.6','6.7'],5:['6.8'],6:[],7:[],8:[]}
    # The polished text displays some formerly inline expressions. Keep them inline.
    inline2={5:[r'$G_k^0=Q_k^0(s,\mathrm{Wait})-Q_k^0(s,\mathrm{Request})$',r'$|\widehat G_k|>\kappa\rho\hat\sigma_g$']}
    inline3={3:[r'$s_i=t+d_i^{\rm zone}+0.5$',r'$2+0.1b_i+0.2d_i^{\rm zone}$'],4:[r'$\pi_{f,0}(\theta)\propto\exp[-\theta^2/(2\tau_f^2)]$',r'$y_j=\log[(L_j-\beta)/\alpha]$',r'$\widehat\theta_{f,t}=\sum_{u\in\Theta}u\pi_{f,t}(u)$']}
    out=[]
    for chapter,chunks,old,maps,inlines in [(5,q2,q2old,maps2,inline2),(6,q3,q3old,maps3,inline3)]:
        oldsections=subsections(old);parts=[old.split(r'\subsection{',1)[0]]
        for n,body in chunks.items():
            title,oldbody=oldsections[n-1]
            body=tex(body)
            body=restore_displays(body,oldbody,maps[n])
            for inline in inlines.get(n,[]):
                body,count=re.subn(r'\\\[.*?\\\]',lambda m:inline,body,count=1,flags=re.S);assert count,(chapter,n,inline)
            if (chapter,n)==(5,5):
                body=body.replace('\n\n'+inlines[n][0]+'\n\n',inlines[n][0]+'。')
                body=body.replace('\n\n'+inlines[n][1]+'\n\n',inlines[n][1])
            if (chapter,n)==(6,3):
                for expression,punctuation in zip(inlines[n],['，','。']):body=body.replace('\n\n'+expression+'\n\n',expression+punctuation)
            if (chapter,n)==(6,4):
                for expression,punctuation in zip(inlines[n],['，','。','']):body=body.replace('\n\n'+expression+'\n\n',expression+punctuation)
            body=re.sub(r'(?m)^[ \t]*5\.6\.[123][ \t]+([^\n]+)$',lambda m:r'\subsubsection{'+m[1]+'}',body)
            body=re.sub(r'(?m)^[ \t]*6\.4\.[12][ \t]+([^\n]+)$',lambda m:r'\subsubsection{'+m[1]+'}',body)
            # A labeled table or figure is copied verbatim, including its layout options.
            tables=original_blocks(oldbody,'table');figures=original_blocks(oldbody,'figure')
            if chapter==5 and n==7:
                for j,t in enumerate(tables,1):
                    mark=f'（表5.{j}保持原样）';assert mark in body;body=body.replace(mark,t)
                needle='将 \\(|G^{\\mathrm{replay}}|\\)'
                assert needle in body;body=body.replace(needle,figures[0]+'\n\n'+needle,1)
            elif chapter==6 and n==7:
                body=re.sub(r'(?m)^\|.*\|[ \t]*\n?','',body)
                body=re.sub(r'<text>.*?</text>',lambda m:tables[0],body,flags=re.S)
                needle='终端残差模型';assert needle in body;body=body.replace(needle,figures[0]+'\n\n'+needle,1)
            elif figures:
                body+='\n\n'+'\n\n'.join(figures)
            for a,b in [('[3]',r'\cite{pomdp}'),('[4]',r'\cite{mandi}'),('[5]',r'\cite{randomsearch}'),('[6]',r'\cite{bo}'),('[7]',r'\cite{trajectory}'),('[8,9]',r'\cite{saa,dynamic}')]:body=body.replace(a,b)
            if chapter==5 and n==2:body=body.replace('具体推导见附录E',r'具体推导见附录\ref{app:q2math}').replace(r'其中 \(t\geq a\)。','')
            if chapter==5 and n==6:body=body.replace('见附录F',r'见附录\ref{app:q2extras}')
            if chapter==6 and n==1:body=body.replace('图6.1',r'图\ref{fig:logic3}')
            if chapter==6 and n==3:body=body.replace('附录H',r'附录\ref{app:extra}')
            if chapter==6 and n==5:
                body=body.replace('Hoeffding–经验Bernstein候选规则','Hoeffding--经验Bernstein候选规则'+r'\cite{maurer2009}').replace('时间一致置信序列作概念区分','时间一致置信序列作概念区分'+r'\cite{howard2021}')
            if chapter==6 and n==6:body=body.replace('配对种子块Bootstrap估计','配对种子块Bootstrap估计'+r'\cite{bootstrap}')
            if chapter==6 and n==1:body=body.replace(r'\(w_i、d_i、C_i\)',r'$w_i,d_i,C_i$')
            body=body.replace('表5.1',r'表\ref{tab:q2main}').replace('表5.2',r'表\ref{tab:q2region}').replace('表6.1',r'表\ref{tab:q3main}')
            assert not any(w in body for w in ['保留原式','保持原样',r'\tag{',r'\[','<text>']),(chapter,n)
            parts.append(r'\subsection{'+title+'}\n'+body)
        if chapter==5:
            # The supplied prose has no replacement for 5.8. Keep its synthesis and clarify the cross-question interface.
            parts.append(r'\subsection{本问小结}'+'\n'+r'本问以预算和时延约束下的动态规划分配请求机会，通过配对回放校正行动价值差，并结合资源条件切换、在线门控及路径区域再校准，分别评价观测时机、资源消耗和剩余不确定性。主场景收益来自相同请求数下的时机调整；第三问沿用当前信息下比较行动价值的思路，另行建立任务时长与付费复核模型。')
        new='\n\n'.join(parts)+'\n';rel=f'sections/0{chapter}_problem_'+('two' if chapter==5 else 'three')+'.tex'
        # Exact block identity catches accidental formula, table and figure rewrites.
        for kind in ['equation','align','table','figure']:
            assert original_blocks(new,kind)==original_blocks(old,kind),(rel,kind)
        (P/rel).write_text(new,encoding='utf-8');out.append(rel)
    discussion=r'\section{模型评价与总体结论}'+'\n'+'\n\n'.join(r'\subsection{'+title+'}\n'+tex(q7[n]) for n,(title,_) in enumerate(subsections(read('sections/07_discussion.tex')),1))+'\n'
    (P/'sections/07_discussion.tex').write_text(discussion,encoding='utf-8')

    abstract=r'''无人超市补货作业中，手部运动变化、观测缺失与任务时长不确定性共同影响状态判断和资源决策。本文基于 EgoDemo、EgoPro 和 EgoStandard 三套操作记录，按照状态估计、主动观测与反馈调度的逻辑展开研究。

\textbf{针对问题一：}考虑到位置观测难以反映运动趋势，而匀速外推又忽略运动持续性的变化，本文选取每手第0号关键点的位置与速度构建六维状态。通过差分噪声分析与未来位移投影，引入有限速度记忆，建立固定速度衰减卡尔曼滤波模型。相较随机游走基线，验证集归一化环境宏平均距离误差由3.9223降至3.3040。进一步以 Student-t 分布刻画重尾误差，在保持预测均值与经验区域不变时，负对数似然平均降低0.7694 nats/目标。

\textbf{针对问题二：}由于观测预算与返回延迟共同限制请求收益，本文以状态后验、信息年龄及剩余资源构造近似信念状态，建立有限时域动态规划。针对近似规划的行动价值偏差，利用同一记录的配对回放校正请求与等待的价值差，并通过支持域门控限制不可靠修正。主场景下，相较经验风险动态规划，验证集与既有测试集均方误差分别降低14.90\%和6.75\%。

\textbf{针对问题三：}本文基于合法示范前缀建立条件时长分布，利用任务完成后自然返回的服务时长，通过截断似然后验更新任务族偏移，并在时间、费用及设备约束下进行共同情景滚动调度。120个新增分配种子上的加权准时率为83.984\%，比无反馈消融提高0.385个百分点；自适应情景分配在准时率基本相当时，较同反馈固定64情景方案减少51.5\%的动作—情景评价量。

最后，通过基线对比、消融和参数敏感性分析，分别检验预测、观测与调度收益，并明确区域欠覆盖、尾部回报及跨环境泛化的适用边界。'''
    abstract=abstract.replace('以 Student-t 分布','以自由度为4的 Student-t 分布')
    oldmain=read('main.tex');start=oldmain.index(r'\abstract{');end=oldmain.index(r'\keywords{',start)
    newmain=oldmain[:start]+'\\abstract{\n'+r'\begingroup\linespread{1.0}\selectfont'+'\n'+abstract+'\n'+r'\par\endgroup'+'\n}\n'+oldmain[end:]
    (P/'main.tex').write_text(newmain,encoding='utf-8')
    (REV/'精简后摘要_中文.txt').write_text(abstract,encoding='utf-8')
    intro=read('sections/01_introduction.tex');a=intro.index(r'\subsection{问题重述}');b=intro.index(r'\subsection{总体问题分析与统一研究框架}',a)
    restatement=r'''\subsection{问题重述}
围绕补货作业中的状态变化、观测缺失与资源约束，题目要求依次解决以下问题。

\paragraph{问题一：作业状态与观测可靠性建模。}
整理三套原始记录，核验时间、坐标、重复与质量标记，说明样本用途及筛选依据。自行定义手部代表点与状态变量，建立状态演化和观测可靠性模型，分析任务、环境或操作阶段的影响；设置简单可复现的基线，报告数据保留、参数不确定性及失效情形。

\paragraph{问题二：观测缺失条件下的状态预测与再观测决策。}
沿用第一问的状态定义，分析误差与不确定性随缺失时长的变化，确定可接受预测时长及请求、等待策略。在相同窗口、预算、成本和返回延迟下开展人工遮蔽回放，比较预测误差、区域覆盖与大小、观测消耗及计算开销；结合自然遮挡分析发生、持续与恢复，未返回信息不得提前使用。

\paragraph{问题三：不确定条件下的补货任务调度。}
由原始操作记录估计时长分布，在释放、前置、单设备、时间及费用约束下，为S1、S2、S3确定任务选择与顺序、预留时长、付费复核、等待和停止决策。策略仅使用已披露前缀及已返回反馈，在共同抽样与种子下比较方案，完成五组时长映射的敏感性分析，报告全部共同指标并保留逐次记录。

'''
    (P/'sections/01_introduction.tex').write_text(intro[:a]+restatement+intro[b:],encoding='utf-8')
    assumptions=read('sections/02_assumptions.tex').replace('\\begin{enumerate}\n','').replace(r'\item ','').replace('\\end{enumerate}\n','\n')
    (P/'sections/02_assumptions.tex').write_text(assumptions,encoding='utf-8')
    # Restore required descriptive evidence that previously survived only in supporting files.
    common=read('sections/13_common_evidence.tex')
    addition='原任务与语义片段仅作离线描述性分组，不作为在线输入。以验证集0.5秒预测为例，瓶装水放置与货架标签调整的归一化MDE分别为4.3074和2.5582；两组各来自一个环境，任务差异与环境差异无法分离。按原语义片段分组，“将矿泉水放到货架并整理”与“继续从塑料袋取出矿泉水瓶并放到桌面”的对应误差分别为1.6348和5.5266，说明统一参数下仍存在操作片段异质性。这些分组不是统一的动作阶段标签，也不用于按保留集重新选择模型。\n\n'
    marker='低质量原始标记合计1000帧';assert marker in common;common=common.replace(marker,addition+marker,1)
    common=common.replace('详细来源、划分、段数及跨度分位数见支撑材料。','EgoDemo、EgoPro和EgoStandard分别含26、85和75个低质量连续段，对应159、440和401条单手观测；记录跨度中位数分别为0.1333、0.0667和0.0667秒。详细划分与跨度分位数见支撑材料。')
    (P/'sections/13_common_evidence.tex').write_text(common,encoding='utf-8')
    backup=json.loads((REV/'备份清单.json').read_text(encoding='utf-8'));assert all(sha(P/p)==h for p,h in backup['protected'].items())
    for rel in changed:
        assert [m[0] for m in DISPLAY.finditer(read(rel))]==[m[0] for m in DISPLAY.finditer((P/rel).read_text(encoding='utf-8'))],rel
    record=dict(passed=True,source=str(USER),changed=changed,all_displayed_formulas_byte_identical=True,Q2_Q3_tables_and_figures_byte_identical=True,protected_files=len(backup['protected']),assumption_numbers_removed=True,abstract_chinese_characters=len(re.findall(r'[\u4e00-\u9fff]',abstract)),formula_layout_settings_unchanged=True,changes=changes)
    (REV/'逐节处理记录.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(record,ensure_ascii=False),flush=True)
if __name__=='__main__':main()
