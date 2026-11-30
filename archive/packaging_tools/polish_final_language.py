from pathlib import Path
from collections import Counter
import difflib,hashlib,json,re,zipfile

W=Path(r'C:/Users/34712/Desktop/数维杯')
D=W/'最终工作目录';P=D/'语言精修工作区';LOG=D/'修订记录/语言精修_20261123'
original_zip=LOG/'修订前/CSWBMCM2635565.zip'
with zipfile.ZipFile(original_zip) as z:original={n:z.read(n) for n in z.namelist()}
texts={n:b.decode('utf-8') for n,b in original.items() if n.endswith('.tex')}
changes=[]
def edit(name,old,new,reason):
    s=texts[name]
    assert s.count(old)==1,(name,s.count(old),old[:90])
    assert old.count('\n\n')==new.count('\n\n'),('paragraph boundary',name)
    line=s[:s.index(old)].count('\n')+1
    texts[name]=s.replace(old,new,1)
    changes.append(dict(file=name,line=line,original=old,revised=new,reason=reason))

n='main.tex'
edit(n,
r'''Restocking in unmanned supermarkets involves continuous hand movements and multiple tasks. Changes in hand motion, missing observations and uncertain task durations complicate decisions under observation budgets and equipment constraints. Using human operation records from EgoDemo, EgoPro and EgoStandard, we build a three-part modeling framework for state estimation, active observation and feedback scheduling. We evaluate the framework through baseline comparisons, ablation studies and replay experiments.''',
r'''Restocking in unmanned supermarkets requires tracking hand movements and coordinating multiple tasks. Hand motion changes, observations go missing, and task durations remain uncertain. Decisions must also respect observation budgets and equipment constraints. We use human operation records from EgoDemo, EgoPro and EgoStandard to study state estimation, active observation and feedback scheduling. Baseline comparisons, ablations and replay experiments assess each part.''',
'拆开背景、约束和研究动作，保留数据来源与验证方式。')
edit(n,
r'''\textbf{Problem 1:} Time alignment and quality checks yield 69 records from 24 environments. Each hand has a six-dimensional state comprising the position and velocity of keypoint 0. Difference-noise analysis and future-displacement projections provide evidence of finite velocity memory, motivating a Kalman filter with velocity damping. Validation mean distance error is normalized by source scale and macro-averaged across environments. It decreases from 3.9223 for the random-walk baseline to 3.3040 for the damped filter. A multivariate Student-t distribution with four degrees of freedom models the heavy tails in the prediction errors. With predictive means and empirical regions fixed, the Student-t model lowers mean validation negative log-likelihood by 0.7694 nats per target relative to the calibrated Gaussian model.''',
r'''\textbf{Problem 1:} Time alignment and quality checks leave 69 records from 24 environments. We represent each hand by the position and velocity of keypoint 0, giving a six-dimensional state. Difference-noise analysis and projected future displacements support a finite velocity memory, which we express through a damped Kalman filter. Validation mean distance error, normalized by source scale and macro-averaged across environments, falls from the random-walk baseline's 3.9223 to 3.3040. To account for heavy-tailed prediction errors, we use a multivariate Student-t distribution with four degrees of freedom. Holding predictive means and empirical regions fixed, this density lowers mean validation negative log-likelihood by 0.7694 nats per target relative to the calibrated Gaussian.''',
'明确状态和分布的建模动作，保留全部精确结果及同均值同区域条件。')
edit(n,
r'''\textbf{Problem 2:} Under request budgets and return delays, a finite-horizon dynamic program uses an approximate belief state containing the state posterior, information age, remaining budget and in-transit requests. It compares the future costs of requesting and waiting to determine observation times. Paired replay on the same recorded trajectories corrects the estimated action values, while support-domain gating limits unreliable corrections in unfamiliar states. In the main resource setting, the corrected policy reduces mean squared error by 14.90\% on validation data and 6.75\% on the reused test set relative to the empirical-risk dynamic program. Without new requests, validation forecasts meet at least 95\% empirical marginal coverage for 0.1/0.2/0.4 seconds at the given tolerances 1.7163/3.4326/6.8653, respectively.''',
r'''\textbf{Problem 2:} We plan observation times by comparing the future costs of requesting and waiting. The finite-horizon dynamic program accounts for the request budget and return delay through an approximate belief state: the state posterior, information age, remaining budget and in-transit requests. Paired replay on the same recorded trajectories corrects action values. A support-domain gate restricts corrections in unfamiliar states. In the main resource setting, the corrected policy reduces mean squared error by 14.90\% on validation data and 6.75\% on the reused test set relative to empirical-risk dynamic programming. Without new requests, validation forecasts retain at least 95\% empirical marginal coverage for 0.1/0.2/0.4 seconds at tolerances 1.7163/3.4326/6.8653, respectively.''',
'使决策动作先于状态清单，拆开校正与门控句；预算、延迟、基线和边际覆盖限定均保留。')
edit(n,
r'''\textbf{Problem 3:} A conditional duration model uses disclosed demonstration prefixes. After each task completes, we use its returned service duration to update the posterior of the task-family shift under the truncated likelihood. The rolling scheduler accounts for release times, precedence constraints, equipment occupancy, costs and deadlines. Adaptive scenario allocation reduces the number of action--scenario evaluations. Across 120 additional assignment seeds from the existing source pool, weighted on-time completion reaches 83.984\%, improving on the no-feedback ablation by 0.385 percentage points. Action--scenario evaluations decrease by 51.5\% relative to the fixed-64-scenario method with the same feedback mechanism.''',
r'''\textbf{Problem 3:} Disclosed demonstration prefixes condition the duration model. When a task finishes, its returned service duration updates the posterior task-family shift through the truncated likelihood. The rolling scheduler then works with release times, precedence constraints, equipment occupancy, costs and deadlines. We allocate scenarios adaptively to reduce action--scenario evaluations. Over 120 additional assignment seeds from the existing source pool, weighted on-time completion reaches 83.984\%, a gain of 0.385 percentage points over the no-feedback ablation. With the same feedback mechanism, adaptive allocation uses 51.5\% fewer action--scenario evaluations than the fixed-64-scenario method.''',
'按信息返回与决策更新的原有关系表达，区分反馈收益和采样节省；数值原样保留。')
edit(n,
r'''We further assess the models through sensitivity analyses, baseline comparisons, ablations and constraint audits. On the available datasets, the framework improves state estimation and active-observation decisions. In the studied scheduling scenarios, naturally returned service-duration feedback improves average on-time performance. Prediction errors and limited cross-environment generalization qualify these conclusions.''',
r'''Sensitivity analyses, baseline comparisons, ablations and constraint audits complete the evaluation. The available data show gains in state estimation and active-observation decisions. In the studied scheduling scenarios, feedback from completed services improves average on-time performance. Prediction errors and the limited evidence for cross-environment generalization define the scope of these findings.''',
'直接说明各类证据及结论范围，避免模板化收尾；没有扩大泛化结论。')

n='sections/01_introduction.tex'
edit(n,
r'''Machine vision, connected sensing and electronic payment have advanced product recognition and checkout in unmanned retail. Reliable operation nevertheless depends on timely, affordable restocking. Hand motion changes during reaching, picking, placing and arranging. Shelf edges, limbs and moving carts can also obscure observations. A system must therefore estimate the current state, assess how long its prediction remains useful, and allocate further observations before scheduling subsequent work.''',
r'''Machine vision, connected sensing and electronic payment have advanced product recognition and checkout in unmanned retail. Timely, affordable restocking remains essential to reliable operation. Hand motion changes as workers reach, pick, place and arrange goods. Shelf edges, limbs and moving carts can obscure these movements. The system must estimate the current state, decide how long its prediction remains useful, and allocate further observations before scheduling subsequent work.''',
'去除不承担必要逻辑作用的连接词，明确动作主体。')
edit(n,
r'''The supplied EgoDemo, EgoPro and EgoStandard records contain video, three-dimensional hand trajectories, camera parameters, timestamps, quality flags and semantic intervals. We use these human records for state inference and observation replay. The recorded operation durations and their uncertainty also inform the prescribed scheduling scenarios~\cite{problem}. Recorded hand states and scenario service times remain distinct from physical product states and measured robot performance.''',
r'''The supplied EgoDemo, EgoPro and EgoStandard records contain video, three-dimensional hand trajectories, camera parameters, timestamps, quality flags and semantic intervals. These human records support state inference and observation replay. Recorded operation durations and their uncertainty also inform the prescribed scheduling scenarios~\cite{problem}. The quantities describe recorded hand states and scenario service times; physical product states and measured robot performance are separate quantities.''',
'减少重复主语，保持人体记录与物理机器人测量之间的区别。')
edit(n,
r'''All three problems ask how incomplete information should influence decisions. Problem 1 identifies a compact motion state and separates motion uncertainty from observation quality. Problem 2 values an additional observation relative to waiting. Problem 3 updates its duration model using feedback from completed tasks and applies it to constrained scheduling. Figure~\ref{fig:overall} summarizes these dependencies and the evidence used at each stage.''',
r'''All three problems ask how to make decisions with incomplete information. Problem 1 identifies a compact motion state and treats motion uncertainty separately from observation quality. The decision in Problem 2 is whether an additional observation is worth requesting rather than waiting. Problem 3 turns to constrained scheduling, updating its duration model with feedback from completed tasks. Figure~\ref{fig:overall} shows the links between these steps and their supporting evidence.''',
'打散三问连续同构句法，保留三问分工和先后依赖。')
edit(n,
r'''\textbf{Interfaces.} The six-dimensional posterior and capture time from Problem 1 directly initialize Problem 2. Problem 3 builds a separate duration model from permitted demonstration prefixes: a hand position is neither a product position nor a substitute for task duration.''',
r'''\textbf{Interfaces.} Problem 2 starts from the six-dimensional posterior and capture time supplied by Problem 1. Problem 3 uses a separate duration model fitted to the permitted demonstration prefixes. Hand position, product position and task duration describe different quantities; the hand-state estimate cannot substitute for either of the latter two.''',
'将接口动作写清楚，保留不同物理量之间的必要界限。')
edit(n,
r'''\textbf{Evidence.} Environment-level splits separate fitting, calibration and evaluation. For state prediction, we assess point error, predictive density and coverage separately. Observation policies are compared by request value and resource use. Scheduling is assessed by completion, punctuality, tardiness, cost and occupancy. An improvement in one measure does not establish an improvement in all others. Each solution follows the same chain: structural limitation, model construction, computation, controlled comparison and scope of validity.''',
r'''\textbf{Evidence.} Environment-level splits separate fitting, calibration and evaluation. State prediction is assessed through point error, predictive density and coverage, each measured separately. Request value and resource use guide the observation-policy comparison. For scheduling, we report completion, punctuality, tardiness, cost and occupancy. Gains are interpreted against the relevant measure. Each solution moves from a structural limitation to model construction, computation and controlled comparison, followed by its scope of validity.''',
'减少被动句与重复否定，保留评价维度不可相互替代的含义和原论述链条。')

