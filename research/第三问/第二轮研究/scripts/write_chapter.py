from write_final import *
def main():
    f=load();g=f.groupby(['role','method'])[METRICS].mean();V=g.loc['validation'];T=g.loc['new_seed_audit'];c=read(RESULT/'conclusion_summary.json');selected=c['selected'];r=c['results']['new_seed_audit'];cf=read(RESULT/'counterfactual_summary.json');timing=read(RESULT/'paired_timing_summary.json');proof=ROUND/'报告/第三问_最终数学论证.md';paper=ROUND/'论文';paper.mkdir(exist_ok=True)
    rows=[];mdrows=[]
    for k in ['CP_mean64','mean64','static64','static_compute','prior64','rolling32','rolling64','old_screen64','option2','conservative2','adaptive_base']:
        test=f'{100*T.loc[k,"weighted_on_time_rate"]:.2f}' if k in T.index else '未追加'
        rows.append(f'{NAMES[k]} & {100*V.loc[k,"weighted_on_time_rate"]:.2f} & {test} & {V.loc[k,"observations"]:.2f} '+r'\\')
        mdrows.append(f'|{NAMES[k]}|{100*V.loc[k,"weighted_on_time_rate"]:.2f}|{test}|{V.loc[k,"observations"]:.2f}|')
    body=r'''\section{问题三：渐进信息下的随机滚动调度}
\subsection{问题分析与求解框架}
任务是否值得执行，不仅取决于其时长均值，还取决于它能否按时完成、是否阻塞后继任务以及执行后的设备位置。本题只在释放时提供0.2秒操作前缀，后续两级信息分别需要一次付费复核；复核与执行共享设备，必须共同服从时间和费用约束。因此，本文沿用前两问基于已返回信息进行决策的原则，先建立任务级条件时长分布，再评价当前首行动对剩余调度的影响。

模型以加权按时率为主目标，相同时依次比较完成权重、拖期与费用。首先依据官方规则约简服务预留量，随后以共同随机情景评价执行、等待和停止行动，在真实完成或释放事件后重排。额外信息只在计入购买代价后评价，不将预测方差下降直接作为调度收益。

\subsection{分级前缀的条件时长分布}
将0.2、0.6、1.0秒累计前缀的运动、质量和姿态统计量分别压缩为六维摘要$X_0,X_1,X_2$，对任务族内的$(X_0,X_1,X_2,Y)$拟合收缩联合高斯，其中$Y=\log D$，再按$D\ge1.2$截断。摘要变换和分布参数只在训练环境拟合。当前已观测部分$O$给定后，未观测部分$U$的高斯条件参数为
\begin{equation}
 m_U=\mu_U+\Sigma_{UO}\Sigma_{OO}^{-1}(x_O-\mu_O),\quad
 C_U=\Sigma_{UU}-\Sigma_{UO}\Sigma_{OO}^{-1}\Sigma_{OU}.
\end{equation}
取对数时长的参数为$m,s$，令$z=(m-\log1.2)/s$，则
\begin{equation}
 \mathbb E[D^k\mid\mathcal I]=e^{km+k^2s^2/2}\frac{\Phi(z+ks)}{\Phi(z)},\quad k=1,2.
\end{equation}
官方服务时长$p=\alpha D+\beta$满足$\mathbb E[p]=\alpha\mathbb E[D]+\beta$、$\operatorname{Var}(p)=\alpha^2\operatorname{Var}(D)$。模拟复核时，时长与未来摘要从同一条件联合分布抽取，保持信息和时长的关联。该分布是统计近似，其适用性通过概率评分与留出环境检验\cite{scoring,forecast}。

\subsection{预留变量的约简与资源约束}
设当前设备在区域$\ell$，至任务$i$的移动距离为$d_{\ell i}$。执行的服务起点为$s_i=t+d_{\ell i}+0.5$，接收条件为$s_i+b_i\le H$，费用为$2+0.1b_i+0.2d_{\ell i}$；此时不得使用隐藏的实际时长$p_i$。完成时刻为$C_i=s_i+p_i$，设备释放时刻为$s_i+\max(p_i,b_i)$。释放、前置和单设备条件同时进入可行动作集合\cite{pinedo}。

对$b_i'\ge b_i\ge0.2$，有$\max(p_i,b_i)\le\max(p_i,b_i')$，费用也不增加。若允许通过合法等待恢复原后续启动时刻，且增加等待不触发200次动作上限，则较小预留可复现原完成时刻。因此，在不额外惩罚超预留的主目标下，取$b_i=0.2$具有条件弱支配性。本文据此约简预留搜索，并独立报告超预留和预留闲置；第一轮1800条耦合轨迹核验予以保留。

\subsection{事件驱动的随机滚动与计算分配}
静态排序无法利用执行完成后暴露出的时间余量变化，因而需要随运行反馈修订计划\cite{dynamic}。在当前合法信息状态$s$，对所有可行首行动$a$生成共同情景$\omega_m$，以
\begin{equation}
 \widehat Q_M(s,a)=\frac1M\sum_{m=1}^M U(s,a,\omega_m;\pi_0)
\end{equation}
评价其后果。$\pi_0$是使用届时合法信息的固定续行规则，$U$依次包含按时权重、完成权重、负拖期和负费用。仅实施当前选出的行动，真实反馈到达后再规划。这是有限情景首行动近似，不是完整随机调度的全局解\cite{saa}。

为将计算集中到难区分的行动，所有候选先分配16个情景，按同情景行动差$D_m=U(a,\omega_m)-U(b,\omega_m)$及其经验标准误筛除明显落后的候选；其余追加到32、64。固定64与自适应方法共用根情景，实际工作量按全部动作-情景对累加。重复筛查中的普通标准误不具有已证明的时间一致覆盖，故本规则只作为经验分配方法。

\subsection{付费复核的两级前瞻与价值修正}
信息价值取决于其能改变的行动后果，而非信息量本身\cite{howard}。记$T_R$为已扣除1秒时间、1单位费用并增加一级披露的状态转移，复核净值为
\begin{equation}
 \Delta_i(s)=\mathbb E[V(T_R(s,Z_i))\mid s]-\max_{a\ne R_i}Q(s,a).
\end{equation}
免费且可忽略的信息不会降低理想最优期望值；本题复核会缩减剩余资源，净值可以为负。

新增候选以条件摘要探针寻找可能改变领先行动的任务，仅精算两个候选；随后展开至多两级的同任务购买选择。每一级用4个外层返回分支，各分支以新的16个条件情景选择后续行动，并由未参与选择的外层时长评价。第二次购买允许拒绝，外层隐藏时长不进入行动选择。该结构保留非预见性，但仍受有限分支和续行近似影响。

进一步在训练环境内构造668条合法配对标签，比较直接回归、净值残差回归和折间分歧门槛。两折环境交叉拟合分别保留一个L族环境，以保证各族均有样本。校准只使用当前风险、截止裕度、后继权重、资源和行动差等特征，不读取源身份。直接与残差形式都属线性岭模型，不以改写回归目标作为独立创新。

\subsection{实验设计与评价口径}
验证采用三场景、五种官方映射及30个官方种子，每方案450次回放。20个方案覆盖时长均值、固定与滚动续行、粒子预算、经典复核、两级期权、价值校准及自适应分配。另在90个预定验证状态中评价531条全候选复核分支，检查实际收益和筛查漏检；这些验证标签不用于重新拟合。

以验证按时率绝对差0.005确定近优集合，并优先简约、不复核的策略。随后冻结主方案与规则，再对预先指定的12个方案使用30个新任务分配种子。新种子仍来自第一轮已查看的四个测试环境，故仅补充检验任务分配变动，不称为新的环境盲测。区间通过30个种子整组重抽样计算，保留三场景和五映射的配对关系\cite{bootstrap}。

\subsection{结果分析与模型取舍}
\begin{table}[htbp]\centering\small
\caption{按时表现与付费复核对照。未追加表示该候选已在验证阶段否决。}
\begin{tabular}{lrrr}\toprule
方案 & 验证/\% & 补充评价/\% & 验证复核次数\\\midrule
@TABLE@
\bottomrule\end{tabular}\end{table}

固定64粒子滚动的验证按时率为@FIXED@\%，高于条件均值对照的@MEAN@\%；从相同首行动评价出发再固定后续顺序，仅达到@STATIC@\%，增加初始计算也未补上差距。它们后续状态和实际评价数仍不同，因此结果支持反馈重规划的价值，而非完全同计算量的单因素因果估计。

两级期权验证按时率为@OPTION@\%，保守校准为@CAL@\%，均未超过无复核基座。全候选诊断中，@POSITIVE@\%的分支实际提高按时率，边界筛查在7个状态漏掉更优候选。校准虽降低原净值估计误差，仍未胜过恒零收益预测。这说明当前预测模型和有限前瞻尚不足以可靠定价复核，其时间与费用代价不能由方差下降自动抵偿。

最终采用自适应无复核滚动。其验证与补充评价按时率分别为@VAL@\%和@TEST@\%，相对固定64粒子的补充差为@DELTA@个百分点，区间[@LO@,@HI@]个百分点。补充评价减少@WORK@\%动作-情景评价；相同公共状态、交替顺序的计时基准中，平均每次决策由@TIME0@毫秒变为@TIME1@毫秒。总策略时间另随回放路径、采样和并发负载变化，不以评价次数下降推定同比加速。

\begin{figure}[htbp]\centering
\includegraphics[width=.95\linewidth]{../figures/06_computation.pdf}
\caption{固定预算与自适应分配的计算工作量、回放耗时和最终情景数。}
\end{figure}

\subsection{稳健性、局限与结论}
五种官方时长映射、各场景名义门槛和全部共同指标均保留至逐次结果。@TRIALS@次正式新增比较、@EVENTS@个动作经独立重建，违规为零；每一时刻的可见摘要还按实际合法等级核对。预留弱支配只适用于本题目标和明确条件，不等于超预留风险消失。

训练源池仅246个区间，L族只有10个区间、两个环境。联合高斯对未来摘要与时长的关联只是近似，增加情景无法消除分布误差。当前两级树也不包括任意任务之间交替购买的信息树。所有仿真复用343个源区间，种子块区间不能覆盖未知环境分布。

因此，本文保留可核算的预留约简、合法反馈滚动与计算分配，并将无效的付费复核作为模型取舍证据。结果说明，在当前信息和资源条件下，应优先利用完成反馈调整计划，额外信息须以可兑现的净行动收益论证。
'''
    values={'TABLE':'\n'.join(rows),'FIXED':f'{100*V.loc["rolling64","weighted_on_time_rate"]:.2f}','MEAN':f'{100*V.loc["mean64","weighted_on_time_rate"]:.2f}','STATIC':f'{100*V.loc["static64","weighted_on_time_rate"]:.2f}','OPTION':f'{100*V.loc["option2","weighted_on_time_rate"]:.2f}','CAL':f'{100*V.loc["conservative2","weighted_on_time_rate"]:.2f}','POSITIVE':f'{100*cf["actual_positive_fraction"]:.1f}','VAL':f'{100*c["results"]["validation"]["selected_rate"]:.2f}','TEST':f'{100*r["selected_rate"]:.2f}','DELTA':f'{100*r["rate_difference"]:+.3f}','LO':f'{100*r["rate_lo"]:+.3f}','HI':f'{100*r["rate_hi"]:+.3f}','WORK':f'{100*r["work_reduction_fraction"]:.1f}','TIME0':f'{timing["mean"][1]["ms"]:.2f}','TIME1':f'{timing["mean"][0]["ms"]:.2f}','TRIALS':str(c['trials']),'EVENTS':str(read(RESULT/'final_integrity_audit_v2.json')['events'])}
    for key,val in values.items():body=body.replace('@'+key+'@',val)
    assert '@TABLE@' not in body
    (paper/'chapter6.tex').write_text(body,encoding='utf-8')
    # A readable Chinese mirror; the fuller logic and proofs are kept in the report files.
    markdown=body.replace('\\section{问题三：渐进信息下的随机滚动调度}','# 第六章 问题三：渐进信息下的随机滚动调度')
    import re
    markdown=re.sub(r'\\subsection\{([^}]+)\}',lambda m:'\n## '+m.group(1)+'\n',markdown)
    markdown=re.sub(r'\\begin\{table\}.*?\\end\{table\}', '|方案|验证/%|补充评价/%|验证复核次数|\n|---|---:|---:|---:|\n'+'\n'.join(mdrows),markdown,flags=re.S)
    markdown=re.sub(r'\\begin\{figure\}.*?\\end\{figure\}', '![计算工作量与耗时](../figures/06_computation.png)',markdown,flags=re.S)
    markdown=markdown.replace(r'\begin{equation}','\n$$\n').replace(r'\end{equation}','\n$$\n').replace(r'\%','%')
    markdown=re.sub(r'\\cite\{([^}]+)\}',lambda m:'〔引用：'+m.group(1)+'〕',markdown)
    (ROUND/'报告/第六章_中文终稿.md').write_text(markdown,encoding='utf-8')
    prooftext=proof.read_text(encoding='utf-8')
    prooftext=re.sub(r'^# .*\n','',prooftext,count=1)
    prooftext=re.sub(r'^## (.*)$',lambda m:r'\subsection{'+re.sub(r'^\d+\.\s*','',m.group(1))+'}',prooftext,flags=re.M)
    prooftext=re.sub(r'\$\$(.*?)\$\$',lambda m:'\n'+r'\begin{equation*}'+m.group(1)+r'\end{equation*}'+'\n',prooftext,flags=re.S)
    (paper/'数学推导附录.tex').write_text(prooftext,encoding='utf-8')
    shutil.copy2(ROOT/'论文写作准备/参考文献核验_20261121/references_core.bib',paper/'references_core.bib')
    wrapper=r'''\documentclass[UTF8,a4paper,12pt]{ctexart}
\usepackage[margin=24mm]{geometry}
\usepackage{amsmath,amssymb,booktabs,graphicx,url,pdflscape,float}
\usepackage[hidelinks]{hyperref}
\setlength{\parindent}{2em}
\setlength{\parskip}{2pt}
\emergencystretch=2em
\setcounter{section}{5}
\begin{document}
\input{chapter6.tex}
\clearpage\appendix
\section{完整比较与反事实诊断}
验证否决的组合没有追加新种子评价，图中对应位置留空。所有差值区间均为固定源池的种子块重抽样区间。
\begin{figure}[H]\centering\includegraphics[width=.98\linewidth]{../figures/05_value_calibration.pdf}\caption{原价值估计、训练环境折外校准与验证反事实之间的关系。}\end{figure}
\begin{landscape}\centering\includegraphics[width=.92\linewidth,height=.88\textheight,keepaspectratio]{../figures/02_paired_policy_effects.pdf}\end{landscape}
\clearpage\section{数学推导与适用条件}
\begingroup\small\setlength{\parskip}{0pt}
\input{数学推导附录.tex}
\endgroup
\clearpage\small
\bibliographystyle{plain}
\bibliography{references_core}
\end{document}
'''
    (paper/'第三问_中文章节预览.tex').write_text(wrapper,encoding='utf-8')
    print('CHAPTER SOURCES WRITTEN',flush=True)
if __name__=='__main__':main()
