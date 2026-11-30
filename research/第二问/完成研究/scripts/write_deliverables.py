"""Chinese completion report and chapter five in a separate LaTeX edition."""
from value_common import *
import shutil
SM=pd.read_csv(OUT/'evaluation_summary.csv');PS=SM[(SM.scenario=='L1_B2_D0.1')&(SM.cohort=='qualified')];CV=pd.read_csv(OUT/'robust_cv_summary.csv');SPEC=read(OUT/'final_policy.json');CHO=read(OUT/'candidate_selection.json')['corrected'];REC=pd.read_csv(OUT/'path_recalibration_summary.csv');TOL=pd.read_csv(OUT/'tolerance_policy_summary.csv');PAIR=pd.read_csv(OUT/'paired_effects.csv');SEARCH=pd.read_csv(OUT/'parameter_search.csv');A=read(OUT/'evaluation_audit.json')
NAMES={'none':'无请求 P0','uniform':'定期请求','raw_threshold':'协方差阈值','cal_threshold':'经验区域阈值','greedy':'单次前瞻','cov_dp':'协方差 DP','risk_dp':'经验风险 DP','quality_dp':'质量增强 DP','mde_dp':'距离损失 DP','ridge':'Ridge 修正','gam':'加性样条修正','tree':'小树修正','history':'历史特征修正','corrected':'选定行动价值校正','iteration':'一次策略迭代','no_conservative':'去保守门控','full_correction':'全强度校正','final':'最终保守策略'}
ROLES_CN={'calibration':'校准环境','validation':'验证环境','test':'旧测试再评价'}
def mdtable(f,fmt=None):
    fmt=fmt or {};cols=list(f.columns);lines=['|'+'|'.join(cols)+'|','|'+'|'.join(['---']*len(cols))+'|']
    for _,r in f.iterrows():lines.append('|'+'|'.join(format(r[c],fmt[c]) if c in fmt else str(r[c]) for c in cols)+'|')
    return '\n'.join(lines)