n='sections/02_assumptions.tex'
edit(n,
r'''\textbf{Coordinate scale.} Within-record geometry supports local motion modeling. Because physical units and anatomical correspondence across sources are not fully established, fixed source scales normalize coordinates. These errors should not be interpreted as measures of physical product-location accuracy.''',
r'''\textbf{Coordinate scale.} Local motion is modeled from within-record geometry. We normalize coordinates with fixed source scales because physical units and anatomical correspondence across sources remain uncertain. The reported errors describe those normalized records; measuring physical product-location accuracy would require verified units and correspondence.''',
'明确归一化的操作主体及误差含义，保留物理精度界限。')
edit(n,
r'''\textbf{Replay.} A request changes when a recorded observation becomes available, without changing the operator's subsequent motion. The same trajectory can therefore compare observation arrangements, but does not establish real robot closed-loop performance.''',
r'''\textbf{Replay.} A request changes the time at which a recorded observation becomes available. The operator's subsequent motion stays fixed, allowing observation arrangements to be compared on the same trajectory. This replay setting leaves real robot closed-loop performance outside the comparison.''',
'拆开重放假设及其可支持的比较，保留闭环实验界限。')
edit(n,
r'''\textbf{State simplification.} The hands are estimated separately, with source-specific noise parameters. This simplifies estimation; it does not imply that the two hands or different environments are physically independent.''',
r'''\textbf{State simplification.} We estimate the hands separately and use source-specific noise parameters. This is an estimation simplification. Physical dependence between the hands, or between environments, remains possible.''',
'用具体估计动作和独立短句表达简化假设，不引入物理独立性。')
edit(n,
r'''Linear transitions, Gaussian working noise, finite motion memory and moment approximations are justified in the corresponding sections. We do not assume that real movements exactly follow exponential damping, that new environments attain nominal coverage, or that approximate rolling decisions are globally optimal.''',
r'''The corresponding sections justify linear transitions, Gaussian working noise, finite motion memory and moment approximations. They are working assumptions. Real motion may depart from exponential damping, coverage may shift in new environments, and the rolling decisions are approximate rather than globally optimal.''',
'集中表达工作假设的三项原有限定，避免长串否定从句。')

# Further edits are registered below before any file is written.
n='sections/04_problem_one.tex'
edit(n,
r'''Hand-position forecasts can fail for two main reasons: the current motion trend may not persist, and occlusion or posture changes may degrade recorded coordinates. We therefore model motion states and short-term observation degradation separately. Position alone omits motion trends, while raw differences amplify noise. A joint position--velocity state permits recursive estimation, with three- and nine-dimensional alternatives testing whether additional states are useful. Quality flags describe recording conditions rather than known noise variances; their use in the main filter must be tested rather than assumed.''',
r'''Hand-position forecasts face two distinct difficulties. The current motion trend may fade, while occlusion or posture changes can degrade the recorded coordinates. We model motion states and short-term observation degradation separately. Position alone omits the motion trend, and raw differences amplify noise. Joint position--velocity estimation addresses both issues recursively; three- and nine-dimensional alternatives test the value of additional states. Quality flags describe recording conditions. Whether they help the main filter is an empirical question, since they do not specify known noise variances.''',
'按原有两类失效原因展开，拆分质量标志与噪声方差的长句，不删除候选维度。')
edit(n,
r'''All positions are finite. The 1,000 flagged observations account for 0.7568\% of hand observations. The main filter uses finite coordinates returned on time; downweighting or skipping flagged updates are alternatives. Only eligible reference targets contribute coordinate error. Quality-based eligibility is fixed independently of model error. When natural degradation has no independent reference, we analyze missingness and recovery but do not calculate true-position error.''',
r'''All positions are finite. The 1,000 flagged observations account for 0.7568\% of hand observations. We keep finite coordinates returned on time in the main filter and test downweighting or skipping flagged updates as alternatives. Coordinate error is scored only against eligible reference targets, with quality-based eligibility fixed independently of model error. During natural degradation, an independent reference may be unavailable. In those cases we analyze missingness and recovery; true-position error remains unmeasured.''',
'将筛选与评分操作写成具体动作，保留所有观测和缺少真值的限制。')
edit(n,
r'''We estimate fitting scales from the corresponding fitting subset. Common evaluation scales follow the earlier convention locked on official training data. Predictions are converted by their scale ratio before scoring. Errors are not labeled in metres because physical units and cross-source keypoint anatomy remain uncertain. At each origin, only captured and returned history is available. Training futures may form offline fitting/calibration targets; held-out futures are for evaluation only.''',
r'''We estimate fitting scales within the corresponding fitting subset and retain the common evaluation scales previously locked on official training data. Before scoring, predictions are converted by the ratio of these scales. Physical units and cross-source keypoint anatomy remain uncertain, so errors are reported without metre units. At each origin the model sees captured and returned history only. Future training observations can supply offline fitting/calibration targets; held-out futures are reserved for evaluation.''',
'改善尺度说明的衔接，保留训练／评估信息角色和单位限制。')
edit(n,
r'''Shorter intervals therefore amplify noise; further differences for acceleration amplify it again. Joint estimation avoids treating these noisy differences as exact velocity measurements. Define''',
r'''Shorter intervals amplify noise, and differencing again to estimate acceleration compounds it. We estimate the state jointly instead of treating these differences as exact velocity measurements. Define''',
'去除冗余连接词，以明确动作引入原状态定义。')
edit(n,
r'''Here $p_t,v_t\in\R^3$, $z_t$ is the recorded position and $\varepsilon_t$ is observation noise. Position is observed directly, while velocity is inferred through history and dynamics. For an ideal differentiable path observed continuously without noise, velocity is the time derivative of position. Discrete noisy or missing records do not provide that derivative exactly. Six dimensions are a parsimonious candidate, not a proof of global optimality or statistical sufficiency. Matched three- and nine-dimensional comparisons test the value of the added components.''',
r'''Here $p_t,v_t\in\R^3$, $z_t$ is the recorded position and $\varepsilon_t$ is observation noise. We observe position directly and infer velocity from history and dynamics. Continuous, noise-free observation of an ideal differentiable path would reveal velocity as its position derivative. Our discrete records contain noise and gaps, leaving that derivative uncertain. Six dimensions give a compact candidate state. Matched three- and nine-dimensional comparisons assess its added components; global optimality and statistical sufficiency would require stronger evidence.''',
'保留理想导数条件与六维状态的候选地位，避免结论接连续否定。')
edit(n,
r'''Smoothing the current velocity does not imply that it persists into the future. For a common set of eligible origins $\mathcal O$, project future displacement onto the estimated initial velocity:''',
r'''A smoothed velocity estimate describes current motion; its persistence still needs to be checked. For a common set of eligible origins $\mathcal O$, project future displacement onto the estimated initial velocity:''',
'以当前估计和未来持续性的具体区别提出原诊断。')
edit(n,
r'''For a nonzero denominator, this measures projected displacement contribution in seconds; it is not a velocity autocorrelation. Environment medians at leads $0.1,0.2,0.5,1,2$ seconds are approximately $0.094,0.156,0.265,0.264,0.154$ seconds. Eight of 12 comparable environments have a lower two-second value than their half-second value (Figure~\ref{fig:memory}). This diagnostic motivates finite predictive memory, but its interpretation depends on the velocity estimate used.''',
r'''With a nonzero denominator, the projection measures a displacement contribution in seconds, distinct from velocity autocorrelation. Environment medians at leads $0.1,0.2,0.5,1,2$ seconds are approximately $0.094,0.156,0.265,0.264,0.154$ seconds. Eight of 12 comparable environments have a lower two-second value than their half-second value (Figure~\ref{fig:memory}). This decline motivates finite predictive memory. Its interpretation depends on how the initial velocity was estimated.''',
'拆开数值现象与建模解释，保留非自相关定义及估计依赖。')
edit(n,
r'''The variance intensity is $q_d$, so the diffusion coefficient is $\sqrt{q_d}$, and $R_d=r_dI_3$ is the observation covariance. Process increments, observation noise and prior errors are independent; axes share noise intensities. These parameters describe the records statistically, rather than identified robot dynamics.''',
r'''The variance intensity $q_d$ gives diffusion coefficient $\sqrt{q_d}$; observation covariance is $R_d=r_dI_3$. We assume independent process increments, observation noise and prior errors, with equal noise intensities across axes. The fitted parameters give a statistical description of the records. Identifying robot dynamics would be a separate task.''',
'明确随机模型假设和参数解释，保留扩散系数与强度的区别。')
edit(n,
r'''Since $a_h\to1/\gamma$, the initial velocity's mean contribution saturates, whereas constant-velocity extrapolation grows linearly. Shared forcing generates the position--velocity cross-covariance, which must be retained. As $\gamma\to0$, the model reduces to a constant-velocity state driven by white acceleration noise. Saturating mean displacement does not bound uncertainty: forcing continues to accumulate. Persistent straight motion, sudden stops and reversals can still violate a single exponential-memory approximation.''',
r'''As $a_h\to1/\gamma$, the mean contribution of the initial velocity saturates; constant-velocity extrapolation would keep growing linearly. Shared forcing also creates position--velocity cross-covariance, so we retain those terms. In the limit $\gamma\to0$, the model becomes a constant-velocity state driven by white acceleration noise. Uncertainty can keep growing as forcing accumulates, even when mean displacement saturates. Persistent straight motion, sudden stops and reversals remain difficult for a single exponential-memory approximation.''',
'将均值、协方差和失效运动分别说明，保持全部极限和不确定性含义。')
edit(n,
r'''Under the stated second-moment and unbiasedness conditions, the Kalman gain minimizes the error covariance within the class of linear fusion estimators. Under a correct linear Gaussian model, the resulting filtered state estimate is also the conditional mean~\cite{kalman}. Missing observations trigger prediction only. Returned observations update the state; missing coordinates are never filled with artificial zeros. Source-specific $Q_d,R_d$ are fitted and fixed in the final model, with adaptive and robust variants retained as comparisons.''',
r'''The Kalman gain minimizes error covariance among linear fusion estimators when the stated second-moment and unbiasedness conditions hold. If the linear Gaussian model is correct, the filtered estimate also equals the conditional mean~\cite{kalman}. With a missing observation, we predict without updating. A returned observation triggers an update; artificial zeros never replace missing coordinates. The final model uses fitted, fixed source-specific $Q_d,R_d$. Adaptive and robust variants remain comparison methods.''',
'拆开最优性条件与递推实现，保留线性估计类、Gaussian条件和缺失处理。')
edit(n,
r'''Here $N_{d,b}$ counts training pairs and $N_{d,b,1}$ counts flagged targets among them. The estimate conditions only on the current flag. It neither asserts a universal Markov process nor converts quality probability into a known coordinate-noise variance. We compare it with the source-wide event rate using Brier score and average precision (AP); overall classification accuracy alone would conceal rare-event performance.''',
r'''Here $N_{d,b}$ counts training pairs and $N_{d,b,1}$ counts flagged targets among them. Conditioning uses the current flag alone. This estimates a short-term flag risk, while a universal Markov law and known coordinate-noise variance remain separate assumptions. Brier score and average precision (AP) compare the estimate with the source-wide event rate. These measures expose rare-event performance that overall classification accuracy can conceal.''',
'集中表述质量风险的含义，保留不能推导Markov律或噪声方差的限制。')
edit(n,
r'''$P_t$ is the origin posterior covariance. The additional $R_d$ is necessary because the scored target is a noisy future observation. A working covariance does not ensure Gaussian errors. We first calibrate scale at a fixed mean, then model heavy tails by''',
r'''$P_t$ is the origin posterior covariance. We add $R_d$ because the scored target is itself a noisy future observation. Gaussian errors are only a working description at this stage. We first calibrate scale at a fixed mean and then account for heavy tails with''',
'明确参考噪声项的来源，避免重复的模型否定句。')
edit(n,
r'''The threshold $c_{\tau,d,h}$ targets coverage $\tau$ using hierarchical weights over environments, records, hands and origins. This empirical threshold is not the theoretical Student-t quantile. Density comparisons therefore keep means and region settings fixed, separating heavy-tail density gains from empirical coverage changes.''',
r'''We estimate $c_{\tau,d,h}$ for target coverage $\tau$ using hierarchical weights over environments, records, hands and origins. Calibration observations determine this threshold; a theoretical Student-t quantile would give a different construction. Holding means and region settings fixed lets the density comparison isolate heavy-tail gains from empirical coverage changes.''',
'用阈值如何求得替代生硬的is distinct from，保留经验与理论区域之别。')
edit(n,
r'''We preselect complex candidates using environment-level cross-validation and accept them on the validation set only if the score, coverage and region size jointly satisfy the specified criteria. The already-used test set is a frozen-model re-evaluation, not a new independent confirmation, and isolated test improvements do not trigger reselection. For each source, we calculate conditional parameter intervals from 100 whole-environment resamples. These intervals condition on the selected model, damping and scales, and exclude model-selection uncertainty.''',
r'''Environment-level cross-validation preselects complex candidates. Acceptance on validation requires the score, coverage and region size to meet the specified criteria jointly. We re-evaluate the frozen model on the already-used test set and keep the selection fixed even if an isolated test score improves. Those results remain repeated evaluation rather than independent confirmation. For each source, 100 whole-environment resamples give conditional parameter intervals with the selected model, damping and scales held fixed. Model-selection uncertainty lies outside these intervals.''',
'按实际候选验收和复评步骤表述，保留测试复用与条件区间限制。')
edit(n,
r'''Table~\ref{tab:means} and Figure~\ref{fig:q1evidence} show why dimensionality alone is insufficient. The 9D acceleration model has no stable advantage. Fixed damping reduces validation $J$ from 3.9223 for RW3 to 3.3040. Conditional damping improves internal CV but attains 3.3238 on validation, so $\gamma=4$ is retained. These results support finite memory plus recursive noise handling, not universal superiority of every 6D model over every 3D or acceleration model.''',
r'''Table~\ref{tab:means} and Figure~\ref{fig:q1evidence} show that dimension alone cannot explain performance. The 9D acceleration model has no stable advantage. Fixed damping reduces validation $J$ from 3.9223 for RW3 to 3.3040. Conditional damping improves internal CV, yet its validation score is 3.3238; we retain $\gamma=4$. The comparisons favor finite memory combined with recursive noise handling. They apply to the tested models, rather than giving a universal ranking of 6D, 3D and acceleration states.''',
'保留固定衰减的优势与取舍原因，限定对象不变；不补写惊讶或猜测。')
edit(n,
r'''Quality conditioning improves the validation Brier score from 0.01348 to 0.01267 in EgoPro and from 0.04605 to 0.04487 in EgoStandard, but only 18 and eight positive pairs are observed; EgoDemo has no positive validation pairs. This sparsity limits inference. Quality-adaptive $R$ has limited early benefit, while history-adaptive $Q$ and robust updates give no stable gain. The quality model remains a separate auxiliary branch.''',
r'''Quality conditioning improves the validation Brier score from 0.01348 to 0.01267 in EgoPro and from 0.04605 to 0.04487 in EgoStandard. Evidence is sparse: the two sources have only 18 and eight positive pairs, and EgoDemo has no positive validation pairs. Quality-adaptive $R$ offers limited early benefit. History-adaptive $Q$ and robust updates give no stable gain, so we retain the quality model as a separate auxiliary branch.''',
'将稀疏样本和不同改造结果分句，保留全部Brier数值与正例数。')
edit(n,
r'''The Student-$t_4$ predictive density reduces validation NLL by 0.7694 nats/target against calibrated Gaussian densities with identical means and region settings. Nominal 95\% regions nevertheless cover only 91.99\%, 91.65\% and 92.29\% at the three main leads. A directional/history-conditioned covariance candidate, P3, improves nested-CV scoring but enlarges validation radius by 12.23\% and reduces one-second coverage by 2.0109 percentage points. It does not meet the joint acceptance criteria. The final P0 configuration combines a fixed-damping Kalman filter, a Student-t predictive density and lead-specific empirical regions; rejected candidates remain documented.''',
r'''The Student-$t_4$ predictive density reduces validation NLL by 0.7694 nats/target against calibrated Gaussian densities with identical means and region settings. Coverage still falls short of the nominal 95\%: it is 91.99\%, 91.65\% and 92.29\% at the three main leads. P3, the directional/history-conditioned covariance candidate, improves nested-CV scoring. On validation, its radius expands by 12.23\% and one-second coverage falls by 2.0109 percentage points. We reject it under the joint acceptance criteria and retain P0: a fixed-damping Kalman filter, a Student-t predictive density and lead-specific empirical regions. The rejected candidates remain documented.''',
'用有记录的验收决定增强过程清晰度，保留欠覆盖、P3失败原因及P0组成。')
edit(n,
r'''For $\gamma\in\{3,4,5\}$ and one-factor multipliers 0.5/2 on $Q$ or $R$, validation $J$ changes by at most 0.8\% and 0.5\%, respectively. This establishes local point-score stability, not coverage stability. EgoPro has only two fitting environments and wide parameter intervals; Appendix~\ref{app:q2extras} reports estimates and perturbations.''',
r'''For $\gamma\in\{3,4,5\}$ and one-factor multipliers 0.5/2 on $Q$ or $R$, validation $J$ changes by at most 0.8\% and 0.5\%, respectively. Point scores are locally stable under these perturbations; coverage stability requires its own assessment. EgoPro has only two fitting environments, leaving wide parameter intervals. Appendix~\ref{app:q2extras} reports the estimates and perturbations.''',
'保留局部灵敏性与覆盖不可替代的含义，减轻结论加否定尾句。')
edit(n,
r'''Calibrating the maximum standardized score over ten checkpoints from 0.1 to 1 second enlarges P0 radii by 25.13\%. Joint coverage rises from 85.33\% to 93.67\% on validation and from 81.12\% to 90.39\% on the reused test set. This improves joint coverage at the cost of larger prediction regions at the specified discrete checkpoints; it does not provide a continuous-time, new-environment or physical-safety guarantee.''',
r'''Calibration of the maximum standardized score over ten checkpoints from 0.1 to 1 second enlarges P0 radii by 25.13\%. Joint coverage rises from 85.33\% to 93.67\% on validation and from 81.12\% to 90.39\% on the reused test set. Larger prediction regions buy higher joint coverage at those discrete checkpoints. Continuous-time coverage, transfer to new environments and physical safety remain outside this evaluation.''',
'使覆盖—大小取舍更直接，完整保留离散时间及适用范围限制。')

