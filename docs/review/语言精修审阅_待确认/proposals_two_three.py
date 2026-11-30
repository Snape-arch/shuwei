"""Loaded by review_language.py; proposals only."""
add(Q2,
'A motion-informed risk proxy estimates missing-period losses, a finite-horizon planner values requesting versus waiting, and paired replay corrects the planner\'s action-value bias.',
'We estimate losses during missing observations with a motion-informed risk proxy. A finite-horizon planner then compares the values of requesting and waiting, and paired replay corrects its action-value bias.',
['长句与修饰堆叠','句式过度对称'], '三个模型名词连续作对称主语；missing-period losses和values requesting显得压缩。',
'先明确损失估计，再交代规划与校正。','损失代理、有限时域比较和配对校正三步不变。')
add(Q2,
'Calibration, validation and reused test contain 841, 413 and 772 eligible single-hand windows, respectively, with hierarchical equal weighting over environment, record, hand and window.',
'The calibration, validation and reused test sets contain 841, 413 and 772 eligible single-hand windows, respectively. Evaluation uses hierarchical equal weighting over environment, record, hand and window.',
['长句与修饰堆叠'], '样本规模与评价权重分别属于数据和评价，with使二者挤在一句。',
'分开窗口数量与分层权重。','三组数量与环境—记录—手—窗口层次完整保留。')
add(Q2,
'From the most recent available posterior at $\\ell$, update at its capture time and then propagate to the current $t\\ge a$:',
'Starting from the most recent available posterior at $\\ell$, we propagate to the capture time and update with the measurement. We then propagate to the current time $t\\ge a$:',
['翻译腔'], 'its可能指posterior而非measurement，首个传播步骤仅在公式中显现。',
'按已有公式明确传播—采集时刻更新—传播的执行顺序。','原公式与中文同节均包含该顺序；两个数学片段保持原样，未新增更新或使用提前返回信息。')
add(Q2,
'$\\widehat L_1$ combines an intercept, covariance and a velocity-based displacement scale; the last feature adds motion information, rather than identifying an exact bias term.',
'$\\widehat L_1$ combines an intercept, covariance and a velocity-based displacement scale. The last feature adds motion information; it does not identify an exact bias term.',
['长句与修饰堆叠'], '特征组成和特征解释通过分号与rather than连接，关键限定容易读成附带说明。',
'先列组成，再明确该项不能识别精确偏差。','保留三项特征及不等于精确偏差项的边界。', '可选微调')
add(Q2,
'At illustrative tolerances 1.7163, 3.4326 and 6.8653, the largest initial sequence of checkpoints with at least 95\\% empirical marginal coverage lasts 0.1/0.2/0.4 seconds on validation and 0.1/0.3/0.5 seconds on reused test.',
'We use illustrative tolerances of 1.7163, 3.4326 and 6.8653. For each tolerance, we find the longest initial sequence of checkpoints with at least 95\\% empirical marginal coverage. In that order, these sequences last 0.1/0.2/0.4 seconds on validation and 0.1/0.3/0.5 seconds on reused test.',
['长句与修饰堆叠'], '一个句子同时规定三个容忍度、连续前缀准则、覆盖率和两组时长。',
'分成容忍度、准则、结果三句，明示结果对应次序。','每项数值及“从起点连续满足边际覆盖”而非任意可接受检查点的含义不变；后文非联合路径保证仍保留。')
add(Q2,
'Future unreturned measurements are replaced in planning by zero-mean innovations and their second moments, giving deterministic summary transition $\\widetilde{\\mathcal T}_k$.',
'The planner represents future unreturned measurements by zero-mean innovations and their second moments. This approximation defines the deterministic summary transition $\\widetilde{\\mathcal T}_k$.',
['长句与修饰堆叠','翻译腔'], '被动replaced与giving衔接压缩了“模型中的近似”关系。',
'以planner为主语，并明确后一句讨论近似转移。','零均值创新、二阶矩和确定性摘要转移不变，不暗示未来实际观测已知。')
add(Q2,
'With $\\lambda_{\\rm int}=0$, force each first action from the same legal state and follow a fixed empirical-risk DP rule $\\pi_0$ thereafter, replanning separately from each branch\'s returned information.',
'With $\\lambda_{\\rm int}=0$, we force each first action from the same legal state. Each branch then follows the fixed empirical-risk DP rule $\\pi_0$ and replans using its own returned information.',
['长句与修饰堆叠'], '条件、强制首动作、固定续行及逐分支重规划同时出现，末尾分词依附较长。',
'把共同起点与分支续行分开。','零请求惩罚、同合法状态、固定pi0以及各分支自己的已返回信息均保留。')
add(Q2,
'Requests change information arrival, not the underlying recorded motion, enabling paired comparison on one trajectory.',
'Requests change when information arrives but leave the underlying recorded motion unchanged. We can therefore compare the two branches on the same trajectory.',
['长句与修饰堆叠','翻译腔'], 'enabling尾句压缩了配对成立的理由。',
'先陈述回放假设，再说明配对比较依据。','仍只针对同一记录的回放比较，未推广为真实控制的因果效果。')
add(Q2,
'Ridge, additive splines and small trees use online covariance, velocity, age and resource features.',
'We compare ridge regression, additive splines and small trees using online covariance, velocity, age and resource features.',
['翻译腔'], '原句只说模型使用特征，中文原意还包含这些修正器的比较。',
'明确compare这一已有实验动作，并补全ridge regression名称。','仅还原中文“修正器比较”，模型集合与特征不变，ridge regression与Ridge是同一方法。')
add(Q2,
'Full-window replay evaluates the resulting policy, because locally improved action labels do not guarantee better trajectories.',
'We evaluate the resulting policy by full-window replay because improvements in local action labels do not guarantee better trajectories.',
['翻译腔'], 'replay evaluates和locally improved labels两处抽象主语使动作较间接。',
'直接说明评价操作，保留局部标签与整窗收益的区别。','整窗回放及不能由局部改进保证轨迹收益的限定不变。', '可选微调')
add(Q2,
'Grid search, random search\\cite{randomsearch} and fixed-kernel GP-EI Bayesian optimization\\cite{bo} each use three seeds and 12 candidate evaluations, sharing the first four points for each seed.',
'Grid search, random search\\cite{randomsearch} and fixed-kernel GP-EI Bayesian optimization\\cite{bo} each use three seeds and 12 candidate evaluations. For each seed, the methods share the first four points.',
['长句与修饰堆叠'], '三个方法、引用、种子和候选预算后又追加sharing短语。',
'将共同初始点的控制条件独立成句。','两处引用顺序、每方法三个种子/12次评价/每种子前四点共享均不变。')
add(Q2,
'Within 1\\% of the minimum training MSE, prefer smaller correction strength, yielding additive splines with $\\rho=0.6704$, $\\kappa=0.5124$.',
'Among candidates within 1\\% of the minimum training MSE, we prefer smaller correction strength. This selects additive splines with $\\rho=0.6704$ and $\\kappa=0.5124$.',
['翻译腔','模板化表达'], '句首within没有明确候选集合，祈使句prefer又接yielding，像压缩实验日志。',
'补全候选主体，分开选择规则与结果。','1%近优规则、较小修正强度偏好、样条及两个参数值不变。')
add(Q2,
'Paired intervals based on four environments are wide, including zero on validation.',
'Paired intervals based on four environments are wide; the validation interval includes zero.',
['翻译腔'], 'including zero on validation的修饰关系不够明确。',
'直接指出包含零的是验证集区间。','四个环境、区间较宽和验证集含零均保留，不附加显著性结论。')
add(Q2,
'MSE and MDE expose sensitivity to environment and error measure.',
'The MSE and MDE results show that policy comparisons depend on the environment and the error measure.',
['翻译腔'], 'expose sensitivity含义抽象，没有指出何种比较受影响。',
'让results作主语并说明策略比较的依赖。','仅澄清原有环境和指标敏感性，不声称新的机制或因果关系。')
add(Q2,
'Reused-test sign accuracy increases from 81.03\\% to 82.96\\%, yet validation single-step paired loss rises slightly while full-window MSE falls.',
'On reused test data, sign accuracy increases from 81.03\\% to 82.96\\%. On validation data, single-step paired loss rises slightly, whereas full-window MSE falls.',
['长句与修饰堆叠'], 'yet和while把不同集合的三个结果绑在同句，容易混淆评价范围。',
'按数据集拆分结果，再保留验证集内部的反向变化。','81.03%、82.96%、验证集单步损失上升和整窗MSE下降全部保留。')
add(Q2,
'Always enabling correction degrades training MSE versus covariance DP by about 5.1\\%, 9.2\\%, 11.4\\% and 5.9\\% under short windows, long windows, one request and zero delay.',
'When correction is always enabled, training MSE is about 5.1\\%, 9.2\\%, 11.4\\% and 5.9\\% higher than for covariance DP under short windows, long windows, one request and zero delay, respectively.',
['翻译腔'], 'degrades MSE描述指标方向不如higher明确，四项结果与条件也缺少respectively。',
'直接说MSE升高并显式对应四项条件。','所有百分比、顺序、training与协方差DP对照均不变。')
add(Q2,
'For error--cost tradeoffs, take tolerances 0.25/0.5/1 times the training no-request RMS. Among five request-fee candidates, minimize mean requests subject to at most 5\\% training exceedance.',
'To examine error--cost tradeoffs, we set tolerances to 0.25/0.5/1 times the training no-request RMS. Among five request-fee candidates, we select the one with the lowest mean number of requests subject to a training exceedance rate of at most 5\\%.',
['翻译腔'], 'take、minimize的祈使式像实验操作报告；training exceedance缺少rate。',
'用we说明已实施的选择规则，补全超限率含义。','三个容忍度、五个费用候选、平均请求最少及训练超限不超过5%均保留。')
add(Q2,
'Budget/delay planning allocates request opportunities; paired replay corrects their value; resource switching and action gating limit different forms of mismatch.',
'The budget- and delay-constrained planner allocates request opportunities. Paired replay corrects action values, while resource switching and action gating address different forms of mismatch.',
['句式过度对称','翻译腔'], '三个分号并列更像模块清单，their value又可能指请求次数而非行动价值。',
'分开规划任务和校正机制，明确action values。','保留预算/延迟、配对校正、两种门控对应不同失配的原有分工。')

