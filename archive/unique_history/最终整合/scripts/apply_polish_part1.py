from pathlib import Path
import re,json,shutil,hashlib
ROOT=Path(__file__).resolve().parents[2];BASE=ROOT/'最终整合';PAPER=BASE/'论文';REV=BASE/'修订记录/第一轮文字打磨';REV.mkdir(parents=True,exist_ok=True)
USER=Path('C:/Users/34712/Desktop/总稿改动第一部分.txt')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def cut(s,a,b):return s.split(a,1)[1].split(b,1)[0].strip()
def tex(s):
    s=s.replace('\u200b','').replace('\ufeff','').strip()
    s=re.sub(r'^#{1,6}\s*4\.3[^\n]*\n?','',s,flags=re.M)
    s=re.sub(r'^####\s*4\.4\.[12]\s*(.+)$',lambda m:'@@SUB'+('1' if '局限' in m[1] else '2')+'@@',s,flags=re.M)
    parts=re.split(r'(\\\[.*?\\\]|\\\(.*?\\\))',s,flags=re.S)
    for i,p in enumerate(parts):
        if i%2:continue
        p=p.replace('%',r'\%').replace('&',r'\&').replace('_',r'\_')
        p=re.sub(r'\*\*(.+?)\*\*',lambda m:r'\textbf{'+m[1]+'}',p,flags=re.S)
        parts[i]=p
    s=''.join(parts)
    s=s.replace('@@SUB1@@',r'\subsubsection{从匀速外推的局限到速度衰减}').replace('@@SUB2@@',r'\subsubsection{精确离散化与递推融合}')
    return s