n='sections/05_problem_two.tex'
edit(n,
r'''Problem 1 provides a motion posterior, but growing uncertainty alone does not determine when to refresh it. An early request may exhaust opportunities needed later; a late request may return too late to help. We fix the forecaster and optimize observation timing over the whole window under common resources:''',
r'''Problem 1 supplies the motion posterior. Choosing when to refresh it requires more than tracking uncertainty: an early request can consume an opportunity needed later, while a late one may return after it can help. We hold the forecaster fixed and optimize observation timing over the whole window under common resources:''',
'用观测时机的具体矛盾引出原目标，保持预测器与资源控制不变。')
edit(n,
r'''Reference observations are used to score offline predictions and never enter online decisions. The main comparison fixes the request budget without an extra request penalty; costs and tolerances are studied separately. We estimate losses during missing observations with a motion-informed risk proxy. A finite-horizon planner then compares the values of requesting and waiting, and paired replay corrects its action-value bias.''',
r'''Reference observations score offline predictions; online decisions use returned information only. The main comparison fixes the request budget and adds no extra request penalty. Costs and tolerances are studied separately. During missing observations, a motion-informed proxy estimates loss. The finite-horizon planner compares requesting with waiting, after which paired replay corrects its action-value bias.''',
'拆分评价、资源设定和建模步骤，保留参考值不能进入决策的约束。')
edit(n,
r'''A measurement $z_c$ captured at $c$ becomes available at $a=c+\delta_{\rm obs}$. Starting from the latest posterior at capture time $\ell$ based on returned observations, we propagate to the new capture time and update with the measurement. We then propagate to the current time $t\ge a$:''',
r'''A measurement $z_c$ is captured at $c$ and becomes available at $a=c+\delta_{\rm obs}$. The latest posterior based on returned observations is indexed by capture time $\ell$. We propagate it to the new capture time, update with the measurement, and then propagate to the current time $t\ge a$:''',
'拆开后验的时间定义和递推动作，保留全部时钟关系。')
edit(n,
r'''This prevents a delayed coordinate from being treated as a current measurement. Under the single-in-transit rule, it matches filtering all returned observations in capture order (Appendix~\ref{app:q2math}). Figure~\ref{fig:q2mechanism} combines the delay mechanism with the two distinct safeguards used by the decision system.''',
r'''The update uses the coordinate at its capture time, even though it arrives later. With one request in transit at most, this is equivalent to filtering returned observations in capture order (Appendix~\ref{app:q2math}). Figure~\ref{fig:q2mechanism} shows the delay mechanism and the decision system's two distinct safeguards.''',
'以实际处理方式替代防御性否定，保留等价性成立条件。')
edit(n,
r'''With fixed linear KF parameters, covariance depends on initial uncertainty and observation times, not measurement values. Two different motions can therefore share a covariance plan. Conditional MSE contains both covariance trace and squared conditional bias, so covariance alone can miss systematic motion errors. For per-axis future-reference variance $v^{\rm ref}$, use''',
r'''For fixed linear KF parameters, initial uncertainty and observation times determine the covariance plan. Measurement values do not enter it. Two different motions can share that plan even when their systematic errors differ. Conditional MSE contains both covariance trace and squared conditional bias, which motivates a motion-dependent loss proxy. For per-axis future-reference variance $v^{\rm ref}$, use''',
'展开协方差相同而误差可能不同的机理，保留偏差—方差分解含义。')
edit(n,
r'''Here $\omega=t-\ell$ is information age. $\widehat L_0$ is exact only for unbiased predictions with matched variance. $\widehat L_1$ combines an intercept, covariance and a velocity-based displacement scale; the last feature adds motion information, rather than identifying an exact bias term. Nonnegative coefficients are fitted with regularization in training-environment CV replay.''',
r'''Here $\omega=t-\ell$ is information age. With unbiased predictions and matched variance, $\widehat L_0$ gives the exact loss. The proxy $\widehat L_1$ adds an intercept and a velocity-based displacement scale to the covariance term. That scale supplies motion information; it is a feature, not an identified bias term. Training-environment CV replay fits nonnegative coefficients with regularization.''',
'将损失成立条件与附加特征分开，保留“运动特征不等于精确偏差”这一必要区别。')
edit(n,
r'''No-request errors grow with information age in continuously qualified two-second windows. We use illustrative tolerances of 1.7163, 3.4326 and 6.8653. For each tolerance, we find the longest initial sequence of checkpoints with at least 95\% empirical marginal coverage. In that order, these sequences last 0.1/0.2/0.4 seconds on validation and 0.1/0.3/0.5 seconds on the reused test set. These results give empirical limits on acceptable prediction horizons based on marginal coverage at individual checkpoints; they are not joint-path guarantees. Motion features use returned history only; undisclosed semantic-stage labels are excluded. Appendix~\ref{app:common} describes task and operation-interval heterogeneity.''',
r'''Without requests, error grows with information age in continuously qualified two-second windows. We examine illustrative tolerances of 1.7163, 3.4326 and 6.8653. For each, the reported horizon is the longest initial sequence of checkpoints reaching at least 95\% empirical marginal coverage. The sequences last 0.1/0.2/0.4 seconds on validation and 0.1/0.3/0.5 seconds on the reused test set, respectively. These are empirical horizons for marginal coverage at individual checkpoints; joint-path coverage requires a separate assessment. Motion features use returned history alone, with undisclosed semantic-stage labels excluded. Appendix~\ref{app:common} describes task and operation-interval heterogeneity.''',
'使可等待时长的定义易读，完整保留容差、边际覆盖及信息限制。')
edit(n,
r'''$\eta_k$ records a pending request and its arrival time; $B_\ell$ is the most recently returned quality flag. The working state summarizes the available observations and resources~\cite{pomdp}. The planner approximates future observations that have not yet returned using zero-mean innovations and their second moments. This approximation yields a deterministic summary transition $\widetilde{\mathcal T}_k$. With no budget, an in-transit request, or the final checkpoint, only waiting is allowed. The recursion is''',
r'''$\eta_k$ records a pending request and its arrival time, and $B_\ell$ is the latest returned quality flag. This working state summarizes available observations and resources~\cite{pomdp}. For future observations still unavailable, the planner uses zero-mean innovations and their second moments. The resulting summary transition $\widetilde{\mathcal T}_k$ is deterministic. Waiting is the only admissible action when the budget is exhausted, a request is in transit, or the final checkpoint has been reached. The recursion is''',
'按状态、矩近似和合法动作逐项表达，不改变近似和动作约束。')
edit(n,
r'''Set $U_{N+1}=0$. Both actions share the current scoring loss, which cancels from their value difference. The main setting has $\lambda_{\rm int}=0$, with ties resolved by waiting. Actual arrivals update the filter using their innovations and trigger replanning. Backward induction is optimal for this deterministic surrogate tree, not the original stochastic observation problem. Eighteen independent enumeration cases reproduce its minimum cost.''',
r'''Set $U_{N+1}=0$. Requesting and waiting share the current scoring loss, so it cancels from their value difference. The main setting uses $\lambda_{\rm int}=0$ and resolves ties by waiting. When a measurement arrives, its innovation updates the filter and triggers replanning. Backward induction finds the optimum of the deterministic surrogate tree; the original observation problem retains stochastic future measurements. Eighteen independent enumeration cases reproduce the surrogate's minimum cost.''',
'保留Bellman最优性的对象，减少“最优但不是原问题”的模板句式。')
edit(n,
r'''High forecast risk need not justify an immediate request: arrival can miss the useful correction period or consume a later opportunity. We therefore compare''',
r'''A high forecast risk still leaves a timing question. A request may arrive after the useful correction period or consume an opportunity needed later. We compare''',
'把抽象判断改成具体时机问题，保留原决策动机。')
edit(n,
r'''Remaining replay costs are normalized by the full window's number of scored checkpoints. Requests change information arrival, not the underlying recorded motion, enabling paired comparison on one trajectory. Nested environment CV on 12 training environments generates 45,090 labels. Future references calculate offline targets only.''',
r'''We normalize remaining replay costs by the full window's number of scored checkpoints. The recorded motion stays fixed while requests change information arrival, allowing paired comparison on one trajectory. Nested environment CV on 12 training environments generates 45,090 labels. Future references are used only to calculate offline targets.''',
'主动化归一化操作，保留配对反事实重放和离线标签来源。')
edit(n,
r'''We compare ridge regression, additive splines and small trees using online covariance, velocity, age and resource features. Fitting the action gap aligns learning with the ranking of request and wait~\cite{mandi}. A proposed flip is accepted only in the training support domain and when''',
r'''Ridge regression, additive splines and small trees use online covariance, velocity, age and resource features. We fit the action gap to learn the ranking of request and wait directly~\cite{mandi}. A proposed flip is accepted only within the training support domain and when''',
'减少同一主语连续重复，保留候选与门控条件。')
edit(n,
r'''$|\widehat G_k|>\kappa\rho\hat\sigma_g$, where $\hat\sigma_g$ is the prediction disagreement of leave-one-environment-out correction models. Otherwise retain the original empirical-risk DP action. Support restrictions limit extrapolation; disagreement discourages flips that depend strongly on the training environment. Full-window replay evaluates the resulting policy, because locally improved action labels do not guarantee better trajectories.''',
r'''$|\widehat G_k|>\kappa\rho\hat\sigma_g$, where $\hat\sigma_g$ measures prediction disagreement among leave-one-environment-out correction models. Otherwise we keep the original empirical-risk DP action. The support restriction limits extrapolation, while disagreement screens flips that depend strongly on a particular training environment. We judge the resulting policy by full-window replay: better local action labels alone leave whole-trajectory performance unresolved.''',
'保留两类保护机制与全窗口验证的必要性，避免重复not a guarantee尾句。')
edit(n,
r'''Outer training-environment CV minimizes full-window MSE over correction strength, gating and lookahead. Grid search, random search~\cite{randomsearch} and fixed-kernel GP-EI Bayesian optimization (BO)~\cite{bo} each use three seeds and 12 candidate evaluations. For each seed, the methods share the first four points. Median terminal MSE is 2.13653, 2.14738 and 2.13446, respectively. BO improves on the grid by only 0.097\%, below the 1\% adoption threshold; online planning retains fixed parameters.''',
r'''We select correction strength, gating and lookahead by minimizing full-window MSE in outer training-environment CV. Grid search, random search~\cite{randomsearch} and fixed-kernel GP-EI Bayesian optimization (BO)~\cite{bo} each receive three seeds and 12 candidate evaluations. They share the first four points for each seed. Median terminal MSE is 2.13653, 2.14738 and 2.13446, respectively. BO's 0.097\% improvement over the grid falls below the 1\% adoption threshold. We retain fixed parameters for online planning.''',
'直接说明搜索预算、结果和部署取舍，保留所有数值和比较条件。')
edit(n,
r'''We enable correction under a resource condition only if its overall training-CV MSE is at least 1\% lower than the baseline and its MSE is lower in at least two of the three folds. Only the main condition passes among seven evaluated settings. We use covariance DP for all other evaluated settings and for new combinations within the implementation range. This resource-level switch differs from the per-action support gate: the former handles resource transfer; the latter controls local extrapolation after correction is enabled.''',
r'''A resource condition enables correction when overall training-CV MSE improves on the baseline by at least 1\% and MSE is lower in at least two of the three folds. Among seven evaluated settings, only the main condition passes. All other evaluated settings, and new combinations within the implementation range, use covariance DP. Resource selection handles transfer between conditions. Once correction is enabled, the per-action support gate controls local extrapolation.''',
'拆开资源级选择和局部门控，保留联合验收阈值及回退范围。')
edit(n,
r'''All active main-setting policies request twice per window, so differences arise from timing. Compared with the empirical-risk DP, correction reduces MSE by 14.90\% on validation and 6.75\% on the reused test set. It improves MSE in three of the four validation environments; the descriptive 95\% environment-paired bootstrap interval for the aggregate improvement is $[-0.79\%,23.92\%]$. Against covariance DP it improves validation by 22.44\%, but is 0.45\% worse on the reused test set. Distance-loss DP improves validation yet reaches test MSE 2.5394. One additional policy iteration improves training MSE by only 0.10\%; the single correction is retained. These results support the value of request timing, but not uniform superiority of action correction across environments or error measures.''',
r'''All active main-setting policies request twice per window. Timing accounts for their differences. Relative to empirical-risk DP, correction reduces MSE by 14.90\% on validation and 6.75\% on the reused test set. Three of the four validation environments improve; the descriptive 95\% environment-paired bootstrap interval for the aggregate improvement is $[-0.79\%,23.92\%]$. The comparison with covariance DP is mixed: validation MSE improves by 22.44\%, while reused-test MSE is 0.45\% worse. Distance-loss DP also improves validation, with test MSE reaching 2.5394. A further policy iteration lowers training MSE by just 0.10\%, so we retain the single correction. Request timing has value in these runs; the preferred policy varies with the environment and error measure.''',
'以配额相同的观察开头，完整保留优势、区间、反例和单步取舍，不扩大普遍性。')
edit(n,
r'''High-impact labels have $|G^{\rm replay}|$ exceeding 1\% of training no-request MSE; near-zero labels are analyzed separately. On reused test data, sign accuracy increases from 81.03\% to 82.96\%. On validation data, single-step paired loss rises slightly, whereas full-window MSE falls. The state distribution encountered during policy execution differs from the distribution represented by the locally generated action labels. When correction is always enabled, its training MSE exceeds that of covariance DP by about 5.1\%, 9.2\%, 11.4\% and 5.9\% under short windows, long windows, a one-request budget and zero delay, respectively. Resource switching avoids these observed training failures, while within-main-setting environment variation remains. Figure~\ref{fig:q2policy} shows the observed budget/delay conditions and a representative timing trace.''',
r'''High-impact labels have $|G^{\rm replay}|$ above 1\% of training no-request MSE; near-zero labels are analyzed separately. On reused test data, sign accuracy rises from 81.03\% to 82.96\%. Validation gives a different local picture: single-step paired loss rises slightly even though full-window MSE falls. Policy execution visits a different state distribution from the one represented by locally generated action labels. Always enabling correction raises training MSE above covariance DP by about 5.1\%, 9.2\%, 11.4\% and 5.9\% under short windows, long windows, a one-request budget and zero delay, respectively. Resource switching avoids those observed training failures. Variation between environments persists within the main setting. Figure~\ref{fig:q2policy} shows the budget/delay conditions and a representative timing trace.''',
'按局部标签、执行分布和资源失败顺序说明现象，保留全部反例与数值。')
edit(n,
r'''The budget- and delay-constrained planner allocates request opportunities. Paired replay corrects action values, while resource switching and action gating address different forms of mismatch. Tolerance experiments quantify request expenditure, while path recalibration accounts for residual uncertainty at the cost of larger prediction regions. Problem 3 carries forward the principle of valuing actions under available information, but uses its own duration and review model.''',
r'''The planner allocates request opportunities within budget and delay constraints. Paired replay corrects action values; resource switching handles transfer between resource conditions, and action gating restricts local extrapolation. Tolerance experiments measure request expenditure. Path recalibration accounts for residual uncertainty by enlarging prediction regions. Problem 3 applies the same principle of valuing actions from available information through a separate duration and review model.''',
'减少连续while并明确原有模块分工，保持与第三问的接口关系。')

