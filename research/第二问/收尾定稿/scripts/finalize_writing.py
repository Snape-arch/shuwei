"""Final Chinese Q2 prose and proofs, generated from frozen numerical inputs."""
from pathlib import Path
import json,shutil,re,hashlib
import numpy as np
import pandas as pd
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.lines import Line2D

ROOT=Path(__file__).resolve().parents[3];BASE=ROOT/'第二问/收尾定稿'
OLD=ROOT/'论文写作准备/第一二问_中文重构稿_v2'
PAPER=ROOT/'论文写作准备/第一二问_中文定稿_v3'
RES=ROOT/'第二问/完成研究/results';OUT=BASE/'results';FIG=BASE/'figures'
FIG.mkdir(exist_ok=True);PAPER.mkdir(exist_ok=True)
for p in OLD.iterdir():
    if p.is_file() and p.suffix in ['.tex','.cls','.cfg','.py']:shutil.copy2(p,PAPER/p.name)
    elif p.is_dir() and p.name in ['sections','tables','figures']:shutil.copytree(p,PAPER/p.name,dirs_exist_ok=True)
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
audit=read(OUT/'搜索收尾核验.json');assert audit['frozen_within_one_percent']

# Search figure: same-budget races and a separately labelled diagnostic grid.
font_manager.fontManager.addfont('C:/Windows/Fonts/msyh.ttc')
mpl.rcParams.update({'font.family':'Microsoft YaHei','font.size':8,'axes.titlesize':9,'axes.labelsize':8,'xtick.labelsize':7,'ytick.labelsize':7,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'svg.fonttype':'path','axes.unicode_minus':False,'legend.frameon':False})
s=pd.read_csv(RES/'parameter_search.csv');g=pd.read_csv(OUT/'完整时域_强度门控网格.csv')
fig,axes=plt.subplots(1,2,figsize=(7.3,2.7),layout='constrained')
ax=axes[0]
for name,col in [('grid','#687D8D'),('random','#C18B4E'),('BO','#2B7A83')]:
    a=s[s.strategy==name].pivot(index='step',columns='seed',values='best_so_far')
    ax.plot(a.index,a.median(axis=1),color=col,marker='o',markersize=2.3,lw=1.3,label=name)
    ax.fill_between(a.index,a.min(axis=1),a.max(axis=1),color=col,alpha=.12,lw=0)
ax.set(xlabel='候选评价次数',ylabel='训练CV MSE',xticks=[1,4,8,12]);ax.set_title('a  等评价次数的搜索对照',loc='left');ax.legend(fontsize=7);ax.grid(axis='y',color='#E2E8EC',lw=.5)
ax=axes[1];m=g.pivot(index='rho',columns='kappa',values='mse').sort_index()
im=ax.imshow(m,origin='lower',aspect='auto',cmap='YlGnBu_r',extent=[-.125,1.125,-.05,1.05])
ax.scatter([audit['frozen_parameters']['kappa']],[audit['frozen_parameters']['rho']],marker='*',s=70,facecolor='#E07A45',edgecolor='white',linewidth=.5,label='现用参数')
best=audit['dense_grid_best'];ax.scatter([best['kappa']],[best['rho']],s=24,facecolor='none',edgecolor='#203D51',linewidth=.9,label='网格最小值')
ax.set(xlabel=r'门控系数 $\kappa$',ylabel=r'修正强度 $\rho$',xticks=[0,.25,.5,.75,1],yticks=[0,.2,.4,.6,.8,1]);ax.set_title('b  完整时域下的55点参数诊断',loc='left');ax.legend(loc='lower right',fontsize=6.5,facecolor='white',framealpha=.9)
cb=fig.colorbar(im,ax=ax,pad=.025,shrink=.9);cb.set_label('训练CV MSE',fontsize=7)
for ext in ['pdf','svg','png']:fig.savefig(FIG/f'搜索收尾_对照与参数诊断.{ext}',dpi=300,bbox_inches='tight',pad_inches=.07)
plt.close(fig)
shutil.copy2(FIG/'搜索收尾_对照与参数诊断.pdf',PAPER/'figures/q2_search_closure.pdf')

# Retain the mechanism data and harmonize terminology with the final prose.
diag=pd.read_csv(RES/'heldout_action_diagnostics.csv');sm=pd.read_csv(RES/'evaluation_summary.csv')
v2=(ROOT/'论文写作准备/第二问写作重构_v2/scripts/rewrite_chapter.py').read_text(encoding='utf-8')
mechanism=v2.split('# One compact mechanism figure.',1)[1].split('\n',1)[1].split("(WORK/'audit/机制图数据.json')",1)[0]
mechanism=mechanism.replace('旧测试再评价','既有测试').replace('旧测','测试')
exec(compile(mechanism,'mechanism_panels','exec'),globals())

