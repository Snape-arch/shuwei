"""Writing-only edition: reuse frozen results, align claims with executable policy."""
from pathlib import Path
import json,shutil,hashlib,re
import numpy as np
import pandas as pd
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
ROOT=Path(__file__).resolve().parents[3];WORK=ROOT/'论文写作准备/第二问写作重构_v2';OLD=ROOT/'论文写作准备/第一二问_中文完成稿_v1';PAPER=ROOT/'论文写作准备/第一二问_中文重构稿_v2';RES=ROOT/'第二问/完成研究/results'
PAPER.mkdir(exist_ok=True)
for p in OLD.iterdir():
    if p.is_file() and p.suffix in ['.tex','.cls','.cfg','.py','.ps1','.json']:shutil.copy2(p,PAPER/p.name)
    if p.is_dir() and p.name in ['sections','tables','figures']:shutil.copytree(p,PAPER/p.name,dirs_exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8'))
sm=pd.read_csv(RES/'evaluation_summary.csv');primary=sm[(sm.scenario=='L1_B2_D0.1')&(sm.cohort=='qualified')];reg=pd.read_csv(RES/'path_recalibration_summary.csv');diag=pd.read_csv(RES/'heldout_action_diagnostics.csv');policy=read(RES/'final_policy.json');update=read(WORK/'audit/官方更新文件核对.json')

# One compact mechanism figure. The original full figures remain in appendix F.
font_manager.fontManager.addfont('C:/Windows/Fonts/msyh.ttc')
mpl.rcParams.update({'font.family':'Microsoft YaHei','font.size':8,'axes.labelsize':8,'axes.titlesize':9,'xtick.labelsize':7,'ytick.labelsize':7,'legend.fontsize':7,'axes.spines.top':False,'axes.spines.right':False,'axes.axisbelow':True,'pdf.fonttype':42,'svg.fonttype':'path','axes.unicode_minus':False,'legend.frameon':False})
fig,axes=plt.subplots(1,2,figsize=(7.3,2.3),layout='constrained');ax=axes[0]
for i,role in enumerate(['validation','test']):
    g=diag[diag.role==role].set_index('model');ax.bar(i-.15,g.loc['base','high_impact_sign']*100,width=.28,color='#A7B7C2',label='基础行动差' if i==0 else None);ax.bar(i+.15,g.loc['corrected','high_impact_sign']*100,width=.28,color='#DD7953',label='价值校正' if i==0 else None)
ax.set_xticks([0,1],['验证','旧测试再评价']);ax.set_ylim(0,100);ax.set_ylabel('高影响行动符号准确率（%）');ax.grid(axis='y',color='#E4E9ED',lw=.6);ax.legend(loc='upper left',fontsize=6.3);ax.set_title('a  行动排序与整窗误差分开检验',loc='left')
ax=axes[1];cv=pd.read_csv(RES/'robust_cv_summary.csv');sc=['L1_B2_D0.1','L0.5_B2_D0.1','L2_B2_D0.1','L1_B1_D0.1','L1_B4_D0.1','L1_B2_D0','L1_B2_D0.2'];heat=[]
for role in ['training_cv','validation','test']:
    vals=[]
    for case in sc:
        g=cv[cv.scenario==case].set_index('method') if role=='training_cv' else sm[(sm.role==role)&(sm.scenario==case)&(sm.cohort=='qualified')].set_index('method');vals.append(100*(1-g.loc['corrected','mse']/g.loc['cov_dp','mse']))
    heat.append(vals)
im=ax.imshow(heat,cmap='BrBG',vmin=-25,vmax=25,aspect='auto')
for i in range(3):
    for j in range(7):ax.text(j,i,f'{heat[i][j]:+.1f}',ha='center',va='center',fontsize=6.2,color='white' if abs(heat[i][j])>17 else '#203C50')
ax.set_yticks(range(3),['训练CV','验证','旧测']);ax.set_xticks(range(7),['主','短','长','B1','B4','d0','d.2']);ax.set_title('b  始终校正相对协方差DP的MSE降幅（%）',loc='left');fig.colorbar(im,ax=ax,pad=.02,ticks=[-25,0,25],shrink=.8)
for ext in ['pdf','svg','png']:fig.savefig(PAPER/f'figures/q2_v2_mechanism.{ext}',dpi=280,bbox_inches='tight',pad_inches=.07)
plt.close(fig)
(WORK/'audit/机制图数据.json').write_text(json.dumps(dict(resources=sc,heat=heat,source_files=['heldout_action_diagnostics.csv','robust_cv_summary.csv','evaluation_summary.csv']),ensure_ascii=False,indent=2),encoding='utf-8')

framework=r'''\begin{figure}[H]\centering
\begin{tikzpicture}[>=Stealth,box/.style={draw=black!50,rounded corners=2pt,align=center,text width=3.8cm,minimum height=.78cm,font=\footnotesize},arr/.style={->,line width=.55pt}]
\node[box,fill=blue!5] (kf) at (0,0) {已返回观测\\六维衰减KF后验};
\node[box,fill=cyan!6] (risk) at (4.7,0) {协方差／经验损失\\描述缺失期间的预测风险};
\node[box,fill=cyan!6] (dp) at (9.4,0) {预算与时延DP\\计算基础行动差$G_k^0$};
\node[box,fill=orange!8] (value) at (9.4,-1.35) {配对回放训练的样条修正\\$\widehat G_k=G_k^0+\rho g_\phi(s_k)$};
\node[box,fill=orange!5] (gate) at (4.7,-1.35) {支持域与分歧门控\\未通过：保留原风险DP动作};
\node[box,fill=blue!5] (act) at (0,-1.35) {请求或等待\\返回后按采集时刻更新};
\draw[arr] (kf)--(risk);\draw[arr] (risk)--(dp);\draw[arr] (dp)--node[left,font=\scriptsize]{资源验收通过}(value);\draw[arr] (value)--(gate);\draw[arr] (gate)--(act);
\draw[arr] (dp.east)--(12,0)--(12,-2.5)--node[below,font=\scriptsize]{资源未验收：使用协方差DP}(0,-2.5)--(act.south);
\draw[arr] (act.west)--++(-.48,0)|-(kf.west);
\node[draw=black!35,dashed,rounded corners,fill=white,font=\scriptsize,align=center] (offline) at (4.7,1.0) {离线：训练配对标签、拟合修正器、比较参数\\网格／随机／BO；BO未进入最终核心};
\draw[arr,dashed] (offline.east)-|(dp.north);
\draw[arr,dashed] (offline.west)--++(-.3,0)--++(0,.5)-|(11.65,-1.35)--(value.east);
\end{tikzpicture}
\caption{在线规划与离线学习的关系。实线为执行循环，虚线为离线工作；两层回退的对象不同。}\label{fig:q2framework}
\end{figure}'''
timeline=r'''\begin{figure}[H]\centering
\begin{tikzpicture}[>=Stealth,font=\footnotesize]
\draw[->](-.3,0)--(12,0) node[right]{时间};
\draw[orange!80!black,line width=2pt](3.8,0)--(7.7,0);
\foreach \x/\name/\desc in {0/\ell/已有后验,3.8/c/请求并采集,7.7/a/实际到达,10.6/t/当前评分}{\fill(\x,0)circle(1.5pt);\node[below,align=center]at(\x,-.1){$\name$\\\desc};}
\draw[<->](3.8,.5)--node[above]{返回前载荷不可见；$a=c+\delta_{\mathrm{obs}}$}(7.7,.5);
\draw[->,cyan!60!black](0,-.95)--node[below]{传播至$c$，使用$z_c$更新}(3.8,-.95);
\draw[->,cyan!60!black](3.8,-.95)--node[below]{再传播至$t$}(10.6,-.95);
\end{tikzpicture}
\caption{观测的采集时刻不等于可用时刻。时间轴仅示意先后关系，不另设实验数值。}\label{fig:q2timeline}
\end{figure}'''
names={'uniform':'定期请求','cov_dp':'协方差DP','risk_dp':'经验风险DP','mde_dp':'距离损失DP','corrected':'行动价值校正','iteration':'一次迭代（未保留）'}
rows=[]
for method in names:
    a=primary[(primary.role=='validation')&(primary.method==method)].iloc[0];b=primary[(primary.role=='test')&(primary.method==method)].iloc[0];rows.append(f'{names[method]} & {a.mse:.4f} & {a.mde:.4f} & {b.mse:.4f} & {b.mde:.4f} & {a.requests:.1f} '+chr(92)*2)
main_table=r'''\begin{table}[H]\centering\small\setlength{\tabcolsep}{3.5pt}
\caption{同预算主场景的误差。归一化记录参考；旧测试为再评价。}\label{tab:q2main}
\begin{tabular}{lrrrrr}\toprule
方法 & 验证MSE & 验证MDE & 旧测MSE & 旧测MDE & 请求\\\midrule
'''+ '\n'.join(rows)+r'''
\bottomrule\end{tabular}
\end{table}'''
rr=[]
for role,name in [('validation','验证'),('test','旧测')]:
    a=primary[(primary.role==role)&(primary.method=='final')].iloc[0];b=reg[(reg.role==role)&(reg.method=='final')&(reg.scenario=='L1_B2_D0.1')&(reg.cohort=='qualified')].iloc[0];rr.append(f'{name} & {a.path_covered*100:.2f} & {b.path_coverage*100:.2f} & {a.mean_radius:.3f} & {b.mean_radius:.3f} '+chr(92)*2)
region_table=r'''\begin{table}[H]\centering\small
\caption{最终策略十检查点路径覆盖与平均半径。覆盖率单位为\%。}\label{tab:q2region}
\begin{tabular}{lrrrr}\toprule
划分 & 原覆盖 & 再校准覆盖 & 原半径 & 再校准半径\\\midrule
'''+ '\n'.join(rr)+r'''
\bottomrule\end{tabular}\end{table}'''

chapter=r'''\section{问题二：缺失观测期间的预测与再观测决策}\label{sec:q2}
\subsection{问题二分析与总体求解框架}
第四章已经给出手部状态后验及未来预测，但区间变宽只能说明信息在变旧，不能决定下一次观测应放在哪里。
请求过早可能耗尽后续预算，过晚则可能因返回延迟而来不及改善窗内预测。
本问因此固定预测器，在相同资源条件下比较整个缺失窗口的请求安排：
\begin{equation}\label{eq:q2objective}
\min_{\pi}\;\mathbb E_\pi\!\left[\frac1N\sum_{k=1}^N\|\hat p_k^\pi-z_k^{\rm ref}\|_2^2\right],
\qquad \sum_{k=1}^N u_k\le B_{\rm obs},\quad u_k\in\{0,1\}.
\end{equation}
参考坐标只用于离线评分。主实验不另加请求罚项，以比较同一预算内的时机；费用与容忍度另作权衡。
求解中有两层需要检验的失配：滤波协方差未必等于真实误差，而误差估得准也未必排对请求收益。
据此先建立预算／时延DP，再用配对回放修正行动差；资源条件的回退规则限制修正的适用范围。
@@FRAMEWORK@@

\subsection{缺失观测回放及延迟状态更新}
保持第四章每手编号0代表点的位置—速度六维状态、$\gamma=4$及分来源固定噪声参数。
采用附件\texttt{record\_split.csv}的环境划分与锁定归一化尺度，不将含噪记录误差解释为米制物理真值。
主场景声明为1秒窗口、2次请求和0.1秒延迟；起点前至少0.5秒历史，检查点为名义0.1秒间隔后的首个实际记录帧。
每点先处理已到达包并评分，再决定当前请求；发出即计费，最多一个在途包，等待不披露隐藏坐标。
这是团队声明的共同场景；现有索引CSV只给出记录划分与源片段映射，不包含缺失观测回放的数值约定。
校准／验证／旧测主比较为841／413／772个合格单手窗口，按环境—记录—手—窗口等权；自然降质另列30／20／26个。

在$c$采集的$z_c$到$a=c+\delta_{\rm obs}$才可用。最近后验位于$\ell$时，到达后应
\begin{equation}\label{eq:q2delay}
(\hat x_\ell^+,P_\ell^+)\xrightarrow{F_{c-\ell},Q_{c-\ell}}
(\hat x_c^-,P_c^-)\xrightarrow{z_c}(\hat x_c^+,P_c^+)
\xrightarrow{F_{t-c},Q_{t-c}}(\hat x_t,P_t),\quad t\ge a.
\end{equation}
把$z_c$当作$z_a$会改变创新和信息年龄。当前单在途设定下，式\eqref{eq:q2delay}与已返回历史的顺序滤波一致；
证明及乱序更新的适用边界见附录\ref{app:q2math}。
@@TIMELINE@@

\subsection{预测损失代理与运动信息修正}
固定线性KF的协方差轨迹只取决于初值、噪声及观测时序，不含具体测量值。
因此两段运动即使速度不同，也可能得到相同协方差计划。
更一般地，条件平方误差等于误差协方差的迹加条件偏差平方；只用协方差可能遗漏系统运动偏差。
记记录预测的每轴方差为$v^{\rm ref}$，采用
\begin{equation}\label{eq:q2loss}
\widehat L_0=3v^{\rm ref},\qquad
\widehat L_1=b_0^{\rm loss}+b_1^{\rm loss}3v^{\rm ref}
+b_2^{\rm loss}a_\omega^2\|\hat v_\ell\|^2,\quad
a_\omega=\frac{1-e^{-\gamma\omega}}{\gamma}.
\end{equation}
$\omega=t-\ell$是信息年龄。$3v^{\rm ref}$只有在无偏且方差正确时才是精确风险；
速度项仅有位移平方尺度的解释，系数非负且在训练环境外回放中正则化拟合，不能当作已证明的真实偏差形式。
连续合格2秒窗口的无请求误差随时距增长；示例容忍度1.7163／3.4326／6.8653下，
各检查点经验边际覆盖连续达到95\%的前缀，在验证为0.1／0.2／0.4秒，旧测为0.1／0.3／0.5秒。
这不是单轨迹的安全外推时长，完整曲线和推导保留于附录。

\subsection{预算与时延约束的有限时域动态规划}
风险描述“可能错多少”，请求安排还须计入剩余机会。用后验、信息年龄、预算、在途状态和剩余时长构造工作状态
\begin{equation}
s_k=(\hat x_\ell,P_\ell,\omega_k,b_k^{\rm obs},\eta_k,T-t_k,B_\ell).
\end{equation}
它是近似信念摘要\cite{pomdp}；跟踪器保留六维均值，规划将未来速度作用压缩为期望二阶矩。
合法动作排除预算耗尽、包在途及最终检查点的请求；窗后返回的请求仍收费，不把它另称协议违规。
给定代理损失和期望矩转移，递推为
\begin{equation}\label{eq:q2bellman}
U_k(s)=\frac{\widehat L(s)}N+\min_{u\in\mathcal A_k(s)}Q_k^0(s,u),\qquad
Q_k^0(s,u)=\lambda_{\rm int}u+\widetilde{\mathbb E}[U_{k+1}(s')\mid s,u].
\end{equation}
$U_{N+1}=0$，共享的当期评分不计入日志中的两分支$Q$，不影响其差值。
主场景$\lambda_{\rm int}=0$；平局等待。未返回观测只按工作创新均值和方差预测，真实返回后再用实际创新重规划。
逆向递推及18个独立枚举案例确认了给定离散代理问题的求解，不确认真实连续POMDP的全局最优。

\subsection{配对回放下的行动价值差校正}
高风险并不一定值得立即请求：载荷可能到得太晚，也可能占用更难预测时段的预算。
因此直接检查$G_k^0=Q_k^0(s,\mathrm{Wait})-Q_k^0(s,\mathrm{Request})$。
请求费用已在分支中，只计一次，不另加信息奖励。
从同一合法状态分别强制两个首动作，之后均执行固定的经验风险DP规则$\pi_0$，并按各自实际返回信息重规划。
同一底层记录给出两分支剩余代价$C_W^{\pi_0},C_R^{\pi_0}$，定义
\begin{equation}\label{eq:q2paired}
G_k^{\rm replay}=C_W^{\pi_0}-C_R^{\pi_0},\qquad
r_k^G=G_k^{\rm replay}-G_k^0,\qquad
\widehat G_k=G_k^0+\rho g_\phi(s_k).
\end{equation}
代价除以整窗合格检查点数。未来参考只作离线标签；配对依赖请求不改变被记录人的运动，不是事后真实最优未来。
45090条环境外标签来自12个环境，相关时点不当作独立样本。
修正器比较Ridge、加性样条和小树，使用协方差、速度、信息年龄及剩余资源等在线特征。
这一设计针对行动排序\cite{mandi}，没有实现该文的排名损失或深度模型。

对拟改变的动作，仅当输入处于训练支持域且
$|\widehat G_k|>\kappa\rho\hat\sigma_g$时允许翻转；$\hat\sigma_g$为环境留一修正器的预测分歧。
否则保留\emph{原经验风险DP动作}。该分歧未被校准为误差上界，因此门控不提供性能或概率保证。
校正后策略也不再具有式\eqref{eq:q2bellman}的同一精确最优性结论。

\subsection{参数选择与跨资源条件回退}
\subsubsection{外层搜索只选择实现参数}
外层固定评价同预算完整回放MSE，不让费用偏好随搜索目标变化。
网格、随机搜索\cite{randomsearch}和固定核GP-EI BO\cite{bo}各运行三个种子，每轮12次逻辑候选，前四点共享。
本次BO相对较好替代方法的终点中位数优势约0.097\%，低于预定1\%门槛，故不进入核心；这不意味着BO普遍无用或已找到全局最优。
\subsubsection{门控和等价参数简化}
选择加性分段线性样条，$\rho=0.6704$、$\kappa=0.5124$。
一次迭代训练收益不足1\%，未因旧测稍好而回选。
主场景最多剩余9步，搜索比例$0.9083682>8/9$使$\lceil0.9083682m\rceil=m$；部署据此等价采用完整时域。
\subsubsection{资源条件与动作门控分开处理}
资源迁移中，始终校正未保持优势。保留环境评价前规定：每个已声明资源条件须在训练CV改善至少1\%、且三折至少两折改善，才启用修正。
七条件仅主场景通过；其余及实现范围内的未知组合退回\emph{协方差DP}。
这不同于已启用场景内的动作门控，两者都只是经验回退，不保证跨环境或资源条件最优。

\subsection{策略效果、机制检验与可靠性评价}
@@MAIN_TABLE@@
相同主场景各主动策略每窗均请求2次，收益来自时机而非节约次数。
校正相对经验风险DP的MSE在验证／旧测下降14.90\%／6.75\%；相对协方差DP则为验证改善22.44\%、旧测略差0.45\%。
距离损失DP的收益同样未稳定迁移，MSE与MDE不能择优报告。
四环境配对区间较宽，验证区间跨零；旧测试已有研究复用，不作新独立确认。

\begin{figure}[H]\centering
\includegraphics[width=\linewidth]{figures/q2_v2_mechanism.pdf}
\caption{行动机制与迁移边界。左：固定续行标签的高影响符号准确率，非整窗误差；右：始终校正的七条件MSE降幅，负值为退化。}\label{fig:q2mechanism}
\end{figure}
高影响定义为$|G^{\rm replay}|$大于训练无请求MSE的1\%，近零组另报。
旧测符号准确率由81.03\%至82.96\%，但验证单步配对损失略升，整窗MSE却下降，说明标签与执行访问分布不同。
训练中短窗／长窗／单次预算／零延迟下的始终校正相对协方差DP退化约5.1\%／9.2\%／11.4\%／5.9\%。
资源回退限制了已知条件的负迁移，仍不能消除主场景的环境迁移。

另以训练无请求RMS的0.25／0.5／1倍作为示例容忍度，在五个费用候选中选择超限率不超过5\%时请求最少的策略。
严格条件训练不可行，中等条件验证超限9.50\%，宽松条件可减少请求；不是求得业务安全阈值。
固定策略后，用四个校准环境的窗口最大标准化误差膨胀路径区域（附录\ref{app:q2math}）：
@@REGION_TABLE@@
覆盖增加伴随半径扩大；时序相关、环境少及策略选择分布变化，不支持严格95\%或连续时间保证\cite{trajectory}。
自然降质只在合格恢复点评分，不把坏坐标当真值。全部资源热图、实例、费用曲线、自然质量和计算开销均留于附录与支撑结果。

\subsection{本问小结与适用边界}
预算与延迟DP解决了剩余窗口的请求安排，配对行动差进一步检查风险代理是否排对请求收益；
最终以明确的两层回退限制修正。证据支持主场景相对经验风险DP的改进，也保留了对协方差基线的局部退化。
未来观测的期望矩近似、固定续行标签及少量环境仍是限制。
第三问可借鉴信息价值和因果访问，不能照搬本问0.1秒再观测规则，而须按题面前缀披露和复核成本另建时长／调度模型。
'''
chapter=chapter.replace('@@FRAMEWORK@@',framework).replace('@@TIMELINE@@',timeline).replace('@@MAIN_TABLE@@',main_table).replace('@@REGION_TABLE@@',region_table)
(PAPER/'sections/05_problem_two.tex').write_text(chapter,encoding='utf-8')

proof=r'''\FloatBarrier\clearpage
\section{第二问数学论证与搜索边界}\label{app:q2math}
下述结论限于指定工作模型；它们不证明真实人手严格服从模型，也不证明新环境上校正一定改善。
\subsection{离散化与未来记录方差}
速度衰减SDE的精确离散化、过程协方差半正定性已在附录\ref{app:discretization}推导，不重复正文。
写$E_h=e^{-\gamma h}$、$a_h=(1-E_h)/\gamma$，单轴后验块为
$P_\ell=\left[\begin{smallmatrix}P_{pp}&P_{pv}\\P_{pv}&P_{vv}\end{smallmatrix}\right]$，则
\begin{equation}
P_{pp}(h)=P_{pp}+2a_hP_{pv}+a_h^2P_{vv}+Q_{pp}(h),\qquad
v^{\rm ref}(h)=P_{pp}(h)+r_d.
\end{equation}
后式要求未来测量噪声独立于状态误差。若目标是潜在无噪声位置，不再加$r_d$。
工作方差与第四章Student散布$T_{d,h}V_{t,h}$、密度协方差$2T_{d,h}V_{t,h}$及经验区域形状$2V_{t,h}$各有含义，不能互换。

\subsection{迟到观测按采集时刻更新}
在$\ell$已有后验、$c$采集、$a=c+\delta_{\rm obs}$到达且无中途插入观测时，
\begin{align}
\hat x_c^-&=F_{c-\ell}\hat x_\ell^+, &P_c^-&=F_{c-\ell}P_\ell^+F_{c-\ell}^{\top}+Q_{c-\ell},\\
\nu_c&=z_c-H_{\rm obs}\hat x_c^-, &S_c&=H_{\rm obs}P_c^-H_{\rm obs}^{\top}+R_d,\\
K_c&=P_c^-H_{\rm obs}^{\top}S_c^{-1},&\hat x_c^+&=\hat x_c^-+K_c\nu_c.
\end{align}
Joseph更新与传播给出
\begin{align}
P_c^+&=(I-K_cH_{\rm obs})P_c^-(I-K_cH_{\rm obs})^{\top}+K_cR_dK_c^{\top},\\
\hat x_t&=F_{t-c}\hat x_c^+,\qquad P_t=F_{t-c}P_c^+F_{t-c}^{\top}+Q_{t-c},\quad t\ge a.
\end{align}
这些式子正是对已返回历史顺序滤波，再传播至$t$。把$z_c$当作$z_a$会将创新改为$z_c-H\hat x_a^-$，
对应不同观测模型。多在途乱序情形须历史重放或平滑，本轮简化不能直接覆盖它。

\subsection{协方差的时序依赖与风险恒等式}
固定$F,Q,H,R$和观测时序，
\begin{equation}
P_k^-=F_kP_{k-1}^+F_k^{\top}+Q_k,\qquad
P_k^+=P_k^--P_k^-H^{\top}(HP_k^-H^{\top}+R_k)^{-1}HP_k^-
\end{equation}
不含$z_k$，故由归纳法其数值轨迹与观测坐标无关。
但自适应请求时序本身可依赖历史；这不表示真实误差与速度无关，也不适用于任意随数据调整$Q,R$的模型。
对任意二阶矩有限的条件误差$e$，令$\mu_e=\mathbb E[e\mid\mathcal I]$，展开平方得
\begin{equation}\label{eq:q2biasvariance}
\mathbb E[\|e\|^2\mid\mathcal I]
=\operatorname{tr}\operatorname{Cov}(e\mid\mathcal I)+\|\mu_e\|^2.
\end{equation}
交叉项期望为零。只有$\mu_e=0$且工作方差正确时，风险才等于$3v^{\rm ref}$。
速度—信息年龄项尺度为位置平方，但不能由式\eqref{eq:q2biasvariance}推导出真实偏差一定具有该形式。
非负系数和正则化属于建模限制，其必要性仍靠环境外决策回放判断。

\subsection{有限行动树的最优性与净行动差}
令$\widetilde{\mathcal T}_k(s,u)$为本轮期望矩工作转移。它替代未来随机观测分支，因此正文$\widetilde{\mathbb E}$可理解为在该确定摘要上的评价，
并非真实过程的完整条件期望；一般也不能令$\mathbb E[U(s')]=U(\mathbb E[s'])$。
终点代价为零。固定第一个合法动作后，剩余最小代理代价按定义为$U_{k+1}$，故
\begin{equation}
U_k(s)=\widehat L(s)/N+min_{u\in\mathcal A_k(s)}
\{\lambda_{\rm int}u+U_{k+1}(\widetilde{\mathcal T}_k(s,u))\}.
\end{equation}
从终点逆向归纳，即得给定当前状态和代理模型下的最优有限行动序列。
真实到达后重规划及额外行动校正不构成真实POMDP的同一最优性定理。
日志分支$Q$省略了两动作共享的当期损失，因而
\begin{equation}
G^0=Q^0(s,0)-Q^0(s,1)
=U_{k+1}(\widetilde{\mathcal T}(s,0))-\lambda_{\rm int}-U_{k+1}(\widetilde{\mathcal T}(s,1)).
\end{equation}
费用已计一次。来不及影响窗内评分的包仍收费；它不是额外的非法动作。
在非负费用的基础代理中此请求不优于等待，平局优先等待，而不是事后删除违规结果。

\subsection{未来速度均值的二阶矩}
工作创新满足$\widetilde{\mathbb E}\nu_c=0$、$\widetilde{\mathbb E}\nu_c\nu_c^{\top}=S_c$时，
\begin{align}
\widetilde{\mathbb E}\|\hat v_c^+\|^2
&=\widetilde{\mathbb E}\|\hat v_c^-+K_{v,c}\nu_c\|^2\\
&=\|\hat v_c^-\|^2+\operatorname{tr}(K_{v,c}S_cK_{v,c}^{\top}).
\end{align}
零均值使交叉项消失，二次型期望给出迹项；各轴相同时为$3K_{v,c}^2S_c$。
它只服务于未来损失代理，不建立多时距Student误差的联合生成模型。

\subsection{固定续行标签与两层回退}
对固定算法$\pi_0$，定义$Q^{\pi_0}(s,u)=\mathbb E[C^{\pi_0}(s,u;\Omega)\mid s]$。
本轮两分支共用同一记录，延迟和通道固定；无须另外虚构随机观测轨迹。
请求不改变人的运动，才允许将记录用于两种信息安排的配对。
这种设计不自动给出真实机器人反事实的无偏估计；续行规则改变，标签含义也改变。

加性修正器以训练分位结点构造分段线性基，拟合$G^{\rm replay}-G^0$，并用训练1\%／99\%分位截尾和固定正则化。
环境留一模型的分歧定义为$\hat\sigma_g(s)=\operatorname{sd}_e[g_\phi^{(-e)}(s)]$。
候选动作不同于原风险DP时，只有支持域和$|\widehat G|>\kappa\rho\hat\sigma_g$同时满足才翻转，
否则保留原风险DP。资源条件未验收则直接走协方差DP，两种退回不可混写。

若另有已知误差界$|\widehat G-G^{\pi_0}|\le\varepsilon$，则$\widehat G>\varepsilon$蕴含$G^{\pi_0}>0$。
此外，符号选择错误时有
\begin{equation}
|G^{\pi_0}|\,\mathbf1\{\operatorname{sign}\widehat G\ne\operatorname{sign}G^{\pi_0}\}
\le |\widehat G-G^{\pi_0}|.
\end{equation}
证明仅需分两种异号情形。它解释为何应检验行动差，但本轮$\hat\sigma_g$没有被证明是$\varepsilon$上界，
也不能由单步固定续行误差界推出执行新策略后的全窗保证。

\subsection{路径区域的经验膨胀}
第一问经验球半径为$r_{ik}^{(0)}=\sqrt{2c_{.95,d,h}v_{ik}^{\rm ref}}$，不以密度温度替代。
固定策略后，定义$m_i=\max_{k\in\mathcal K_i}\|z_{ik}^{\rm ref}-\hat p_{ik}\|^2/(r_{ik}^{(0)})^2$，
按环境—记录—手—窗口等权取经验95\%分位数$c\ge1$，再令$r_{ik}^{\rm path}=\sqrt c\,r_{ik}^{(0)}$。
$m_i\le c$恰等价于该窗所有被评分检查点都落入区域，不包括检查点之间的轨迹。
对覆盖事件$A_k$，不依赖独立性有
\begin{equation}
\max\{0,1-\textstyle\sum_k[1-P(A_k)]\}\le P(\cap_k A_k)\le\min_kP(A_k).
\end{equation}
单点95\%不能推出整窗95\%。相关窗口、四个校准环境及主动策略诱导的分布变化，也不满足普通独立同分布共形保证的直接使用条件。

\subsection{搜索评估及未实施的改进方向}
对于固定外部最小化目标$f$，GP给出均值$\mu_\theta$、标准差$\sigma_\theta$，令$f_*$为已见最小值，
$z=(f_*-\xi-\mu_\theta)/\sigma_\theta$，则从正部改进的积分得到
\begin{equation}
\operatorname{EI}(\theta)=(f_*-\xi-\mu_\theta)\Phi(z)+\sigma_\theta\varphi(z),\quad\sigma_\theta>0.
\end{equation}
本轮固定核GP-EI使用$\xi=0.005$，三个种子各12次逻辑候选、共享前四点；
缓存影响墙钟，故只比较等候选次数，不声称计算时间公平优势。
这一结果只限定当前搜索域和预算，不证明BO普遍无效或参数全局最优。

剩余步数$m\le9$时，对任意比例$r>8/9$均有$\lceil rm\rceil=m$，说明这一段搜索参数存在行为等价。
新增搜索次数不一定改变策略。若后续研究，应先去重实际规划长度，再检查决策边界附近的误判、
固定续行到最终续行的标签漂移及简单符号／排序损失；本次不重新训练排名器，也不将这些方向写成新成果。
'''
(PAPER/'sections/10_q2_derivations.tex').write_text(proof,encoding='utf-8')

main=(PAPER/'main.tex').read_text(encoding='utf-8').replace('中文展开稿：第一、二问完成，第三问待续','中文逻辑重构稿：第一、二问完成，第三问待续')
main=main.replace(r'\input{sections/09_appendices}',r'\input{sections/09_appendices}'+'\n'+r'\input{sections/10_q2_derivations}')
main=main.replace(r'\appendix',r'\appendix'+'\n'+r'\addtocontents{toc}{\protect\setcounter{tocdepth}{1}}')
main=main.replace(r'\bibitem{bo}',r'''\bibitem{mandi} Mandi, J., Bucarey, V., Mulamba, M., Guns, T.
Decision-Focused Learning: Through the Lens of Learning to Rank.
Proceedings of ICML, PMLR 162:14935--14947, 2022.
\bibitem{randomsearch} Bergstra, J., Bengio, Y.
Random Search for Hyper-Parameter Optimization. Journal of Machine Learning Research, 13:281--305, 2012.
\bibitem{bo}''')
main=main.replace('\\url{https://papers.neurips.cc/paper_files/paper/2012/hash/05311655a15b75fab86956663e1819cd-Abstract.html}.','').replace('\\url{https://proceedings.mlr.press/v235/zhou24l.html}.','')
(PAPER/'main.tex').write_text(main,encoding='utf-8')
notation=(PAPER/'sections/03_notation.tex').read_text(encoding='utf-8').replace(r'\hat\sigma_G',r'\hat\sigma_g').replace('环境留一修正器预测分歧',r'环境留一残差修正器预测分歧（未乘$\rho$）')
(PAPER/'sections/03_notation.tex').write_text(notation,encoding='utf-8')

# Separate Markdown mirrors: no editorial placeholders or manual equation numbers.
def mdtable(text,region=False):
    if region:headers=['划分','原覆盖%','再校准覆盖%','原半径','再校准半径'];source=rr
    else:headers=['方法','验证MSE','验证MDE','旧测MSE','旧测MDE','请求'];source=rows
    return '\n'.join(['|'+'|'.join(headers)+'|','|'+'|'.join(['---']*len(headers))+'|']+['|'+'|'.join(x.replace('\\','').strip().split(' & '))+'|' for x in source])
def markdown(tex):
    aux=PAPER/'build/main.aux'
    refs={'eq:q2delay':'5.2','eq:q2bellman':'5.5','eq:q2biasvariance':'G.8','app:q2math':'G','app:discretization':'A'}
    if aux.exists():refs.update(dict(re.findall(r'\\newlabel\{([^}]+)\}\{\{([^}]+)\}',aux.read_text(encoding='utf-8'))))
    cites={key:str(i+1) for i,key in enumerate(re.findall(r'\\bibitem\{([^}]+)\}',main))}
    pdf_link=str((WORK/'第五章_中文重构阅读版.pdf').resolve()).replace('\\','/')
    t=tex.replace(framework,'\n[图5.1：总体框架（PDF第1页）]('+pdf_link+')\n').replace(timeline,'\n[图5.2：请求—采集—到达时间线（PDF第2页）]('+pdf_link+')\n').replace(main_table,mdtable(main_table)).replace(region_table,mdtable(region_table,True))
    t=re.sub(r'\\begin\{figure\}.*?\\end\{figure\}',lambda m:'\n![行动机制与迁移边界]('+str((PAPER/'figures/q2_v2_mechanism.png').resolve()).replace('\\','/')+')\n',t,flags=re.S)
    for c,h in [('section','#'),('subsection','##'),('subsubsection','###')]:t=re.sub(r'\\'+c+r'\{([^{}]+)\}',lambda m:h+' '+m[1]+'\n',t)
    t=re.sub(r'\\label\{[^}]+\}','',t).replace(r'\FloatBarrier','').replace(r'\clearpage','').replace(r'\%','%')
    t=re.sub(r'\\begin\{(equation|align)\}',lambda m:'\n$$\n'+(r'\begin{aligned}' if m[1]=='align' else ''),t);t=re.sub(r'\\end\{(equation|align)\}',lambda m:(r'\end{aligned}' if m[1]=='align' else '')+'\n$$\n',t)
    t=re.sub(r'\\texttt\{([^}]+)\}',lambda m:'`'+m[1].replace(r'\_','_')+'`',t);t=re.sub(r'\\emph\{([^}]+)\}',lambda m:'**'+m[1]+'**',t)
    t=re.sub(r'\\eqref\{([^}]+)\}',lambda m:'（'+refs[m[1]]+'）',t);t=re.sub(r'\\ref\{([^}]+)\}',lambda m:refs[m[1]],t)
    t=re.sub(r'\\cite\{([^}]+)\}',lambda m:'['+','.join(cites[k] for k in m[1].split(','))+']',t)
    return t
md=markdown(chapter);count=[0]
def heading(m):count[0]+=1;return '## 5.'+str(count[0])+' '+m[1]
md=re.sub(r'^## ([^\n]+)',heading,md,flags=re.M)
bib=main.split(r'\begin{thebibliography}',1)[1].split(r'\end{thebibliography}',1)[0]
bib_items=re.split(r'\\bibitem\{[^}]+\}',bib)[1:]
md_refs='\n\n## 参考文献（与整稿编号一致）\n\n'+'\n\n'.join(f'[{i+1}] '+re.sub(r'\s+',' ',s.replace(r'\&','&')).strip() for i,s in enumerate(bib_items))+'\n'
md_refs=re.sub(r'\\url\{([^}]+)\}',lambda m:'[原始来源]('+m[1]+')',md_refs)
(WORK/'第五章_中文重构稿.md').write_text(md+md_refs,encoding='utf-8');(WORK/'第二问_数学推导与搜索边界.md').write_text(markdown(proof)+md_refs,encoding='utf-8')
manifest=dict(kind='writing_only_no_new_model_experiments',old_paper=str(OLD.relative_to(ROOT)),new_paper=str(PAPER.relative_to(ROOT)),Q1_body_unchanged=sha(OLD/'sections/04_problem_one.tex')==sha(PAPER/'sections/04_problem_one.tex'),source_results={str(p.relative_to(ROOT)):sha(p) for p in [RES/'final_policy.json',RES/'final_freeze.json',RES/'evaluation_summary.csv',RES/'heldout_action_diagnostics.csv',RES/'path_recalibration_summary.csv']},new_official_files_identical=update['all_existing_copies_byte_identical'])
(WORK/'audit/写作来源与不变项.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print('Writing v2 generated; Q1 and experimental inputs unchanged:',manifest['Q1_body_unchanged'])