n='sections/06_problem_three.tex'
edit(n,
r'''A short disclosed prefix cannot determine realized duration. Job order also changes travel cost, equipment location and later punctuality. We model task duration conditional on the permitted prefixes. At each event time, we compare feasible first actions by simulating complete heuristic continuations~\cite{saa,dynamic}. The objective is''',
r'''A short disclosed prefix leaves realized duration uncertain. Job order affects travel cost, equipment location and later punctuality as well. We condition the duration model on the permitted prefixes, then compare feasible first actions at each event time by simulating complete heuristic continuations~\cite{saa,dynamic}. The objective is''',
'用具体未决量和决策动作开篇，保持条件模型与模拟继续策略不变。')
edit(n,
r'''Weights, due times and completion times are $w_i,d_i,C_i$. We refer to this weighted on-time completion rate as punctuality. Policy $\pi$ uses only disclosed information; the scheduling horizon, cost budget, release times, precedence constraints and single-equipment occupancy are enforced as hard constraints. More scenarios reduce Monte Carlo error under a given duration model, but cannot remove distribution-shift bias. Cross-environment diagnostics show that duration shifts can change action rankings. We therefore update task-family duration shifts from completed-service feedback within each trial and use them in subsequent rolling decisions.''',
r'''Weights, due times and completion times are $w_i,d_i,C_i$. We call the weighted on-time completion rate punctuality. Policy $\pi$ uses disclosed information only, with the scheduling horizon, cost budget, release times, precedence constraints and single-equipment occupancy enforced as hard constraints. More scenarios reduce Monte Carlo error under a given duration model. Distribution-shift bias remains, and cross-environment diagnostics show that duration shifts can change action rankings. We use completed-service feedback within each trial to update task-family duration shifts for subsequent rolling decisions.''',
'拆开采样误差与分布偏移，保留反馈建模动机和全部硬约束。')
edit(n,
r'''Truncate at $Y_i\ge\ell=\log1.2$. The same joint model simulates all three prefix levels, maintaining information consistency. The final policy buys no extra reviews: initial predictions use the disclosed 0.2-second prefix and later updates use returned service feedback.''',
r'''We truncate at $Y_i\ge\ell=\log1.2$ and use the same joint model to simulate all three prefix levels, keeping their information consistent. Initial predictions use the disclosed 0.2-second prefix. Later updates use returned service feedback, so the final policy buys no extra reviews.''',
'以信息来源和更新时间组织句子，保留截断与零额外付费复核事实。')
edit(n,
r'''Service starts at $s_i$, completes at $s_i+L_i$, and releases the equipment at $s_i+\max(L_i,b_i)$. Execution cost includes $0.1b_i$ with $b_i\ge0.2$. For a punctuality objective, reducing the reservation leaves completion unchanged and relaxes the admission and cost constraints. It also makes the equipment available no later than under the original reservation. If the action budget permits the extra waits needed to mimic a larger-reservation policy, those waits reproduce its later actions. Thus $b_i=0.2$ weakly dominates larger reservations within that policy class. Appendix~\ref{app:extra} supplies sufficient conditions under the 200-action limit.''',
r'''Service starts at $s_i$, completes at $s_i+L_i$, and releases the equipment at $s_i+\max(L_i,b_i)$. Execution cost includes $0.1b_i$ with $b_i\ge0.2$. Reducing the reservation leaves completion unchanged, relaxes admission and cost constraints, and makes the equipment available no later. For the punctuality objective, a policy can reproduce the later actions of a larger-reservation policy by waiting, provided the action budget allows those extra waits. Within that policy class, $b_i=0.2$ weakly dominates larger reservations. Appendix~\ref{app:extra} gives sufficient conditions under the 200-action limit.''',
'合并同义的可行性描述，保留弱支配所需等待预算条件与目标范围。')
edit(n,
r'''S1--S3 contain 8/12/16 jobs, with horizons 100/100/125 seconds, budgets 32/34/40 and review limits 4/6/8. For zone distance $d_i^{\rm zone}$, service starts at $s_i=t+d_i^{\rm zone}+0.5$ and costs $2+0.1b_i+0.2d_i^{\rm zone}$. Admission checks the reservation interval and cumulative cost before execution. This simplification does not minimize overrun; a different penalty or reservation rule needs a new analysis. The resulting final action set is execute a feasible job, wait until the next release, or stop.''',
r'''S1--S3 contain 8/12/16 jobs, with horizons 100/100/125 seconds, budgets 32/34/40 and review limits 4/6/8. For zone distance $d_i^{\rm zone}$, service starts at $s_i=t+d_i^{\rm zone}+0.5$ and costs $2+0.1b_i+0.2d_i^{\rm zone}$. Before execution, admission checks the reservation interval and cumulative cost. The simplification serves punctuality rather than overrun minimization; changing the penalty or reservation rule would require a new analysis. The final action set is to execute a feasible job, wait until the next release, or stop.''',
'主动化准入检查，保留题面数值、目标和适用规则边界。')
edit(n,
r'''Completed tasks inform later members of the same family without assuming an extra common physical shock in the official simulator. We estimate prior scales from group-mean residuals obtained by leaving out one training environment at a time. We subtract the within-group noise contribution to the variance of the group means and shrink the resulting variance estimates toward the pooled variance:''',
r'''Completed tasks inform the duration law for later members of the same family. The uncertainty concerns that law, with no extra common physical shock added to the official simulator. To estimate prior scales, we leave out one training environment at a time and collect group-mean residuals. We subtract within-group noise from the variance of those means, then shrink the variance estimates toward the pooled variance:''',
'拆开参数不确定性解释和先验拟合步骤，保留官方独立抽样机制。')
edit(n,
r'''The truncation normalizer depends on $\theta$ and cannot be dropped. Bayes' rule gives''',
r'''Because the truncation normalizer depends on $\theta$, we retain it in the likelihood. Bayes' rule gives''',
'用明确数学依赖说明操作，而非额外否定句。')
edit(n,
r'''We use $\widehat\theta_{f,t}=\sum_{u\in\Theta}u\pi_{f,t}(u)$ to shift the joint model's $Y$ mean while keeping covariance unchanged. We then draw future duration scenarios. The prior tempers extreme updates based on limited feedback; accumulated data increasingly influence the posterior. Recomputing visible-history log-likelihoods avoids double-counting a task.''',
r'''We shift the joint model's $Y$ mean by $\widehat\theta_{f,t}=\sum_{u\in\Theta}u\pi_{f,t}(u)$ and keep covariance unchanged before drawing future duration scenarios. With little feedback, the prior tempers extreme updates; as data accumulate, they have more influence on the posterior. Each update recomputes log-likelihoods from visible history, preventing a task from being counted twice.''',
'串联原有计算步骤，保持后验均值代入、协方差固定和不重复计数。')
edit(n,
r'''The update is measurable with respect to $\mathcal F_t$. Subsequent simulation and action selection remain nonanticipative when they use these quantities only. Optimal policies allowed free feedback include policies that ignore it, so optimal information value is nonnegative. Posterior-mean substitution, finite scenarios and heuristic continuation are approximations whose actual gains require experiments. If a task is censored at the horizon, the trial ends and no further scheduling decision is made. Its unobserved full duration is not used to update the posterior.''',
r'''The update is measurable with respect to $\mathcal F_t$. Using these quantities alone keeps subsequent simulation and action selection nonanticipative. A policy allowed free feedback can still ignore it, so the optimal information value is nonnegative. Our implementation uses posterior-mean substitution, finite scenarios and heuristic continuation; experiments assess the gains from those approximations. A task censored at the horizon ends the trial. There is then no further scheduling decision, and its unobserved full duration is excluded from the posterior update.''',
'保留正式可测性和信息价值条件，拆开实现近似与删失处理。')
edit(n,
r'''The 1.5-standard-error rule is empirical, not a confidence guarantee. A separate Hoeffding--empirical-Bernstein rule~\cite{maurer2009} uses three scheduled looks and constructs simultaneous bounds for all action pairs. This rule differs from time-uniform confidence sequences~\cite{howard2021}. The rule often cannot certify a decision within the 64-scenario budget. We include it as a statistical control, not as a guarantee for the final allocation rule. Figure~\ref{fig:q3trace} combines a returned-feedback mechanism trace with the resulting schedule changes.''',
r'''We use the 1.5-standard-error rule as an empirical elimination threshold. Formal control is examined separately with a Hoeffding--empirical-Bernstein rule~\cite{maurer2009}: three scheduled looks give simultaneous bounds for all action pairs. These scheduled-look bounds differ from time-uniform confidence sequences~\cite{howard2021} and often leave a decision uncertified at the 64-scenario cap. Their guarantee belongs to that statistical control, rather than to the final empirical allocation rule. Figure~\ref{fig:q3trace} traces returned feedback and the resulting schedule changes.''',
'集中说明经验规则与正式控制的不同对象，保留预算下未认证和非时间一致限制。')
edit(n,
r'''We run $55\times3\times5\times30=24{,}750$ validation trials across fifty-five methods and 3,240 transfer trials across 18 methods. We retain only candidates whose mean transfer performance is no worse than that of the previous method. Among candidates within 0.2 percentage points of the best validation score, we select the one with the fewest action--scenario evaluations. The selected method is feedback-adaptive scheduling, which is then frozen.''',
r'''We run $55\times3\times5\times30=24{,}750$ validation trials across fifty-five methods and 3,240 transfer trials across 18 methods. A candidate first has to match or exceed the previous method's mean transfer performance. From those within 0.2 percentage points of the best validation score, we choose the one requiring the fewest action--scenario evaluations. This selects feedback-adaptive scheduling. We then freeze the method.''',
'将联合选择准则按原先后关系表达，保留预算和冻结顺序。')
edit(n,
r'''We then run ten prespecified comparisons over 4,500 trials using 30 new seeds. The paired difference interval for the first confirmation batch includes zero. We therefore keep the models and parameters fixed. Before running the fixed 7,200-trial precision extension, we specify 120 further seeds and four required comparisons in the experiment protocol. Both batches use new assignments drawn from the same four test environments; neither constitutes a blind test on unseen environments. We calculate difference intervals from 10,000 paired seed-block bootstrap resamples. Each resample retains all cases and mappings within each seed~\cite{bootstrap}.''',
r'''Ten prespecified comparisons over 4,500 trials use 30 new seeds. The first confirmation batch gives a paired difference interval that includes zero. We keep the models and parameters fixed and specify 120 further seeds and four required comparisons before running the fixed 7,200-trial precision extension. Both batches draw new assignments from the same four test environments. They assess assignment variation within those pools, leaving unseen-environment testing separate. Difference intervals use 10,000 paired seed-block bootstrap resamples, each retaining all cases and mappings within a seed~\cite{bootstrap}.''',
'使首次批次、固定追加批次和区间计算清楚连贯，保留无新环境盲测的范围。')
edit(n,
r'''Across 120 additional seeds, the final policy achieves 83.984\% versus 83.565\% previously: a gain of 0.419 percentage points, with a 95\% interval of [0.040, 0.742]. Against the clean no-feedback ablation, the gain is 0.385 percentage points [0.008, 0.709]. These comparisons indicate that natural feedback improves average on-time completion (Figure~\ref{fig:q3results}).''',
r'''Across 120 additional seeds, the final policy reaches 83.984\%, compared with the previous method's 83.565\%. The gain is 0.419 percentage points, with a 95\% interval of [0.040, 0.742]. Relative to the clean no-feedback ablation, the gain is 0.385 percentage points [0.008, 0.709]. We regard these paired comparisons as evidence that natural feedback improves average on-time completion in the studied setting (Figure~\ref{fig:q3results}).''',
'用有数值支撑的作者判断说明结果，保留精确区间及现有场景限定。')
edit(n,
r'''Table~\ref{tab:q3attribution} separates duration accuracy, feedback gains and computational savings. The separate timing benchmark uses three cases, four confirmation seeds and three repetitions under the nominal mapping, with method order rotated; policy time excludes simulator stepping. Distribution updates add overhead: the final policy's 72.13 ms/trial exceeds the previous adaptive policy's 59.54 ms/trial.''',
r'''Table~\ref{tab:q3attribution} distinguishes duration accuracy, feedback gains and computational savings. For timing, we use a separate benchmark with three cases, four confirmation seeds and three repetitions under the nominal mapping. Method order rotates, and measured policy time excludes simulator stepping. Distribution updates add overhead. The final policy takes 72.13 ms/trial, compared with 59.54 ms/trial for the previous adaptive policy.''',
'拆开计时条件与结果，保留策略耗时定义及相对上一版变慢事实。')
edit(n,
r'''A terminal residual model reduces out-of-fold MSE from 0.017416 to 0.014299 without improving scheduling. Second-action optimization, CVaR mixtures and other heuristic combinations likewise did not meet the joint selection criteria. Affine duration calibration performs well on the first batch of new assignments. However, its mean score on the environment-transfer evaluation is 2.066 percentage points below that of the previous adaptive policy, and the nested Brier score worsens from 0.178178 to 0.195611. We therefore do not adopt it based on its score on a single source pool.''',
r'''A terminal residual model lowers out-of-fold MSE from 0.017416 to 0.014299, yet scheduling fails to improve. Second-action optimization, CVaR mixtures and other heuristic combinations also fall short of the joint selection criteria. Affine duration calibration scores well on the first batch of new assignments. Its environment-transfer mean, however, is 2.066 percentage points below the previous adaptive policy, while nested Brier score worsens from 0.178178 to 0.195611. That transfer result rules it out despite the favorable score on a single source pool.''',
'保留负向候选与拒绝依据，避免只因文风把失败实验删掉。')
edit(n,
r'''In the 120-seed sample, the final policy's mean return over the worst-performing 20\% of trials is 51.351\%, versus 51.875\% previously: the lower tail does not improve. Neither transfer group has a lower mean score, but the wide intervals do not establish performance in arbitrary environments. Location shifts, a finite grid and posterior-mean substitution can miss multimodality, scale changes and within-family heterogeneity. Continuations omit counterfactual feedback updates, so this is an approximate feedback-adaptive rolling scheduler, not a full Bayes-adaptive dynamic program.''',
r'''In the 120-seed sample, mean return over the worst-performing 20\% of trials is 51.351\% for the final policy and 51.875\% previously. The lower tail remains a weakness. Mean score is no lower in either transfer group, although the wide intervals leave performance in arbitrary environments unresolved. Location shifts, a finite grid and posterior-mean substitution can miss multimodality, scale changes and within-family heterogeneity. The rolling scheduler is feedback-adaptive but approximate: continuations omit counterfactual feedback updates required by a full Bayes-adaptive dynamic program.''',
'将不同局限分别落在具体结果和近似环节上，保留尾部变差与非完整Bayes规划。')