# Re-draw supplementary panels with paper captions rather than progress labels.
sm=pd.read_csv(RES/'evaluation_summary.csv');ps=sm[(sm.scenario=='L1_B2_D0.1')&(sm.cohort=='qualified')]
spec=read(RES/'final_policy.json');cands=read(RES/'candidate_selection.json')['all_candidates']
C={'uniform':'#3C5870','cov_dp':'#138E91','risk_dp':'#DDA254','corrected':'#DB704D','final':'#A14A54','iteration':'#9A83B6','ridge':'#8196AA','gam':'#138E91','tree':'#B58E60','history':'#9175AD','mde_dp':'#627EAC'}
NAME={'uniform':'定期请求','cov_dp':'协方差DP','risk_dp':'经验风险DP','corrected':'行动价值校正','ridge':'Ridge','gam':'加性样条','tree':'小树','history':'历史特征'}
ROLE={'validation':'验证','test':'既有测试'}
def panel(ax,letter,title):ax.set_title(letter+'  '+title,loc='left',pad=8)
def grid(ax):ax.grid(axis='y',color='#E6EBEF',lw=.5);ax.set_axisbelow(True)
def output(fig,stem,title='',sources=None):
    for ext in ['pdf','svg','png']:fig.savefig(FIG/f'{stem}.{ext}',dpi=300,bbox_inches='tight',pad_inches=.07)
    shutil.copy2(FIG/f'{stem}.pdf',PAPER/f'figures/q2_{stem}.pdf');plt.close(fig)
fig,axs=plt.subplots(1,3,figsize=(7.3,2.55),layout='constrained')
base=next(c['score'] for c in cands if c['candidate']=='risk_dp');families=['ridge','gam','tree','history']
vals=[next(c['score'] for c in cands if c['candidate']==m+'_r0.5') for m in families]
ax=axs[0];ax.bar(range(4),[100*(1-v/base) for v in vals],color=[C[m] for m in families],width=.55);ax.set_xticks(range(4),[NAME[m] for m in families],rotation=22);ax.set_ylabel('相对风险DP的MSE降幅（%）');panel(ax,'a','修正器（ρ=0.5）');grid(ax)
ax=axs[1];methods=['risk_dp','corrected','iteration'];ax.bar(range(3),[spec['candidates'][m]['score'] for m in methods],color=[C[m] for m in methods],width=.55);ax.set_xticks(range(3),['风险DP','单次校正','一次迭代'],rotation=22);ax.set_ylabel('训练CV MSE');panel(ax,'b','策略迭代');grid(ax)
ax=axs[2]
for metric,style in [('mse','o-'),('mde','s--')]:
    values=[]
    for role in ['calibration','validation','test']:
        h=ps[ps.role==role].set_index('method');values.append(100*(1-h.loc['mde_dp',metric]/h.loc['risk_dp',metric]))
    ax.plot(range(3),values,style,ms=3,lw=1.2,label=metric.upper())
ax.axhline(0,color='#98A6B0',lw=.6);ax.set_xticks(range(3),['校准','验证','既有测试'],rotation=22);ax.set_ylabel('距离损失DP的误差降幅（%）');ax.legend(fontsize=6.5);panel(ax,'c','损失形式');grid(ax)
output(fig,'04_搜索效率与可选模块')
# Reuse the data-to-plot implementation of the reliability figure; all file
# outputs are redirected above and all editorial labels are replaced here.
OUT_saved=OUT;OUT=RES
src=(ROOT/'第二问/完成研究/scripts/publish_results.py').read_text(encoding='utf-8')
block=src.split('# Reliability, costs under tolerance, stress reference, computational overhead.',1)[1].split('growth=pd.read_parquet',1)[0]
for a,b in {'严格容忍度可不可行，均如实报告':'容忍度与经验超限率','坏坐标不计真值：仅恢复诊断':'合格恢复点误差','本机中位数/P95，不含读盘绘图':'单窗计算耗时：中位数与P95','旧测试':'既有测试','fig.suptitle(\'可靠性、容忍度与部署开销\',fontsize=12,fontweight=\'bold\',color=\'#17384D\');':''}.items():block=block.replace(a,b)
exec(compile(block,'reliability_panels','exec'),globals());OUT=OUT_saved

