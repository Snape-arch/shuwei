from policy_v3 import *
import shutil,platform
def table_md(frame):
    def cell(x):return '—' if pd.isna(x) else f'{x:.3f}' if isinstance(x,(float,np.floating)) else str(x)
    return '\n'.join(['| '+' | '.join(map(str,frame.columns))+' |','| '+' | '.join(['---']*len(frame.columns))+' |']+['| '+' | '.join(cell(x) for x in row)+' |' for row in frame.itertuples(index=False,name=None)])
def main():
    roles=['validation','transfer','confirmation','precision'];S={k:pd.read_csv(RES/f'summary_{k}.csv').set_index('method') for k in roles};timing=pd.read_csv(RES/'matched_timing_summary.csv').set_index('method');names={'v2_adaptive':'上一版自适应','adaptive_clean':'无反馈干净消融','base64':'固定64情景','base128':'固定128情景','feedback_adaptive':'自然反馈＋自适应','feedback_point_s1':'自然反馈＋固定64','feedback_moments':'后验方差加噪','feedback_naive':'无收缩反馈','affine_calibrated':'仿射时长校正','certified64':'有限轮置信比较','V_L3_s0.5':'三级前沿价值修正','deep64':'条件第二动作优化','cvar10':'CVaR混合0.10','cvar25':'CVaR混合0.25'}
    selected='feedback_adaptive';a=S['precision'].loc[selected];old=S['precision'].loc['v2_adaptive'];clean=pd.read_csv(RES/'effects_vs_clean.csv');clean=clean[(clean.role=='precision')&(clean.method==selected)].iloc[0];folds=pd.read_csv(RES/'transfer_folds.csv').set_index('method');full=S['validation'];rows=[]
    for m in ['v2_adaptive','adaptive_clean','base64','base128','feedback_point_s1',selected,'feedback_moments','feedback_naive','affine_calibrated','certified64','V_L3_s0.5','deep64','cvar10','cvar25']:
        rows.append({'方案':names[m],**{k:100*S[k].loc[m,'rate'] if m in S[k].index else np.nan for k in roles}})
    compact=pd.DataFrame(rows);compact.to_csv(RES/'delivery_comparison.csv',index=False,encoding='utf-8-sig')
    report=f'''# 第三问第三轮：最终模型与完整验证结果

更新：2026-11-22。最终方案在首批新增种子前冻结；首批30种子后仅追加预登记固定120种子进行精度确认，参数和选择均未改变。

## 最终采用方案

**合法前缀条件时长模型＋任务族自然反馈贝叶斯校正＋16/32/64共同情景自适应滚动调度，最小预留0.2秒，不购买额外复核。**

新增120个种子的独立任务分配评价中，加权准时率从{100*old.rate:.3f}%提高至{100*a.rate:.3f}%，提升{100*a.gain:.3f}个百分点，配对种子块95%区间为[{100*a.ci_low:.3f}, {100*a.ci_high:.3f}]个百分点。无反馈干净消融为{100*S['precision'].loc['adaptive_clean','rate']:.3f}%；相对该消融提升{100*clean.gain:.3f}个百分点，区间[{100*clean.ci_low:.3f}, {100*clean.ci_high:.3f}]。

此处“最终”指依据既定跨环境门槛、验证主指标及计算量规则选择的推荐方案。它有小幅可复现的平均收益，保持低情景评价量；未证明全局最优，也没有在每个映射、尾部指标或所有已比较设置上都取得最高数字。

## 从瓶颈到改进的逻辑

基础随机滚动已经续接至场景终点；增加规划深度的实际改动应是优化后续动作或修正启发式剩余价值。55个验证设置、16个时长留一环境以及两组环境隔离调度表明，固定分布的跨环境偏差是比模拟精度更突出的限制。

题目允许任务完成后返回实际服务时长。原有重排主要更新当前时间和完成集合；本轮进一步把反馈用于学习任务族时长分布。先在训练环境中估计对数时长偏移的先验尺度，执行后用含最短时长截断项的似然更新族后验，再以其后验均值修正后续任务预测。少量反馈受到先验收缩，避免一次异常服务改变整族判断；每次试验重新初始化。

官方任务源仍按任务独立有放回抽样。这里学习的是未知族分布参数，没有添加官方不存在的共同任务冲击。执行反馈无需复核费用，贝叶斯计算仍消耗现实运行时间。

完整推导见[建模逻辑与数学论证](建模逻辑与数学论证.md)，连续论文表达见[第六章LaTeX](../论文/chapter6.tex)。

## 评价设计与选择

| 层次 | 样本与用途 |
|---|---|
| 训练 | 16环境、246个源区间；时长16折留一，仿射校正嵌套留一；终端价值632条训练标签；反馈先验仅由训练折外误差估计。 |
| 完整验证 | 55方案×3任务集×5时长映射×30种子＝24750次；逐次和逐动作结果保存。 |
| 环境迁移 | 2组各8环境，基础时长、校正、价值函数和反馈先验全部仅在另一组训练；18方案×2折×3任务集×5映射×6种子＝3240次。 |
| 首批冻结确认 | 10个预定对照×3任务集×5映射×30新种子＝4500次；最终模型已在此前冻结。 |
| 固定精度追加 | 首批区间包含零后，预登记120个新种子、4个必要对照，固定7200次后结束；不调参，不以显著性为提前停止条件。 |

正式比较合计39690次，另有筛查、训练轨迹和顺序计时。新增种子继续使用已经查看过的4个测试环境，只检验新任务分配，不能写成新环境盲测或官方最终测评。

独立核算重建了467903个动作的源抽样、合法前缀、释放与前置、设备占用、费用和全部共同指标，并从可见历史重算107814次反馈后验；违规动作数为零。第一、二轮冻结文件未改动。

选择先要求在两组环境隔离实验中，汇总均值相对上一版不下降；再在通过该门槛的候选中，取验证主指标距离最高值不超过0.2个百分点、实际动作--情景评价量最小者。该规则在查看新增确认结果前落实并冻结。

## 主要对照

表中数值为加权准时率（%），列名对应上述四层评价；空项表示该候选未安排该层实验。

{table_md(compact.rename(columns={'validation':'完整验证','transfer':'环境隔离','confirmation':'首批30种子','precision':'追加120种子'}))}

最终方案：验证{100*S['validation'].loc[selected,'rate']:.3f}%、两组环境均值{100*S['transfer'].loc[selected,'rate']:.3f}%、首批新种子{100*S['confirmation'].loc[selected,'rate']:.3f}%、固定120种子{100*a.rate:.3f}%。各源池难度不同，不把不同列的绝对下降解释为参数更新失败。

两组环境中，上一版分别为{100*folds.loc['v2_adaptive','0']:.3f}%、{100*folds.loc['v2_adaptive','1']:.3f}%，最终方案分别为{100*folds.loc[selected,'0']:.3f}%、{100*folds.loc[selected,'1']:.3f}%。两组均值均不下降，但只有两组固定池、六个种子，不能据此推断任意新环境的普遍优势。

## 改造分别是否有效

- **自然反馈族后验：保留。** 三类主要评价及120种子精度追加的均值方向一致；与无反馈干净实现的比较支持分布更新带来的贡献。先验P/A/L尺度为0.816938/0.709122/0.799564，采用81点有限网格；完成反馈只使用已返回时长和已披露前缀。
- **自适应情景分配：保留。** 在120种子中，自然反馈固定64方案为{100*S['precision'].loc['feedback_point_s1','rate']:.3f}%，自适应方案为{100*a.rate:.3f}%；后者实际评价{a.work:.1f}个动作--情景对，比同反馈固定64的{S['precision'].loc['feedback_point_s1','work']:.1f}减少{100*(1-a.work/S['precision'].loc['feedback_point_s1','work']):.1f}%。收益极接近，计算量明显减少。
- **有限轮置信动作识别：作为有边界的统计对照。** 处理了三次观察和动作对的多重比较；64粒子下往往难以认证，未带来主指标提升。达到预算上限仍未认证的动作如实标记，不把经验1.5SE称为95%保证。
- **终端价值：不纳入最终方案。** 训练折外均方误差从0.017416降至0.014299，验证主指标及环境迁移未获得对应收益。教师残差标签、模型误差、状态访问分布和决策边界之间存在差异。
- **第二动作优化：不纳入最终方案。** 内层独立样本选择第二动作，外层配对评价，避免预见；有限8×8采样和窄候选束引入噪声，额外计算未转化为收益。不能由这一负结果推出所有多阶段方法无效。
- **仿射时长校正：保留为局限性证据。** 验证和首批确认的绝对分数更高，但环境迁移相对上一版下降{100*abs(S['transfer'].loc['affine_calibrated','gain']):.3f}个百分点，嵌套Brier由0.178178恶化到0.195611，因此不按单一源池高分改选。最终方案也不宣称是首批确认的最高分候选。
- **信息收缩：不替换主基座。** 训练阈值评分选出P/A/L强度1/0/1，但统计预测诊断与调度排序改善并不等价。
- **CVaR混合：不作为本题主优化目标。** 平均准时率降低；风险偏好改变时应重新设定目标并评价，不能事后挑选另一指标宣称成功。
- **无收缩反馈、方差加噪：不保留。** 前者在部分池有效但验证明显下降，后者把参数不确定性近似为独立时长噪声后过度改变调度。最终点后验校正的经验稳定性更好。

## 不确定性、灵敏度与代价

所有差值区间使用10000次配对种子块Bootstrap，一次重抽样保留该种子对应的全部任务集、映射及固定环境折。区间反映固定源池下的任务分配波动；55方案的验证区间不作选择后无偏推断，冻结后的120种子主对照提供独立确认。

首批30种子增益为{100*S['confirmation'].loc[selected,'gain']:.3f}个百分点，95%区间[{100*S['confirmation'].loc[selected,'ci_low']:.3f}, {100*S['confirmation'].loc[selected,'ci_high']:.3f}]，包含零。固定120种子结果单独报告，没有覆盖或合并替换首批结果。

五组(α,β)映射与三任务集的15格灵敏度表、先验尺度0.5/1/2消融、无收缩及方差近似消融、固定32/64/128/256粒子与不同续接规则均保存。平均收益不意味着每一格都有提升。

顺序交错计时采用三个任务集、四个固定种子、三轮重复、五个策略，共180次计时。包含后验更新，排除模拟器记账：上一版{timing.loc['v2_adaptive','mean_ms']:.2f} ms，最终方案{timing.loc[selected,'mean_ms']:.2f} ms，同反馈固定64为{timing.loc['feedback_point_s1','mean_ms']:.2f} ms。最终方案比上一版增加{100*(timing.loc[selected,'mean_ms']/timing.loc['v2_adaptive','mean_ms']-1):.1f}%现实计算时间；不宣传为运行时间全面占优。早期验证日志policy_ms是规划核心时间，未含反馈更新；正式时延比较使用外层完整计时。

120种子的最差20%加权准时率均值，最终方案为{100*a.bottom20:.3f}%，上一版为{100*old.bottom20:.3f}%，没有提高。故当前贡献是平均准时收益和较低情景评价量，不是已验证的尾部风险改善。

## 可以写入论文的创新点

1. 从环境迁移误差提出任务族时长偏移，以合法执行反馈更新单次任务序列内的族后验，建立预测--执行--分布校正--重排的闭环。
2. 在最短源时长约束下保留完整截断似然；用训练折外环境误差设定收缩先验，抑制少量反馈过度调整。
3. 将更新分布接入共同情景、存活候选内的自适应计算，使质量改进与计算量取舍有可核查的消融证据。
4. 用环境隔离、冻结新增分配、固定精度追加和逐事件合法性核算验证增益，同时保留不支持的复杂扩展。

数学贡献与经验贡献分开：最小预留的条件弱支配、后验的非预见性、免费反馈最优信息价值非负可论证；具体启发式的平均收益由实验支持。算法仍是近似滚动，不是完整求解贝叶斯自适应MDP。

## 全部55方案验证结果

排序仅为展示。没有迁移评价的设置不参与最终跨环境门槛选择；高预算设置单列诊断。rate单位为%，gain及ci上下界单位为百分点，work为每次试验的动作--情景评价次数。完整逐种子指标见results，原工程预检另行隔离。

{table_md(full.reset_index()[['method','rate','gain','ci_low','ci_high','work']].assign(rate=lambda x:x.rate*100,gain=lambda x:x.gain*100,ci_low=lambda x:x.ci_low*100,ci_high=lambda x:x.ci_high*100))}
'''
    (R/'报告/第三轮_最终模型与验证结果.md').write_text(report,encoding='utf-8')
    texrows=[]
    for row in rows[:6]+[rows[8]]:
        vals=['---' if pd.isna(row[k]) else f'{row[k]:.3f}' for k in roles];texrows.append(row['方案']+' & '+' & '.join(vals)+r' \\')
    body=r'''\section{问题三：自然反馈驱动的随机滚动调度}
\subsection{问题分析与求解思路}
任务执行时长无法直接从短前缀确定，而执行顺序又影响预算、设备位置、前置关系和后续任务的准时机会。因此，以合法前缀建立条件时长分布，在每个事件时刻比较可行动作，并模拟其后续完整任务序列\cite{saa,dynamic}。目标为
\begin{equation}\max_\pi\ \mathbb E\left[\frac{\sum_i w_i\mathbf1\{C_i\le d_i,\ i\text{完成}\}}{\sum_iw_i}\right].\end{equation}
其中$w_i,d_i,C_i$分别为任务权重、截止时刻和完成时刻，$\pi$只能依赖当时已经披露的信息。时间上限、费用预算、任务释放、前置关系和单设备占用均作为硬约束。

基础滚动对每个首动作均续接至场景终点，后续使用固定启发式。增加粒子只能减小该模拟模型下的价值估计误差。跨环境诊断发现，时长分布偏移仍会系统性改变排序。为此，利用题目允许的执行完成反馈，在一次试验内学习任务族的时长偏移，并将更新后的分布用于下一轮决策。图\ref{fig:logic3}给出闭环。
\begin{figure}[htbp]\centering\includegraphics[width=\linewidth]{../figures/01_model_logic.pdf}\caption{合法历史、族分布更新与自适应滚动调度的闭环。}\label{fig:logic3}\end{figure}

\subsection{合法信息与条件时长分布}
设$\mathcal F_t$为当前合法信息，包括时间、费用、设备区域、完成与尝试集合、公开任务属性、已披露运动前缀和已返回服务时长。状态还包含由这些信息更新的任务族参数后验。策略不接收源记录身份、未披露前缀或未执行任务真实时长。

源时长$D_i\ge1.2$，服务时长为$p_i=\alpha D_i+\beta$。对三级允许前缀分别提取六个主成分，与$Y_i=\log D_i$建立同一个收缩高斯联合模型。已观测部分为$X_O=x_O$时，条件参数为
\begin{align}
m_i&=\mu_Y+\Sigma_{YO}\Sigma_{OO}^{-1}(x_O-\mu_O),\\
s_i^2&=\Sigma_{YY}-\Sigma_{YO}\Sigma_{OO}^{-1}\Sigma_{OY}.
\end{align}
再将条件分布截断至$Y_i\ge\ell=\log1.2$。同一个联合模型用于三级前缀模拟，保持信息演化的一致性。最终策略不购买额外复核，反馈更新使用已经合法披露的0.2秒前缀。

\subsection{预留决策的结构化简}
服务从$s_i$开始，实际完成于$s_i+p_i$，设备再次可用时刻为$s_i+\max(p_i,b_i)$，执行费用含$0.1b_i$，且$b_i\ge0.2$。在题目规定的准时率目标下，缩小预留不改变实际完成时刻，却放宽准入与费用条件，并使设备更早可用。通过等待可重现原预留策略的后续时刻和动作，因而$b_i=0.2$在可达最优准时收益上条件弱支配较大预留。

这一化简不要求超时量同时改善。若另加超时惩罚或改变预留规则，应重新分析。化简后只需比较执行一个当前可行任务、等待下一释放、停止三类动作。

\subsection{基于自然反馈的任务族分布更新}
\subsubsection{从环境偏移建立参数后验}
官方按任务独立有放回抽取源记录。模型保留该生成机制，并用任务族参数$\theta_f$描述对当前族时长规律的认识不确定性：
\begin{equation}Y_i\mid X_i,\theta_f\sim\mathcal N(m_i+\theta_f,s_i^2),\qquad Y_i\ge\ell.\end{equation}
这使同族完成任务的反馈能够帮助判断后续任务，无需假定官方额外设置共同随机冲击。先验由训练环境留一预测的组均值残差估计，扣除组内噪声并收缩至汇总方差，得到
\begin{equation}(\tau_P,\tau_A,\tau_L)=(0.816938,0.709122,0.799564).\end{equation}
实现采用81点网格$\Theta=\{-2,-1.95,\ldots,2\}$，先验权重为$\pi_{f,0}(\theta)\propto\exp[-\theta^2/(2\tau_f^2)]$，即有限支持的离散正态形状近似。每次试验重新初始化。

\subsubsection{含最短时长约束的更新}
完成任务$j$返回$p_j$后，重建$y_j=\log[(p_j-\beta)/\alpha]$。令$\mathcal C_f(t)$仅包含此前已经返回完整反馈的同族完成任务，似然为
\begin{equation}L_j(\theta)=\frac{\phi((y_j-m_j-\theta)/s_j)}{s_j\Phi((m_j+\theta-\ell)/s_j)}\mathbf1_{y_j\ge\ell}.
\end{equation}
截断归一化项随$\theta$改变，更新时予以保留。后验为
\begin{equation}\pi_{f,t}(\theta)=\frac{\pi_{f,0}(\theta)\prod_{j\in\mathcal C_f(t)}L_j(\theta)}{\sum_{u\in\Theta}\pi_{f,0}(u)\prod_{j\in\mathcal C_f(t)}L_j(u)}.\end{equation}
用$\widehat\theta_{f,t}=\sum_{u\in\Theta}u\pi_{f,t}(u)$修正联合模型中$Y$的均值，协方差保持不变，再抽取后续时长情景。先验限制少量异常反馈造成的过度调整，反馈增多后似然逐渐发挥作用。实现重算可见历史的对数权重，避免重复计入同一任务。

该更新对$\mathcal F_t$可测；只要后续模拟和动作选择依赖这些量，策略便保持非预见性。获得免费反馈的最优策略类包含忽略反馈的原策略，最优信息价值非负。但后验均值代入、有限粒子和启发式续接仍是近似，具体收益由实验检验。场景终点截断的执行不产生下一决策，没有将其隐藏完整时长输入更新。

\subsection{共同情景下的自适应动作比较}
对每个候选动作$a$，用共同情景计算其首动作及完整因果续接的归一化准时回报$r(a,\omega_m)\in[0,1]$。首批使用16个情景，在存活候选中确定领先者$a^*$；若
\begin{equation}\overline{r(a)-r(a^*)}+1.5\frac{s_{a,a^*}}{\sqrt n}<0,\end{equation}
则不再为$a$分配后续评价，其余候选增加至32、64。达到上限后在存活集合中选择；主目标相同时依次比较完成、拖期和费用。每次生成64条共同路径，实际节省来自减少动作--情景续接评价。

该1.5倍标准误门槛是经验计算规则。另实现三次预定观察、全部动作对联合覆盖的Hoeffding--经验Bernstein候选\cite{maurer2009}，与时间一致置信序列作概念区分\cite{howard2021}。它在64粒子内经常无法认证，故保留为统计对照，不将其保证附加到最终经验算法上。

\subsection{环境隔离与冻结实验设计}
训练集含16个环境、246个源区间。时长模型采用环境留一诊断；仿射校正采用嵌套环境留一；终端价值由环境隔离的教师轨迹构建632条标签。反馈先验仅用训练折外误差。调度迁移评价将16环境分成两组各8个，分别用另一组拟合全部参数；每个持出组包含P/A/L源池。

55个方案在3个任务集、5组时长映射、30个共同种子上完成24750次验证；18个方案完成3240次环境隔离评价。先要求迁移汇总均值相对原方案不下降，再在验证主指标距最高值0.2个百分点内选择动作--情景评价量最小者，冻结自然反馈自适应方案。

随后对10个预定对照完成30个新种子、4500次确认。首批区间包含零后，固定模型和参数，再登记120个新种子及4个必要对照，完成固定7200次精度追加后结束。两批确认使用已有4个测试环境的新分配，不代表新环境盲测。差值区间采用10000次配对种子块Bootstrap\cite{bootstrap}，保留同种子下的全部任务集和映射。

\subsection{结果、消融与模型选择}
表\ref{tab:q3main}给出主要对照，单位为加权准时率百分数。不同列使用不同源池与分配，列间绝对水平不直接比较。
\begin{table}[htbp]\centering\small\caption{主要模型比较；横线表示未安排该层评价。}\label{tab:q3main}\begin{tabular}{lrrrr}\toprule 方案 & 验证 & 环境迁移 & 新30种子 & 新120种子\\\midrule
__ROWS__
\bottomrule\end{tabular}\end{table}
冻结方案在120种子中的准时率为__NEW__\%，上一版为__OLD__\%，提升__GAIN__个百分点，95\%区间为[__LO__, __HI__]个百分点。相对无反馈干净实现提升__CGAIN__个百分点，区间[__CLO__, __CHI__]。这支持自然反馈学习对平均准时收益的贡献。

同反馈固定64情景方案的准时率为__POINT__\%，与自适应结果接近；后者评价量减少__SAVE__\%。顺序匹配计时中，上一版、最终方案、同反馈固定64分别为__TOLD__、__TNEW__、__TPOINT__ ms/次试验。更新分布增加现实运行成本，不能由评价量减少直接推出相对上一版更快。
\begin{figure}[htbp]\centering\includegraphics[width=.98\linewidth]{../figures/07_fixed_precision_confirmation.pdf}\caption{固定120种子的增益区间及计算消融。区间针对固定源池的新分配。}\end{figure}

终端残差模型的训练折外均方误差从0.017416降至0.014299，调度收益却未同步提升，说明预测残差拟合与动作价值改进之间仍有距离。额外第二动作优化、CVaR混合和不同启发式组合亦未通过最终选择。仿射校正在首批新分配上分数更高，但环境迁移均值下降2.066个百分点，嵌套Brier从0.178178恶化至0.195611，故未按单一源池高分改选。

\subsection{灵敏度、失效情形与衔接}
五组$(\alpha,\beta)$与三任务集构成15格灵敏度评价；另比较先验尺度0.5、1、2，无收缩更新、后验方差加噪和不同粒子预算。先验过宽或直接追随少量残差会放大局部异常；把参数方差全部转成独立时长噪声，也可能过度改变排序。

120种子中，最终方案最差20\%回报均值为__TAILNEW__\%，上一版为__TAILOLD__\%，尾部指标未改善。因此，本文贡献限定于当前源池下平均准时收益及情景计算量的取舍。两组迁移评价中均值均不下降，但其区间仍宽，不能推断任意新环境的保证。

最终方案采用位置偏移、有限网格和后验均值代入；多峰变化、时长尺度改变及族内异质性仍可能造成失配。模拟续接不继续学习假想反馈，因而并非完整的贝叶斯自适应动态规划。所有实验保留未支持的扩展，最终创新落在合法反馈驱动的分布学习与滚动决策闭环。
'''
    substitutions={'__ROWS__':'\n'.join(texrows),'__NEW__':f'{100*a.rate:.3f}','__OLD__':f'{100*old.rate:.3f}','__GAIN__':f'{100*a.gain:.3f}','__LO__':f'{100*a.ci_low:.3f}','__HI__':f'{100*a.ci_high:.3f}','__CGAIN__':f'{100*clean.gain:.3f}','__CLO__':f'{100*clean.ci_low:.3f}','__CHI__':f'{100*clean.ci_high:.3f}','__POINT__':f'{100*S["precision"].loc["feedback_point_s1","rate"]:.3f}','__SAVE__':f'{100*(1-a.work/S["precision"].loc["feedback_point_s1","work"]):.1f}','__TOLD__':f'{timing.loc["v2_adaptive","mean_ms"]:.2f}','__TNEW__':f'{timing.loc[selected,"mean_ms"]:.2f}','__TPOINT__':f'{timing.loc["feedback_point_s1","mean_ms"]:.2f}','__TAILNEW__':f'{100*a.bottom20:.3f}','__TAILOLD__':f'{100*old.bottom20:.3f}'}
    for x,y in substitutions.items():body=body.replace(x,y)
    (R/'论文/chapter6.tex').write_text(body,encoding='utf-8')
    preamble=r'''\documentclass[UTF8,a4paper,11pt]{ctexart}
\usepackage[margin=24mm]{geometry}
\usepackage{amsmath,amssymb,booktabs,graphicx,url,float,pdflscape}
\usepackage[hidelinks]{hyperref}
\setlength{\parindent}{2em}\setlength{\parskip}{2pt}\emergencystretch=2em
\setcounter{section}{5}
\begin{document}\input{chapter6.tex}
\clearpage\appendix
\section{配对比较与映射灵敏度}
未追加某层评价的候选在图中留空。统计区间均针对固定源池的任务分配波动。
\begin{figure}[H]\centering\includegraphics[width=\linewidth]{../figures/02_paired_effects.pdf}\caption{相对上一版的配对增益区间；验证、固定环境迁移与首批冻结确认分别展示。}\end{figure}
\begin{figure}[H]\centering\includegraphics[width=\linewidth]{../figures/03_mapping_sensitivity.pdf}\caption{最终方案相对上一版的15格时长映射灵敏度，单位为百分点。}\end{figure}
\begin{figure}[H]\centering\includegraphics[width=\linewidth]{../figures/05_feedback_ablation.pdf}\caption{反馈先验与近似方式消融。}\end{figure}
\clearpage\section{有限轮置信比较的适用范围}
设动作数为$A$，三次预定观察数为16、32、64，$K=3A(A-1)/2$，$\alpha_0=0.05$。对配对回报差$D_m\in[-1,1]$使用
\begin{align*}
h_n=\min\Bigg\{&\sqrt{\frac{2\log(4K/\alpha_0)}n},\\
&\sqrt{\frac{2s_D^2\log(8K/\alpha_0)}n}+\frac{14\log(8K/\alpha_0)}{3(n-1)}\Bigg\}.
\end{align*}
对动作对、观察次数、两个尾部及两种界分配失败概率，得到一次决策内的同时覆盖。领先动作对全部存活动作的下界达到$-\delta$时可报告近优认证，$\delta=0.005$；仅在其对某动作的下界超过$\delta$时淘汰该动作。预算用尽但未满足认证条件时报告预算终止。经验1.5SE主方案不使用这项保证。

这一覆盖要求拟合模型内情景独立，并以同一情景配对比较动作；不保证未知环境时长分布正确，不是全场景所有决策联合95\%保证，也不证明全局调度最优。加入截断终端残差时，归一化动作差范围扩大为$[-3,3]$，范围项乘3。时间一致置信序列提供另一类序贯构造\cite{howard2021}，本实验未实现其完整算法。

\section{计算与固定实例}
\begin{figure}[H]\centering\includegraphics[width=\linewidth]{../figures/04_computation.pdf}\caption{55方案验证与顺序完整计时，贝叶斯更新纳入运行时间。}\end{figure}
\begin{figure}[H]\centering\includegraphics[width=.93\linewidth]{../figures/06_predesignated_feedback_trace.pdf}\caption{固定采用S3、名义映射及首个新增种子2026112200展示反馈后验与执行轨迹，未按增益筛选实例。色带表示后验均值加减一个标准差。}\end{figure}
\clearpage\small\bibliographystyle{plain}\bibliography{references_core}
\end{document}
'''
    (R/'论文/第三问_第三轮中文章节预览.tex').write_text(preamble,encoding='utf-8');bib=(R.parent/'第二轮研究/论文/references_core.bib').read_text(encoding='utf-8')+r'''
@misc{maurer2009,author={Maurer, Andreas and Pontil, Massimiliano},title={Empirical Bernstein Bounds and Sample Variance Penalization},year={2009},eprint={0907.3740},archivePrefix={arXiv},doi={10.48550/arXiv.0907.3740},url={https://arxiv.org/abs/0907.3740},note={COLT 2009; verified 2026-11-22}}
@article{howard2021,author={Howard, Steven R. and Ramdas, Aaditya and McAuliffe, Jon and Sekhon, Jasjeet},title={Time-uniform, nonparametric, nonasymptotic confidence sequences},journal={The Annals of Statistics},volume={49},number={2},pages={1055--1080},year={2021},doi={10.1214/20-AOS1991},url={https://doi.org/10.1214/20-AOS1991}}
''';(R/'论文/references_core.bib').write_text(bib,encoding='utf-8')
    shutil.copy2(OUT/'duration_selected.pkl',RES/'duration_base_frozen.pkl');save(RES/'runtime_environment.json',dict(python=sys.version,platform=platform.platform(),numpy=np.__version__,pandas=pd.__version__,matplotlib=__import__('matplotlib').__version__,sklearn=__import__('sklearn').__version__))
    (R/'requirements.txt').write_text('numpy\npandas\nscipy\nscikit-learn\npyarrow\nmatplotlib\npillow\n',encoding='utf-8')
    intro=f'''# 第三问第三轮：当前交付入口

最终采用**自然反馈贝叶斯校正＋自适应随机滚动**。120个冻结后新增种子中，加权准时率{100*old.rate:.3f}% → {100*a.rate:.3f}%，提升{100*a.gain:.3f}个百分点，配对95%区间[{100*a.ci_low:.3f}, {100*a.ci_high:.3f}]。

- [最终结论、全部55方案及取舍](报告/第三轮_最终模型与验证结果.md)
- [建模逻辑、数学论证及边界](报告/建模逻辑与数学论证.md)
- [中文LaTeX章节预览](论文/第三问_第三轮中文章节预览.pdf)、[可合稿章节](论文/chapter6.tex)
- [最终模型与选择](results/final_policy_v3.json)、[新增评价前冻结清单](results/freeze_v3.json)
- [全部配对统计](results/paired_effects_all.csv)、[独立核算](results/integrity_audit_v3.json)、[120种子追加核算](results/integrity_audit_precision.json)
- [七组矢量图](figures/)、[新增文献逐条核验](资料/新增参考文献逐条核验.md)
- [120种子固定精度登记](results/precision_registration.json)

39690次正式比较，含24750次验证、3240次环境隔离、4500次首批冻结确认及7200次固定精度追加。此前工程预检和筛查单列，不进入正式分母。第一、二轮代码与冻结文件原样保留。

新增任务分配继续使用此前看过的4个测试环境，不能称作新环境盲测。末尾20%收益未改善，端到端耗时较上一版增加。所推荐方案是按跨环境门槛、验证主指标和计算量规则选择的均衡解；仿射校正在部分源池分数更高，但跨环境下降，完整保留。

## 目录

`scripts/`保存模型、训练、搜索、逐次核算、统计、绘图与写作脚本；`build/`保存Windows x64原生库；`results/runs_validation/`、`runs_confirmation/`、`runs_precision/`保存逐次和逐事件Parquet；`environment_transfer/`为两组完整隔离评价；`cv_fits/`含各折拟合参数及环境名单；`资料/工程预检/`保存未验收工程输出。

## 复现

解压完整包时保留目录关系，在项目根目录运行。继承前两轮已提取的343个前缀缓存与官方元数据，调度重放无需5.8GB原始包；重新提取特征才需原始数据。主模型副本为`results/duration_base_frozen.pkl`，运行仍按冻结路径加载第一轮同一模型，哈希可交叉核对。

```powershell
python 第三问/第三轮研究/scripts/run_v3.py verify
python 第三问/第三轮研究/scripts/verify_feedback.py
python 第三问/第三轮研究/scripts/run_v3.py validation
python 第三问/第三轮研究/scripts/run_v3.py confirmation
python 第三问/第三轮研究/scripts/run_precision.py
python 第三问/第三轮研究/scripts/audit_v3.py
python 第三问/第三轮研究/scripts/audit_v3.py --precision
python 第三问/第三轮研究/scripts/analyze_v3.py
python 第三问/第三轮研究/scripts/plot_v3.py
```

缺失批次补跑，已有批次复用。新数据版本复现实验时先建立独立输出目录，不覆盖本轮冻结；不要重跑setup、register、freeze或环境训练脚本改写历史登记。软件版本见runtime_environment.json，原生库针对Windows x64；跨平台需用同一C源重新编译并调整库加载。LaTeX使用XeLaTeX、BibTeX，再运行两遍XeLaTeX。

论文正文按“合法信息与时长分布—预留化简—自然反馈族后验—自适应动作比较—环境隔离与冻结设计—消融和灵敏度”展开。后续三问合稿时压缩附录和重复符号，再统一英译；原第二轮章节保留为历史稿。
''';(R/'README.md').write_text(intro,encoding='utf-8');print('REPORT AND LATEX WRITTEN',flush=True)
if __name__=='__main__':main()