n='sections/07_discussion.tex'
edit(n,
r'''Theory and experiments support different claims. Exact discretization, structural observability, positive-semidefinite covariance, finite-horizon Bellman recursion and posterior measurability establish mathematical properties under stated conditions. Parameter searches compare configurations but do not replace independent evaluation.''',
r'''The mathematical results and experiments answer different questions. Exact discretization, structural observability, positive-semidefinite covariance, finite-horizon Bellman recursion and posterior measurability hold under their stated conditions. Parameter searches compare configurations. Independent evaluation is still needed to assess their empirical performance.''',
'拆开数学性质、选型与独立评价三种证据，保留原有逻辑。')
edit(n,
r'''Earlier validation and test sets informed multiple research rounds (Table~\ref{tab:evaluationhistory}). Later freezes establish within-round order and reproducibility, not independent test status. Additional scheduling seeds change assignments within existing source pools, not environments. Appendix~\ref{app:history} reconstructs the retained records and extension protocol.''',
r'''Earlier validation and test sets informed multiple research rounds (Table~\ref{tab:evaluationhistory}). Later freezes document within-round order and reproducibility. They leave the earlier test exposure unchanged. Additional scheduling seeds generate different assignments within the existing source pools, with the environments held fixed. Appendix~\ref{app:history} reconstructs the retained records and extension protocol.''',
'保留测试复用实质局限，减少连续“X而不是Y”的机械句式。')
edit(n,
r'''Eligible records remain noisy, so normalized distance is a relative score, not measured product-location accuracy.''',
r'''Eligible records remain noisy. Normalized distance measures relative prediction error against those records; physical product-location accuracy would require separate measurements.''',
'以评分对象说明精度界限，不改变误差解释。')
edit(n,
r'''Prediction regions can under-cover; action correction does not dominate across resources or environments; average scheduling gains do not imply lower-tail gains; and fewer simulations do not necessarily reduce runtime. The modeling principles may transfer, but the current parameters and scores do not establish performance elsewhere. Physical deployment requires independent calibration of coordinates, product states and durations, and tests of how control actions alter subsequent motion.''',
r'''The remaining weaknesses are specific. Prediction regions can under-cover, action correction varies across resources and environments, and average scheduling gains can coexist with a weaker lower tail. Simulation counts and runtime also capture different computational costs. The modeling principles may transfer; performance with the current parameters and scores still needs evaluation elsewhere. Physical deployment requires independent calibration of coordinates, product states and durations, together with tests of how control actions alter subsequent motion.''',
'逐项保留原有局限，改用具体对象叙述而不重复否定模板。')