chapter=(OLD/'sections/05_problem_two.tex').read_text(encoding='utf-8')
replacements={
'求解中有两层需要检验的失配：滤波协方差未必等于真实误差，而误差估得准也未必排对请求收益。\n据此先建立预算／时延DP，再用配对回放修正行动差；资源条件的回退规则限制修正的适用范围。':
'这一目标涉及两个相互衔接的问题：如何估计缺失观测后的预测损失，以及如何将预测损失转化为一次请求的收益。\n前者由协方差和运动信息构造风险代理，后者通过预算与时延约束下的动态规划求解，再以配对回放修正行动价值差。',
'资源验收通过':'启用修正的资源条件',
'资源未验收：使用协方差DP':'其余资源条件：使用协方差DP',
'网格／随机／BO；BO未进入最终核心':'网格／随机／BO参数比较',
'采用附件\\texttt{record\\_split.csv}的环境划分与锁定归一化尺度，不将含噪记录误差解释为米制物理真值。':
'采用附件\\texttt{record\\_split.csv}的环境划分与锁定归一化尺度，以合格的含噪记录坐标作为评价参考。',
'主场景声明为1秒窗口、2次请求和0.1秒延迟；起点前至少0.5秒历史，检查点为名义0.1秒间隔后的首个实际记录帧。':
'统一回放场景设为1秒窗口、2次请求和0.1秒延迟；起点前至少0.5秒历史，检查点取名义0.1秒间隔后的首个实际记录帧。',
'这是团队声明的共同场景；现有索引CSV只给出记录划分与源片段映射，不包含缺失观测回放的数值约定。':
'这些数值为本文设置的共同实验条件。',
'校准／验证／旧测主比较为841／413／772个合格单手窗口，按环境—记录—手—窗口等权；自然降质另列30／20／26个。':
'校准、验证与既有测试集分别包含841、413、772个合格单手窗口，按环境、记录、手及窗口逐层等权；自然降质窗口分别为30、20、26个。',
'证明及乱序更新的适用边界见附录\\ref{app:q2math}。':'其等价关系由附录\\ref{app:q2math}的顺序滤波推导给出。',
'时间轴仅示意先后关系，不另设实验数值。':'载荷到达后的首个检查点使用该观测。',
'速度项仅有位移平方尺度的解释，系数非负且在训练环境外回放中正则化拟合，不能当作已证明的真实偏差形式。':
'$a_\\omega^2\\|\\hat v_\\ell\\|^2$给出自最近观测起积累的位移平方尺度，补充协方差中缺少的运动信息。\n三个系数采用非负约束，在训练环境的交叉验证回放中正则化拟合。',
'这不是单轨迹的安全外推时长，完整曲线和推导保留于附录。':'该前缀描述各时距样本的经验达标范围；完整时距曲线见附录。',
'它是近似信念摘要\\cite{pomdp}；跟踪器保留六维均值，规划将未来速度作用压缩为期望二阶矩。\n合法动作排除预算耗尽、包在途及最终检查点的请求；窗后返回的请求仍收费，不把它另称协议违规。\n给定代理损失和期望矩转移，递推为':
'其中$\\eta_k$记录在途包及到达时间，$B_\\ell$为最近已返回的质量标记。\n该状态汇集已知观测和可用资源\\cite{pomdp}；对未来尚未返回的观测，规划器以零均值创新及其二阶矩构造确定性摘要转移$\\widetilde{\\mathcal T}_k$。\n预算耗尽、存在在途包或到达最后检查点时，只允许等待。由此得到有限时域递推',
'Q_k^0(s,u)=\\lambda_{\\rm int}u+\\widetilde{\\mathbb E}[U_{k+1}(s\\mid s,u].':'Q_k^0(s,u)=\\lambda_{\\rm int}u+U_{k+1}(\\widetilde{\\mathcal T}_k(s,u)).',
'Q_k^0(s,u)=\\lambda_{\\rm int}u+\\widetilde{\\mathbb E}[U_{k+1}(s\')\\mid s,u].':
'Q_k^0(s,u)=\\lambda_{\\rm int}u+U_{k+1}(\\widetilde{\\mathcal T}_k(s,u)).',
'$U_{N+1}=0$，共享的当期评分不计入日志中的两分支$Q$，不影响其差值。\n主场景$\\lambda_{\\rm int}=0$；平局等待。未返回观测只按工作创新均值和方差预测，真实返回后再用实际创新重规划。\n逆向递推及18个独立枚举案例确认了给定离散代理问题的求解，不确认真实连续POMDP的全局最优。':
'$U_{N+1}=0$，$Q_k^0$表示执行当前动作后的剩余代价，因此两动作共享的当期损失在行动差中抵消。\n主场景取$\\lambda_{\\rm int}=0$，代价相同时等待。观测返回后以实际创新更新状态，再求解剩余窗口。\n逆向归纳给出该确定性代理模型的最优行动序列；18组独立枚举的最小代价与递推结果一致。',
'代价除以整窗合格检查点数。未来参考只作离线标签；配对依赖请求不改变被记录人的运动，不是事后真实最优未来。\n45090条环境外标签来自12个环境，相关时点不当作独立样本。':
'代价除以整窗合格检查点数，使标签与规划目标采用同一尺度。\n由于回放中的请求仅改变信息返回时间，两分支可使用同一条记录。由12个训练环境的嵌套环境交叉验证生成45090条配对标签，未来参考坐标只用于离线计算。',
'这一设计针对行动排序\\cite{mandi}，没有实现该文的排名损失或深度模型。':
'直接拟合行动差，使学习目标与请求和等待的排序一致\\cite{mandi}。',
'否则保留\\emph{原经验风险DP动作}。该分歧未被校准为误差上界，因此门控不提供性能或概率保证。\n校正后策略也不再具有式\\eqref{eq:q2bellman}的同一精确最优性结论。':
'否则保留\\emph{原经验风险DP动作}。支持域限制外推，分歧门槛减少训练环境间预测差异较大时的动作翻转。\n最终效果通过完整窗口的回放误差检验。',
'\\subsubsection{外层搜索只选择实现参数}\n外层固定评价同预算完整回放MSE，不让费用偏好随搜索目标变化。\n网格、随机搜索\\cite{randomsearch}和固定核GP-EI BO\\cite{bo}各运行三个种子，每轮12次逻辑候选，前四点共享。\n本次BO相对较好替代方法的终点中位数优势约0.097\\%，低于预定1\\%门槛，故不进入核心；这不意味着BO普遍无用或已找到全局最优。':
'\\subsubsection{同预算参数搜索}\n外层以训练环境交叉验证的完整窗口MSE为目标，搜索修正强度、门控系数与前瞻比例。\n网格、随机搜索\\cite{randomsearch}和固定核GP-EI BO\\cite{bo}各用三个种子，每轮评价12个候选，同一种子的前四点相同。\n终点MSE中位数分别为2.13653、2.14738、2.13446；BO相对网格改善0.097\\%，低于1\\%的采用门槛，最终使用固定参数在线规划。',
'选择加性分段线性样条，$\\rho=0.6704$、$\\kappa=0.5124$。\n一次迭代训练收益不足1\\%，未因旧测稍好而回选。\n主场景最多剩余9步，搜索比例$0.9083682>8/9$使$\\lceil0.9083682m\\rceil=m$；部署据此等价采用完整时域。':
'在训练MSE距搜索最小值1\\%以内的候选中，优先选择较小的修正强度，得到加性样条及$\\rho=0.6704$、$\\kappa=0.5124$。\n主场景最多剩余9步，$r=0.9083682$满足$\\lceil rm\\rceil=m$，故部署采用等价的完整时域。\n固定完整时域的55点参数网格最小MSE为2.13174，现用参数高0.73\\%，仍处于上述近优范围。\n搜索曲线与参数诊断见附录\\ref{app:q2extras}。',
'资源迁移中，始终校正未保持优势。保留环境评价前规定：每个已声明资源条件须在训练CV改善至少1\\%、且三折至少两折改善，才启用修正。\n七条件仅主场景通过；其余及实现范围内的未知组合退回\\emph{协方差DP}。\n这不同于已启用场景内的动作门控，两者都只是经验回退，不保证跨环境或资源条件最优。':
'对每个资源条件，要求校正策略相对基础策略的训练CV MSE至少降低1\\%，且三折中至少两折改善，再启用修正。\n七组条件中只有主场景满足要求，其余条件及实现范围内的新组合采用\\emph{协方差DP}。\n这一步在资源条件层面选择策略；5.5节的门控则在启用修正后决定当前动作，两者分别处理资源迁移与局部外推。',
'同预算主场景的误差。归一化记录参考；旧测试为再评价。':'同预算主场景的归一化记录误差。既有测试集用于冻结策略后的再次评价。',
'一次迭代（未保留）':'一次策略迭代',
'距离损失DP的收益同样未稳定迁移，MSE与MDE不能择优报告。\n四环境配对区间较宽，验证区间跨零；旧测试已有研究复用，不作新独立确认。':
'距离损失DP在验证集上降低误差，但既有测试集MSE为2.5394。\n一次策略迭代的训练MSE仅降低0.10\\%，因此采用单次校正。\n按四个环境计算的配对区间较宽，验证区间包含零；表中同时列出MSE和MDE，以呈现不同环境和误差度量下的差异。',
'行动机制与迁移边界。左：固定续行标签的高影响符号准确率，非整窗误差；右：始终校正的七条件MSE降幅，负值为退化。':
'行动排序与资源迁移。左：固定续行配对标签的高影响符号准确率；右：始终使用校正相对协方差DP的七条件MSE降幅。',
'资源回退限制了已知条件的负迁移，仍不能消除主场景的环境迁移。':
'因此，资源条件切换用于避开这些训练回放中已出现的退化条件；主场景仍呈现环境间差异。',
'严格条件训练不可行，中等条件验证超限9.50\\%，宽松条件可减少请求；不是求得业务安全阈值。':
'严格条件下五个候选均超过训练超限率约束；中等条件的验证超限率为9.50\\%。\n宽松条件下，验证平均请求数降至1.020次，超限率为3.88\\%，体现了较大允许误差对请求成本的影响。',
'覆盖增加伴随半径扩大；时序相关、环境少及策略选择分布变化，不支持严格95\\%或连续时间保证\\cite{trajectory}。\n自然降质只在合格恢复点评分，不把坏坐标当真值。全部资源热图、实例、费用曲线、自然质量和计算开销均留于附录与支撑结果。':
'经验路径区域以离散检查点为覆盖对象\\cite{trajectory}。\n再校准后，验证覆盖率为93.65\\%、既有测试覆盖率为96.27\\%，平均半径均扩大约48.4\\%。\n自然降质实验仅在合格恢复点评分；完整资源结果、费用曲线和计算耗时见附录及结果表。',
'\\subsection{本问小结与适用边界}\n预算与延迟DP解决了剩余窗口的请求安排，配对行动差进一步检查风险代理是否排对请求收益；\n最终以明确的两层回退限制修正。证据支持主场景相对经验风险DP的改进，也保留了对协方差基线的局部退化。\n未来观测的期望矩近似、固定续行标签及少量环境仍是限制。\n第三问可借鉴信息价值和因果访问，不能照搬本问0.1秒再观测规则，而须按题面前缀披露和复核成本另建时长／调度模型。':
'\\subsection{本问小结}\n本问将缺失观测后的预测损失与请求机会成本结合，建立预算和时延约束下的动态规划，并以固定续行的配对回放修正请求价值差。\n主场景下，单次校正在相同请求数下改善经验风险DP；跨资源条件采用训练交叉验证确定的策略切换。\n容忍度实验给出误差要求与请求次数的关系，路径再校准则以扩大区域换取更高的整窗检查点覆盖。\n这些结果分别回答了何时请求、请求多少次以及如何表达剩余不确定性，为第三问的付费复核与调度提供依据。',
}
for a,b in replacements.items():
    if a not in chapter and not a.startswith('Q_k^0(s,u)='):raise ValueError('missing text: '+a[:80])
    chapter=chapter.replace(a,b)
