"""Last finite editorial pass, constrained to the supplied review list."""
from pathlib import Path
from collections import Counter
import json,re,difflib,hashlib
R=Path(__file__).resolve().parent
B=R.parents[1];P=B/'英文终稿';OLD=R/'修改前/source'
files=sorted(f.relative_to(OLD).as_posix() for f in OLD.rglob('*') if f.is_file())
before={f:(OLD/f).read_text(encoding='utf-8') for f in files};after=dict(before)
items=[]
M='main.tex';I='sections/01_introduction.tex';A='sections/02_assumptions.tex'
Q1='sections/04_problem_one.tex';Q2='sections/05_problem_two.tex';Q3='sections/06_problem_three.tex'
D='sections/07_discussion.tex';P1='sections/09_q1_proofs.tex';P2='sections/10_q2_proofs.tex'
P3='sections/11_additional_proofs.tex';C='sections/13_common_evidence.tex'
def edit(id,f,a,b,why='按审阅修改局部语言，研究内容不变。'):
 assert after[f].count(a)==1,(id,f,a,after[f].count(a))
 after[f]=after[f].replace(a,b,1)
 items.append(dict(id=id,file=f,original=a,final=b,reason=why))

edit('A1',M,'Changing motion, missing observations and uncertain durations complicate decisions under observation budgets and equipment constraints.',
 'Changes in hand motion, missing observations and uncertain task durations complicate decisions under observation budgets and equipment constraints.')
edit('A2',M,'Difference-noise analysis and future-displacement projections identify finite velocity memory, motivating a Kalman filter with velocity damping.',
 'Difference-noise analysis and future-displacement projections provide evidence of finite velocity memory, motivating a Kalman filter with velocity damping.',
 '经验诊断支持建模选择，不将诊断写成物理机制的独立识别。')
edit('A3',M,'A multivariate Student-t distribution with four degrees of freedom addresses heavy-tailed errors.',
 'A multivariate Student-t distribution with four degrees of freedom models the heavy tails in the prediction errors.')
edit('A4',M,'With predictive means and empirical regions unchanged, mean validation negative log-likelihood decreases by 0.7694 nats per target relative to a calibrated Gaussian model.',
 'With predictive means and empirical regions fixed, the Student-t model lowers mean validation negative log-likelihood by 0.7694 nats per target relative to the calibrated Gaussian model.')
edit('A5',M,'Paired replays of the same record correct action values, while support-domain gating limits unreliable corrections in unfamiliar states.',
 'Paired replay on the same recorded trajectories corrects the estimated action values, while support-domain gating limits unreliable corrections in unfamiliar states.')
edit('A6',M,'Rolling scheduling considers release times, precedence, equipment occupancy, costs and deadlines; adaptive scenario allocation reduces evaluation work.',
 'The rolling scheduler accounts for release times, precedence constraints, equipment occupancy, costs and deadlines. Adaptive scenario allocation reduces the number of action--scenario evaluations.')
edit('A7',M,'Finally, sensitivity analyses, baseline comparisons, ablations and constraint audits assess the models.',
 'We further assess the models through sensitivity analyses, baseline comparisons, ablations and constraint audits.')
edit('A8',M,'Prediction errors and limited generalization across environments restrict these conclusions.',
 'Prediction errors and limited cross-environment generalization qualify these conclusions.')
edit('B1',I,'Problem 3 learns duration uncertainty from completed work and uses it in constrained scheduling.',
 'Problem 3 updates its duration model using feedback from completed tasks and applies it to constrained scheduling.')
edit('B2',A,'Coordinate error is scored only when alignment, fields and reference eligibility are valid.',
 'We score coordinate errors only for observations with valid temporal alignment, complete required fields and eligible reference targets.')
edit('B3',A,'Other observations support quality and recovery analysis; a finite coordinate returned on time may still update the main filter.',
 'Other observations are used to analyze quality and recovery; an observation with finite coordinates may still update the main filter if it arrives on time.')
edit('B4',A,'Errors are not interpreted as physical product-location accuracy.',
 'These errors should not be interpreted as measures of physical product-location accuracy.')
edit('B5',A,'Complete environments remain within one split.',
 'Each environment is kept entirely within a single split.')