def main():
    affected=['main.tex','sections/01_introduction.tex','sections/02_assumptions.tex','sections/04_problem_one.tex']
    if not (REV/'备份清单.json').exists():
        for rel in affected:
            p=REV/'修改前'/rel;p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(PAPER/rel,p)
        shutil.copy2(PAPER/'中文版总稿.pdf',REV/'修改前_中文版总稿.pdf');shutil.copy2(BASE/'数维杯C题_Overleaf中文版总稿.zip',REV/'修改前_Overleaf源码.zip')
        protected=[p for p in PAPER.rglob('*') if p.is_file() and p.suffix in ['.tex','.bib','.cls','.cfg','.pdf','.svg'] and str(p.relative_to(PAPER)).replace('\\','/') not in affected and 'build' not in p.parts and p.name!='中文版总稿.pdf']
        (REV/'备份清单.json').write_text(json.dumps(dict(changed_before={r:sha(PAPER/r) for r in affected},protected={p.relative_to(PAPER).as_posix():sha(p) for p in protected}),ensure_ascii=False,indent=2),encoding='utf-8')
    shutil.copy2(USER,REV/'收到的文字稿_原样.txt');s=USER.read_text(encoding='utf-8-sig').replace('\u200b','');changes=[]
    def fix(text,old,new,why,section):
        assert old in text,(section,old);changes.append(dict(section=section,original=old,revised=new,reason=why));return text.replace(old,new)
    abstract=cut(s,'第一部分（摘要）：','**关键词：**')
    abstract=abstract.replace('**针对问题一：',r'\textbf{针对问题一：}')
    abstract=fix(abstract,'本文选取左右手第0号关键点的位置与速度构建六维状态空间','本文分别选取左右手第0号关键点的位置与速度，构建每手六维状态空间','左右手分别六维，合起来不是六维','摘要')
    abstract=fix(abstract,'并利用自然反馈显著降低了调度开销','并利用自然反馈改善了平均准时表现，自适应情景分配则减少了动作—情景评价量','反馈改善准时收益；51.5%计算量收益来自自适应对固定64情景的消融，不能归因于反馈或泛指运行时间','摘要')
    abstract=fix(abstract,'有效提升了状态估计精度与主动观测决策效率','改善了状态预测及主场景下的观测时机选择','同预算主场景请求次数仍为2，结果不等同节约次数或普遍降低求解时间','摘要')
    abstract=abstract.replace('使得为后续研究提供了改进方向','为后续研究提供了改进方向')
    abstract=tex(abstract)
    keywords=cut(s,'**关键词：**','第二部分（背景和问题重述）').strip()
    before=(REV/'修改前/main.tex').read_text(encoding='utf-8');a=before.index('\\abstract{');b=before.index('\\keywords{',a);end=before.index('\n',b)
    newmain=before[:a]+'\\abstract{\n'+r'\begingroup\linespread{1.0}\selectfont'+'\n'+abstract+'\n'+r'\par\endgroup'+'\n}\n\\keywords{'+keywords+'}'+before[end:]
    newmain=newmain.replace(r'\raggedbottom\emergencystretch=2em',r'\linespread{1.2}'+'\n'+r'\raggedbottom\emergencystretch=2em')
    newmain=newmain.replace(r'\linespread{1.2}',r'\linespread{1.2}'+'\n'+r'\AtBeginEnvironment{thebibliography}{\linespread{1.05}\selectfont}',1)
    (PAPER/'main.tex').write_text(newmain,encoding='utf-8')
    bg=cut(s,'背景：','重述部分：');rest=cut(s,'重述部分：','第三部分： 总体问题分析与统一研究框架').replace('。、','。')
    general=cut(s,'第三部分： 总体问题分析与统一研究框架','第二章：模型假设与实验约定').replace('其实三问','三问')
    oldintro=(REV/'修改前/sections/01_introduction.tex').read_text(encoding='utf-8');figure=re.search(r'\\begin\{figure\}.*?\\end\{figure\}',oldintro,re.S)[0]
    rest=tex(rest)
    for heading in ['问题一：作业状态与观测可靠性建模。','问题二：观测缺失条件下的状态预测与再观测决策。','问题三：不确定条件下的补货任务调度。']:rest=rest.replace(heading,'\\paragraph{'+heading+'}')
    general=tex(general);general=general.replace(r'\textbf{状态信息的衔接。}',figure+'\n\n'+r'\textbf{状态信息的衔接。}')
    intro=r'\section{问题背景、重述与总体分析}'+'\n'+r'\subsection{问题背景}'+'\n'+tex(bg)+r'\cite{problem}。'+'\n\n'+r'\subsection{问题重述}'+'\n'+rest+'\n\n'+r'\subsection{总体问题分析与统一研究框架}'+'\n'+general+'\n'
    intro=intro.replace('。\\cite{problem}。',r'\cite{problem}。');(PAPER/'sections/01_introduction.tex').write_text(intro,encoding='utf-8')
    assumptions=cut(s,'第二章：模型假设与实验约定','第四章：第一问');items=re.split(r'(?m)^\d\.\s*',assumptions)[1:];assert len(items)==6
    items[0]=fix(items[0],'其余样本仅用于观测质量或恢复情况分析。','其余样本用于观测质量或恢复情况分析，其中按时返回且坐标有限的观测仍可用于主滤波更新。','低质量不作误差真值，但主滤波仍使用已返回有限坐标，避免与4.2冲突','假设1')
    items[2]=fix(items[2],'未来坐标、片段终点及隐藏源身份仅用于离线评价，不参与在线策略计算。','训练期的未来坐标、片段终点及源身份可用于离线构造目标与分组；保留集中的这些信息仅用于评价，未披露的信息不参与在线策略计算。','与4.2保持一致，区分离线训练目标和在线可用信息','假设3')
    tail=items[-1].split('各模型采用的',1);items[-1]=tail[0].strip();ending='各模型采用的'+tail[1]
    out=r'\section{模型假设与实验约定}'+'\n'+r'\begin{enumerate}'+'\n'+'\n\n'.join(r'\item '+tex(t.strip()) for t in items)+'\n'+r'\end{enumerate}'+'\n'+tex(ending)+'\n';(PAPER/'sections/02_assumptions.tex').write_text(out,encoding='utf-8')
    q=s.split('第四章：第一问',1)[1];pieces=re.split(r'(?m)^[ \t]*4\.([1-9])(?:[ \t]+[^\n]*)?[ \t]*$',q);chunks={int(pieces[i]):pieces[i+1].strip() for i in range(1,len(pieces),2)};assert sorted(chunks)==list(range(1,10))
    chunks[2]=fix(chunks[2],'由于原始时间戳以整数纳秒记录，我们选择先减去各记录自身的时间原点，再换算为秒。','对于以整数纳秒记录的时间戳，我们先减去各记录自身的时间原点，再换算为秒；EgoDemo原生的秒时间则直接保留。','预处理代码对EgoDemo保留原生秒，不能笼统声称所有来源都是纳秒','4.2')
    chunks[2]=fix(chunks[2],'各来源的归一化尺度仅由拟合部分确定，并在校准、验证和测试阶段保持固定。模型输出在评分前按照预先锁定的来源尺度比例进行线性换算。','模型拟合用的来源尺度仅由相应拟合部分确定，共同评分用的尺度沿用早期在官方训练部分锁定的约定。模型输出在评分前按照拟合尺度与评价尺度的比例进行线性换算。','区分拟合尺度与固定评价尺度，与原程序两种尺度一致','4.2')
    chunks[2]=fix(chunks[2],'未来语义终点、坐标及其派生量只用于离线评价，不参与模型拟合和在线预测。','未来语义终点、坐标及其派生量不作为当前预测的输入。训练期的未来记录可用于离线构造拟合与校准目标，保留集中的未来记录仅用于评价。','监督拟合可以使用训练未来标签；禁止的是作为在线输入或将保留集用于拟合','4.2')
    chunks[3]=chunks[3].replace('系统能够直接获取位置，却不能直接测量速度','系统能够直接获取含噪位置观测，却不能直接测量速度')
    chunks[3]=fix(chunks[3],'在连续且无噪声的观测条件下，速度可以由相邻位置的变化率确定','在位置可微且连续无噪声观测的理想条件下，速度可以由位置对时间的导数确定','离散两帧差商是平均变化率，不在一般加速运动下等于瞬时速度','4.3')
    chunks[4]=chunks[4].replace('该统计量反映未来位移沿当前运动方向的投影贡献','在分母非零时，该统计量反映未来位移沿当前运动方向的投影贡献').replace('[2]',r'\cite{kalman}')
    chunks[4]=chunks[4].replace(r'\(0.1、0.2、0.5、1、2\)',r'\(0.1,0.2,0.5,1,2\)')
    chunks[4]=chunks[4].replace(r'\(0.094、0.156、0.265、0.264、0.154\)',r'\(0.094,0.156,0.265,0.264,0.154\)')
    chunks[4]=chunks[4].replace('记\n\n',r'当 \(\gamma>0\) 时，记'+'\n\n',1)
    chunks[5]=fix(chunks[5],'精确率—召回率曲线下面积（PR-AUC）','平均精确率（AP，用于概括精确率—召回率表现）','原实现为average_precision_score，AP不等同一般梯形积分PR-AUC','4.5')
    chunks[7]=fix(chunks[7],'最终模型依据交叉验证结果预先确定，验证集用于检验模型选择结果，测试集仅用于最终评价，不因测试集上个别指标的偶然改善而重新挑选方案。','复杂候选先依据交叉验证结果预选，再由验证集进行验收，不因既有测试集上个别指标的偶然改善而重新挑选方案。既有测试集已在前期研究中使用，本阶段的冻结后复评不视为新的独立确认。','保留真实的既有测试重复使用状态，避免读者误认为全新盲测','4.7')
    chunks[7]=fix(chunks[7],r'本文以0.2、0.5和1秒三个预测时距下的来源尺度归一化平均距离误差（MDE）作为主要评价指标 \(J\)，并按环境进行宏平均。',r'本文分别计算0.2、0.5和1秒预测时距下的来源尺度归一化平均距离误差（MDE），进行环境宏平均后，再对三个时距等权平均，得到主要评价指标 \(J\)。','明确J对环境和三个时距的汇总方式','4.7')
    chunks[8]=chunks[8].replace('Demo 中则未观察到正例','Demo 的验证配对中则未观察到正例').replace(r'协方差 \(P_3\)',r'协方差候选P3')
    chunks[8]=fix(chunks[8],r'最终保留固定速度衰减KF、Student-\(t_4\) 预测密度及分时距经验预测区域，并将',r'最终保留固定速度衰减KF、Student-\(t_4\) 预测密度及分时距经验预测区域，将这一组合记为P0，并将','在4.9使用P0名称前先定义，不改变模型','4.8')
    chunks[9]=fix(chunks[9],'真实位置落入对应预测区域','合格参考记录的位置落入对应预测区域','当前覆盖对象是含噪参考记录，不是独立物理真值','4.9')
    chunks[9]=chunks[9].replace(r'\(\gamma=3、4、5\)',r'\(\gamma\in\{3,4,5\}\)')
    chunks[9]=chunks[9].replace(r'\(Q/R\)',r'\(Q\)、\(R\)')
    original=(REV/'修改前/sections/04_problem_one.tex').read_text(encoding='utf-8')
    def equation(label):
        for m in re.finditer(r'\\begin\{equation\}(.*?)\\end\{equation\}',original,re.S):
            if '\\label{'+label+'}' in m[0]:return m[0]
        raise ValueError(label)
    kf=re.search(r'\\begin\{align\}\s*\\hat x_k.*?\\end\{align\}',original,re.S)[0]
    F=r'\begin{equation}F(h)=\begin{bmatrix}I_3&a_hI_3\\0&E_hI_3\end{bmatrix}.\label{eq:F}\end{equation}'
    Q=r'\begin{equation}Q_d(h)=q_d\begin{bmatrix}(h-2a_h+b_h)/\gamma^2&(a_h-b_h)/\gamma\\(a_h-b_h)/\gamma&b_h\end{bmatrix}\otimes I_3.\label{eq:Q}\end{equation}'
    quality=r'\begin{equation}\hat\theta_{d,b}=\frac{N_{d,b,1}+1}{N_{d,b}+2}.\label{eq:quality}\end{equation}'
    restore={'（保留公式4.2）':equation('eq:memory'),'（保留公式4.3）':equation('eq:sde'),'（保留公式4.4）':F,'（保留公式4.5）':Q,'（保留公式4.6—4.9）':kf,'（保留公式4.10）':quality,'（保留公式4.11）':equation('eq:recordvar')}
    titles={1:'问题分析与求解思路',2:'数据预处理与有效样本构建',3:'操作状态变量的构建与选择',4:'基于有限运动记忆的状态演化模型',5:'观测质量的短时风险估计',6:'多时距预测分布与不确定性校准',7:'参数求解与共同实验设计',8:'实验结果与模型选择',9:'稳健性、失效分析与本问小结'}
    outputs=[]
    for n,body in chunks.items():
        if n==3:body=re.sub(r'^##[^\n]+\n','',body)
        body=tex(body)
        for marker,formula in restore.items():body=body.replace(marker,formula)
        for num,label in [('4.1','eq:observation'),('4.12','eq:region'),('4.13','eq:pathbound')]:
            pattern=r'\\\[\s*((?:(?!\\\]).)*?)\\tag\{'+re.escape(num)+r'\}\s*\\\]'
            body=re.sub(pattern,lambda m:r'\begin{equation}'+m[1].strip()+r'\label{'+label+r'}\end{equation}',body,flags=re.S)
        body=body.replace('表4.1',r'表\ref{tab:means}')
        if n==8:
            fig=re.search(r'\\begin\{figure\}.*?\\end\{figure\}',original,re.S)[0];body=r'\input{tables/mean_models}'+'\n'+body;body=body.replace('在预测分布方面，',fig+'\n\n在预测分布方面，',1)
        outputs.append(r'\subsection{'+titles[n]+'}\n'+body)
    q1=r'\section{问题一：作业状态与观测可靠性建模}\label{sec:q1}'+'\n'+'\n\n'.join(outputs)+'\n'
    assert '保留公式' not in q1 and r'\tag{' not in q1
    (PAPER/'sections/04_problem_one.tex').write_text(q1,encoding='utf-8')
    backup=json.loads((REV/'备份清单.json').read_text(encoding='utf-8'));assert all(sha(PAPER/p)==h for p,h in backup['protected'].items())
    (REV/'必要修订逐条记录.json').write_text(json.dumps(changes,ensure_ascii=False,indent=2),encoding='utf-8')
    report=dict(passed=True,replaced=['摘要与关键词','1.1','1.2','1.3','第二章','4.1--4.9'],notation_chapter_preserved=True,Q2_Q3_body_and_all_appendices_preserved=True,protected_files=len(backup['protected']),restored_numbered_equations='4.1--4.13',formatting=dict(body_font_pt=12,body_line_spread=1.2,abstract_line_spread=1.0,bibliography_line_spread=1.05,prose_shortened_for_pagination=False),source='收到的文字稿_原样.txt',changes=changes)
    (REV/'逐节审核记录.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print('PART 1 APPLIED',len(changes),'necessary factual corrections',flush=True)
if __name__=='__main__':main()