def get(role,method):return PS[(PS.role==role)&(PS.method==method)].iloc[0]
def gain(role,method,base):return 100*(1-get(role,method).mse/get(role,base).mse)
tbl=PS[PS.method.isin(['uniform','cov_dp','risk_dp','mde_dp','corrected','iteration','final'])][['role','method','mse','mde','requests']].copy();tbl.role=tbl.role.map(ROLES_CN);tbl.method=tbl.method.map(NAMES);tbl.columns=['数据角色','方法','MSE','MDE','请求数']
modules=[
('冻结预测与延迟更新','完成','沿用 Q1；按采集时刻更新后传播'),('DP 行动值与在线接口','完成','导出 Qwait/Qrequest/行动差；act 不接受未来坐标'),('配对行动标签','完成','45090 条环境外训练标签；12 个环境；不是独立样本数'),('Ridge / 加性样条 / 小树','完成','四种候选含历史增强，按训练 CV 比较'),('保守修正与支持域回退','完成','环境留一模型分歧门控；不宣称置信保证'),('BO / 网格 / 随机','完成，不保留 BO 为核心','3 种方法 × 3 种种子 × 12 次逻辑评价'),('直接距离损失','完成，保留对照','环境收益不一致，主指标维持 MSE'),('一次策略迭代','完成，不进入最终核心','相对首次校正训练增益不足 1%'),('创新/历史特征','完成，不进入最终核心','全部在线可得；未胜出'),('资源条件保守切换','完成并冻结','仅主场景启用校正，其余条件回基础 DP'),('费用 Pareto','完成','5 个预设内部费用权重'),('容忍度—成本','完成','3 个训练尺度示例；不可行和迁移失败均保留'),('路径经验再校准','完成','4 个校准环境，报告覆盖和区域大小'),('自然降质与质量','完成','只给合格检查点评分；源质量段与恢复诊断分开'),('敏感性与来源/环境','完成','7 组共同资源条件，含零延迟'),('计算、失效和复现','完成','逐事件审计、运行时、配对失败窗口与冻结哈希')]
mod=pd.DataFrame(modules,columns=['部分','完成状态','证据/取舍']);mod.to_csv(OUT/'completion_matrix.csv',index=False,encoding='utf-8-sig')
re=REC[(REC.scenario=='L1_B2_D0.1')&(REC.cohort=='qualified')&(REC.method=='final')&REC.role.isin(['validation','test'])];clock=read(OUT/'clock_weight_summary.json');runtime=pd.read_csv(OUT/'runtime_summary.csv').set_index('method');diag=pd.read_csv(OUT/'heldout_action_diagnostics.csv');searchend=SEARCH[SEARCH.step==12].groupby('strategy').best_so_far.agg(['median','min','max'])
report=f'''# 第二问完成报告：模型定稿、全部可选实验与交付

## 1. 最终确认的模型

本轮确认的工作模型为：**第一问固定衰减 KF → 预算/时延约束的有限时域近似信念状态 DP → 低维加性样条行动价值残差 → 保守动作门控与资源条件回退 → 返回后更新和重规划。**

DP 是在线优化基座；未来随机观测分支采用期望矩近似。BO 是已完成比较的离线选参候选，不进入最终核心。不能将该模型称为真实连续 POMDP 的全局最优解，也不将已复用的旧测试称为新独立确认。

方案总体合理，本轮完成了三项关键收紧：固定配对标签的续行策略；对齐计划和评分的检查点权重；把“某个资源条件下有收益”与“跨资源条件普遍适用”分开。外层评分始终为硬预算下的环境宏平均 MSE，MDE 同时报告，费用权衡单列，不通过调低费用或放宽容忍度改善同一评分。

## 2. 完成范围与负结果

{mdtable(mod)}

收到方案明确不建议的深度强化学习、完整 POMDP 精确求解、额外 VOI 奖励和严格物理覆盖保证，没有被混入已完成成果。

## 3. 数据、标签与冻结顺序

保持 Q1 的每手编号 0 三维位置—速度六维状态、gamma=4 及固定 R。三套数据单位未确认，结果使用冻结归一化尺度，不解释为米。Q1 现有三个实验冻结清单和原 22 页论文均不修改；本轮论文为独立的新版本。

12 个拟合环境作三折环境外评价。外层价值模型的训练标签使用内层留出 Q1 基模型生成，外层留出环境不进入价值模型及其风险头训练。最终修正器的 45090 条标签来自三折环境外回放，包含七个资源条件、无请求/定期/风险 DP 三种可见历史，每条历史最多抽两个合法时点。重复窗口、行为策略和相邻时点不是独立环境。

对同一合法状态强制“当前请求”和“当前等待”，两分支之后均运行预先固定的经验风险 DP，并允许依据各自已经返回的信息重规划。标签是两分支剩余参考平方误差之差，除以整窗合格检查点数。未来参考只用于离线标签和评分。该配对定义依赖“请求不会改变被记录人的运动”的回放设定。

训练 CV 用于候选和参数选择，因此选中候选的 CV 成绩不视为无偏泛化估计。`final_freeze.json` 在本轮保留环境评价前锁定协议、核心代码与最终规则。随后才进行校准、验证、旧测试回放；不因后两者的排序改变规则。

主场景为 1 秒、2 次预算、100 ms 延迟，合格单手窗口分别为校准 841、验证 413、旧测试 772。自然降质窗口另列 30/20/26，旧测试涉及两个环境。请求只返回原始实际时刻的信息；先预测评分再做当前动作，一个包在途时不能重复请求。

官方 `missing_observation_experiments.md` 仍未在现有数据包找到，以上数值是本地共同场景，不冒称官方参数。

## 4. 主场景结果与模型取舍

{mdtable(tbl,{'MSE':'.4f','MDE':'.4f','请求数':'.2f'})}

相对同版本经验风险 DP，行动价值校正在验证/旧测试上的 MSE 分别降低 **{gain('validation','corrected','risk_dp'):.2f}% / {gain('test','corrected','risk_dp'):.2f}%**；相对定期请求分别降低 {gain('validation','corrected','uniform'):.2f}% / {gain('test','corrected','uniform'):.2f}%。

相对协方差 DP，验证集改善 {gain('validation','corrected','cov_dp'):.2f}%，旧测试变化 {gain('test','corrected','cov_dp'):.2f}%，即旧测试略差。不能写成对所有基线全面占优。验证/旧测试中各自有三分之四环境优于经验风险 DP；描述性环境 bootstrap 区间见 `paired_effects.csv`，验证区间跨零，不能把数千窗口当成高置信的独立样本。

一次策略迭代训练 MSE 从 {SPEC['candidates']['corrected']['score']:.6f} 变为 {SPEC['candidates']['iteration']['score']:.6f}，改善不足 1%，按预定规则不保留。旧测试迭代版稍好也不能据此回选。

## 5. 从真实堵点形成的创新及其边界

**行动价值校正解决的是行动排序失配。** 原风险头预测“可能错多少”，本轮学习“现在请求相对等待的整窗收益差”。定义 G0=Qwait−Qrequest，目标为 paired_gap−G0，使用低维加性分段线性样条和固定正则化。所选校正强度 rho={CHO['rho']:.7f}，保守系数 kappa={CHO['kappa']:.7f}；环境留一模型分歧只作不确定性诊断，不是置信区间保证。

**资源条件保守切换来自修正的迁移局限。** 始终使用校正，在短窗、单次预算、零延迟等训练条件下未稳定优于基础协方差 DP。预先登记的规则要求每条件至少改善 1%、且三折中至少两折改善才启用。结果仅主场景通过；其他六个条件及未知条件回退基础模型。七条件相对协方差 DP 的训练 MSE 比值均值，始终校正为 {SPEC['global_score_relative_cov']:.4f}，保守切换为 {SPEC['guard_score_relative_cov']:.4f}。这支持降低迁移代价，不构成跨资源最优保证。

旧测试主场景仍略逊协方差 DP，表明资源条件保护不能完全处理环境变化。它不能通过读取环境身份或隐藏参考再选择赢家；本轮未做这种选择。

**计划目标平坦性是另一个重要局限。** v1 近均匀时间加权到 v2 检查点等权后，约 {100*clock['changed_fraction']:.2f}% 的训练加权窗口改变协方差计划；平均代理损失差只有 {clock['proxy_difference_v2_minus_v1']:.6f}，真实 MSE 却有变化。因此全部新增改进都相对同一个 v2 内核比较，不能把对齐造成的变化计作学习收益。这个现象提示：近等价行动的收益排序比进一步逼近代理最小值更重要。

## 6. BO、保守修正、历史特征和 MDE 的结果

行动差诊断将绝对配对收益大于“训练无请求MSE的1%”定义为高影响，其余列为近零组。`action_gap_condition_diagnostics.csv`另按影响大小、资源条件、来源、环境、窗口质量和最近返回包质量分组；每组重新宏平均。稀疏坏包组的环境和窗口数同时保留，不把稀少事件当成稳定收益证据。

BO/网格/随机均运行三种种子，每种每轮 12 次逻辑候选评价，前四点共享。候选固定评估训练 CV MSE。搜索结果的终点中位数：

{mdtable(searchend.reset_index(),{'median':'.6f','min':'.6f','max':'.6f'})}

BO 相对较好的替代搜索方法仅改善约 {100*SPEC['BO_median_improvement_vs_best_alternative']:.3f}%，未达到 1% 保留门槛。不同轮次缓存重复参数，墙钟时间不用于声称公平速度优势。BO 实现及曲线完整交付，但论文不把 BO 当成主创新。

Ridge、加性样条、小树及因果历史增强均已比较；完整结果在 `initial_candidates.json` 和评价表。保守门控、全强度、去门控均有单独消融。直接拟合欧氏距离损失的 DP 在验证集有改善，旧测试优势不稳定；没有将最终主指标改成对候选更有利的指标。

行动差标签诊断并非全面改善：旧测试高影响符号准确率从 {100*diag[(diag.role=='test')&(diag.model=='base')].iloc[0].high_impact_sign:.2f}% 提升至 {100*diag[(diag.role=='test')&(diag.model=='corrected')].iloc[0].high_impact_sign:.2f}%，配对行动损失下降；验证配对行动损失略升，但整窗策略误差改善。两者访问分布、续行假设和权重不同，所以标签回归改善不能代替完整策略验收。

## 7. 容忍度、费用与覆盖

无请求误差增长沿用同一冻结 KF 的连续合格 2 秒窗口回放，源表为上一轮 `missing_duration_growth.parquet`，未重新拟合。示例容忍度 1.7163/3.4326/6.8653 下，从首检查点开始持续满足各检查点样本边际覆盖至少 95% 的最大已检前缀，在验证为 0.1/0.2/0.4 秒，旧测试为 0.1/0.3/0.5 秒。这不是单条轨迹可安全外推的时间保证；图06给出完整 0.1—2 秒曲线。

费用权重为训练尺度的 0/0.01/0.03/0.1/0.3，输出五点费用曲线。容忍度取训练无请求 RMS 的 0.25/0.5/1 倍，均为示例条件而非业务允许误差。先在训练 CV 选择满足经验超限率不超过 5% 时请求最少的候选，再在保留划分核验：

{mdtable(TOL,{'tolerance_factor':'.2f','delta':'.4f','lambda_factor':'.2f','requests':'.3f','exceedance':'.2%'})}

最严格容忍度训练不可行，报告零费用罚项的回退结果但不称满足约束。中等容忍度在验证环境超限率约 9.50%，未达到 5%。较宽条件能减少请求，但这是尺度相关的经验权衡。

固定策略后，在四个校准环境用整窗最大标准化误差估计路径膨胀因子。最终策略主场景：

{mdtable(re[['role','factor','path_coverage','mean_radius']],{'factor':'.4f','path_coverage':'.2%','mean_radius':'.4f'})}

覆盖提高的同时半径扩大；覆盖对象只有离散检查点的含噪记录参考，不包括连续时间和物理安全。路径校准没有反向用于行动选模。

自然质量连续段及时间模型已在第一轮分析，本轮补全所有策略的自然降质恢复回放。坏标记点不计真实位置误差，恢复结果有选择性、环境少；不把人工遮蔽实验和自然遮挡真值验证互换。

## 8. 计算、接口和审计

新版通过 18 个 DP 独立枚举、9 个独立配对标签、36 组未来替换检查；1280 组跨语言修正器输出最大差异小于 1e-15。保留环境共 {A['rows']} 条窗口—策略—场景结果、{A['request_events']} 个已审计请求事件，预算和提前使用违规为零。63 组纯状态在线接口与回放初始决策一致。输出条目不代表独立样本数。

`scripts/final_policy.py` 的 `FrozenObservationPolicy.act()` 只接受来源、公共时钟、后验、时间、预算、在途状态和因果历史摘要，不接受未来坐标/质量。要求冻结评价归一化单位、每轴共享的 2×2 位置—速度协方差。未知资源条件退回协方差 DP；当前实现范围窗口≤2秒、预算≤4、延迟≤0.2秒、0.1秒名义检查点。返回 Qwait/Qrequest、行动差、动作与区域诊断。

最终资源保护在唯一启用条件下的搜索前瞻比例 0.9083682 与完整时域等价：剩余步数不超过9，ceil(0.9083682*m)=m。因此部署包装器写为完整时域，保留原始冻结搜索记录并逐轨迹核对等价，不重新调参。

运行耗时见 `runtime_summary.csv`，包含 Python 调用及原生回放，不含加载、训练和绘图，也不是机器人端到端延迟。最终主策略本机每窗中位数约 {runtime.loc['final','median_ms']:.4f} ms，P95约 {runtime.loc['final','p95_ms']:.4f} ms。

## 9. 交付与写作状态

中文第五章按 5.1—5.8 完成：目标 → 合法信息/延迟 → 风险损失 → DP → 行动价值 → 参数与资源保护 → 实验 → 局限。独立 LaTeX 新稿在 `论文写作准备/第一二问_中文完成稿_v1`，沿用官方 LaTeX 类；第三问仍待完成，不是可直接提交的全篇成稿。

本轮提供全部源代码、参数、逐窗口表、请求日志、失效窗口排序、六组可编辑矢量图和离线交互 HTML。第一轮材料完整保留，不用新分数覆盖历史。最终统一核验冻结清单、结果来源、图表数值、PDF版面和交付 ZIP。

## 10. 引用与后续边界

- [Kaelbling 等，部分可观测决策](https://cs.brown.edu/research/pubs/techreports/reports/96/cs96-08.pdf)：信念状态建模的来源；本文只实现声明的近似规划。
- [Snoek 等，2012，贝叶斯优化](https://papers.neurips.cc/paper_files/paper/2012/hash/05311655a15b75fab86956663e1819cd-Abstract.html)：离线超参数搜索参考；本轮固定核 GP-EI 是有界实现，不声称复现其全部算法。
- [Zhou 等，2024，轨迹共形预测](https://proceedings.mlr.press/v235/zhou24l.html)：轨迹覆盖相关研究；本轮经验路径膨胀没有实现其保证条件。

第三问的付费复核是题面规定的前缀披露，不能直接套用本问 100 ms 再观测。能够复用的是因果信息、延迟与行动价值的分析方式，调度状态与时长模型需另建。
'''
(BASE/'报告/第二问_最终实验与模型定稿.md').write_text(report,encoding='utf-8')