edit('B6',A,'This reduces complexity without asserting physical independence between hands or environments.',
 'This simplifies estimation; it does not imply that the two hands or different environments are physically independent.')
edit('C1',Q1,'Hand-position forecasts fail for two different reasons:',
 'Hand-position forecasts can fail for two main reasons:')
edit('C2',Q1,'The resulting position mean is','The resulting mean position is')
edit('C3',Q1,"A source's overall degradation rate cannot express dependence on its current quality.",
 'A source-wide degradation rate does not capture how degradation risk depends on the current quality flag.')
edit('C4',Q1,'The threshold $c_{\\tau,d,h}$ targets coverage $\\tau$ using hierarchical environment, record, hand and origin weights.',
 'The threshold $c_{\\tau,d,h}$ targets coverage $\\tau$ using hierarchical weights over environments, records, hands and origins.')
edit('C5',Q1,'It is distinct from a theoretical Student quantile.',
 'This empirical threshold is not the theoretical Student-t quantile.')
edit('C6',Q1,'Complex candidates are preselected by environment cross-validation and accepted on validation only when score, coverage and size jointly meet the specified criteria.',
 'We preselect complex candidates using environment-level cross-validation and accept them on the validation set only if the score, coverage and region size jointly satisfy the specified criteria.')
edit('C7',Q1,'Quality conditioning improves validation Brier score from 0.01348 to 0.01267 in Pro and 0.04605 to 0.04487 in Standard,',
 'Quality conditioning improves the validation Brier score from 0.01348 to 0.01267 in EgoPro and from 0.04605 to 0.04487 in EgoStandard,')
edit('C8',Q1,'Demo has no validation positives.','EgoDemo has no positive validation pairs.')
edit('C9',Q1,'The final P0 combines fixed-damping KF, Student density and lead-specific empirical regions;',
 'The final P0 configuration combines a fixed-damping Kalman filter, a Student-t predictive density and lead-specific empirical regions;')
edit('C10',Q1,'It fails joint acceptance.','It does not meet the joint acceptance criteria.')
edit('C11',Q1,'This trades region size for coverage at specified discrete checkpoints; it is not a continuous-time, new-environment or physical-safety guarantee.',
 'This improves joint coverage at the cost of larger prediction regions at the specified discrete checkpoints; it does not provide a continuous-time, new-environment or physical-safety guarantee.')
edit('C12',Q1,'Fixed damping and source scaling can fail at reversals, changes of observation regime or shifted motion.',
 'Fixed damping and source scaling can fail when motion reverses, the observation regime changes or motion patterns shift.')
edit('C13',Q2,'Prediction and Re-Observation during Missing Observations',
 'Prediction and Re-observation during Observation Gaps')

edit('D1',Q2,'The first problem supplies a motion posterior,',
 'Problem 1 provides a motion posterior,','新增数字1仅为章节指代，不是新增实验数字。')
edit('D2',Q2,'References score offline predictions and never enter online decisions.',
 'Reference observations are used to score offline predictions and never enter online decisions.')
edit('D3',Q2,'At a checkpoint, process arrived observations and score predictions before choosing a request.',
 'At each checkpoint, we process observations that have arrived and score predictions before deciding whether to issue a request.')
edit('D4',Q2,'Evaluation uses hierarchical equal weighting over environment, record, hand and window.',
 'We apply hierarchical equal weighting across environments, records, hands and windows.')
edit('D5',Q2,'Starting from the most recent available posterior at $\\ell$, we propagate to the capture time and update with the measurement.',
 'Starting from the latest posterior at capture time $\\ell$ based on returned observations, we propagate to the new capture time and update with the measurement.',
 '明确ell是最近已返回观测的采集时刻，不误写为实际返回时刻。')
edit('D6',Q2,'This summarizes available observations and resources\\cite{pomdp}.',
 'The working state summarizes the available observations and resources\\cite{pomdp}.')
edit('D7',Q2,'The planner represents future unreturned measurements by zero-mean innovations and their second moments.',
 'The planner approximates future observations that have not yet returned using zero-mean innovations and their second moments.')