n='sections/09_q1_proofs.tex'
edit(n,
r'''These are the entries of~\eqref{eq:Q}, including the common-forcing position--velocity covariance. For any vector $y$,
$y^\top Q(h)y=q\int_0^h(y^\top g(u))^2\,\mathrm du\ge0$,
so $Q$ is positive semidefinite. For finite $h$, $g(u)\to(u,1)^\top$ as $\gamma\to0$. The integral limit gives the constant-velocity covariance entries $h^3/3,h^2/2,h$. This establishes exactness relative to the assumed SDE, not that real movements follow it exactly.''',
r'''These are the entries of~\eqref{eq:Q}, including the position--velocity covariance from common forcing. For any vector $y$,
$y^\top Q(h)y=q\int_0^h(y^\top g(u))^2\,\mathrm du\ge0$,
so $Q$ is positive semidefinite. For finite $h$, $g(u)\to(u,1)^\top$ as $\gamma\to0$. The integral limit gives the constant-velocity covariance entries $h^3/3,h^2/2,h$. The discretization is exact for the assumed SDE; whether real movements follow that SDE is an empirical question.''',
'只调整证明后的解释句，保留全部积分、极限、协方差项和模型条件。')
edit(n,
r'''The last term is positive semidefinite. Thus $K_*$ minimizes error covariance and its trace in this unbiased linear fusion class. With a correct Gaussian model, the linear mean is the conditional mean. The optimality result need not hold empirically when the model or parameters are mismatched.''',
r'''The last term is positive semidefinite, so $K_*$ minimizes error covariance and its trace in this unbiased linear fusion class. A correct Gaussian model also makes the linear mean equal to the conditional mean. In practice, this optimality depends on how well the model and parameters match the data.''',
'使用常见词说明最优性条件，保留模型失配时的适用限制。')
edit(n,
r'''and MSE $3r\{(1+h/\Delta)^2+(h/\Delta)^2\}$. The first method incurs motion bias; the second amplifies noise. Neither dominates unconditionally. This illustration motivates noisy-state estimation; it is not the complete risk of the implemented local regression or KF.''',
r'''and MSE $3r\{(1+h/\Delta)^2+(h/\Delta)^2\}$. The choice depends on the balance between motion bias in the first method and noise amplification in the second. This two-frame illustration motivates noisy-state estimation. The implemented local regression and KF have a fuller risk calculation.''',
'保留两帧例子的取舍和非完整风险性质，避免连续两句否定。')
edit(n,
r'''For $\nu=4$, covariance is $2\Sigma$, or $2T_{d,h}V_{t,h}$ here. This identity does not establish empirical reference coverage.''',
r'''For $\nu=4$, covariance is $2\Sigma$, or $2T_{d,h}V_{t,h}$ here. Empirical reference coverage is assessed separately from this distributional identity.''',
'保留协方差恒等式和经验覆盖的不同证据地位。')
edit(n,
r'''A positive weighted residual gives positive second derivative, so there is at most one interior root; if no root lies in the feasible interval, select the appropriate boundary. This is the pre-shrinkage single-group solution. The implementation additionally shrinks source log-temperatures toward the pooled value at that lead, so the resulting source temperatures are not independent exact NLL minimizers.''',
r'''With a positive weighted residual, the second derivative is positive and there is at most one interior root. If the feasible interval contains no root, select the appropriate boundary. This solves the single-group problem before shrinkage. The implementation then shrinks source log-temperatures toward the pooled value at that lead. Exact separate-group NLL minimization applies before this pooling step.''',
'拆分数值求解说明，保留凸性、边界及收缩后不再逐组精确最优。')
edit(n,
r'''Matrix validity does not imply transfer benefit; P3 fails the main acceptance criteria.''',
r'''The matrix is valid. Transfer benefit is assessed by the experiments, where P3 fails the main acceptance criteria.''',
'区分数学合法性和实验取舍，不改变P3失败结论。')