# Generate compact tables used by the manuscript from the same source rows.
PAPER=ROOT/'论文写作准备/第一二问_中文完成稿_v1';PAPER.mkdir(exist_ok=True)
oldpaper=ROOT/'论文写作准备/LaTeX中文工作稿'
for p in oldpaper.iterdir():
    if p.is_file() and p.suffix in ['.tex','.cls','.cfg','.py','.ps1','.json']:shutil.copy2(p,PAPER/p.name)
    elif p.is_dir() and p.name in ['sections','tables','figures']:shutil.copytree(p,PAPER/p.name,dirs_exist_ok=True)
for p in FIG.glob('*.pdf'):shutil.copy2(p,PAPER/'figures'/('q2_'+p.name))
table=[]
for method in ['uniform','cov_dp','risk_dp','mde_dp','corrected','iteration']:
    v=get('validation',method);t=get('test',method);table.append(f"{NAMES[method]} & {v.mse:.4f} & {v.mde:.4f} & {t.mse:.4f} & {t.mde:.4f} & {v.requests:.1f} "+chr(92)*2)
(PAPER/'tables/q2_main.tex').write_text('\n'.join(table),encoding='utf-8')
re_table=[]
for role in ['validation','test']:
    a=get(role,'final');b=re[(re.role==role)].iloc[0];re_table.append(f"{ROLES_CN[role]} & {100*a.path_covered:.2f} & {100*b.path_coverage:.2f} & {a.mean_radius:.3f} & {b.mean_radius:.3f} "+chr(92)*2)