edit('D8',Q2,'This approximation defines the deterministic summary transition $\\widetilde{\\mathcal T}_k$.',
 'This approximation yields a deterministic summary transition $\\widetilde{\\mathcal T}_k$.')
edit('D9',Q2,'These are empirical lead-wise acceptable prefixes, not joint-path guarantees.',
 'These results give empirical limits on acceptable prediction horizons based on marginal coverage at individual checkpoints; they are not joint-path guarantees.')
edit('D10',Q2,'fixed-kernel GP-EI Bayesian optimization\\cite{bo}',
 'fixed-kernel GP-EI Bayesian optimization (BO)\\cite{bo}')
edit('D11',Q2,'Enable correction for a resource condition only if training-CV MSE improves by at least 1\\% over the base and improves in at least two of three folds.',
 'We enable correction under a resource condition only if its overall training-CV MSE is at least 1\\% lower than the baseline and its MSE is lower in at least two of the three folds.',
 '保留总体至少1%与至少两折取得任意正改善两个不同判据，不扩大成每折都必须改善1%。')
edit('D12',Q2,'Other settings, and new combinations within the implementation range, use covariance DP.',
 'We use covariance DP for all other evaluated settings and for new combinations within the implementation range.')
edit('D13',Q2,'Against empirical-risk DP, correction reduces MSE',
 'Compared with the empirical-risk DP, correction reduces MSE')
edit('D14',Q2,'Paired intervals based on four environments are wide; the validation interval includes zero.',
 'Paired intervals estimated from only four environments are wide, and the validation interval includes zero.')
edit('D15',Q2,'Local action labels and executed state distributions differ.',
 'The state distribution encountered during policy execution differs from the distribution represented by the locally generated action labels.')
edit('D16',Q2,'When correction is always enabled, training MSE is about 5.1\\%, 9.2\\%, 11.4\\% and 5.9\\% higher than for covariance DP under short windows, long windows, one request and zero delay, respectively.',
 'When correction is always enabled, its training MSE exceeds that of covariance DP by about 5.1\\%, 9.2\\%, 11.4\\% and 5.9\\% under short windows, long windows, a one-request budget and zero delay, respectively.',
 '保留about以对应原文近似量，四组数值和条件的对应顺序不变。')
edit('D17',Q2,'No candidate satisfies the strict tolerance.',
 'No candidate meets the training exceedance constraint at the strictest error tolerance.',
 '原条件是训练超限率不超过5%，不是所有误差都必须低于严格容忍度。')
edit('D18',Q2,'After freezing the policy, recalibrate window-maximum standardized errors on four calibration environments (Appendix~\\ref{app:q2math}).',
 'After freezing the policy, we recalibrate the path regions using window-maximum standardized errors from four calibration environments (Appendix~\\ref{app:q2math}).')
edit('D19',Q2,'Path regions cover discrete checkpoints\\cite{trajectory}.',
 'The resulting pathwise regions are evaluated at the specified discrete checkpoints\\cite{trajectory}.')
edit('D20',Q2,'Recalibration raises validation coverage from 76.73\\% to 93.65\\% and reused-test coverage from 78.64\\% to 96.27\\%, with approximately 48.4\\% larger radii.',
 'Recalibration raises validation coverage from 76.73\\% to 93.65\\% and coverage on the reused test set from 78.64\\% to 96.27\\%, while increasing mean region radii by approximately 48.4\\%.')
edit('D21',Q2,'Natural-degradation errors use eligible recovery points only; full resource, fee, waiting and runtime results are retained in the supporting tables.',
 'Natural-degradation errors use eligible recovery points only. The supporting tables report results for all resource settings, request fees, waiting policies and runtime measures.')
edit('D22',Q2,'Tolerance experiments address request expenditure, while path recalibration expresses residual uncertainty at a size cost.',
 'Tolerance experiments quantify request expenditure, while path recalibration accounts for residual uncertainty at the cost of larger prediction regions.')

edit('E1',Q3,'We model conditional duration from permitted prefixes.',
 'We model task duration conditional on the permitted prefixes.')
