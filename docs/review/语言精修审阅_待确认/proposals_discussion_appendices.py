"""Discussion, captions and appendix proposals; no manuscript mutation."""
add(D,
'The three problems progress from recognizing state, through acquiring information, to acting under uncertainty.',
'The three problems address state estimation, information acquisition and decisions under uncertainty in sequence.',
['模板化表达','翻译腔'], 'progress from...through...to重复摘要的递进模板，recognizing state也不如原有state estimation准确。',
'用论文既有术语直接说明三问次序。','只统一状态估计术语，保留三问依次展开的关系。')
add(D,
'Problem 1 combines difference-noise analysis and finite-memory diagnostics to select a position--velocity state with fixed-damping KF, while separating density from empirical coverage.',
'Difference-noise analysis and finite-memory diagnostics support the position--velocity state and fixed-damping KF in Problem 1. Predictive density and empirical coverage are assessed separately.',
['长句与修饰堆叠','句式过度对称'], '状态选择、动力学与概率评价被while附在同句；本段连续Problem 1/2/3的模块清单感较强。',
'以分析证据为主语，将概率评价另列一句。','两种分析、位置—速度状态、固定衰减KF和密度/覆盖分开评价均保留。')
add(D,
'Problem 2 translates loss proxies into request values under budget and delay, corrects action rankings through fixed-continuation paired replay, and limits mismatch through resource transfer tests and online gates.',
'In Problem 2, loss proxies determine request values under budget and delay constraints. Fixed-continuation paired replay corrects action rankings; resource transfer tests and online gates limit mismatch.',
['长句与修饰堆叠','抽象名词堆叠'], '三个抽象动作和两个through串联，将不同机制压成一句。',
'先交代预算/延迟下的价值计算，再说明校正和防护各自作用。','损失代理、固定续行配对回放、资源迁移检验和在线门控的分工均保持不变。')
add(D,
'Problem 3 updates duration distributions with returned service feedback, improving average punctuality without additional reviews; adaptive common-scenario comparison reduces continuation work.',
'Returned service feedback updates duration distributions in Problem 3. The resulting policy improves average punctuality without additional reviews, and adaptive common-scenario comparison reduces continuation work.',
['长句与修饰堆叠','句式过度对称'], 'improving附在模型动作后，机制与实验结果未明确分开，整段三问题句法高度一致。',
'以返回反馈为主语，分开更新机制与实际策略结果。','平均收益、无额外复核及减少续行工作均保留；不声称所有样本或尾部均改善。')
add(D,
'The useful transferable object is the framework linking legal information, probability calibration, resource decisions and feedback learning, not its current parameters or score values.',
'The framework links legal information, probability calibration, resource decisions and feedback learning. These modeling principles may transfer to other settings; the current parameters and score values do not establish performance there.',
['模板化表达','翻译腔'], 'useful transferable object名词化且较生硬，框架可推广与数值不可外推挤在一句。',
'先说明框架内容，再明确可借鉴的是建模原则而非现有分数。','四个模块及不外推当前参数和性能值的边界完整保留；may保留审慎语气。')