(PAPER/'tables/q2_regions.tex').write_text('\n'.join(re_table),encoding='utf-8')
chapter=r'''\section{问题二：缺失观测期间的预测与再观测决策}
\subsection{问题二分析与优化目标}
第四章给出了含噪手部记录下的状态后验与未来预测，但预测区域扩大本身并不回答何时应当补充观测。
在缺失窗口内，过早请求可能耗尽后续预算，过晚请求又可能来不及改善窗内预测。
因此，本问将问题转为在共同预算和返回延迟下安排请求与等待，使完整窗口的预测损失尽可能小。

记请求策略为$\pi$，窗口含$N$个评分检查点，总请求预算为$B_{\mathrm{obs}}$，则主目标为
\begin{equation}\label{eq:q2objective}
 \min_{\pi}\;\mathbb E_\pi\left[\frac1N\sum_{k=1}^{N}
 \|\hat p_k-z_k^{\mathrm{ref}}\|^2\right],\qquad
 \sum_{k=1}^{N}u_k\le B_{\mathrm{obs}},\quad u_k\in\{0,1\}.
\end{equation}
其中$u_k=1$表示请求，且须同时满足在途、返回时间和窗口终点约束。
我们以均方误差为预先固定的优化指标，并同时报告平均距离误差MDE。
费用权重扫描与容忍度约束另作权衡实验，不以调低费用或放宽容忍度来改善同一个评分。

\subsection{状态预测、信息可用性与延迟回放}
\paragraph{沿用状态与预测器。}
本问保留第四章每手编号0关键点的位置和速度六维状态，使用固定$\gamma=4$的衰减KF及分来源参数。
质量标记不改变最终滤波器的$R_d$。坐标仍按已锁定尺度归一化，不赋予未经确认的米制解释。

\paragraph{请求、返回与更新。}
在$c$采集的观测至$a=c+\delta_{\mathrm{obs}}$才可使用。若最近后验位于$\ell$，
返回后先传播至$c$并更新，再传播到当前时刻$t$：
\begin{equation}\label{eq:q2delay}
 (\hat x_\ell^+,P_\ell^+)\xrightarrow{F(c-\ell),Q(c-\ell)}
 (\hat x_c^-,P_c^-)\xrightarrow{z_c}
 (\hat x_c^+,P_c^+)\xrightarrow{F(t-c),Q(t-c)}(\hat x_t,P_t).
\end{equation}
在本轮最多一个在途请求的条件下，其间没有其他新观测插入，式\eqref{eq:q2delay}与对已返回历史顺序滤波一致。
将$z_c$当作$z_a$会改变创新和信息年龄，因此不采用这种近似。

\paragraph{共同人工遮蔽。}
主场景为1秒缺失窗口、2次请求预算和0.1秒返回延迟。
起点前至少有0.5秒可见历史，窗口起点间隔1秒；每0.1秒选取名义时刻之后首个实际记录帧作为检查点。
每个检查点先处理到达包并预测评分，再决定当前请求；本次动作不倒改已经产生的预测。
发出即计费，等待不会揭示新信息。主比较要求整个底层窗口合格，自然降质窗口只给其中合格点评分。
题面所列回放说明附件未在现有包中找到，因此这些数值明确作为本地共同场景，而非官方固定参数。

校准、验证、既有测试分别含841、413、772个合格单手窗口；自然降质另列30、20、26个。
统计按环境、记录、手、窗口逐级等权。已有验证与测试在前期研究中被查看，本文相应结果为冻结规则后的再评价。

\subsection{基础预测风险与经验损失估计}
仅使用KF协方差时，三维各向同性参考模型的平方误差代理为
\begin{equation}\label{eq:q2loss}
 \widehat L_0(s)=\operatorname{tr}V(s)=3v^{\mathrm{ref}}(s),\qquad
 \widehat L_1(s)=b_0^{\mathrm{loss}}+b_1^{\mathrm{loss}}3v^{\mathrm{ref}}(s)
 +b_2^{\mathrm{loss}}a_{\omega}^2\|\hat v_\ell\|^2.
\end{equation}
这里$\omega=t-\ell$为信息年龄，$a_\omega=(1-e^{-\gamma\omega})/\gamma$，
$v^{\mathrm{ref}}$含未来记录噪声。$b_j^{\mathrm{loss}}\ge0$通过训练环境外回放误差拟合。
速度项用于描述快速运动和信息陈旧造成的额外误差；常数项在固定窗口的行动差中抵消。

给定观测时间序列，线性KF协方差递推不依赖具体观测坐标。
因此，$\widehat L_0$规划无法区分相同协方差下的不同运动强度，构成引入$\widehat L_1$的动机。
但风险回归更准确不必然使请求收益排序更准确，后文将直接检查这种失配。
另拟合欧氏距离损失及质量项作为对照，均不预设其有效。

\subsection{预算与时延约束的有限时域动态规划}
采用近似信念状态
\begin{equation}
 s_k=(\hat x_\ell,P_\ell,\omega_k,b_k^{\mathrm{obs}},\eta_k,T-t_k,B_\ell),
\end{equation}
其中$b_k^{\mathrm{obs}}$为剩余预算，$\eta_k$记录在途包及到达时刻，$B_\ell$为最近已返回的质量标记。
公共时钟和资源条件可见；未来参考、质量、片段终点和事后窗口类别均不可见。
这属于部分可观测问题的信念状态工作近似\cite{pomdp}，不假定该有限摘要包含真实人手运动的全部历史信息。

\begin{equation}\label{eq:q2bellman}
 U_k(s)=\frac{\widehat L(s)}{N}+\min_{u\in\mathcal A(s)}
 \left\{\lambda_{\mathrm{int}}u+
 \widetilde{\mathbb E}[U_{k+1}(s')\mid s,u]\right\}.
\end{equation}
其中$\mathcal A(s)$排除预算耗尽、已有在途包及最终检查点的请求。
主场景$\lambda_{\mathrm{int}}=0$，费用实验单独改变它。
有限动作、有限时域下，对给定代理转移与损失，终点起始的逆向归纳可枚举最优合法行动序列。
我们用独立行动枚举核对18个新版小案例，数值目标一致。

未来新观测未知，规划将速度均值平方替换为工作模型期望矩。
在创新均值为零、协方差为$S_c$的条件下，展开更新平方并消去交叉项得
\begin{equation}\label{eq:q2moment}
 \widetilde{\mathbb E}\|\hat v_c^+\|^2
 =\|\hat v_c^-\|^2+\operatorname{tr}(K_{v,c}S_cK_{v,c}^{\top}).
\end{equation}
各轴相同时，末项为$3K_{v,c}^2S_c$。
实际包返回后使用真实创新重规划。期望矩没有展开全部未来观测分支，也不将各时距Student误差独立拼成轨迹；
式\eqref{eq:q2bellman}的求解最优性只针对该离散代理问题。

\subsection{基于配对回放的行动价值差校正}
\paragraph{由风险失配转向行动排序。}
高风险状态未必值得立即请求：若返回过晚或消耗了后续更有用的预算，请求收益可能很小。
定义基础DP的净行动差
\begin{equation}\label{eq:q2gap}
 G_k^0(s)=Q_k(s,\mathrm{Wait})-Q_k(s,\mathrm{Request}).
\end{equation}
请求分支已经计入费用与资源消耗，因此不再额外添加一次信息价值奖励。

\paragraph{固定续行策略的配对标签。}
从同一合法状态，分别强制当前请求和当前等待；两个分支之后都运行事先固定的经验风险DP，
并根据各自返回的信息正常重规划。记其剩余窗口实测代价为$C_W,C_R$，构造
\begin{equation}\label{eq:q2paired}
 G_k^{\mathrm{replay}}=C_W-C_R,\qquad
 r_k^G=G_k^{\mathrm{replay}}-G_k^0(s),\qquad
 \widehat G_k=G_k^0(s)+\rho g_\phi(s).
\end{equation}
代价仍除以整窗合格检查点数，使标签与DP行动差尺度一致。
这里估计的是指定续行规则的行动差，不是事后真实最优未来。
隐藏未来只进入离线标签与评分；该配对依赖请求信息不改变被记录人的运动这一回放前提。

\paragraph{低维修正与保守门控。}
比较Ridge、加性分段线性样条和深度不超过3的小树。
样条输入为协方差、最后速度、信息年龄、剩余预算比例、剩余时长、延迟、总预算、基础行动差和可用返回比例，
均为当时可得信息；每个连续特征采用训练分位结点，使用固定正则化，目标按训练1\%与99\%分位截尾。
历史/创新增强另作消融。

对环境留一修正器计算预测分歧$\hat\sigma_G$。
只有改动作后的$|\widehat G_k|>\kappa\rho\hat\sigma_G$且输入位于训练支持范围时才允许翻转基础动作，
否则回退基础DP。该分歧是保守性诊断，不是校准后的置信限。
本轮生成45090条环境外训练标签，涉及12个环境；重叠窗口和不同历史不视为独立样本。

\subsection{策略参数选择与资源条件保护}
外层始终评价同预算下的训练CV均方误差，内层执行完整合法回放。
网格、随机搜索和固定核GP期望改进BO\cite{bo}分别运行三种种子，每轮12次逻辑候选评价，前四点共享。
BO终点中位数相对较好替代方法的收益不足0.1\%，未达到预设1\%门槛，故不列为最终核心。
缓存复用的墙钟时间不用于宣称公平速度优势。

行动价值校正选择加性样条，$\rho=0.6704$、$\kappa=0.5124$。
一次额外策略迭代的训练增益不足1\%，按规则不保留，未据旧测试中的稍好结果回选。

训练中，校正的收益随资源条件迁移。
因此在保留环境评价前登记保护规则：每个已声明资源条件仅当均方误差改善至少1\%、且三折中至少两折改善时启用校正，
否则退回基础DP；未知资源条件使用协方差DP。
七条件中只有主场景通过。训练中七场景相对协方差DP的MSE比值均值，始终校正为1.0338，保护后为0.9897。
这是一项训练验收的保守组合，不保证每个新环境都优于基础方法。

最终唯一启用校正的场景共有10个评分点。
原搜索前瞻比例0.9083682大于$8/9$，对所有剩余步数$m\le9$均有$\lceil0.9083682m\rceil=m$，
所以实际等同完整剩余时域；部署采用全时域并保留原搜索记录，未再次调参。

\subsection{实验结果、消融与敏感性分析}
\paragraph{共同条件下的主要结果。}
表\ref{tab:q2main}使用同一新版回放内核和相同窗口。
新版将近均匀时间权重统一为与评分一致的检查点等权；不将版本对齐的变化计作学习收益。
\begin{table}[htbp]\centering\small\setlength{\tabcolsep}{4pt}
\caption{主场景结果。误差使用归一化记录参考；校正与最终策略在本场景相同。}\label{tab:q2main}
\begin{tabular}{lrrrrr}\toprule
方法 & 验证MSE & 验证MDE & 旧测MSE & 旧测MDE & 请求数\\\midrule
\input{tables/q2_main}
\bottomrule\end{tabular}\end{table}

相对未校正经验风险DP，行动价值校正的MSE在验证与既有测试分别降低14.90\%和6.75\%，
每窗请求数均为2，收益来自请求安排。
相对协方差DP，验证改善22.44\%，旧测试则略差约0.45\%，不构成全面占优。
每组仅四个环境，描述性环境配对区间较宽，验证区间跨零；
不以大量相关窗口制造独立样本意义上的显著性。
\begin{figure}[htbp]\centering
\includegraphics[width=\linewidth]{figures/q2_01_最终策略主要证据.pdf}
\caption{主场景的误差、环境配对差异与费用权衡。训练CV用于选择候选，保留划分均为再评价。}
\end{figure}\FloatBarrier

\paragraph{行动差诊断与实际执行。}
将绝对配对收益大于训练无请求MSE的1\%定义为高影响，其余单列近零组。
七资源场景配对样本中，既有测试的高影响符号准确率由81.03\%升至82.96\%，单步配对行动损失下降。
验证配对行动损失却略升，而完整策略误差改善，说明固定续行标签与最终访问分布仍有差异。
因此本问同时检验行动差和整窗收益，不以回归拟合代替策略验证。
\begin{figure}[htbp]\centering
\includegraphics[width=\linewidth]{figures/q2_03_行动价值与因果实例.pdf}
\caption{固定续行规则的行动差诊断，以及按定期请求误差中位数选取的验证实例。色段表示返回延迟。}
\end{figure}\FloatBarrier

\paragraph{资源迁移和可选模块。}
分别改变窗口0.5/1/2秒、预算1/2/4和延迟0/0.1/0.2秒，参数不依据保留划分重调。
始终校正在部分资源条件退化，保护规则只在训练通过的条件启用；
既有测试主场景仍略逊协方差DP，说明资源保护不能消除环境迁移。
\begin{figure}[htbp]\centering
\includegraphics[width=\linewidth]{figures/q2_02_资源迁移与保守切换.pdf}
\caption{七个单因素资源场景的相对误差。数值为相对协方差DP的MSE降幅，色标三组一致；负值为退化。}
\end{figure}
\begin{figure}[htbp]\centering
\includegraphics[width=\linewidth]{figures/q2_04_搜索效率与可选模块.pdf}
\caption{等预算搜索与修正器、一次策略迭代、直接距离损失的消融。未达到验收标准的增强不进入核心。}
\end{figure}\FloatBarrier

\paragraph{费用、容忍度和可靠性。}
将训练无请求RMS的0.25/0.5/1倍作为示例容忍度，选择经验超限率不超过5\%时请求最少的费用候选。
最严格条件在训练中即不可行；中等条件在验证超限约9.50\%，未满足目标；较宽条件允许显著减少请求。
这些尺度不是由数据自动确定的业务安全阈值。

固定策略后，在四个校准环境对整窗最大标准化误差估计路径膨胀因子。
表\ref{tab:q2region}同时报告覆盖与半径，以免把放大区域本身当作性能提高。
\begin{table}[htbp]\centering\small
\caption{最终策略主场景的十检查点路径区域。覆盖率单位\%，半径为归一化单位。}\label{tab:q2region}
\begin{tabular}{lrrrr}\toprule
划分 & 原路径覆盖 & 再校准覆盖 & 原半径 & 再校准半径\\\midrule
\input{tables/q2_regions}
\bottomrule\end{tabular}\end{table}
时序相关、环境少及选择分布变化，使该经验校准不具备严格95\%或连续时间保证；
完整轨迹共形方法需要相应假设和专门构造\cite{trajectory}，本文未声称实现其保证。

自然降质窗口仅在合格恢复点评分，不使用坏坐标作为真值。
新版全量请求时延和预算审计均通过；另用63组纯状态在线接口核对回放决策，均值一致。
运行耗时只包括本机Python调用与原生回放，不是机器人端到端延迟。
\begin{figure}[htbp]\centering
\includegraphics[width=\linewidth]{figures/q2_05_可靠性容忍度与开销.pdf}
\caption{覆盖与区域大小、容忍度迁移、自然降质恢复和本机耗时。源质量标记不等于独立物理遮挡真值。}
\end{figure}\FloatBarrier

\subsection{模型局限与本问小结}
本问由有限预算与返回延迟出发，建立可审计的近似信念状态DP；
配对回放将改进对象从状态风险转为请求收益差，并以资源条件保护限制未经验证的校正迁移。
实验支持其相对经验风险DP的主场景改进，同时保留了对协方差基线的局部退化和容忍度迁移失败。

局限主要有三点：未来观测使用期望矩而非完整随机分支；
修正器只有12个训练环境，分布和续行策略变化仍影响标签；
四个校准环境和既有测试复用不足以提供新环境物理保证。
本问直接复用第一问的状态接口，第三问可借鉴信息价值与因果访问的分析方式，
但其固定前缀披露与场景复核成本须另按题面执行，不能照搬本问100毫秒请求规则。
'''
import re as regex
extras=[]
def optional_figures(match):
    block=match.group()
    if 'q2_04_' in block or 'q2_05_' in block:extras.append(block);return '\n\n'
    return block