edit('E2',Q3,'Policy $\\pi$ uses disclosed information only; horizon, cost, releases, precedence and single-equipment occupancy are hard constraints.',
 'Policy $\\pi$ uses only disclosed information; the scheduling horizon, cost budget, release times, precedence constraints and single-equipment occupancy are enforced as hard constraints.')
edit('E3',Q3,', a finite-support discrete normal approximation. Reset it at every trial.',
 ', forming a finite-support discrete normal approximation. We reset these prior weights at the start of every trial.')
edit('E4',Q3,'When completed task $j$ returns $L_j$, reconstruct',
 'When task $j$ completes and its service duration $L_j$ is returned, we reconstruct')
edit('E5',Q3,'Let $\\mathcal C_f(t)$ contain same-family tasks whose complete feedback has returned. Their truncated-normal likelihood is',
 'Let $\\mathcal C_f(t)$ denote the set of same-family tasks whose complete service-duration feedback has arrived. For each task in this set, the truncated-normal likelihood is',
 '保留完整且已返回的反馈条件；不把截断执行的隐藏完整时长当作反馈。')
edit('E6',Q3,'The prior tempers extreme updates from little feedback;',
 'The prior tempers extreme updates based on limited feedback;')
edit('E7',Q3,'When service is censored at the horizon, no further decision follows. We do not use its hidden complete duration to update the posterior.',
 'If a task is censored at the horizon, the trial ends and no further scheduling decision is made. Its unobserved full duration is not used to update the posterior.',
 '保留场景终点之后没有后续决策，不缩小为仅对该任务没有后续决策。')
edit('E8',Q3,'For candidate $a$, common scenarios simulate its first action and complete causal continuation,',
 'For each candidate action $a$, common scenarios simulate the first action and its full nonanticipative continuation,')
edit('E9a',Q3,'Start with 16 scenarios and identify the leading surviving action',
 'We start with 16 scenarios and identify the leading surviving action')
edit('E9b',Q3,'stop allocating further evaluation to $a$ and remove it; other candidates advance to 32 and then 64 scenarios.',
 'we stop evaluating action $a$ and eliminate it; the remaining candidates advance to 32 and then 64 scenarios.')
edit('E10',Q3,'At the cap, select among survivors; break primary ties by completion, tardiness and cost. Generate 64 common paths per decision; savings arise from fewer action--scenario continuations.',
 'At the scenario cap, we select among the remaining actions, breaking primary ties by completion, then tardiness and finally cost. We generate 64 common scenarios per decision; computational savings come from evaluating fewer action--scenario pairs.')
edit('E11',Q3,'It often cannot certify a decision within 64 scenarios and remains a statistical control, not a guarantee for the final allocation rule.',
 'The rule often cannot certify a decision within the 64-scenario budget. We include it as a statistical control, not as a guarantee for the final allocation rule.')
edit('E12',Q3,'Training contains 16 environments and 246 source intervals.',
 'The training split contains 16 environments and 246 source intervals.')
edit('E13',Q3,'affine calibration uses nested environmental folds.',
 'affine calibration uses nested folds grouped by environment.')
edit('E14',Q3,'Isolated teacher trajectories generate 632 terminal-value labels.',
 'We obtain 632 terminal-value labels from isolated teacher trajectories.')
edit('E15',Q3,'Feedback priors use training out-of-fold residuals only.',
 'We estimate feedback priors using only out-of-fold residuals from the training split.')
edit('E16',Q3,'Transfer evaluation divides training environments into two groups of eight, each fitted using the other group; every held-out group contains P/A/L source pools.',
 'For transfer evaluation, we divide the training environments into two groups of eight. Each model is fitted on one group and evaluated on the other; each held-out group contains P/A/L source pools.')
edit('E17',Q3,'Fifty-five methods complete $3\\times5\\times30=24{,}750$ validation trials; 18 methods complete 3,240 transfer trials.',
 'We run $55\\times3\\times5\\times30=24{,}750$ validation trials across fifty-five methods and 3,240 transfer trials across 18 methods.',
 '修正原行内计数式漏写55个方案的乘数。原总数24750及全部实验不变；唯一行内数学例外明确记录。')
edit('E18',Q3,'Candidates must not reduce mean transfer performance relative to the previous method.',
 'We retain only candidates whose mean transfer performance is no worse than that of the previous method.')