add(Q3,
'We model conditional duration from legal prefixes, compare feasible first actions at events, and simulate complete heuristic continuations\\cite{saa,dynamic}.',
'We model conditional duration from legal prefixes. At each event, we compare feasible first actions by simulating complete heuristic continuations\\cite{saa,dynamic}.',
['长句与修饰堆叠','句式过度对称'], '三个动词并列掩盖了“通过完整续行比较首动作”的手段关系，at events也略显生硬。',
'将建模与事件时刻的动作评价分开。','合法前缀、可行首动作、完整启发式续行及两条引用保持不变。')
add(Q3,
'Let $\\mathcal F_t$ contain current time, cost, equipment zone, completed/attempted jobs, public task attributes, disclosed numerical prefixes and returned service durations, including the posterior derived from them.',
'Let $\\mathcal F_t$ contain current time, cost, equipment zone, completed/attempted jobs, public task attributes, disclosed numerical prefixes and returned service durations. It also contains the posterior derived from this information.',
['长句与修饰堆叠'], '多项合法信息之后的including可能被读成仅由service durations推导后验。',
'保留完整列表，单独说明后验也属于合法信息。','信息集符号与所有可用项不变，后验仍来自这些已披露信息。')
add(Q3,
'Extract six principal components for each allowed prefix level and combine them with $Y_i=\\log D_i$ in one shrinkage Gaussian joint model.',
'We extract six principal components for each allowed prefix level and combine them with $Y_i=\\log D_i$ in one shrinkage Gaussian joint model.',
['翻译腔'], 'Extract...combine的祈使句像实现说明，步骤和模型被压缩。',
'明确作者的特征提取与联合建模动作。','每级六个主成分、同一个收缩高斯联合模型及Y的定义不变。')
add(Q3,
'For a punctuality objective, reducing reservation leaves completion unchanged, relaxes admission and cost, and releases equipment no later.',
'For a punctuality objective, reducing the reservation leaves completion unchanged, relaxes the admission and cost constraints, and releases equipment no later.',
['翻译腔'], 'relaxes admission and cost省略了constraints，搭配不完整；原有三项并列具有实际数学意义，可以保留。',
'补全constraints，保留这组有实际数学意义的平行结构。','准时率目标、完成时刻不变、准入与费用放宽和设备不晚可用均保留；后句动作预算条件完整保留。')
add(Q3,
'Leave-one-training-environment-out group-mean residuals estimate prior scales after subtracting within-group noise and shrinking toward pooled variance:',
'We estimate prior scales from group-mean residuals obtained by leaving out one training environment at a time. We subtract within-group noise and shrink toward pooled variance:',
['长句与修饰堆叠','抽象名词堆叠'], '长复合修饰语和residuals estimate把残差来源、扣噪和收缩全挤在一句。',
'先说明训练环境留一残差来源，再说明先验尺度估计步骤。','训练留一、组均值残差、扣除组内噪声、向汇总方差收缩及后续公式不变。')
add(Q3,
'Use $\\widehat\\theta_{f,t}=\\sum_{u\\in\\Theta}u\\pi_{f,t}(u)$ to shift the joint model\'s $Y$ mean, leaving covariance unchanged, then draw future duration scenarios.',
'We use $\\widehat\\theta_{f,t}=\\sum_{u\\in\\Theta}u\\pi_{f,t}(u)$ to shift the joint model\'s $Y$ mean while keeping covariance unchanged. We then draw future duration scenarios.',
['长句与修饰堆叠','翻译腔'], 'Use...leaving...then draw像代码说明，均值修正和情景抽样不易区分。',
'明确均值修正并单列抽样步骤。','后验均值完整公式、仅改Y均值、不改协方差及后续抽样都保留。')
add(Q3,
'Horizon-censored service has no subsequent decision and its hidden complete duration is not used for updating.',
'When service is censored at the horizon, no further decision follows. We do not use its hidden complete duration to update the posterior.',
['翻译腔'], 'service has no decision不自然；不使用隐藏完整时长是重要信息边界。',
'分别表述终点截断及更新限制。','场景终点截断、无后续决策、不用隐藏完整时长的限定不变。')
add(Q3,
'A separate three-look, all-action-pair Hoeffding--empirical-Bernstein rule\\cite{maurer2009} is distinguished from time-uniform confidence sequences\\cite{howard2021}.',
'A separate Hoeffding--empirical-Bernstein rule\\cite{maurer2009} uses three scheduled looks and covers all action pairs. This rule differs from time-uniform confidence sequences\\cite{howard2021}.',
['长句与修饰堆叠','抽象名词堆叠'], 'three-look, all-action-pair堆叠修饰语且is distinguished没有说明规则做什么。',
'说明预定检查与动作对覆盖，再作概念区分。','三次预定观察、全部动作对、两种统计工具及对应引用关系均保留；后句不继承最终规则保证的限定不变。')
add(Q3,
'It often cannot certify a decision within 64 scenarios and remains a statistical control, not a guarantee for the final allocation rule.',
'The rule often cannot certify a decision within 64 scenarios. It serves as a statistical control and gives no guarantee for the final allocation rule.',
['长句与修饰堆叠'], '计算预算内的认证表现和最终算法保证的边界合在一句。',
'先陈述64情景内的结果，再明确统计对照角色。','64情景、经常不能认证和不保证最终分配规则的含义完整保留。', '可选微调')
add(Q3,
'Fifty-five methods complete $3\\times5\\times30=24{,}750$ validation trials; 18 methods complete 3,240 transfer trials.',
'We evaluate fifty-five methods in $3\\times5\\times30=24{,}750$ validation trials and 18 methods in 3,240 transfer trials.',
['翻译腔'], 'methods complete trials偏向拟人化的报告用语。',
'直接说明已完成的评价数量。','全部方法数、次数及乘积公式保持不变。', '可选微调')
add(Q3,
'Among those within 0.2 percentage points of the best validation score, select the smallest action--scenario evaluation count, freezing feedback-adaptive scheduling.',
'Among candidates within 0.2 percentage points of the best validation score, we select the one with the fewest action--scenario evaluations. The selected method is feedback-adaptive scheduling, which is then frozen.',
['长句与修饰堆叠','翻译腔'], 'select the count而非select a candidate，句末freezing也省略了对象和先后顺序。',
'明确选择候选，再交代最终冻结。','0.2个百分点近优规则与最少评价量标准不变；前句迁移表现不能下降的筛选条件继续保留。')
add(Q3,
'After the initial difference interval includes zero, models and parameters remain fixed; 120 further seeds and four necessary comparisons are registered before a fixed 7,200-trial precision extension.',
'The initial difference interval includes zero. We therefore keep the models and parameters fixed and register 120 further seeds and four necessary comparisons before a fixed 7,200-trial precision extension.',
['长句与修饰堆叠','翻译腔'], 'After...includes时态搭配生硬，多个被动动作混在分号句中。',
'先说明首批结果，再按既有顺序说明冻结和预登记。','含零、模型参数不变、120新种子、四对照、追加前登记及固定7200次均保留。')
add(Q3,
'Difference intervals use 10,000 paired seed-block bootstrap resamples, retaining all cases and mappings within each seed\\cite{bootstrap}.',
'We calculate difference intervals from 10,000 paired seed-block bootstrap resamples. Each resample retains all cases and mappings within each seed\\cite{bootstrap}.',
['长句与修饰堆叠'], '区间估计方法后接retaining，块结构的关键条件读起来像附注。',
'单独说明每个重采样块保留的内容。','10000次、种子块配对、全部任务集与映射及bootstrap引用不变。')
add(Q3,
'Matched-order timing is 59.54/72.13/99.48 ms per trial for previous adaptive, final adaptive and feedback-fixed-64.',
'With matched evaluation order, mean runtime is 59.54, 72.13 and 99.48 ms per trial for previous adaptive, final adaptive and feedback-fixed-64, respectively.',
['翻译腔'], 'Matched-order timing和斜杠压缩对应关系，省略冠词使其像结果日志。',
'用runtime明确耗时，并将方法—数值一一对应。','三项耗时、单位、相同计时顺序及对照方法名称不变。')
add(Q3,
'Affine duration calibration scores highly on the first new assignments but reduces mean transfer performance by 2.066 points and worsens nested Brier from 0.178178 to 0.195611; it is not adopted on a single-pool score.',
'Affine duration calibration scores highly on the first new assignments. However, it reduces mean transfer performance by 2.066 points and worsens nested Brier from 0.178178 to 0.195611. We therefore do not adopt it on the strength of a single-pool score.',
['长句与修饰堆叠','翻译腔'], '首批表现、迁移下降、Brier变差和拒绝原因堆在一句，not adopted on a score也较生硬。',
'按首批表现—其他证据—取舍组织三句。','下降2.066个百分点、两项Brier、首批源池范围和不据单一源池采用的判断全部保留。')
add(Q3,
'Five $(\\alpha,\\beta)$ mappings and three cases give 15 sensitivity conditions.',
'Sensitivity analysis covers five $(\\alpha,\\beta)$ mappings across three cases, giving 15 conditions.',
['翻译腔'], 'mappings and cases give conditions像计算清单，未点明分析行为。',
'用sensitivity analysis说明这些条件的用途。','参数符号、五映射、三任务集和15条件不变。', '可选微调')
add(Q3,
'Location shifts, a finite grid and posterior-mean substitution can miss multimodality, scale changes and within-family heterogeneity.',
'The model uses location shifts, a finite grid and posterior-mean substitution. These approximations can miss multimodality, scale changes and within-family heterogeneity.',
['抽象名词堆叠'], '三项近似与三项失配形式同句排列，使局限像对称名词清单。',
'先明确模型采用的近似，再说明可能漏掉的变化。','三项近似与三项局限全部保留，不补充新的分布机制。')
add(Q3,
'Its supported contribution is the observed tradeoff between average punctuality and scenario work on the studied pools.',
'The experiments support a tradeoff between average punctuality and scenario work on the studied source pools.',
['模板化表达','翻译腔'], 'supported contribution is the observed tradeoff是抽象评价词叠加。',
'直接说明实验支持的结论及源池范围。','保留平均准时率—情景工作量权衡及现有源池限定；不改为任意环境普遍改善。')