add(P1,
'Applying an integrating factor to $\\mathrm dv=-\\gamma v\\,\\mathrm dt+\\sqrt q\\,\\mathrm dW$ and integrating $\\mathrm dp=v\\,\\mathrm dt$ gives',
'We apply an integrating factor to $\\mathrm dv=-\\gamma v\\,\\mathrm dt+\\sqrt q\\,\\mathrm dW$ and integrate $\\mathrm dp=v\\,\\mathrm dt$ to obtain',
['长句与修饰堆叠'], '两项推导由长动名词主语承载，后面再接一组公式。',
'用we明确推导动作；原有积分结果不改。','两条随机微分方程逐字保留，只改公式引导语。', '可选微调')
add(P1,
'Model or parameter mismatch can defeat empirical optimality.',
'The optimality result need not hold empirically when the model or parameters are mismatched.',
['翻译腔'], 'defeat empirical optimality是不自然搭配，且可明确“哪个结论”的适用限制。',
'直接交代模型失配时理论最优不能保证经验表现。','仍保留模型或参数失配这一条件，不否定前述假设下的线性最优性。')
add(P1,
'A positive weighted residual gives positive second derivative, so there is at most one interior root; if no root lies in the feasible interval, select the appropriate boundary.',
'If a weighted residual is positive, the second derivative is positive and there is at most one interior root. If no root lies in the feasible interval, we select the appropriate boundary.',
['长句与修饰堆叠'], '二阶导数、唯一性和区间端点选择两类条件在一个分号句内。',
'区分内部根的条件和端点求解规则。','保留存在正加权残差、至多一个内点根及可行区间无根选端点的全部条件；不改为必有唯一内点根。')
add(P2,
'This is the filter\'s working variance. Student4 scatter, density covariance and empirical-region shape are respectively $T_{d,h}V_{t,h}$, $2T_{d,h}V_{t,h}$ and $2V_{t,h}$, serving different evaluations.',
'This is the filter\'s working variance. Student4 scatter, density covariance and empirical-region shape are respectively $T_{d,h}V_{t,h}$, $2T_{d,h}V_{t,h}$ and $2V_{t,h}$. These quantities serve different evaluations.',
['长句与修饰堆叠'], '三种矩阵及其用途说明由末尾分词一并连接。',
'保留三项精确对应，另句说明评价角色不同。','三个公式片段与respectively对应关系逐字保留，不将密度协方差和区域形状混同。', '可选微调')
add(P2,
'A request issued at checkpoint $k$ is first usable at $\\min\\{j>k:t_j\\ge a\\}$; even zero delay obeys scoring before the new request.',
'An observation requested at checkpoint $k$ is first usable at $\\min\\{j>k:t_j\\ge a\\}$. Even with zero delay, scoring precedes the new request.',
['翻译腔'], 'zero delay obeys scoring拟人化且压缩了事件顺序。',
'单独写清零延迟时仍先评分后请求。','检查点公式保持不变，保留j>k而非当前评分点即可使用。')
add(P2,
'This supports directly learning action differences, not a global improvement theorem for the final replanning policy.',
'The bound supports learning action differences directly. It does not establish global improvement for the final replanning policy.',
['翻译腔'], 'supports learning与supports a theorem并列不自然，This也可明确为前述界。',
'分开训练目标依据与全局策略收益的界限。','仅改论述，不改误选损失不等式及相同续行条件；仍不提供全局改进保证。')
add(P2,
'The gate uses environment-omission disagreement $\\hat\\sigma_g(s)=\\operatorname{sd}_e[g_\\phi^{(-e)}(s)]$; proposed flips require support and $|\\widehat G|>\\kappa\\rho\\hat\\sigma_g$.',
'The gate uses disagreement among leave-one-environment-out models, $\\hat\\sigma_g(s)=\\operatorname{sd}_e[g_\\phi^{(-e)}(s)]$. A proposed flip is accepted only when its input lies in the support domain and satisfies $|\\widehat G|>\\kappa\\rho\\hat\\sigma_g$.',
['翻译腔'], 'environment-omission和require support过度省略，含义需要读者倒推。',
'沿用正文的leave-one-environment-out说法，明确支持域条件。','两个数学片段、留一环境模型分歧和门控双条件均保持不变。')
add(P2,
'This measures environmental fit agreement, not a strict confidence interval.',
'This disagreement measures how consistently models trained on different environment subsets predict at the same state. It is not a strict confidence interval.',
['翻译腔'], 'environmental fit agreement名词堆叠，this的对象也可明确。',
'解释分歧量的含义，并独立保留非置信区间的边界。','仍仅描述不同环境拟合的一致性，不赋予统计置信保证。')
add(P3,
'If $P\\succeq0,Q\\succeq0,R\\succ0$, prediction and Joseph update are sums of positive-semidefinite congruences and remain positive semidefinite, independently of Gaussian empirical errors.',
'If $P\\succeq0,Q\\succeq0,R\\succ0$, prediction and Joseph update are sums of positive-semidefinite congruences and remain positive semidefinite. This property does not require empirical errors to be Gaussian.',
['长句与修饰堆叠','翻译腔'], 'independently of Gaussian empirical errors容易误读为随机独立性，而原意是不要求经验高斯分布。',
'将不依赖分布形状的条件单独说清。','P/Q/R的矩阵条件、半正定性质和不要求经验高斯均保留；不增加独立性假设。')
add(P3,
'For fixed realized task durations, reducing each reservation to 0.2 seconds can nonanticipatively mimic a feasible policy with unchanged on-time completion and no greater cost, provided enough action budget remains for waits until the original equipment-availability times.',
'Fix the realized task durations. If enough action budget remains for waits until the original equipment-availability times, reducing each reservation to 0.2 seconds allows a nonanticipative policy to mimic the original feasible policy. On-time completion is unchanged and cost is no greater.',
['长句与修饰堆叠'], '命题一句包含固定实现、预留值、非预见模仿、两项收益与长尾provided条件。',
'先固定实现，把动作预算条件前置，再说明保持的结果。','0.2秒、相同时长实现、合法额外等待、原可行策略、非预见性和费用不增全部保留；未删去200动作条件所在上下文。')
add(P3,
'Fixed priors, conditional parameters from disclosed prefixes and already-returned complete feedback make multiplication, summation and normalization measurable functions of legal history.',
'The priors are fixed, the conditional parameters come from disclosed prefixes, and complete feedback has already returned. Under these conditions, multiplication, summation and normalization are measurable functions of legal history.',
['长句与修饰堆叠','抽象名词堆叠'], '三组前提与三种运算堆成名词主语；条件和结论不易快速区分。',
'先列可测性的前提，再给运算结论。','固定先验、合法前缀参数、已完整返回反馈及三种运算的可测性均保留。')
add(P3,
'Bayes-optimal feasible policies allowed free feedback include every policy that ignores it, so optimal expected return cannot decrease.',
'The feasible policy class that permits free feedback includes every policy that ignores it. Allowing free feedback therefore cannot decrease Bayes-optimal expected return.',
['翻译腔'], '严格说包含关系属于“允许反馈的可行策略类”，原句将Bayes-optimal policies和可行类的表述压在一起。',
'只澄清原论证中的策略类包含关系，不改变最优信息价值论断。','对照中文“允许获取免费反馈的贝叶斯最优策略类包含全部忽略反馈的策略”；此项需要特别检查不引入具体启发式收益保证。')
add(P3,
'The bound addresses finite-candidate estimation under the assumed simulator, not globally optimal continuation or unknown environments; empirical adaptive elimination cannot directly use this fixed-$M$ result.',
'The bound concerns finite-candidate estimation under the assumed simulator. It does not establish globally optimal continuation or performance in unknown environments. The empirical adaptive elimination rule cannot directly use this fixed-$M$ result.',
['长句与修饰堆叠'], '三个不同理论范围限制由not和分号压在一句。',
'分别说明所证明对象、未证明对象及不能套用的算法。','假定模拟器、有限候选、非全局最优、未知环境与固定M不能直接套用于自适应淘汰的限制全部保留。')
add(P3,
'Supporting material includes authored source, frozen configurations, principal results, event-log indexes and environment details; complete research records are archived separately.',
'The supporting material contains authored source, frozen configurations, principal results, event-log indexes and environment details. Complete research records are archived separately.',
['长句与修饰堆叠'], '附件内容与完整归档位置是两类信息，分号虽正确但可更清楚。',
'分开附件清单和完整研究归档。','原有材料范围与另行归档事实不变。', '可选微调')