edit('E19',Q3,'Ten prespecified comparisons then complete 4,500 trials on 30 new seeds.',
 'We then run ten prespecified comparisons over 4,500 trials using 30 new seeds.')
edit('E20',Q3,'The difference interval from the first confirmation batch includes zero.',
 'The paired difference interval for the first confirmation batch includes zero.')
edit('E21',Q3,'We therefore keep the models and parameters fixed and register 120 further seeds and four necessary comparisons before a fixed 7,200-trial precision extension.',
 'We therefore keep the models and parameters fixed. Before running the fixed 7,200-trial precision extension, we specify 120 further seeds and four required comparisons in the experiment protocol.',
 '保留运行前锁定种子、对照及固定次数的事实，不误写为事后追加，也不暗示外部平台的公开预注册。')
edit('E22',Q3,'Both samples use new assignments from the existing four test environments, not unseen-environment blind tests.',
 'Both batches use new assignments drawn from the same four test environments; neither constitutes a blind test on unseen environments.')
edit('E23',Q3,'On 120 new seeds,','Across 120 additional seeds,')
edit('E24',Q3,'a 0.419-percentage-point gain with 95\\% interval [0.040, 0.742].',
 'a gain of 0.419 percentage points, with a 95\\% interval of [0.040, 0.742].')
edit('E25',Q3,'These comparisons support an average punctuality benefit from natural feedback (Figure~\\ref{fig:q3results}).',
 'These comparisons indicate that natural feedback improves average on-time completion (Figure~\\ref{fig:q3results}).')
edit('E26',Q3,'Second-action optimization, CVaR mixtures and other heuristic combinations likewise fail joint selection.',
 'Second-action optimization, CVaR mixtures and other heuristic combinations likewise did not meet the joint selection criteria.')
edit('E27',Q3,'Five $(\\alpha,\\beta)$ mappings and three cases give 15 sensitivity conditions.',
 'The five $(\\alpha,\\beta)$ duration mappings across the three cases yield 15 sensitivity conditions.')
edit('E28',Q3,'Broad priors or direct responses to a few residuals can amplify anomalies.',
 'Broad priors or posterior updates based on only a few residuals can amplify anomalous observations.')
edit('E29',Q3,"In the 120-seed sample, the final policy's worst-20\\% mean return is 51.351\\%, versus 51.875\\% previously: the lower tail does not improve.",
 "In the 120-seed sample, the final policy's mean return over the worst-performing 20\\% of trials is 51.351\\%, versus 51.875\\% previously: the lower tail does not improve.",
 '已核对analyze_v3.py：bottom20按逐次试验回报取最小20%，与种子块Bootstrap的单位不同。')
edit('E30',Q3,'Both transfer groups have nondecreasing means, but wide intervals do not establish performance in arbitrary environments.',
 'The mean score does not decrease in either transfer group, but the wide intervals do not establish performance in arbitrary environments.')
edit('E31',Q3,'Simulated continuations do not themselves learn counterfactual feedback, so this is approximate feedback-adaptive rolling scheduling, not a full Bayes-adaptive dynamic program.',
 'The simulated continuations do not update the feedback model using counterfactual outcomes. The resulting method is therefore an approximate feedback-adaptive rolling scheduler, not a full Bayes-adaptive dynamic program.')
edit('E32',D,'Fixed-continuation paired replay corrects action rankings; resource transfer tests and online gates limit mismatch.',
 'Paired replay with fixed continuations corrects action rankings, while resource-transfer tests and online gates limit model mismatch.')
edit('E33',D,'Parameter searches assist comparison and do not replace independent evaluation.',
 'Parameter searches help compare candidate configurations but do not replace independent evaluation.')
edit('E34',D,'Additional scheduling seeds reassign the same source pools, rather than introduce new environments.',
 'Additional scheduling seeds generate new assignments from the same source pools; they do not introduce new environments.')
edit('E35',D,'Physical robot deployment would require independent calibration of coordinates, product states and durations, plus tests of how control changes subsequent motion.',
 'Physical robot deployment would require independent calibration of coordinates, product states and durations, as well as tests of how control actions alter subsequent motion.')