n='sections/10_q2_proofs.tex'
edit(n,
r'''Coordinates do not appear on the right. Induction therefore gives identical covariance trajectories for identical initial covariances and observation schedules, despite different motions. For any conditional error $e$ with finite second moment, write $\mu_e=\mathbb E[e\mid\mathcal I]$:''',
r'''The right-hand side uses covariances and the observation schedule alone. By induction, identical initial covariances and schedules give identical covariance trajectories even when motion differs. For any conditional error $e$ with finite second moment, write $\mu_e=\mathbb E[e\mid\mathcal I]$:''',
'明确归纳依据，保留协方差与测量值无关的数学条件。')
edit(n,
r'''The bound supports learning action differences directly. It does not establish global improvement for the final replanning policy. Its complete-window behavior is evaluated by replay. The gate uses disagreement among leave-one-environment-out models, $\hat\sigma_g(s)=\operatorname{sd}_e[g_\phi^{(-e)}(s)]$. A proposed action flip is accepted only when the current state lies within the training support domain and satisfies $|\widehat G|>\kappa\rho\hat\sigma_g$. This disagreement measures how consistently models trained on different environment subsets predict at the same state. It is not a strict confidence interval.''',
r'''The bound motivates learning action differences for the fixed continuation used in the comparison. We assess the final replanning policy over complete windows by replay. The gate uses disagreement among leave-one-environment-out models, $\hat\sigma_g(s)=\operatorname{sd}_e[g_\phi^{(-e)}(s)]$. A proposed action flip is accepted only within the training support domain and when $|\widehat G|>\kappa\rho\hat\sigma_g$. This quantity measures agreement between models fitted on different environment subsets at the same state. It represents fit-to-fit disagreement rather than a calibrated confidence interval; the bound itself gives no global improvement result for the final policy.''',
'保留固定继续策略、全局改进限制和门控条件，将两种不确定性集中说明。')
edit(n,
r'''because $(m-1)/m\le8/9$. The selected $r=0.9083682$ is therefore equivalent to the full horizon. The separate grid uses $\rho\in\{0,0.1,\ldots,1\}$ and $\kappa\in\{0,0.25,0.5,0.75,1\}$: 55 points, minimum MSE 2.13174, and a 0.73\% gap for the frozen setting. This diagnostic is not pooled with the 12-candidate search comparison.''',
r'''because $(m-1)/m\le8/9$. The selected $r=0.9083682$ gives the same lookahead as the full horizon. The separate grid uses $\rho\in\{0,0.1,\ldots,1\}$ and $\kappa\in\{0,0.25,0.5,0.75,1\}$: 55 points, minimum MSE 2.13174, and a 0.73\% gap for the frozen setting. We keep this diagnostic separate from the 12-candidate search comparison.''',
'改用直接表达，保留离散前瞻等价性和搜索预算分离。')

n='sections/11_additional_proofs.tex'
edit(n,
r'''Subtracting the first block row leaves diagonal blocks $I_3$ and $a_hI_3$, giving rank six. This is structural observability, not a velocity-accuracy guarantee: short intervals can be ill-conditioned and missing or anomalous measurements affect estimation. Position directions have unit eigenvalues, so velocity damping does not establish full-state open-loop asymptotic stability.''',
r'''Subtracting the first block row leaves diagonal blocks $I_3$ and $a_hI_3$, giving rank six and hence structural observability. Velocity accuracy also depends on conditioning and measurement quality: short intervals can be ill-conditioned, and missing or anomalous measurements affect estimation. Position directions retain unit eigenvalues, leaving the full open-loop state short of asymptotic stability despite velocity damping.''',
'保留秩、可观测性与稳定性区别，避免连用guarantee/does not establish。')
edit(n,
r'''If $P\succeq0,Q\succeq0,R\succ0$, both the prediction step and the Joseph-form update preserve positive semidefiniteness because they consist of sums of positive-semidefinite congruence terms. This property does not require empirical errors to be Gaussian. Irregular sampling and missingness do not justify a blanket time-invariant Riccati convergence claim.''',
r'''If $P\succeq0,Q\succeq0,R\succ0$, prediction and the Joseph-form update preserve positive semidefiniteness: both sum positive-semidefinite congruence terms. The covariance conditions are sufficient for this property even with non-Gaussian empirical errors. Riccati convergence under irregular sampling and missingness requires more than the usual time-invariant argument.''',
'简化句法但保留半正定条件、非Gaussian适用性和Riccati收敛边界。')
edit(n,
r'''Posterior-mean substitution changes only the joint model's log-duration mean, preserving covariance. It is not full posterior integration of a shared parameter. Truncation destroys ordinary normal conjugacy; grid computation does not use an untruncated closed-form update or imply that every observation reduces posterior variance.''',
r'''Posterior-mean substitution shifts only the joint model's log-duration mean and preserves covariance. Integration over the shared parameter's full posterior remains uncomputed. Truncation breaks ordinary normal conjugacy, so the grid uses the truncated likelihood rather than an untruncated closed-form update. A decrease in posterior variance after every observation is not assumed.''',
'保留近似推断方式、截断非共轭和后验方差限制，使用更常见动词。')
edit(n,
r'''The feasible policy class that permits free feedback includes every policy that ignores it. Allowing free feedback therefore cannot decrease Bayes-optimal expected return. This does not establish nondecreasing performance for finite scenarios, mean substitution or heuristic continuation; frozen experiments test the actual algorithm. Paid, time-consuming reviews require accounting for opportunity cost and do not inherit an unconditional free-information conclusion.''',
r'''Every policy that ignores free feedback remains feasible when feedback is allowed. The larger policy class has Bayes-optimal expected return at least as high. Our finite-scenario algorithm, with mean substitution and heuristic continuation, still needs frozen experiments to assess its actual performance. Paid reviews take time and carry opportunity cost, placing them outside this unconditional free-information comparison.''',
'以策略类包含关系表述原证明，不把理论信息价值转写成算法单调收益。')
edit(n,
r'''A union bound covers pairs, scheduled looks, tails and choice of bounds within one decision~\cite{maurer2009}. If the scenario cap is reached before near-optimality can be certified, we report budget termination rather than certification. The final empirical 1.5SE rule does not inherit this guarantee. A finite scheduled-look bound is not a time-uniform confidence sequence~\cite{howard2021} and does not control unknown-environment model error.''',
r'''A union bound covers pairs, scheduled looks, tails and the choice of bounds within one decision~\cite{maurer2009}. Reaching the scenario cap without a near-optimality certificate is recorded as budget termination. This guarantee applies to the statistical control at its scheduled looks. The final empirical 1.5SE rule has a different status, as do time-uniform confidence sequences~\cite{howard2021}. Unknown-environment model error remains outside the bound.''',
'集中说明置信控制的适用对象，保留未认证、非时间一致及模型误差边界。')
edit(n,
r'''This combines per-action Hoeffding bounds and requires no independence between actions within a scenario. If all empirical values are within $\epsilon$, the chosen candidate is within $2\epsilon$ of the best true candidate: $Q(a^*)-Q(\hat a)\le[Q(a^*)-\widehat Q(a^*)]+[\widehat Q(\hat a)-Q(\hat a)]$. The bound concerns finite-candidate estimation under the assumed simulator. It does not establish globally optimal continuation or performance in unknown environments. The empirical adaptive elimination rule cannot directly use this fixed-$M$ result.''',
r'''We combine the per-action Hoeffding bounds; actions within a scenario can be dependent. If all empirical values are within $\epsilon$, the chosen candidate is within $2\epsilon$ of the best true candidate: $Q(a^*)-Q(\hat a)\le[Q(a^*)-\widehat Q(a^*)]+[\widehat Q(\hat a)-Q(\hat a)]$. The result covers finite-candidate estimation under the assumed simulator. Globally optimal continuation and performance in unknown environments remain separate questions. The empirical adaptive elimination rule changes the sampling scheme, so the fixed-$M$ result cannot be applied directly.''',
'保留界的推导、独立性条件和适用范围，不改变固定预算与自适应抽样的差别。')

n='sections/13_common_evidence.tex'
edit(n,
r'''Source-duration diagnostics use 62 intervals from four reused test environments. Table~\ref{tab:duration} uses source seconds, not mapped scenario service times; coverage refers to nominal 90\% duration intervals. These diagnostics evaluate the frozen duration model separately from scheduling performance; they are not a new independent test.''',
r'''Source-duration diagnostics use 62 intervals from four reused test environments. Table~\ref{tab:duration} reports source seconds before mapping to scenario service times; coverage refers to nominal 90\% duration intervals. These are frozen-model diagnostics from the reused environments, reported separately from scheduling performance rather than as a new independent test.''',
'将单位与证据角色集中说明，保留复用测试性质。')
edit(n,
r'''These are existing evaluations of the frozen base model; the joint prefix model does not outperform the family prior here. Feedback's scheduling benefit is tested on new assignments separately, rather than interpreted as an unseen-environment duration gain.''',
r'''In these existing frozen-base-model evaluations, the joint prefix model offers no overall advantage over the family prior. We assess feedback's scheduling benefit separately on new assignments. That comparison concerns scheduling within the source pools, rather than improved duration prediction in unseen environments.''',
'保留前缀模型无优势与反馈收益的不同评价对象。')
edit(n,
r'''There are 1,000 low-quality hand observations. We group these observations into contiguous flagged runs for each hand. A run's recorded span is the last flagged timestamp minus the first; it is zero for a singleton and is not the true occlusion duration. EgoDemo/EgoPro/EgoStandard have 26/85/75 runs and 159/440/401 flagged observations, with median spans 0.1333/0.0667/0.0667 seconds. Full split-specific counts and quantiles are retained. Natural-degradation coordinate errors use eligible recovery points only, not unreferenced hidden positions.''',
r'''There are 1,000 low-quality hand observations. For each hand, we group adjacent flagged observations into runs. The recorded span is the last flagged timestamp minus the first, giving zero for a singleton. It measures the span of flags; true occlusion duration remains unobserved. EgoDemo/EgoPro/EgoStandard have 26/85/75 runs and 159/440/401 flagged observations, with median spans 0.1333/0.0667/0.0667 seconds. Full split-specific counts and quantiles are retained. Natural-degradation coordinate errors are scored at eligible recovery points only, where a reference is available.''',
'拆开标志持续时间定义，保留全部计数、单点零跨度及隐藏坐标不可评分条件。')
edit(n,
r'''In these nominal validation results, no paid reviews or reserved idle time occur in any of the three cases. Trial records retain censoring, cost components and occupancy. The nominal mean on-time rate exceeds 0.50 in all three cases, although this does not guarantee performance in new environments.''',
r'''All three cases in these nominal validation results use no paid reviews or reserved idle time. Trial records retain censoring, cost components and occupancy. Each case has a nominal mean on-time rate above 0.50. Performance in new environments still needs its own evaluation.''',
'保留零复核、零预留空闲和新环境适用边界，拆开长句。')