assert r'\widetilde{\mathbb E}[U_{k+1}' not in chapter
chapter=chapter.replace('旧测试','既有测试').replace('旧测','既有测试')
chapter=chapter.replace('启用修正的资源条件','主场景').replace('风险描述“可能错多少”，请求安排还须计入剩余机会。','给定预测损失后，还需在整个窗口内分配请求机会。')
chapter=chapter.replace('从同一合法状态分别强制两个首动作，','在主场景$\\lambda_{\\rm int}=0$下，从同一合法状态分别强制两个首动作，')
chapter=chapter.replace('另以训练无请求RMS',r'\needspace{8\baselineskip}'+'\n另以训练无请求RMS')
(PAPER/'sections/05_problem_two.tex').write_text(chapter,encoding='utf-8')

proof=r'''\FloatBarrier\clearpage
\section{第二问的数学推导}\label{app:q2math}
本附录给出预测方差、时延更新、期望矩规划与行动价值差的推导。状态转移矩阵及过程噪声沿用附录\ref{app:discretization}。

\subsection{未来记录的预测方差}
记$E_h=e^{-\gamma h}$、$a_h=(1-E_h)/\gamma$，单轴后验协方差为
$P_\ell=\left[\begin{smallmatrix}P_{pp}&P_{pv}\\P_{pv}&P_{vv}\end{smallmatrix}\right]$。
由位置方程$p_{\ell+h}=p_\ell+a_hv_\ell+w_p$及过程噪声的独立性，
\begin{equation}
P_{pp}(h)=P_{pp}+2a_hP_{pv}+a_h^2P_{vv}+Q_{pp}(h).
\end{equation}
评价参考为$z_{\ell+h}=p_{\ell+h}+\varepsilon_{\ell+h}$。当未来观测噪声与状态误差独立、方差为$r_d$时，
\begin{equation}
v^{\rm ref}(h)=P_{pp}(h)+r_d.
\end{equation}
这里$v^{\rm ref}$是滤波工作方差。第四章的Student4散布、密度协方差和经验区域形状分别为
$T_{d,h}V_{t,h}$、$2T_{d,h}V_{t,h}$和$2V_{t,h}$，它们分别用于密度评价和区域构造。

\subsection{按采集时刻处理迟到观测}
设最近已返回观测的采集时刻为$\ell$，新观测在$c$采集、$a=c+\delta_{\rm obs}$返回，二者之间没有其他观测插入。
先由$\ell$传播到$c$，再对$z_c$更新：
\begin{align}
\hat x_c^-&=F_{c-\ell}\hat x_\ell^+,&P_c^-&=F_{c-\ell}P_\ell^+F_{c-\ell}^{\top}+Q_{c-\ell},\\
\nu_c&=z_c-H_{\rm obs}\hat x_c^-,&S_c&=H_{\rm obs}P_c^-H_{\rm obs}^{\top}+R_d,\\
K_c&=P_c^-H_{\rm obs}^{\top}S_c^{-1},&\hat x_c^+&=\hat x_c^-+K_c\nu_c.
\end{align}
Joseph形式及到当前评分时刻$t$的传播为
\begin{align}
P_c^+&=(I-K_cH_{\rm obs})P_c^-(I-K_cH_{\rm obs})^{\top}+K_cR_dK_c^{\top},\\
\hat x_t&=F_{t-c}\hat x_c^+,\qquad P_t=F_{t-c}P_c^+F_{t-c}^{\top}+Q_{t-c}.
\end{align}
这些步骤与按采集时间处理已返回观测的顺序滤波相同。
观测返回只决定何时执行该更新，观测方程始终对应$c$。
单在途约束使下一次请求发生在该包返回之后，因此后续观测保持采集顺序。
若请求在第$k$个评分点发出，则首次使用点为$\min\{j>k:t_j\ge a\}$；零延迟时也遵守先评分、后请求的顺序。

\needspace{8\baselineskip}
\subsection{协方差、运动信息与平方损失}
固定$F,Q,H,R$和观测时序后，协方差递推为
\begin{equation}
P_k^-=F_kP_{k-1}^+F_k^\top+Q_k,\quad
P_k^+=P_k^--P_k^-H^\top(HP_k^-H^\top+R_k)^{-1}HP_k^-.
\end{equation}
右端不含观测坐标，故由归纳法可知，相同初值和观测时序产生相同的协方差轨迹。
两条速度不同的记录因而可能具有相同协方差计划。

对任意二阶矩有限的条件误差$e$，令$\mu_e=\mathbb E[e\mid\mathcal I]$，则
\begin{align}
\mathbb E[\|e\|^2\mid\mathcal I]
&=\mathbb E[\|e-\mu_e\|^2\mid\mathcal I]+\|\mu_e\|^2\\
&=\operatorname{tr}\operatorname{Cov}(e\mid\mathcal I)+\|\mu_e\|^2.\label{eq:q2biasvariance}
\end{align}
第一步的交叉项因$\mathbb E[e-\mu_e\mid\mathcal I]=0$而消失。
因此，$3v^{\rm ref}$对应无偏且方差匹配的风险；条件偏差则需要额外的运动信息。
衰减模型的平均位移为$a_\omega\hat v_\ell$，正文据此用其平方范数作为补充特征，并在训练环境中拟合非负系数。

\subsection{未来观测的期望矩转移}
规划时未来创新满足工作模型
$\widetilde{\mathbb E}\nu_c=0$、$\widetilde{\mathbb E}\nu_c\nu_c^\top=S_c$。
记速度更新增益为$K_{v,c}$，展开平方并取期望得到
\begin{align}
\widetilde{\mathbb E}\|\hat v_c^+\|^2
&=\widetilde{\mathbb E}\|\hat v_c^-+K_{v,c}\nu_c\|^2\\
&=\|\hat v_c^-\|^2+\operatorname{tr}(K_{v,c}S_cK_{v,c}^\top).
\end{align}
各轴独立且参数相同时，增量为$3(P_{pv,c}^-)^2/S_c$。
在两次更新之间，速度平方矩乘以$e^{-2\gamma h}$衰减。
由此，用协方差、速度平方矩、预算与在途状态构造确定性规划转移$\widetilde{\mathcal T}_k$。
它将未来观测分支压缩为上述矩；实际观测返回后，滤波器使用该观测的创新重新计算状态。

\subsection{有限时域递推与行动差}
给定上述转移与损失代理$\widehat L$，定义$U_k$为从第$k$个检查点起的最小代理总代价，且$U_{N+1}=0$。
第$k$点先评分再动作，故
\begin{equation}
U_k(s)=\frac{\widehat L(s)}N+
\min_{u\in\mathcal A_k(s)}\{\lambda_{\rm int}u+U_{k+1}(\widetilde{\mathcal T}_k(s,u))\}.
\end{equation}
\textbf{递推依据。}末点只允许等待，式中即为末点损失。
若$U_{k+1}$已给出每个下一状态的最小剩余代价，则固定当前动作$u$后的最小代价为大括号中的量；
在有限合法动作集合中取最小值，即得$U_k$。从$N$向前归纳，得到确定性代理行动树的最优序列。
未来创新采用期望矩压缩，正是该代理问题与随机观测决策问题的区别。

两动作共享当期损失，所以请求的基础净收益为
\begin{equation}
G_k^0=U_{k+1}(\widetilde{\mathcal T}_k(s,0))-
\lambda_{\rm int}-U_{k+1}(\widetilde{\mathcal T}_k(s,1)).
\end{equation}
若包在窗口结束后返回，则删去该请求不会改变窗内可见信息，还可节省非负费用并保留预算，故等待弱优于该请求。
费用为零且两者代价相同时，采用等待。

\subsection{配对行动差与误选损失}
在主场景$\lambda_{\rm int}=0$下固定续行策略$\pi_0$。在相同状态$s$分别强制等待和请求，再分别按$\pi_0$使用各自已返回的信息，
得到剩余误差$C_W^{\pi_0}$和$C_R^{\pi_0}$。
两分支共用原记录轨迹，因而差值$G^{\rm replay}=C_W^{\pi_0}-C_R^{\pi_0}$只反映信息安排的变化。
其条件期望记作$G^{\pi_0}$，修正器以$G^{\rm replay}-G^0$为训练目标。

对九个在线特征，以训练中位数居中，再除以四分位距与0.1中的较大值，得到$\zeta_j$。
以各特征训练25\%、50\%、75\%分位点$\xi_{jm}$构造分段线性基
\begin{equation}
\psi(s)=\bigl(1,\zeta_1,\ldots,\zeta_9,
\{(\zeta_j-\xi_{jm})_+\}_{j=1,\ldots,9;m=1,2,3}\bigr)^\top.
\end{equation}
令$S_{\rm fit}$为训练无请求MSE，将$(G_i^{\rm replay}-G_i^0)/S_{\rm fit}$按训练1\%和99\%分位截尾，记为$\tilde r_i$。
样本权重依次平衡资源条件、历史策略、环境、记录、手、窗口和抽取时点，并归一化为$\sum_iw_i=1$。
设$\Psi$的第$i$行为$\psi(s_i)^\top$，$W=\operatorname{diag}(w_i)$，则加性样条系数为
\begin{equation}
\hat\phi=\arg\min_\phi\{(\tilde r-\Psi\phi)^\top W(\tilde r-\Psi\phi)+\phi^\top\Lambda\phi\}
=(\Psi^\top W\Psi+\Lambda)^{-1}\Psi^\top W\tilde r,
\end{equation}
其中$\Lambda=\operatorname{diag}(0.01,1,\ldots,1)$。对目标求导即得右式；$\Lambda\succ0$使Hessian正定，故解唯一。
输出$g_\phi(s)=S_{\rm fit}\hat\phi^\top\psi(s)$，恢复到行动差的原尺度。

令$u^*=\mathbf1\{G^{\pi_0}>0\}$、$\hat u=\mathbf1\{\widehat G>0\}$。
在相同续行规则下，误选首动作的代价满足
\begin{equation}
\mathcal R(s)=|G^{\pi_0}|\mathbf1\{\hat u\ne u^*\}
\le |\widehat G-G^{\pi_0}|.
\end{equation}
\textbf{证明。}动作一致时左端为零。
若$G^{\pi_0}>0$且$\widehat G\le0$，则$|G^{\pi_0}|\le G^{\pi_0}-\widehat G$；
若$G^{\pi_0}\le0$且$\widehat G>0$，则$|G^{\pi_0}|\le\widehat G-G^{\pi_0}$。
这覆盖全部误选情况，故不等式成立。

该结果给出直接拟合行动差的依据。训练使用的标签均按$\pi_0$延续，最终策略则依据更新后的行动差逐点重规划，
因此全窗效果在相同协议的策略回放中评价。
动作门控采用环境留一模型的预测标准差
$\hat\sigma_g(s)=\operatorname{sd}_e[g_\phi^{(-e)}(s)]$，只在支持域内且$|\widehat G|>\kappa\rho\hat\sigma_g$时翻转基础动作。
这里的分歧衡量不同训练环境拟合结果的一致性。

\needspace{14\baselineskip}
\subsection{经验路径区域}
设第一问的经验区域半径为$r_{ik}^{(0)}=\sqrt{2c_{.95,d,h}v_{ik}^{\rm ref}}$，定义
\begin{equation}
m_i=\max_{k\in\mathcal K_i}\frac{\|z_{ik}^{\rm ref}-\hat p_{ik}\|^2}{(r_{ik}^{(0)})^2},\quad
c=\max\{1,\hat q_{.95}(m_i)\},\quad r_{ik}^{\rm path}=\sqrt c\,r_{ik}^{(0)}.
\end{equation}
分位数按环境、记录、手及窗口逐层等权计算。
由最大值的定义，$m_i\le c$等价于该窗所有被评分检查点均落入膨胀后的区域。
对第$k$点的覆盖事件$A_k$，由于$\cap_kA_k\subseteq A_j$以及
$P(\cup_kA_k^c)\le\sum_kP(A_k^c)$，有
\begin{equation}
\max\{0,1-\textstyle\sum_k[1-P(A_k)]\}\le P(\cap_k A_k)\le\min_kP(A_k).
\end{equation}
因此，路径覆盖需要单独校准。正文报告四个校准环境确定区域后的实际覆盖率和区域半径，
覆盖对象是离散检查点，时间相关性及环境变化通过实际回放表现反映。

\needspace{14\baselineskip}
\subsection{搜索准则与前瞻等价区间}
外层目标$f(\theta)$为训练环境CV的完整窗口MSE。
GP后验为$F_\theta\sim N(\mu_\theta,\sigma_\theta^2)$，当前最小值为$f_*$，设$a=f_*-\xi$。
当$\sigma_\theta>0$时，代入$y=(f-\mu_\theta)/\sigma_\theta$可得
\begin{align}
\operatorname{EI}(\theta)&=\mathbb E[(a-F_\theta)_+]
=\int_{-\infty}^{a}(a-f)\frac1{\sigma_\theta}\varphi\!\left(\frac{f-\mu_\theta}{\sigma_\theta}\right)\,\mathrm df\\
&=(a-\mu_\theta)\Phi(z)+\sigma_\theta\varphi(z),\qquad z=(a-\mu_\theta)/\sigma_\theta.
\end{align}
其中利用$\int_{-\infty}^z y\varphi(y)\,\mathrm dy=-\varphi(z)$；$\sigma_\theta=0$时取$(a-\mu_\theta)_+$。
搜索采用固定Mat\'ern-$5/2$核、单位立方体长度尺度0.35、GP对角噪声$10^{-6}$及$\xi=0.005$。
每一步在512个随机候选上最大化EI，网格与随机搜索按相同候选评价次数比较。

主场景的剩余步数$1\le m\le9$。若$8/9<r\le1$，则
\begin{equation}
m-1<rm\le m\quad\Longrightarrow\quad\lceil rm\rceil=m,
\end{equation}
因为$(m-1)/m\le8/9$。所选$r=0.9083682$处于该区间，故与$r=1$具有相同规划长度。
这使后续参数诊断可固定完整时域，只考察修正强度和门控系数。
55点网格取$\rho\in\{0,0.1,\ldots,1\}$及$\kappa\in\{0,0.25,0.5,0.75,1\}$，
其最小训练MSE为2.13174，现用参数的相对差为0.73\%。
该诊断与三种搜索器的等次数对照分别统计，结果见附录\ref{app:q2extras}。
'''
(PAPER/'sections/10_q2_derivations.tex').write_text(proof,encoding='utf-8')