chapter=regex.sub(r'\\begin\{figure\}.*?\\end\{figure\}',optional_figures,chapter,flags=regex.S)
growth_text=r'''
\paragraph{误差增长与可持续预测时长。}
在连续合格2秒窗口中，无请求误差随信息年龄增长（图\ref{fig:q2growth}）。
训练尺度示例容忍度1.7163、3.4326、6.8653下，从首检查点开始持续满足各时点样本边际覆盖至少95\%的已检前缀，
验证为0.1、0.2、0.4秒，既有测试为0.1、0.3、0.5秒。
该诊断沿用同一冻结预测器的既有回放；不是单条轨迹安全预测时长，也不是业务容差。
\begin{figure}[!htbp]\centering
\includegraphics[width=\linewidth]{figures/q2_06_缺失时长与容忍度.pdf}
\caption{无新观测时的误差与容忍度关系。连续合格窗口是离线评价筛选条件，不供策略使用。}\label{fig:q2growth}
\end{figure}
'''
chapter=chapter.replace(r'\subsection{预算与时延约束的有限时域动态规划}',growth_text+'\n'+r'\subsection{预算与时延约束的有限时域动态规划}')
chapter=chapter.replace(r'\input{tables/q2_main}','\n'.join(table)+'\n').replace(r'\input{tables/q2_regions}','\n'.join(re_table)+'\n')
chapter=chapter.replace(r'\begin{table}[htbp]','\n\n'+r'\begin{table}[H]').replace(r'\end{table}',r'\end{table}'+'\n\n').replace(r'\begin{figure}[htbp]','\n\n'+r'\begin{figure}[!htbp]').replace(r'\end{figure}',r'\end{figure}'+'\n\n')
chapter=chapter.replace('自然降质窗口仅在合格恢复点评分','可选模块、费用与运行时图件补充于附录F。自然降质窗口仅在合格恢复点评分')
(PAPER/'sections/05_problem_two.tex').write_text(chapter,encoding='utf-8')
md=chapter+'\n\n'+r'\section{第二问可选模块与可靠性补充}'+'\n'+'\n\n'.join(extras)
for cmd,level in [('section','#'),('subsection','##'),('paragraph','###')]:md=regex.sub(r'\\'+cmd+r'\{([^{}]*)\}',lambda m:level+' '+m.group(1)+'\n',md)
md=regex.sub(r'\\begin\{table\}.*?\\end\{table\}',lambda m:mdtable(tbl,{'MSE':'.4f','MDE':'.4f','请求数':'.2f'}) if 'tab:q2main' in m.group() else mdtable(re[['role','path_coverage','mean_radius']],{'path_coverage':'.2%','mean_radius':'.3f'}),md,flags=regex.S)
def markdown_figure(match):
    block=match.group();name=regex.search(r'figures/q2_([^}]+)\.pdf',block).group(1);return '\n!['+name+']('+str((FIG/(name+'.png')).resolve()).replace('\\','/')+')\n'