n='sections/14_evaluation_history.tex'
edit(n,
r'''The retained manifests distinguish a freeze before a particular evaluation from a final model fixed before any test results were inspected. They document the former. A complete log of human inspection is unavailable, so the first inspection time cannot be reconstructed for every problem. Times below are UTC and are taken from the original manifests, not file modification times. Original records and their hashes are supplied in \texttt{audit\_evidence/evaluation\_history/}.''',
r'''The retained manifests record freezes before particular evaluations. Establishing that the final model preceded all test inspection would require a complete inspection log, which is unavailable; the first inspection time remains unrecorded for some problems. Times below come from the original manifests in UTC, rather than file modification times. Original records and their hashes are supplied in \texttt{audit\_evidence/evaluation\_history/}.''',
'用记录能够说明的时间顺序开篇，保留首次查看不可完整追溯这一事实。')
edit(n,
r'''The third-round freeze is dated 13:28:52, followed by reused-test evaluation at 13:33:33. Its validation acceptance rule rejects candidate P3: the radius ratio is 1.1223, above 1.10, and the largest coverage drop is 2.0109 percentage points, above 2. The final model retains the earlier P0 distribution and fixed damped mean. The records report no test-based parameter refitting in these rounds. This narrower statement does not exclude influence from earlier inspection on the research agenda. Final validation and test scores are therefore development and exploratory re-evaluation evidence, respectively.''',
r'''The third-round freeze is dated 13:28:52, followed by reused-test evaluation at 13:33:33. Candidate P3 fails the validation acceptance rule: its radius ratio is 1.1223, above 1.10, and its largest coverage drop is 2.0109 percentage points, above 2. We retain the earlier P0 distribution and fixed damped mean. The records report no test-based parameter refitting in these rounds. Earlier inspection may still have influenced the research agenda. The final validation scores serve as development evidence, while the test scores remain exploratory re-evaluation evidence.''',
'保留冻结记录、全部验收阈值及测试影响范围，只调整语言。')
edit(n,
r'''These records support fixed-policy replay within the final round, not a final policy chosen before the original test data were ever inspected. In the main setting all active methods use two requests. Relative to empirical-risk DP, the final policy wins in three of four validation environments, with 14.90\% aggregate MSE improvement and a descriptive environment-paired 95\% bootstrap interval of $[-0.79\%,23.92\%]$. It is 0.45\% worse than covariance DP on the reused test set. This supports useful timing choices under the reported conditions, not uniform policy superiority.''',
r'''The final round replays a fixed policy, although the original test data had already been inspected during earlier development. All active methods in the main setting use two requests. Relative to empirical-risk DP, the final policy wins in three of four validation environments, with 14.90\% aggregate MSE improvement and a descriptive environment-paired 95\% bootstrap interval of $[-0.79\%,23.92\%]$. It is 0.45\% worse than covariance DP on the reused test set. Timing choices help under the reported conditions, with the policy ranking still depending on the comparison.''',
'保留复评性质、配额和反向基线结果，减少同一段内的对比否定模板。')
edit(n,
r'''After the initial 30-seed paired interval included zero, a separate fixed-size extension was registered at 16:58:50. The registration lists 120 seeds and four comparisons, with no model tuning or optional stopping. The two batches are reported separately. Their order supports evaluation of a fixed policy on new assignments from the existing pools; it does not support a blind test in new environments or erase earlier development on those pools. The reported bootstrap intervals describe assignment-seed variation conditional on those pools, rather than uncertainty from unseen environments.''',
r'''After the initial 30-seed paired interval included zero, we registered a separate fixed-size extension at 16:58:50. The registration lists 120 seeds and four comparisons, with no model tuning or optional stopping. The batches are reported separately and evaluate a fixed policy on new assignments from the existing pools. Earlier development on those pools remains part of the history, and no new-environment blind test is added. The bootstrap intervals describe assignment-seed variation conditional on those pools, with unseen-environment uncertainty outside their scope.''',
'保持追加试验的先后事实、固定样本及同源池条件，不改变独立性判断。')

# Three grounded author judgments, requested separately by the team.
edit('sections/04_problem_one.tex',
r'''We reject it under the joint acceptance criteria and retain P0: a fixed-damping Kalman filter, a Student-t predictive density and lead-specific empirical regions.''',
r'''It fails the joint acceptance criteria. We favor P0 here: a fixed-damping Kalman filter, a Student-t predictive density and lead-specific empirical regions.''',
'少量作者判断：偏好对应已有验收取舍，不增加主观经历或结果。')
edit('sections/05_problem_two.tex',
r'''We retain fixed parameters for online planning.''',
r'''For this task, we prefer to retain fixed parameters for online planning.''',
'少量作者判断：紧接0.097%收益与1%阈值，保留原部署方案。')

# Use familiar words where they have the same technical meaning.
edit('sections/05_problem_two.tex',
r'''from the same admissible decision state.''',
r'''from the same valid decision state.''',
'在普通叙述中使用常见valid；合法信息条件仍由原模型与协议定义。')

edit('main.tex',
r'''support a finite velocity memory, which we express through a damped Kalman filter.''',
r'''support finite velocity memory, which we express through a damped Kalman filter.''',
'去掉不可数抽象名词前不自然的冠词。')
edit('main.tex',
r'''Holding predictive means and empirical regions fixed, this density lowers mean validation negative log-likelihood by 0.7694 nats per target relative to the calibrated Gaussian.''',
r'''With predictive means and empirical regions fixed, the Student-t density lowers mean validation negative log-likelihood by 0.7694 nats per target relative to the calibrated Gaussian model.''',
'避免分词结构的逻辑主语不清，明确同条件下比较的两种密度。')
edit('main.tex',
r'''Disclosed demonstration prefixes condition the duration model. When a task finishes, its returned service duration updates the posterior task-family shift through the truncated likelihood. The rolling scheduler then works with release times, precedence constraints, equipment occupancy, costs and deadlines.''',
r'''The duration model uses disclosed demonstration prefixes. When a task finishes, its returned service duration updates the posterior distribution of the task-family shift using the truncated likelihood. The rolling scheduler accounts for release times, precedence constraints, equipment occupancy, costs and deadlines.''',
'使用常见动词并明确更新的是后验分布，保持目标与约束含义。')
edit('sections/04_problem_one.tex',
r'''This estimates a short-term flag risk, while a universal Markov law and known coordinate-noise variance remain separate assumptions.''',
r'''This estimates short-term flag risk. Interpreting it as a universal Markov law or a known coordinate-noise variance would require additional assumptions.''',
'明确标志风险不能直接赋予Markov律或已知噪声方差的含义。')
edit('sections/06_problem_three.tex',
r'''Distribution-shift bias remains, and cross-environment diagnostics show that duration shifts can change action rankings.''',
r'''Increasing the scenario count leaves distribution-shift bias unaddressed. Cross-environment diagnostics show that duration shifts can change action rankings.''',
'避免把潜在偏移写成所有场景下均存在的偏差，保留原方法动机。')
edit('sections/09_q1_proofs.tex',
r'''The implemented local regression and KF have a fuller risk calculation.''',
r'''The implemented local regression and KF require separate risk analyses.''',
'不将局部示例的范围说明改写成已经完成全面风险计算的主张。')
edit('sections/10_q2_proofs.tex',
r'''This quantity measures agreement between models fitted on different environment subsets at the same state. It represents fit-to-fit disagreement rather than a calibrated confidence interval; the bound itself gives no global improvement result for the final policy.''',
r'''This quantity measures prediction differences between models fitted on different environment subsets at the same state. It describes model disagreement rather than a calibrated confidence interval; the bound itself gives no global improvement result for the final policy.''',
'用常见词准确表达标准差对应模型分歧，而非形式置信区间。')
edit('sections/11_additional_proofs.tex',
r'''Integration over the shared parameter's full posterior remains uncomputed.''',
r'''This step uses the shared parameter's posterior mean in place of full posterior integration.''',
'以常见use表达均值代入近似，保留没有完整积分的事实。')
edit('sections/11_additional_proofs.tex',
r'''This guarantee applies to the statistical control at its scheduled looks. The final empirical 1.5SE rule has a different status, as do time-uniform confidence sequences~\cite{howard2021}.''',
r'''This guarantee belongs to the statistical control; the final empirical 1.5SE rule is a heuristic. The control's finite scheduled looks also differ from time-uniform confidence sequences~\cite{howard2021}.''',
'分别点明经验规则与时间一致置信序列，避免含混的different status。')

def norm(s):return s.replace('\r\n','\n').replace('\r','\n')
display=re.compile(r'\\begin\{(equation|align)\}.*?\\end\{\1\}|\\\[.*?\\\]',re.S)
inline=re.compile(r'(?<!\\)\$(?:\\.|[^$])*(?<!\\)\$',re.S)
numbers=re.compile(r'\d+(?:[.,]\d+)*')
structure=re.compile(r'\\(?:section|subsection|subsubsection|paragraph)\*?(?:\[[^\]]*\])?\{[^}]*\}|\\(?:input|label|includegraphics|FloatBarrier|appendix|tableofcontents)\b(?:\[[^\]]*\])?(?:\{[^}]*\})?')
links=re.compile(r'\\(?:cite|ref|eqref)\{[^}]*\}')
checks=[];count=0
modified=sorted({x['file'] for x in changes})
for name in modified:
    before=norm(original[name].decode('utf-8'));after=norm(texts[name])
    bdisp=[m[0] for m in display.finditer(before)];adisp=[m[0] for m in display.finditer(after)]
    assert bdisp==adisp,('displayed mathematics',name)
    assert Counter(inline.findall(display.sub('',before)))==Counter(inline.findall(display.sub('',after))),('inline mathematics',name)
    assert Counter(numbers.findall(before))==Counter(numbers.findall(after)),('numerical tokens',name,Counter(numbers.findall(after))-Counter(numbers.findall(before)),Counter(numbers.findall(before))-Counter(numbers.findall(after)))
    assert structure.findall(before)==structure.findall(after),('structure',name)
    assert links.findall(before)==links.findall(after),('citation/ref order',name)
    assert before.count('\n\n')==after.count('\n\n'),('paragraph count',name)
    for env in ['table','figure','verbatim']:
        pattern=re.compile(r'\\begin\{'+env+r'\}.*?\\end\{'+env+r'\}',re.S)
        assert pattern.findall(before)==pattern.findall(after),(env,name)
    assert before.count(r'\textsuperscript{AI}')==after.count(r'\textsuperscript{AI}'),('AI marker',name)
    if name=='sections/07_discussion.tex':
        assert before[before.index(r'\noindent\textbf{AI disclosure.}'):]==after[after.index(r'\noindent\textbf{AI disclosure.}'):]
    if name=='sections/11_additional_proofs.tex':
        assert before[before.index('OpenAI Codex assisted'):]==after[after.index('OpenAI Codex assisted'):]
    checks.append(dict(file=name,paragraph_boundaries_unchanged=True,numbers_unchanged=True,displayed_math_blocks=len(bdisp),inline_math_unchanged=True,structure_and_refs_unchanged=True,tables_figures_and_code_unchanged=True))
    count+=len(bdisp)

# All other sources and assets, including the user-edited AI report, remain byte-identical.
for name,raw in original.items():
    if name not in modified:assert (P/name).read_bytes()==raw,name
for name in modified:(P/name).write_text(texts[name],encoding='utf-8',newline='\n')

report=dict(passed=True,scope='Grammar and wording within existing paragraphs only',
    edited_passages=len(changes),modified_files=modified,numerical_tokens_unchanged=True,
    displayed_and_inline_math_unchanged=True,headings_order_and_paragraph_boundaries_unchanged=True,
    table_figure_code_blocks_and_citation_order_unchanged=True,
    ai_report_and_disclosure_text_unchanged=True,all_other_original_files_byte_identical=True,files=checks)
LOG.mkdir(parents=True,exist_ok=True)
(LOG/'语言修改清单.json').write_text(json.dumps(changes,ensure_ascii=False,indent=2),encoding='utf-8')
(LOG/'语言修订不变量核验.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
md=['# 逐段语言精修清单','', '本轮仅修改既有段落内的语法与措辞。标题、章节顺序、段落边界、数学表达式、全部数值、表图、引用顺序及AI声明保持不变。未评估或承诺任何文本检测分数。','']
for i,c in enumerate(changes,1):
    md += [f"## {i}. {c['file']}:{c['line']}",'',f"**理由：** {c['reason']}",'','**原文：**',c['original'],'','**修订：**',c['revised'],'']
(LOG/'逐段语言精修清单.md').write_text('\n'.join(md),encoding='utf-8')
diff=[]
for name in modified:diff.extend(difflib.unified_diff(norm(original[name].decode('utf-8')).splitlines(True),norm(texts[name]).splitlines(True),fromfile='before/'+name,tofile='after/'+name))
(LOG/'仅语言修改.diff').write_text(''.join(diff),encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k!='files'},ensure_ascii=False,indent=2))