add(C,
'These expose heterogeneity, not a common stage taxonomy or grounds for held-out-model reselection.',
'These results show heterogeneity. They neither define a common stage taxonomy nor justify model reselection using held-out results.',
['翻译腔'], 'expose后接heterogeneity、taxonomy和grounds三种不平行对象，held-out-model reselection不自然。',
'分别写出描述性发现与两条不能推出的用途。','操作片段异质性、不是统一阶段标签、不能据保留集重新选模型的边界均保留。')
add(C,
'Split them into contiguous single-hand flagged runs; a run\'s recorded span is last minus first flagged timestamp, zero for a singleton, not the true occlusion duration.',
'We group these observations into contiguous flagged runs for each hand. A run\'s recorded span is the last flagged timestamp minus the first; it is zero for a singleton and is not the true occlusion duration.',
['长句与修饰堆叠','翻译腔'], '祈使句及last minus first省略式像处理日志；定义和真实遮挡边界堆在同句。',
'明确分组动作，完整写出记录跨度定义。','按手连续段、末时刻减首时刻、单帧为零和不等于真实遮挡时长全部保留。')
add(C,
'Jobs are sorted by ID and draw independently with replacement from source-family rows in official index order, using Python \\texttt{random.Random(seed).choice}.',
'We sort jobs by ID and draw a source-family row independently with replacement for each job. The rows follow official index order, and sampling uses Python \\texttt{random.Random(seed).choice}.',
['长句与修饰堆叠','翻译腔'], 'jobs draw与被动are sorted混用，末尾using还叠加随机实现细节。',
'明确排序、每任务抽样及索引/随机函数的对应。','任务ID排序、独立有放回、来源族行、官方索引顺序及Python函数原样保留。')
add(C,
'Paid reviews occupy one scenario second and cost one unit, exposing cumulative source prefixes 0.6 then 1.0 seconds; waiting alone does not reveal additional samples.',
'Each paid review occupies one scenario second and costs one unit. Reviews expose cumulative source prefixes of 0.6 and then 1.0 seconds. Waiting alone does not reveal additional samples.',
['长句与修饰堆叠'], '费用、场景时间、源前缀和等待机制四类事实由分词与分号连接。',
'分别交代资源消耗、披露层级和等待边界。','一场景秒、一费用单位、累计0.6再1.0源秒和等待不披露的规则全部保留。')

add('tables/sensitivity.tex',
'Local frozen-model perturbations: relative J change; negative values improve error.',
'Local perturbations of the frozen model: relative change in J; negative values indicate lower error.',
['翻译腔'], 'negative values improve error把数值和模型行为混用。',
'直接说明负值对应误差降低。','仍为冻结模型局部J相对变化；表内所有扰动和数值不变。')