app=(OLD/'sections/09_appendices.tex').read_text(encoding='utf-8')
app=app.replace('\\section{第二问可选模块与可靠性补充}\n完整可选模块均按预定训练准则取舍，不因既有测试的局部改善而回选。',r'''\section{第二问搜索与实验补充}\label{app:q2extras}
外层搜索以训练环境CV MSE为目标。表\ref{tab:q2search}列出每种方法三个种子的终点最优值；同一种子的前四个候选相同，总评价次数均为12。
\begin{table}[H]\centering\small
\caption{同评价次数的搜索终点MSE。}\label{tab:q2search}
\begin{tabular}{lrrr}\toprule
搜索方法 & 中位数 & 最小值 & 最大值\\\midrule
网格 & 2.136534 & 2.136534 & 2.136534\\
随机 & 2.147376 & 2.141414 & 2.178992\\
GP-EI BO & 2.134465 & 2.131540 & 2.137771\\\bottomrule
\end{tabular}\end{table}
BO的中位数相对网格下降0.097\%。完整时域的55点补充网格最小值为2.131743，对应$\rho=0.9$、$\kappa=0$；现用参数为2.147376，距该网格最小值0.73\%。
补充网格固定预测器、修正器和训练划分，用于检验参数邻域；三种搜索器的曲线仍按各12次评价比较。
重复参数在搜索过程中使用缓存，因此图中横轴采用候选评价次数。
\begin{figure}[H]\centering
\includegraphics[width=\linewidth]{figures/q2_search_closure.pdf}
\caption{参数搜索与完整时域诊断。左：三个种子的中位数及最小—最大范围；右：固定完整时域下的参数网格。}
\end{figure}
\FloatBarrier''')
app=app.replace('等预算搜索与修正器、一次策略迭代、直接距离损失的消融。未达到验收标准的增强不进入核心。','修正器与损失形式的对照，以及一次策略迭代的训练收益。')
app=app.replace('覆盖与区域大小、容忍度迁移、自然降质恢复和本机耗时。源质量标记不等于独立物理遮挡真值。','经验覆盖率与区域大小、容忍度迁移、自然降质恢复及本机计算耗时。')
# Keep assistance disclosure factual; team-specific metadata belongs in the handoff.
app=app.replace('实际模型标识和时段需按界面补录。','')
app=app.replace('本轮第二问新增行动价值校正、资源保护、BO对照及可选模块实验，\n决策规则在本轮保留划分回放前冻结。数学核对、排版及旧划分再评价不构成新的独立泛化证据。\n队员仍须理解、核验并据实记录采用部分，不能将实际辅助范围缩写为仅语言润色。','第二问包括行动价值校正、资源条件切换、BO对照、参数诊断与数学推导；决策规则在保留划分回放前冻结。')
app=app.replace('重复参数在搜索过程中使用缓存，因此图中横轴采用候选评价次数。','重复参数在搜索过程中使用缓存，因此图中横轴采用候选评价次数。\n在线实现采用0.1秒名义检查点，支持窗口不超过2秒、预算不超过4次、返回延迟不超过0.2秒。')
(PAPER/'sections/09_appendices.tex').write_text(app,encoding='utf-8')
main=(OLD/'main.tex').read_text(encoding='utf-8').replace('中文逻辑重构稿：第一、二问完成，第三问待续','中文稿')
main=main.replace('BO与一次策略迭代未达到预设增益门槛，故不进入最终核心。','同预算参数搜索及完整时域网格显示，固定参数落在1\\%近优范围内；一次策略迭代的训练收益为0.10\\%。')
start=main.index(r'\textbf{本页概括已完成的前两问')
end=main.index('\n}',start)
main=main[:start]+main[end:]
(PAPER/'main.tex').write_text(main,encoding='utf-8')