md=regex.sub(r'\\begin\{figure\}.*?\\end\{figure\}',markdown_figure,md,flags=regex.S)
md=regex.sub(r'\\label\{[^}]+\}','',md).replace(r'\begin{equation}','\n$$\n').replace(r'\end{equation}','\n$$\n').replace(r'\FloatBarrier','').replace(r'\%','%')
numbering={'eq:q2objective':'5.1','eq:q2delay':'5.2','eq:q2loss':'5.3','eq:q2bellman':'5.5','eq:q2moment':'5.6','eq:q2gap':'5.7','eq:q2paired':'5.8','fig:q2growth':'5.1','tab:q2main':'5.1','tab:q2region':'5.2'}
md=regex.sub(r'\\eqref\{([^}]+)\}',lambda m:'（'+numbering.get(m.group(1),m.group(1))+'）',md);md=regex.sub(r'\\ref\{([^}]+)\}',lambda m:numbering.get(m.group(1),m.group(1)),md)
heading_count=[0]
def number_heading(match):heading_count[0]+=1;return '## 5.'+str(heading_count[0])+' '+match.group(1)
md=regex.sub(r'^## ([^\n]+)',number_heading,md,flags=regex.M)
md=md.replace(r'\cite{pomdp}','[Kaelbling等](https://cs.brown.edu/research/pubs/techreports/reports/96/cs96-08.pdf)').replace(r'\cite{bo}','[Snoek等](https://papers.neurips.cc/paper_files/paper/2012/hash/05311655a15b75fab86956663e1819cd-Abstract.html)').replace(r'\cite{trajectory}','[Zhou等](https://proceedings.mlr.press/v235/zhou24l.html)')
(BASE/'报告/第五章_问题二_中文论文稿.md').write_text(md,encoding='utf-8')
main=(PAPER/'main.tex').read_text(encoding='utf-8').replace('中文工作稿：只完成第一问。第二、三问与全篇摘要须后续完成。','中文工作稿：第一、二问完成；第三问与全篇压缩翻译待续。').replace('中文工作稿：第一问已形成，第二、三问待补','中文展开稿：第一、二问完成，第三问待续')
main=main.replace('\\textbf{本页仅概括已完成的第一问，不是最终全篇摘要。}',r'''对于再观测决策，本文在共同预算与返回延迟下建立近似信念状态动态规划，
以固定续行策略的配对回放学习请求收益差校正，并对资源迁移采用训练验收的保守切换。
主场景相对未校正经验风险DP，均方误差在验证与既有测试分别降低14.90\%和6.75\%；
既有测试仍略逊协方差DP，表明校正没有普遍优势。
BO与一次策略迭代未达到预设增益门槛，故不进入最终核心。

\textbf{本页概括已完成的前两问，不是最终全篇摘要。}''')
main=main.replace('第二问请求与等待、第三问调度结果完成后，应重写标题、摘要及总贡献，并统一译为英文。','第三问调度完成后，应重写全篇标题、摘要与总贡献，压缩中文展开稿并统一译为英文。')
main=main.replace('\\keywords{速度衰减；卡尔曼滤波；观测质量；重尾误差；环境验证}','\\keywords{速度衰减；卡尔曼滤波；动态规划；行动价值；环境验证}')
main=main.replace(r'\usepackage{placeins}',r'''\usepackage{placeins}
\usepackage{float}
\renewcommand{\topfraction}{.95}
\renewcommand{\bottomfraction}{.95}
\renewcommand{\textfraction}{.05}
\renewcommand{\floatpagefraction}{.8}
\raggedbottom
\makeatletter\setlength{\@fptop}{0pt}\makeatother''')
main=main.replace('有限运动记忆下的补货作业状态估计与观测可靠性','有限运动记忆下的作业状态估计与预算约束再观测').replace('数维杯C题中文工作稿：作业状态与观测可靠性','数维杯C题中文工作稿：状态估计与主动再观测')
main=main.replace(r'\input{sections/05_problem_two}',r'\clearpage'+'\n'+r'\input{sections/05_problem_two}'+'\n'+r'\clearpage')
main=main.replace(r'\@starttoc{toc}',r'{\small\linespread{1.05}\selectfont\@starttoc{toc}\par}')
main=main.replace('\\end{thebibliography}',r'''\bibitem{pomdp} Kaelbling, L. P., Littman, M. L., Cassandra, A. R.
Planning and Acting in Partially Observable Stochastic Domains. Artificial Intelligence, 1998, 101:99--134.
\url{https://doi.org/10.1016/S0004-3702(98)00023-X}.
\bibitem{bo} Snoek, J., Larochelle, H., Adams, R. P.
Practical Bayesian Optimization of Machine Learning Algorithms. NeurIPS, 2012.
\url{https://papers.neurips.cc/paper_files/paper/2012/hash/05311655a15b75fab86956663e1819cd-Abstract.html}.
\bibitem{trajectory} Zhou, Y., Lindemann, L., Sesia, M.
Conformalized Adaptive Forecasting of Heterogeneous Trajectories. ICML, 2024, PMLR 235:62002--62056.
\url{https://proceedings.mlr.press/v235/zhou24l.html}.
\end{thebibliography}''')
(PAPER/'main.tex').write_text(main,encoding='utf-8')
appendices=(oldpaper/'sections/09_appendices.tex').read_text(encoding='utf-8')
appendices=appendices.replace('本文重写不重新训练、不改评分窗口、不根据论文叙事调整结果。','第一问的结构重写不重新训练、不改其评分窗口，不根据论文叙事调整结果。')
appendices=appendices.replace('本次重写未追加性能实验；数学核对与排版检查不构成新的泛化证据。','本轮第二问新增行动价值校正、资源保护、BO对照及可选模块实验，\n决策规则在本轮保留划分回放前冻结。数学核对、排版及旧划分再评价不构成新的独立泛化证据。')
appendices+='\n\\FloatBarrier\n\\clearpage\n\\section{第二问可选模块与可靠性补充}\n完整可选模块均按预定训练准则取舍，不因既有测试的局部改善而回选。\n'+'\n\\FloatBarrier\n'.join(extras)+'\n\\FloatBarrier\n'
(PAPER/'sections/09_appendices.tex').write_text(appendices,encoding='utf-8')
notation=(PAPER/'sections/03_notation.tex').read_text(encoding='utf-8').replace('第二、三问表中符号按题面条件预留，后续求解时在本章统一补充。','第二问决策符号在本章统一补充，第三问符号按题面预留。')
extra=r'''$B_{\mathrm{obs}},b_k^{\mathrm{obs}},u_k$ & 总请求预算、剩余请求预算、请求或等待动作\\
$\omega_k,\eta_k$ & 信息年龄、在途请求及其到达状态\\
$U_k,Q_k,G_k^0$ & 剩余窗口代价、行动值、请求相对等待的基础净收益\\
$b_j^{\mathrm{loss}},g_\phi$ & 经验损失系数、行动价值残差修正器\\
$\rho,\kappa,\hat\sigma_G$ & 修正强度、保守门控系数、环境留一修正器预测分歧\\
$\lambda_{\mathrm{int}},\epsilon_{\mathrm{tol}}$ & 内部请求费用系数、外部示例允许误差\\
'''
notation=notation.replace('$i,s_i,b_i$',extra+'$i,s_i,b_i$');(PAPER/'sections/03_notation.tex').write_text(notation,encoding='utf-8')
assumptions=(PAPER/'sections/02_assumptions.tex').read_text(encoding='utf-8');assumptions+=r'''
\paragraph{假设6：人工回放的请求不改变已有人的运动。}
再观测只改变信息可用时刻，不改变原记录后续轨迹。因此可以在同一原始窗口比较不同观测安排；
该替代性假设不自动外推为机器人闭环控制效果。
''';(PAPER/'sections/02_assumptions.tex').write_text(assumptions,encoding='utf-8')
conclusion=(PAPER/'sections/08_conclusion.tex').read_text(encoding='utf-8').replace('当前只完成第一问的实质内容','当前已完成第一、二问的实质内容');(PAPER/'sections/08_conclusion.tex').write_text(conclusion,encoding='utf-8')
discussion=(PAPER/'sections/07_discussion.tex').read_text(encoding='utf-8').replace('第一问的具体结果集中在4.8--4.9','第一问的具体结果集中在4.8--4.9，第二问的决策与适用边界集中在5.7--5.8');(PAPER/'sections/07_discussion.tex').write_text(discussion,encoding='utf-8')
save(OUT/'writing_sources.json',dict(paper=str(PAPER.relative_to(ROOT)),original_paper_unchanged=True,Q1_chapter_unchanged=sha(PAPER/'sections/04_problem_one.tex')==sha(oldpaper/'sections/04_problem_one.tex'),chapter5=str((PAPER/'sections/05_problem_two.tex').relative_to(ROOT)),main_table_source='evaluation_summary.csv',reference_policy='final_policy.json'))
print('Chinese report and separate LaTeX edition written',flush=True)