edit('F1',P1,'Derive one axis first, then extend by $I_3$ for independent equal-intensity axes.',
 'We first derive the one-dimensional case and then extend it to three dimensions using $I_3$, assuming independent axes with equal noise intensity.')
edit('F2',P1,"It\\^o isometry and its cross-covariance identity yield", "It\\^o's isometry and the corresponding cross-covariance identity give")
edit('F3',P2,'The latest returned observation was captured at $\\ell$.',
 'The most recent returned observation was captured at $\\ell$.')
edit('F4',P2,'The selected $r=0.9083682$ is therefore equivalent to a full horizon.',
 'The selected $r=0.9083682$ is therefore equivalent to the full horizon.')
edit('F5',C,'Task names and original semantic intervals are descriptive offline groups, never online inputs.',
 'Task names and original semantic intervals are used only to define descriptive groups for offline analysis; they are never used as online inputs.')
edit('F6',C,'The five duration mappings are nominal $(1,0.5)$, changes of $\\alpha$ to 0.75/1.5 with $\\beta=0.5$, and changes of $\\beta$ to 0/1 with $\\alpha=1$.',
 'The five duration mappings comprise the nominal setting $(1,0.5)$, two changes to $\\alpha$ (0.75 and 1.5) with $\\beta=0.5$, and two changes to $\\beta$ (0 and 1) with $\\alpha=1$.')
edit('F7',C,'Full 55-method, five-mapping trial records retain all common metrics.',
 'The trial records for all 55 methods and five duration mappings retain every common metric.')
edit('F8',C,'Unfinished tasks remain in denominators and use $C_i=H_{\\rm sc}$ for tardiness; overrun is observed only until termination.',
 'Unfinished tasks remain in the denominators; for tardiness calculations, we set $C_i=H_{\\rm sc}$. Overrun is observed only until termination.')
edit('F9',C,'Reviews, idle time, censoring, invalid commands and equipment occupancy are not omitted.',
 'The accounting includes reviews, idle time, censored tasks, invalid commands and equipment occupancy.')
edit('F10',C,'All three means have zero paid reviews and reserved idle time.',
 'In these nominal validation results, no paid reviews or reserved idle time occur in any of the three cases.',
 '保留表格的官方验证、名义映射范围，不将零复核和零预留空闲推广到任意场景。')
edit('F11',C,'Although punctuality is the primary objective, nominal mean on-time rate also exceeds 0.50 in each case; this is not a guarantee for new environments.',
 'The nominal mean on-time rate exceeds 0.50 in all three cases, although this does not guarantee performance in new environments.')
edit('F12',P3,'If $P\\succeq0,Q\\succeq0,R\\succ0$, prediction and Joseph update are sums of positive-semidefinite congruences and remain positive semidefinite.',
 'If $P\\succeq0,Q\\succeq0,R\\succ0$, both the prediction step and the Joseph-form update preserve positive semidefiniteness because they consist of sums of positive-semidefinite congruence terms.')
edit('F13',P3,'Our event-driven class explicitly waits until future releases at most $n$ times,',
 'Our event-driven class explicitly waits for future releases at most $n$ times,')
edit('F14',P3,'The argument excludes arbitrary policies that split waiting and exhaust 200 commands.',
 'This argument does not cover arbitrary policies that divide waiting into many separate commands and thereby exhaust the 200-action budget.')
edit('F15',P3,'Candidate actions share independent simulation scenarios.',
 'Candidate actions are evaluated on the same set of independent simulation scenarios.')
edit('F16',P3,'If the scenario cap cannot certify near-optimality, report budget termination rather than certification.',
 'If the scenario cap is reached before near-optimality can be certified, we report budget termination rather than certification.')
edit('F17',P3,'Supporting material includes authored source,',
 'Supporting material includes authored source code,')
edit('F18',P3,'Use records are retained; reproducible programs and frozen results determine model facts and numerical claims.',
 'Records of Codex use are retained; reproducible code and frozen results determine the reported model facts and numerical claims.')