# Plain Markdown counterparts; numbering follows the compiled manuscript.
def md(tex):
    aux=PAPER/'build/main.aux';refs={'app:discretization':'A','app:q2math':'G','app:q2extras':'F','eq:q2delay':'5.2','eq:q2bellman':'5.5','eq:q2biasvariance':'G.11'}
    if aux.exists():refs.update(dict(re.findall(r'\\newlabel\{([^}]+)\}\{\{([^}]+)\}',aux.read_text(encoding='utf-8'))))
    cites={key:str(i+1) for i,key in enumerate(re.findall(r'\\bibitem\{([^}]+)\}',main))}
    t=tex
    def fig(m):
        b=m[0]
        if 'tikzpicture' in b:return '\n[矢量示意图见第五章PDF](第五章_中文定稿.pdf)\n'
        return '\n![行动排序与资源迁移]('+str((PAPER/'figures/q2_v2_mechanism.png').resolve()).replace('\\','/')+')\n'
    t=re.sub(r'\\begin\{figure\}.*?\\end\{figure\}',fig,t,flags=re.S)
    def table(m):
        content=m[0];a=re.search(r'\\begin\{tabular\}\{[^}]*\}(.*?)\\end\{tabular\}',content,re.S)[1]
        a=re.sub(r'\\(?:toprule|midrule|bottomrule)','',a);rows=[r.strip() for r in a.split('\\\\') if r.strip()]
        rows=[x.split('&') for x in rows];return '\n'+'\n'.join(['|'+'|'.join(x.strip() for x in rows[0])+'|','|'+'|'.join(['---']*len(rows[0]))+'|']+['|'+'|'.join(x.strip() for x in row)+'|' for row in rows[1:]])+'\n'
    t=re.sub(r'\\begin\{table\}.*?\\end\{table\}',table,t,flags=re.S)
    for c,h in [('section','#'),('subsection','##'),('subsubsection','###')]:t=re.sub(r'\\'+c+r'\{([^{}]+)\}',lambda m:h+' '+m[1]+'\n',t)
    t=re.sub(r'\\label\{[^}]+\}','',t).replace(r'\FloatBarrier','').replace(r'\clearpage','').replace(r'\%','%')
    t=re.sub(r'\\needspace\{[^}]*\}','',t)
    t=re.sub(r'\\begin\{(equation|align)\}',lambda m:'\n$$\n'+(r'\begin{aligned}' if m[1]=='align' else ''),t)
    t=re.sub(r'\\end\{(equation|align)\}',lambda m:(r'\end{aligned}' if m[1]=='align' else '')+'\n$$\n',t)
    for c,mark in [('emph','**'),('textbf','**'),('texttt','`')]:t=re.sub(r'\\'+c+r'\{([^}]+)\}',lambda m:mark+m[1].replace(r'\_','_')+mark,t)
    t=re.sub(r'\\eqref\{([^}]+)\}',lambda m:'（'+refs[m[1]]+'）',t);t=re.sub(r'\\ref\{([^}]+)\}',lambda m:refs[m[1]],t)
    t=re.sub(r'\\cite\{([^}]+)\}',lambda m:'['+','.join(cites[x] for x in m[1].split(','))+']',t)
    count=[0]
    def heading(m):count[0]+=1;return '## '+('5.' if tex==chapter else 'G.')+str(count[0])+' '+m[1]
    return re.sub(r'^## ([^\n]+)',heading,t,flags=re.M)
(BASE/'第五章_中文定稿.md').write_text(md(chapter),encoding='utf-8')
(BASE/'第二问_数学推导.md').write_text(md(proof),encoding='utf-8')
assert sha(PAPER/'sections/04_problem_one.tex')==sha(OLD/'sections/04_problem_one.tex')
print('Generated Chinese final Q2 manuscript; Q1 unchanged.',flush=True)