# Consistency changes requested in section IV of the supplied review.
edit('T1',Q3,'Weights, due times and completion times are $w_i,d_i,C_i$.',
 'Weights, due times and completion times are $w_i,d_i,C_i$. We refer to this weighted on-time completion rate as punctuality.')
edit('T2',Q3,'With identical feedback, fixed-64 scheduling attains',
 'With identical feedback, the fixed-64-scenario method attains')
edit('T3',P1,'Student Scatter, Density Temperature and Empirical Regions',
 'Student-t Scatter, Density Temperature and Empirical Regions')
edit('T4',P1,'For Student4 scatter $TV_i$,',
 'For Student-t scatter $TV_i$ with 4 degrees of freedom,')
edit('T5',P2,'Student4 scatter, density covariance and empirical-region shape are respectively',
 'For the Student-t distribution with 4 degrees of freedom, scatter, density covariance and empirical-region shape are respectively')
edit('T6',Q1,'actual Student covariance is','actual Student-t covariance is')
edit('T7',Q1,'Student-$t_4$ reduces validation NLL',
 'The Student-$t_4$ predictive density reduces validation NLL')
edit('T8','sections/03_notation.tex','Student scatter temperature','Student-t scatter temperature')
edit('T9',C,'EgoDemo/Pro/Standard have','EgoDemo/EgoPro/EgoStandard have')
terms={
 'on reused test data':'on the reused test set',
 'on reused test.':'on the reused test set.',
 'reused-test values':'values on the reused test set',
 'Reused-test J':'Reused test J',
}
for f in files:
 if not f.endswith('.tex'):continue
 for a,b in terms.items():
  if a in after[f]:
   count=after[f].count(a);after[f]=after[f].replace(a,b)
   items.append(dict(id='TERM',file=f,original=a,final=b,count=count,reason='统一reused test set在名词及表头中的表述。'))
 norm=re.sub(r'\b([Aa])ction-scenario\b',r'\1ction--scenario',after[f])
 if norm!=after[f]:
  items.append(dict(id='DASH',file=f,reason='action--scenario统一用LaTeX双连字符输出短破折号。'))
  after[f]=norm
 spaced=re.sub(r'([^\s~])(?=\\cite\{)',r'\1~',after[f])
 if spaced!=after[f]:
  items.append(dict(id='CITE_SPACE',file=f,reason='文中数字引用前统一保留不可断空格，不改变引用次序。'))
  after[f]=spaced

edit('PAGINATION',M,r'\clubpenalty=\@M\widowpenalty=\@M',
 r'\clubpenalty=\@M\widowpenalty=\@M\brokenpenalty=\@M',
 '防止将单词连字符的后半段单独分到下一页；字体、字号、行距和页边距不变。')

def maths(s):return re.findall(r'(?<!\\)\$(?:\\.|[^$])*?(?<!\\)\$|\\\(.*?\\\)',s,re.S)
def displays(s):
 p=r'\\begin\{(?P<e>equation\*?|align\*?)\}.*?\\end\{(?P=e)\}|\\\[.*?\\\]'
 return [m.group(0) for m in re.finditer(p,s,re.S)]
def nums(s):return Counter(re.findall(r'\d+(?:[.,]\d+)*',s))
def cites(s):return re.findall(r'\\(?:cite\w*|ref|eqref|label)\*?(?:\[[^\]]*\])?\{[^}]*\}',s)
COUNT_OLD=r'$3\times5\times30=24{,}750$'
COUNT_NEW=r'$55\times3\times5\times30=24{,}750$'
checks=[];diff=[]
for f in files:
 expected_math=maths(before[f])
 if f==Q3:expected_math=[COUNT_NEW if x==COUNT_OLD else x for x in expected_math]
 expected_num=nums(before[f])
 if f==Q2:expected_num.update({'1':1})
 if f==Q3:expected_num.update({'55':1})
 c=dict(file=f,numerical_values_preserved=nums(after[f])==expected_num,
  inline_math_preserved_except_logged_count_typo=maths(after[f])==expected_math,
  displayed_equations_identical=displays(before[f])==displays(after[f]),
  references_and_labels_identical=cites(before[f])==cites(after[f]))
 assert all(v for k,v in c.items() if k!='file'),(f,c,nums(after[f])-expected_num,expected_num-nums(after[f]))
 checks.append(c)
 if before[f]!=after[f]:diff.extend(difflib.unified_diff(before[f].splitlines(True),after[f].splitlines(True),fromfile='before/'+f,tofile='final/'+f))
 assert (P/f).read_text(encoding='utf-8') in [before[f],after[f]],('Unexpected external edit',f)

# Table row values, including confidence bounds, remain byte-for-byte the same
# after stripping only the documented wording changes in table headers.
for f in files:
 pat=r'\\begin\{(?:tabular|longtable)\}.*?\\end\{(?:tabular|longtable)\}'
 a=re.findall(pat,before[f],re.S);b=re.findall(pat,after[f],re.S)
 assert len(a)==len(b)
 for old,new in zip(a,b):
  new=new.replace('Reused test J','Reused-test J').replace('Student-t scatter temperature','Student scatter temperature')
  assert old==new,('Table changed beyond documented header wording',f)

q3=after[Q3];q2=after[Q2]
anchors={
 'transfer_selection_not_worse':'mean transfer performance is no worse than that of the previous method' in q3,
 'separate_resource_thresholds':'overall training-CV MSE is at least 1\\% lower' in q2 and 'MSE is lower in at least two of the three folds' in q2,
 'protocol_fixed_before_extension':'Before running the fixed 7,200-trial precision extension' in q3,
 'tail_unit_is_trial':'worst-performing 20\\% of trials' in q3,
 'tail_not_improved':'the lower tail does not improve' in q3,
 'zero_delay_next_checkpoint':'even a zero-delay request can first be used at a later checkpoint' in after[P2],
 'no_censored_complete_feedback':'Its unobserved full duration is not used to update the posterior.' in q3,
 'not_full_bayes_adaptive':'not a full Bayes-adaptive dynamic program' in q3,
 'not_new_environment_blind':'neither constitutes a blind test on unseen environments' in q3,
 'empirical_allocation_not_certified':'The 1.5-standard-error rule is empirical, not a confidence guarantee.' in q3,
 'codex_disclosure_retained':'OpenAI Codex assisted' in after[P3] and 'Records of Codex use are retained' in after[P3],
 'gain_conditions_retained':'Under the stated second-moment and unbiasedness conditions' in after[Q1] and 'the resulting filtered state estimate is also the conditional mean' in after[Q1],
}
assert all(anchors.values()),anchors
covered={re.match(r'[A-F]\d+',x['id'])[0] for x in items if re.match(r'[A-F]\d+',x['id'])}
expected={f'{letter}{n}' for letter,count in [('A',8),('B',6),('C',13),('D',22),('E',35),('F',18)] for n in range(1,count+1)}
assert covered==expected,(covered^expected)
assert 55*3*5*30==24750

for f in files:
 if before[f]!=after[f]:(P/f).write_text(after[f],encoding='utf-8')
out=dict(passed=True,review_positions=len(covered),local_edits=len(items),
 date='2026-11-23',model_or_experiment_changed=False,bibliography_unchanged=before['references_core.bib']==after['references_core.bib'],
 displayed_equations=sum(len(displays(s)) for s in after.values()),per_file=checks,contextual_safeguards=anchors,
 explicit_exceptions=[dict(type='arithmetic transcription typo',before=COUNT_OLD,after=COUNT_NEW,note='已有55个方案因子漏写；原报告总数24750正确，实验未改变。'),dict(type='chapter reference',file=Q2,note='新增Problem 1的数字1仅为明确章节指代。')],
 deliberate_retention=['摘要所有精确结果','已有Kalman增益条件及滤波条件均值表述','不删除或替换全部连接词','原研究信息访问边界与Codex披露'])
(R/'最终语言核对.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
(P/'QA/final_language_checks.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
(R/'最终改动条目.json').write_text(json.dumps(items,ensure_ascii=False,indent=2),encoding='utf-8')
(R/'最终源码差异.diff').write_text(''.join(diff),encoding='utf-8')
print(json.dumps(dict(passed=True,review_positions=len(covered),local_edits=len(items),displayed_equations=out['displayed_equations'],count_typo_fixed=True),ensure_ascii=False))
