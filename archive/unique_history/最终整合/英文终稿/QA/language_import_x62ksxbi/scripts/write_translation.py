from pathlib import Path
import json,re
P=Path(__file__).resolve().parents[1]
M=json.loads((P/'QA/chinese_math_blocks.json').read_text(encoding='utf-8'))
def put(name,s):
    def repl(m):return M[name][int(m[1])].replace(r'i\text{完成}',r'i\text{ completed}').replace(r'\ i\text{完成}',r'\ i\text{ completed}')
    s=re.sub(r'@@(\d+)@@',repl,s)
    assert not re.search('[\u4e00-\u9fff]',s),(name,'untranslated Chinese')
    (P/'sections'/name).write_text(s.strip()+'\n',encoding='utf-8')

def front():
    main=r'''% !TeX program = xelatex
\RequirePackage{fontspec}
\documentclass{swmcmthesis}
\defaultfontfeatures{Ligatures=TeX}
\setmainfont{Times New Roman}[Path=fonts/,Extension=.ttf,UprightFont=times,BoldFont=timesbd,ItalicFont=timesi,BoldItalicFont=timesbi]
\AtBeginDocument{\setmainfont{Times New Roman}[Path=fonts/,Extension=.ttf,UprightFont=times,BoldFont=timesbd,ItalicFont=timesi,BoldItalicFont=timesbi]}
\usepackage{tabularx,placeins,float,etoolbox,needspace}
\usepackage{colortbl}
\normalem
\definecolor{selectedrow}{HTML}{EDF6F5}
\captionsetup[figure]{font=small,labelfont=bf,textfont=normalfont,labelsep=period,justification=raggedright,singlelinecheck=false}
\captionsetup[table]{font=small,labelfont=bf,textfont=normalfont,labelsep=period,justification=raggedright,singlelinecheck=false}
\graphicspath{{figures/}}
\setlength{\headheight}{20pt}
\renewcommand{\topfraction}{.95}\renewcommand{\bottomfraction}{.95}
\renewcommand{\textfraction}{.05}\renewcommand{\floatpagefraction}{.8}
\linespread{1.08}
\setlength{\parskip}{2pt}
\setlength{\textfloatsep}{10pt plus 2pt minus 2pt}
\setlength{\intextsep}{10pt plus 2pt minus 2pt}
\AtBeginEnvironment{thebibliography}{\linespread{1.0}\selectfont}
\apptocmd{\thebibliography}{\setlength{\itemsep}{1pt}\setlength{\parsep}{0pt}}{}{\PackageError{final}{Bibliography spacing patch failed}{Check class}}
\raggedbottom\emergencystretch=2em
\makeatletter\setlength{\@fptop}{0pt}
\patchcmd{\@maketitle}{\fontsize{20pt}{\baselineskip}\selectfont\color{red}\swmcm@tokens@baominghao}{\fontsize{14pt}{16pt}\selectfont\color{black}\swmcm@tokens@baominghao}{}{\PackageError{final}{Team header patch failed}{Check official class}}
\renewcommand\tableofcontents{\thispagestyle{empty}\centerline{\Large\bfseries Contents}\par\medskip{\normalsize\linespread{1.0}\selectfont\@starttoc{toc}\par}}
\AtBeginDocument{
\renewcommand\swmcm@cap@contentsname{Contents}
\renewcommand\swmcm@cap@refname{References}
\renewcommand\swmcm@cap@figurename{Figure}
\renewcommand\swmcm@cap@tablename{Table}
\renewcommand\swmcm@cap@keywordsname{Keywords:}
\renewcommand\swmcm@cap@appendixname{Appendix}}
\makeatother
\renewcommand{\thesection}{\arabic{section}}
\renewcommand{\thesubsection}{\thesection.\arabic{subsection}}
\renewcommand{\thesubsubsection}{\thesubsection.\arabic{subsubsection}}
\numberwithin{equation}{section}\counterwithin{table}{section}\counterwithin{figure}{section}
\setcounter{tocdepth}{1}
\newcommand{\R}{\mathbb R}
\hypersetup{pdftitle={State Estimation, Active Observation and Feedback Scheduling for Restocking under Incomplete Information},pdfauthor={}}
\title{State Estimation, Active Observation and Feedback Scheduling for Restocking under Incomplete Information}
\baominghao{SWBMCM2635565}\zubie{C}\date{2026}
\abstract{
\begingroup\linespread{1.0}\selectfont
Restocking in unmanned supermarkets involves continuous hand movements and multiple tasks. Changing motion, missing observations and uncertain durations complicate decisions under observation budgets and equipment constraints. Using human operation records from EgoDemo, EgoPro and EgoStandard, we develop a framework progressing from state estimation to active observation and feedback scheduling, evaluated through baseline comparisons, ablations and replay experiments.

\textbf{Problem 1:} Time alignment and quality checks yield 69 records from 24 environments. Each hand has a six-dimensional state comprising the position and velocity of keypoint 0. Difference-noise analysis and future-displacement projections identify finite velocity memory, motivating a Kalman filter with velocity damping. Relative to a random-walk baseline, validation mean distance error, normalized by source scale and macro-averaged across environments, decreases from 3.9223 to 3.3040. A multivariate Student-t distribution with four degrees of freedom addresses heavy-tailed errors. With predictive means and empirical regions unchanged, mean validation negative log-likelihood decreases by 0.7694 nats per target relative to a calibrated Gaussian model.

\textbf{Problem 2:} Under request budgets and return delays, a finite-horizon dynamic program uses an approximate belief state containing the state posterior, information age, remaining budget and in-transit requests. It compares the future costs of requesting and waiting to determine observation times. Paired replays of the same record correct action values, while support-domain gating limits unreliable corrections in unfamiliar states. In the main resource setting, the corrected policy reduces mean squared error by 14.90\% on validation data and 6.75\% on reused test data relative to the empirical-risk dynamic program.

\textbf{Problem 3:} A conditional duration model uses legally disclosed demonstration prefixes. Service durations returned after task completion update task-family shifts through a truncated-likelihood posterior. Rolling scheduling considers release times, precedence, equipment occupancy, costs and deadlines; adaptive scenario allocation reduces evaluation work. Across 120 additional assignment seeds from the existing source pool, weighted on-time completion reaches 83.984\%, improving on the no-feedback ablation by 0.385 percentage points. Action-scenario evaluations decrease by 51.5\% relative to the fixed-64-scenario method with the same feedback mechanism.

Finally, sensitivity analyses, baseline comparisons, ablations and constraint audits assess the models. Under the studied data and scenarios, the framework improves state estimation and active observation decisions, while natural completion feedback improves scheduling returns. Prediction errors and generalization across environments delimit its applicability.
\par\endgroup}
\keywords{Finite motion memory; State estimation; Kalman filtering; Active observation; Feedback scheduling}
\begin{document}
\maketitle\tableofcontents\clearpage
\input{sections/01_introduction}
\input{sections/02_assumptions}
\input{sections/03_notation}
\input{sections/04_problem_one}\FloatBarrier
\input{sections/05_problem_two}\FloatBarrier
\input{sections/06_problem_three}\FloatBarrier
\input{sections/07_discussion}
\FloatBarrier\bibliographystyle{unsrt}\bibliography{references_core}
\label{end:main}\clearpage\appendix
\addtocontents{toc}{\protect\setcounter{tocdepth}{0}}
\input{sections/09_q1_proofs}
\input{sections/10_q2_proofs}
\input{sections/12_search_and_details}
\input{sections/13_common_evidence}
\input{sections/11_additional_proofs}
\end{document}
'''
    (P/'main.tex').write_text(main,encoding='utf-8')
    put('01_introduction.tex',r'''
\section{Background, Problem Restatement and Overall Analysis}
\subsection{Background}
Machine vision, connected sensing and electronic payment have advanced product recognition and checkout in unmanned retail. Reliable operation nevertheless depends on timely, affordable restocking. Reaching, picking, placing and arranging generate changing hand motion, while shelf edges, limbs and moving carts can obscure observations. A system must therefore estimate the current state, assess how long its prediction remains useful, and allocate further observations before scheduling subsequent work.

The supplied EgoDemo, EgoPro and EgoStandard records contain video, three-dimensional hand trajectories, camera parameters, timestamps, quality flags and semantic intervals. We use these human records for state inference and observation replay, and transfer duration uncertainty to the prescribed scheduling scenarios\cite{problem}. Recorded hand states and scenario service times remain distinct from physical product states and measured robot performance.
\subsection{Problem Restatement}
\paragraph{Problem 1: Operational states and observation reliability.}
Organize the three datasets; verify time, coordinate conventions, duplicates and quality flags; and justify sample eligibility. Define a representative hand point and state, model state evolution and observation reliability, and examine task, environment or stage differences. Include simple reproducible baselines, parameter uncertainty and failure analysis.
\paragraph{Problem 2: Prediction and re-observation during missing observations.}
Retain the first problem's state representation. Study error and uncertainty as information ages, identify acceptable prediction durations, and determine request and waiting decisions. Compare methods under identical masking windows, budgets, costs and delays; report error, region coverage and size, observation expenditure and computation. Analyze natural degradation and recovery without using information before it returns.
\paragraph{Problem 3: Scheduling under duration uncertainty.}
Estimate duration distributions from the records. For S1--S3, choose jobs, order, reservations, paid reviews, waiting and stopping under release, precedence, equipment, time and cost constraints. Use disclosed prefixes and returned feedback only. Compare paired assignments across all five duration mappings and retain every common metric and event log.
\subsection{Overall Analysis and a Unified Framework}
All three problems ask how incomplete information should influence decisions. Problem 1 identifies a compact motion state and separates motion uncertainty from observation quality. Problem 2 values an additional observation relative to waiting. Problem 3 learns duration uncertainty from completed work and uses it in constrained scheduling. Figure~\ref{fig:overall} summarizes these dependencies and the evidence used at each stage.
\begin{figure}[H]\centering\includegraphics[width=\linewidth]{figures/01_overall_framework.pdf}
\caption{Unified framework. Solid arrows denote implemented information flow; the dashed link transfers the information-value principle to a separate scheduling model. All online decisions use returned information only.}\label{fig:overall}\end{figure}
\textbf{Interfaces.} The six-dimensional posterior and capture time from Problem 1 directly initialize Problem 2. Problem 3 builds a separate duration model from legal demonstration prefixes: a hand position is neither a product position nor a substitute for task duration.

\textbf{Information mechanisms.} A request in Problem 2 returns an existing, temporarily hidden coordinate after a fixed delay. A paid review in Problem 3 extends a demonstration prefix from 0.2 to 0.6 or 1.0 source seconds. These mechanisms have different accounting rules. Completed service durations provide additional free feedback within the current scheduling trial.

\textbf{Evidence.} Environment-level splits separate fitting, calibration and evaluation. We assess point error, predictive density and coverage separately; then assess request value and resource use; and finally assess completion, punctuality, tardiness, cost and occupancy. An improvement in one measure does not establish an improvement in all others. Each solution follows the same chain: structural limitation, model construction, computation, controlled comparison and scope of validity.
''')
    put('02_assumptions.tex',r'''
\needspace{11\baselineskip}\section{Model Assumptions and Experimental Conventions}
\textbf{Observation quality.} Eligible records are noisy references, not independent physical truth. Coordinate error is scored only when alignment, fields and reference eligibility are valid. Other observations support quality and recovery analysis; a finite coordinate returned on time may still update the main filter.

\textbf{Coordinate scale.} Within-record geometry supports local motion modeling. Because physical units and anatomical correspondence across sources are not fully established, fixed source scales normalize coordinates. Errors are not interpreted as physical product-location accuracy.

\textbf{Information availability.} Online decisions use disclosed or returned information only. Future training records may define offline targets and groups. Held-out future information is used for evaluation, and undisclosed information never enters a policy. Complete environments remain within one split.

\textbf{Replay.} A request changes when a recorded observation becomes available, without changing the operator's subsequent motion. The same trajectory can therefore compare observation arrangements, but does not establish real robot closed-loop performance.

\textbf{State simplification.} The hands are estimated separately, with source-specific noise parameters. This reduces complexity without asserting physical independence between hands or environments.

\textbf{Scheduling trials.} We follow the prescribed tasks, independent sampling with replacement, and time and cost rules. Family shifts represent uncertain duration parameters. Their posteriors use completed tasks' returned service times and reset at the start of every trial.

Linear transitions, Gaussian working noise, finite motion memory and moment approximations are justified in the corresponding sections. We do not assume that real movements exactly follow exponential damping, that new environments attain nominal coverage, or that approximate rolling decisions are globally optimal.
''')
    put('03_notation.tex',r'''
\section{Notation}
Time index $t$ describes motion and index $i$ describes a job. $H_{\rm obs}$ is the observation matrix; $H_{\rm sc}$ is the scheduling horizon. Intermediate quantities are defined where introduced.
\begin{longtable}{p{.23\linewidth}p{.70\linewidth}}
\toprule Symbol & Meaning and scope\\\midrule\endfirsthead
\toprule Symbol & Meaning and scope (continued)\\\midrule\endhead\bottomrule\endfoot
$t,\Delta,h,\mathcal I_t$ & Capture time, sampling interval, forecast lead and returned history\\
$p_t,v_t,x_t$ & Representative point, latent velocity and six-dimensional state\\
$z_t,H_{\rm obs},B_t$ & Recorded position, observation matrix and low-quality flag\\
$d,\ell_d^{\rm fit},\ell_d^{\rm ev}$ & Source, fitting scale and locked evaluation scale\\
$\gamma,q_d,r_d$ & Damping rate, driving variance intensity and observation variance\\
$F(h),Q_d(h),R_d$ & Transition, process covariance and observation covariance\\
$\hat x_t,P_t,K_t,S_t$ & Posterior mean/covariance, Kalman gain and innovation covariance\\
$\mu_{t,h},V_{t,h},T_{d,h}$ & Future-reference mean, working covariance and Student scatter temperature\\
$\tau,c_{\tau,d,h},\mathcal R_{\tau,t,h}$ & Target coverage, empirical threshold and prediction region\\
$J,k_{\rm path}$ & Multi-lead macro-averaged distance error and path-threshold multiplier\\
$B_{\rm obs},\delta_{\rm obs},u_k$ & Request budget, return delay and request/wait action\\
$s_k,\omega_k,\eta_k$ & Working decision state, information age and in-transit status\\
$U_k,Q_k^0,G_k^0$ & Surrogate cost-to-go, action value and request benefit\\
$g_\phi,\rho,\kappa$ & Action-gap correction, strength and disagreement gate\\
$\lambda_{\rm int},\epsilon_{\rm tol}$ & Request penalty and illustrative error tolerance\\
$D_i,L_i,\alpha,\beta$ & Source duration, service duration and mapping $L_i=\alpha D_i+\beta$\\
$w_i,d_i,C_i,s_i,b_i$ & Job weight, due time, completion, service start and reservation\\
$H_{\rm sc},B_{\rm sc},K_{\rm rev}$ & Scenario horizon, cost budget and review limit\\
$m_i,\sigma_i,\theta_f,\tau_f$ & Conditional log-duration mean/SD, family shift and prior scale\\
$\pi_{f,t},M,r(a,\omega)$ & Family posterior, scenario count and normalized on-time return\\
\end{longtable}
''')

def q1():
    put('04_problem_one.tex',r'''
\section{Problem 1: Operational States and Observation Reliability}\label{sec:q1}
\subsection{Analysis and Solution Strategy}
Hand-position forecasts fail for two different reasons: the current motion trend may not persist, and occlusion or posture changes may degrade recorded coordinates. We therefore model motion states and short-term observation degradation separately. Position alone omits motion trends, while raw differences amplify noise. A joint position--velocity state permits recursive estimation, with three- and nine-dimensional alternatives testing whether additional states are useful. Quality flags describe recording conditions rather than known noise variances; their use in the main filter must be tested rather than assumed.
\subsection{Preprocessing and Eligible Samples}
CRC checks and acquisition-identifier deduplication yield 69 records in 24 environments, containing 66,070 source timestamps and 132,140 single-hand observations. All 21 keypoints, rotations and related fields are retained. Integer-nanosecond timestamps are centered on the record origin before conversion to seconds; EgoDemo's native second timestamps are preserved. We check monotonicity, paired hand channels and quality correspondence, retaining irregular intervals. Coordinates are translated within records and normalized by fixed source scales; different records do not form a shared spatial map.

All positions are finite. The 1,000 flagged observations account for 0.7568\% of hand observations. The main filter uses finite coordinates returned on time; downweighting or skipping flagged updates are alternatives. Only eligible reference targets contribute coordinate error. Quality-based eligibility is fixed independently of model error. Natural degradation without an independent reference supports missingness and recovery analysis, not true-position error.

The official split contains 16 training, four validation and four test environments. Training is further divided into 12 fitting environments (47 records) and four calibration environments (eight records); validation and test each contain seven records. Environments remain intact. Operator overlap across sources and splits prevents an interpretation as entirely unseen-operator generalization.

Fitting scales use the corresponding fitting subset; common evaluation scales retain the earlier convention locked on official training data. Predictions are converted by their scale ratio before scoring. Errors are not labeled in metres because physical units and cross-source keypoint anatomy remain uncertain. At each origin, only captured and returned history is available. Training futures may form offline fitting/calibration targets; held-out futures are for evaluation only.
\subsection{Constructing and Selecting the Operational State}
We compare position-only (3D), position--velocity (6D), and position--velocity--acceleration (9D) representations. Keypoint 0 of each hand is the position target. Let $p_t$ and $v_t$ denote its position and latent velocity. With independent observation noise of per-axis variance $r$ at interval $\Delta$, differencing produces
@@0@@
Shorter intervals therefore amplify noise; further differences for acceleration amplify it again. Joint estimation avoids treating these noisy differences as exact velocity measurements. Define
@@1@@
@@2@@
Here $p_t,v_t\in\R^3$, $z_t$ is the recorded position and $\varepsilon_t$ is observation noise. Position is observed directly, while velocity is inferred through history and dynamics. In an ideal differentiable, continuously and noiselessly observed path, velocity is the time derivative of position. Discrete noisy or missing records do not provide that derivative exactly. Six dimensions are a parsimonious candidate, not a proof of global optimality or statistical sufficiency. Matched three- and nine-dimensional comparisons test the value of the added components.
\subsection{State Evolution with Finite Motion Memory}
\subsubsection{From Constant Extrapolation to Velocity Damping}
Smoothing the current velocity does not imply that it persists into the future. For a common set of eligible origins $\mathcal O$, project future displacement onto the estimated initial velocity:
@@3@@
For a nonzero denominator, this measures projected displacement contribution in seconds; it is not a velocity autocorrelation. Environment medians at leads $0.1,0.2,0.5,1,2$ seconds are approximately $0.094,0.156,0.265,0.264,0.154$ seconds. Eight of 12 comparable environments have a lower two-second value than their half-second value (Figure~\ref{fig:memory}). This motivates finite predictive memory, while remaining conditional on the velocity estimate used in the diagnostic.
\begin{figure}[htbp]\centering\includegraphics[width=\linewidth]{figures/02_motion_memory.pdf}
\caption{Empirical motivation for finite motion memory. Each thin line is one environment. The right panel pairs the 0.5- and 2-second projections; it describes motion persistence, not an independently measured physical autocorrelation.}\label{fig:memory}\end{figure}
To obtain a recursive model, let $c(h)$ be the retained velocity contribution, with $c(0)=1$. Assume continuity, differentiability and the simplified multiplicative memory relation
@@4@@
Then $c'(h)=c'(0)c(h)$. Writing $c'(0)=-\gamma$, $\gamma\ge0$, gives
@@5@@
Combining this deterministic retention with random forcing yields
@@6@@
The variance intensity is $q_d$, so the diffusion coefficient is $\sqrt{q_d}$, and $R_d=r_dI_3$ is the observation covariance. Process increments, observation noise and prior errors are independent; axes share noise intensities. These parameters describe the records statistically, rather than identified robot dynamics.
\subsubsection{Exact Discretization and Recursive Fusion}
Irregular observations require a transition for any interval $h$. For $\gamma>0$, set
@@7@@
Integrating the state equations gives
@@8@@
and the covariance of the integrated common forcing is
@@9@@
The resulting position mean is
@@10@@
Since $a_h\to1/\gamma$, the initial velocity's mean contribution saturates, whereas constant-velocity extrapolation grows linearly. Shared forcing generates the position--velocity cross-covariance, which must be retained. As $\gamma\to0$, the model reduces to a constant-velocity state driven by white acceleration noise. Saturating mean displacement does not bound uncertainty: forcing continues to accumulate. Persistent straight motion, sudden stops and reversals can still violate a single exponential-memory approximation.

At observation time $t_k$, let $\Delta_k=t_k-t_{k-1}$, $F_k=F(\Delta_k)$ and $Q_k=Q_d(\Delta_k)$. Prediction and update are
@@11@@
Under the stated second-moment and unbiasedness conditions, the Kalman gain minimizes covariance within linear fusion; with a correct linear Gaussian model it also gives the conditional mean\cite{kalman}. Missing observations trigger prediction only. Returned observations update the state; missing coordinates are never filled with artificial zeros. Source-specific $Q_d,R_d$ are fitted and fixed in the final model, with adaptive and robust variants retained as comparisons.
\subsection{Short-Term Observation-Quality Risk}
A source's overall degradation rate cannot express dependence on its current quality. Let $B_t=1$ indicate a low-quality flag. For source $d$ and current flag $b$, estimate the probability that the next observation at nominal lead 0.2 seconds is flagged. A Beta$(1,1)$ prior smooths sparse events:
@@12@@
Here $N_{d,b}$ counts training pairs and $N_{d,b,1}$ counts flagged targets among them. The estimate conditions only on the current flag. It neither asserts a universal Markov process nor converts quality probability into a known coordinate-noise variance. We compare it with the source-wide event rate using Brier score and average precision (AP); overall classification accuracy alone would conceal rare-event performance.
\subsection{Multi-Lead Predictive Distributions and Calibration}
To predict future recorded coordinates, propagate the posterior and include future reference noise:
@@13@@
$P_t$ is the origin posterior covariance. The additional $R_d$ is necessary because the scored target is a noisy future observation. A working covariance does not ensure Gaussian errors. We first calibrate scale at a fixed mean, then model heavy tails by
@@14@@
The source/lead temperature $T_{d,h}$ minimizes weighted calibration NLL, with shrinkage toward the pooled value at that lead. The second argument is scatter: actual Student covariance is $2T_{d,h}V_{t,h}$. This density adjustment does not modify filter updates.

Coverage is assessed separately. Fix the region shape $C_0=2V_{t,h}$ and score
@@15@@
An empirical calibration quantile defines
@@16@@
The threshold $c_{\tau,d,h}$ targets coverage $\tau$ using hierarchical environment, record, hand and origin weights. It is distinct from a theoretical Student quantile. Density comparisons therefore keep means and region settings fixed, separating heavy-tail density gains from empirical coverage changes.
\subsection{Parameter Estimation and Common Experimental Design}
Fitting environments estimate source noise; calibration environments set density temperatures and region thresholds. State and mean models share targets, origins, fitting environments and computational budgets. The main score $J$ averages source-normalized mean distance error (MDE) over environments, then equally over leads 0.2, 0.5 and 1 second. NLL, coverage and equal-volume radius assess different aspects of uncertainty; results from different forecast budgets or calibration roles are not pooled.

Complex candidates are preselected by environment cross-validation and accepted on validation only when score, coverage and size jointly meet the specified criteria. The already-used test set is a frozen-model re-evaluation, not a new independent confirmation, and isolated test improvements do not trigger reselection. Conditional parameter intervals use 100 whole-environment resamples per source, given the selected model, damping and scales; they omit model-selection uncertainty.
\subsection{Results and Model Selection}
\input{tables/mean_models}
Table~\ref{tab:means} and Figure~\ref{fig:q1evidence} show why dimensionality alone is insufficient. The 9D acceleration model has no stable advantage. Fixed damping reduces validation $J$ from 3.9223 for RW3 to 3.3040. Conditional damping improves internal CV but attains 3.3238 on validation, so $\gamma=4$ is retained. These results support finite memory plus recursive noise handling, not universal superiority of every 6D model over every 3D or acceleration model.
\begin{figure}[htbp]\centering\includegraphics[width=\linewidth]{figures/03_state_density_results.pdf}
\caption{State and uncertainty evidence. (a) Matched state/dynamics comparisons. (b) Density calibration at fixed means. (c) Empirical P0 coverage versus the nominal 95\% target. Heavy-tail NLL gains do not imply better point forecasts or unchanged-size coverage guarantees.}\label{fig:q1evidence}\end{figure}
Quality conditioning improves validation Brier score from 0.01348 to 0.01267 in Pro and 0.04605 to 0.04487 in Standard, but only 18 and eight positive pairs are observed; Demo has no validation positives. This sparsity limits inference. Quality-adaptive $R$ has limited early benefit, while history-adaptive $Q$ and robust updates give no stable gain. The quality model remains a separate auxiliary branch.

Student-$t_4$ reduces validation NLL by 0.7694 nats/target against calibrated Gaussian densities with identical means and region settings. Nominal 95\% regions nevertheless cover only 91.99\%, 91.65\% and 92.29\% at the three main leads. A directional/history-conditioned covariance candidate, P3, improves nested-CV scoring but enlarges validation radius by 12.23\% and reduces one-second coverage by 2.0109 percentage points. It fails joint acceptance. The final P0 combines fixed-damping KF, Student density and lead-specific empirical regions; rejected candidates remain documented.
\subsection{Robustness, Failure Analysis and Summary}
For $\gamma\in\{3,4,5\}$ and one-factor multipliers 0.5/2 on $Q$ or $R$, validation $J$ changes by at most 0.8\% and 0.5\%, respectively. This establishes local point-score stability, not coverage stability. EgoPro has only two fitting environments and wide parameter intervals; Appendix~\ref{app:q2extras} reports estimates and perturbations.

Marginal coverage does not ensure whole-path coverage. If $A_j$ is the event that eligible reference $j$ lies in its region, the union bound gives
@@17@@
Calibrating the maximum standardized score over ten checkpoints from 0.1 to 1 second enlarges P0 radii by 25.13\%. Joint coverage rises from 85.33\% to 93.67\% on validation and from 81.12\% to 90.39\% on the reused test set. This trades region size for coverage at specified discrete checkpoints; it is not a continuous-time, new-environment or physical-safety guarantee.

Fixed damping and source scaling can fail at reversals, changes of observation regime or shifted motion. References themselves contain measurement error. The interface to Problem 2 therefore supplies the six-dimensional posterior, capture time and forecast functions from returned history only; observation budgets and delays must determine when that information should be refreshed.
''')

def q2():
    put('05_problem_two.tex',r'''
\section{Problem 2: Prediction and Re-Observation during Missing Observations}\label{sec:q2}
\subsection{Analysis and Overall Solution}
The first problem supplies a motion posterior, but growing uncertainty alone does not determine when to refresh it. An early request may exhaust opportunities needed later; a late request may return too late to help. We fix the forecaster and optimize observation timing over the whole window under common resources:
@@0@@
References score offline predictions and never enter online decisions. The main comparison fixes the request budget without an extra request penalty; costs and tolerances are studied separately. A motion-informed risk proxy estimates missing-period losses, a finite-horizon planner values requesting versus waiting, and paired replay corrects the planner's action-value bias.
\subsection{Replay and Capture-Time Updates}
We retain each hand's 6D state, $\gamma=4$, source-specific fixed noise, environment split and locked evaluation scales. Qualified coordinates are noisy references. The main replay uses a one-second masking window, two requests and 0.1-second return delay. Origins have at least 0.5 seconds of history. A checkpoint is the first recorded frame following each nominal 0.1-second increment. At a checkpoint, process arrived observations and score predictions before choosing a request. Requests are charged immediately and at most one is in transit.

Calibration, validation and reused test contain 841, 413 and 772 eligible single-hand windows, respectively, with hierarchical equal weighting over environment, record, hand and window. Natural-degradation cohorts contain 30, 20 and 26 windows. Window, budget and delay are our prespecified common experimental conditions, not additional official constants.

A measurement $z_c$ captured at $c$ becomes available at $a=c+\delta_{\rm obs}$. From the most recent available posterior at $\ell$, update at its capture time and then propagate to the current $t\ge a$:
@@1@@
This prevents a delayed coordinate from being treated as a current measurement. Under the single-in-transit rule, it matches filtering all returned observations in capture order (Appendix~\ref{app:q2math}). Figure~\ref{fig:q2mechanism} combines the delay mechanism with the two distinct safeguards used by the decision system.
\begin{figure}[htbp]\centering\includegraphics[width=\linewidth]{figures/04_observation_mechanism.pdf}
\caption{Observation timing and model correction. A captured payload remains hidden until arrival. Resource-level selection determines whether correction is enabled; an enabled policy then applies a separate support/disagreement gate to each proposed action flip.}\label{fig:q2mechanism}\end{figure}
\subsection{Predictive-Loss Proxies and Motion Information}
With fixed linear KF parameters, covariance depends on initial uncertainty and observation times, not measurement values. Two different motions can therefore share a covariance plan. Conditional MSE contains both covariance trace and squared conditional bias, so covariance alone can miss systematic motion errors. For per-axis future-reference variance $v^{\rm ref}$, use
@@2@@
Here $\omega=t-\ell$ is information age. $\widehat L_0$ is exact only for unbiased predictions with matched variance. $\widehat L_1$ combines an intercept, covariance and a velocity-based displacement scale; the last feature adds motion information, rather than identifying an exact bias term. Nonnegative coefficients are fitted with regularization in training-environment CV replay.

No-request errors grow with information age in continuously qualified two-second windows. At illustrative tolerances 1.7163, 3.4326 and 6.8653, the largest initial sequence of checkpoints with at least 95\% empirical marginal coverage lasts 0.1/0.2/0.4 seconds on validation and 0.1/0.3/0.5 seconds on reused test. These are empirical lead-wise acceptable prefixes, not joint-path guarantees. Motion features use returned history only; undisclosed semantic-stage labels are excluded. Appendix~\ref{app:common} describes task and operation-interval heterogeneity.
\subsection{Finite-Horizon Planning under Budget and Delay}
The working decision state collects the posterior, information age, remaining budget, in-transit status and remaining time:
@@3@@
$\eta_k$ records a pending request and its arrival time; $B_\ell$ is the most recently returned quality flag. This summarizes available observations and resources\cite{pomdp}. Future unreturned measurements are replaced in planning by zero-mean innovations and their second moments, giving deterministic summary transition $\widetilde{\mathcal T}_k$. With no budget, an in-transit request, or the final checkpoint, only waiting is allowed. The recursion is
@@4@@
Set $U_{N+1}=0$. Both actions share the current scoring loss, which cancels from their value difference. The main setting has $\lambda_{\rm int}=0$, with ties resolved by waiting. Actual arrivals update the filter using their innovations and trigger replanning. Backward induction is optimal for this deterministic surrogate tree, not the original stochastic observation problem. Eighteen independent enumeration cases reproduce its minimum cost.
\subsection{Paired Replay for Action-Value Correction}
High forecast risk need not justify an immediate request: arrival can miss the useful correction period or consume a later opportunity. We therefore compare
$G_k^0=Q_k^0(s,\mathrm{Wait})-Q_k^0(s,\mathrm{Request})$.
Any request fee appears exactly once in its action branch; no separate information reward is added. With $\lambda_{\rm int}=0$, force each first action from the same legal state and follow a fixed empirical-risk DP rule $\pi_0$ thereafter, replanning separately from each branch's returned information. Define
@@5@@
Remaining replay costs are normalized by the full window's number of scored checkpoints. Requests change information arrival, not the underlying recorded motion, enabling paired comparison on one trajectory. Nested environment CV on 12 training environments generates 45,090 labels. Future references calculate offline targets only.

Ridge, additive splines and small trees use online covariance, velocity, age and resource features. Fitting the action gap aligns learning with the ranking of request and wait\cite{mandi}. A proposed flip is accepted only in the training support domain and when
$|\widehat G_k|>\kappa\rho\hat\sigma_g$, where $\hat\sigma_g$ is the prediction disagreement of leave-one-environment-out correction models. Otherwise retain the original empirical-risk DP action. Support restrictions limit extrapolation; disagreement discourages flips that depend strongly on the training environment. Full-window replay evaluates the resulting policy, because locally improved action labels do not guarantee better trajectories.
\subsection{Parameter Selection and Resource-Condition Fallback}
\subsubsection{Equal-Budget Parameter Search}
Outer training-environment CV minimizes full-window MSE over correction strength, gating and lookahead. Grid search, random search\cite{randomsearch} and fixed-kernel GP-EI Bayesian optimization\cite{bo} each use three seeds and 12 candidate evaluations, sharing the first four points for each seed. Median terminal MSE is 2.13653, 2.14738 and 2.13446, respectively. BO improves on the grid by only 0.097\%, below the 1\% adoption threshold; online planning retains fixed parameters.
\subsubsection{Gating and Equivalent Lookahead}
Within 1\% of the minimum training MSE, prefer smaller correction strength, yielding additive splines with $\rho=0.6704$, $\kappa=0.5124$. At most nine decision steps remain. The selected lookahead ratio $r=0.9083682$ satisfies $\lceil rm\rceil=m$, so the deployed planner uses the equivalent full horizon. A separate 55-point full-horizon grid attains MSE 2.13174; the frozen setting is only 0.73\% higher. Search trajectories and the discrete parameter grid appear in Appendix~\ref{app:q2extras}.
\subsubsection{Separate Resource Selection from Action Gating}
Enable correction for a resource condition only if training-CV MSE improves by at least 1\% over the base and improves in at least two of three folds. Only the main condition passes among seven evaluated settings. Other settings, and new combinations within the implementation range, use covariance DP. This resource-level switch differs from the per-action support gate: the former handles resource transfer; the latter controls local extrapolation after correction is enabled.
\subsection{Policy Performance, Mechanism and Reliability}
\begin{table}[htbp]\centering\small\setlength{\tabcolsep}{5pt}
\caption{Main-setting normalized reference errors. The test column is a frozen-policy re-evaluation.}\label{tab:q2main}
\begin{tabular}{lrrrrr}\toprule
&\multicolumn{2}{c}{Validation}&\multicolumn{2}{c}{Reused test}&\\
\cmidrule(lr){2-3}\cmidrule(lr){4-5}
Policy & MSE & MDE & MSE & MDE & Requests\\\midrule
Periodic & 5.3457 & 1.5859 & 2.6079 & 1.1470 & 2.0\\
Covariance DP & 5.6150 & 1.5498 & 2.3563 & 1.0868 & 2.0\\
Empirical-risk DP & 5.1179 & 1.4863 & 2.5383 & 1.1197 & 2.0\\
Distance-loss DP & 4.5149 & 1.4791 & 2.5394 & 1.1199 & 2.0\\
\rowcolor{selectedrow}\textbf{Action-gap correction} & 4.3552 & 1.4514 & 2.3670 & 1.0939 & 2.0\\
One policy iteration & 4.3536 & 1.4509 & 2.3415 & 1.0900 & 2.0\\
\bottomrule\end{tabular}\end{table}
All active main-setting policies request twice per window, so differences arise from timing. Against empirical-risk DP, correction reduces MSE by 14.90\% on validation and 6.75\% on reused test. Against covariance DP it improves validation by 22.44\%, but is 0.45\% worse on reused test. Distance-loss DP improves validation yet reaches test MSE 2.5394. One additional policy iteration improves training MSE by only 0.10\%; the single correction is retained. Paired intervals based on four environments are wide, including zero on validation. MSE and MDE expose sensitivity to environment and error measure.
\begin{figure}[htbp]\centering\includegraphics[width=\linewidth]{figures/05_observation_results.pdf}
\caption{Controlled policy evidence: matched-budget errors, environment-specific gains, resource transfer and coverage--size tradeoff. Training selection and held-out performance are shown separately.}\label{fig:q2results}\end{figure}
High-impact labels have $|G^{\rm replay}|$ exceeding 1\% of training no-request MSE; near-zero labels are analyzed separately. Reused-test sign accuracy increases from 81.03\% to 82.96\%, yet validation single-step paired loss rises slightly while full-window MSE falls. Local action labels and executed state distributions differ. Always enabling correction degrades training MSE versus covariance DP by about 5.1\%, 9.2\%, 11.4\% and 5.9\% under short windows, long windows, one request and zero delay. Resource switching avoids these observed training failures, while within-main-setting environment variation remains. Figure~\ref{fig:q2policy} shows the observed budget/delay conditions and a representative timing trace.
\begin{figure}[htbp]\centering\includegraphics[width=\linewidth]{figures/06_resource_policy.pdf}
\caption{Resource-dependent policy and timing. Only evaluated combinations are colored; cell percentages are training-CV gains. The trace is the first validation window in identifier order with a legal supported action flip, selected without using error gains. At 0.2 seconds, correction changes the request benefit from 0.2621 to $-0.1200$, replacing request with wait.}\label{fig:q2policy}\end{figure}
For error--cost tradeoffs, take tolerances 0.25/0.5/1 times the training no-request RMS. Among five request-fee candidates, minimize mean requests subject to at most 5\% training exceedance. No candidate satisfies the strict tolerance. Validation exceedance is 9.50\% at the middle tolerance; the loose tolerance reduces requests to 1.020 with 3.88\% exceedance.

After freezing the policy, recalibrate window-maximum standardized errors on four calibration environments (Appendix~\ref{app:q2math}).
\begin{table}[htbp]\centering\small
\caption{Ten-checkpoint path coverage (\%) and mean radius for the final policy.}\label{tab:q2region}
\begin{tabular}{lrrrr}\toprule
Split & Original coverage & Recalibrated & Original radius & Recalibrated\\\midrule
Validation & 76.73 & 93.65 & 4.027 & 5.975\\
Reused test & 78.64 & 96.27 & 2.539 & 3.767\\
\bottomrule\end{tabular}\end{table}
Path regions cover discrete checkpoints\cite{trajectory}. Recalibration raises validation coverage from 76.73\% to 93.65\% and reused-test coverage from 78.64\% to 96.27\%, with approximately 48.4\% larger radii.
\begin{samepage}
Natural-degradation errors use eligible recovery points only; full resource, fee, waiting and runtime results are retained in the supporting tables.\par
\end{samepage}
\subsection{Summary}
Budget/delay planning allocates request opportunities; paired replay corrects their value; resource switching and action gating limit different forms of mismatch. Tolerance experiments address request expenditure, while path recalibration expresses residual uncertainty at a size cost. Problem 3 carries forward the principle of valuing actions under available information, but uses its own duration and review model.
''')

def q3():
    put('06_problem_three.tex',r'''
\needspace{18\baselineskip}\section{Problem 3: Feedback-Adaptive Scheduling}
\subsection{Analysis and Solution Strategy}
A short disclosed prefix cannot determine realized duration. Job order also changes travel cost, equipment location and later punctuality. We model conditional duration from legal prefixes, compare feasible first actions at events, and simulate complete heuristic continuations\cite{saa,dynamic}. The objective is
@@0@@
Weights, due times and completion times are $w_i,d_i,C_i$. Policy $\pi$ uses disclosed information only; horizon, cost, releases, precedence and single-equipment occupancy are hard constraints. More scenarios reduce Monte Carlo error under a given duration model, but cannot remove distribution-shift bias. Cross-environment diagnostics show that duration shifts can change action rankings. We therefore update task-family duration shifts from completed-service feedback within each trial and use them in subsequent rolling decisions.
\subsection{Legal Information and Conditional Durations}
Let $\mathcal F_t$ contain current time, cost, equipment zone, completed/attempted jobs, public task attributes, disclosed numerical prefixes and returned service durations, including the posterior derived from them. Hidden record identities, undisclosed prefix data and unexecuted true durations are excluded.

Eligible source durations satisfy $D_i\ge1.2$, and service duration is $L_i=\alpha D_i+\beta$. Extract six principal components for each allowed prefix level and combine them with $Y_i=\log D_i$ in one shrinkage Gaussian joint model. Conditional on $X_O=x_O$,
@@1@@
Truncate at $Y_i\ge\ell=\log1.2$. The same joint model simulates all three prefix levels, maintaining information consistency. The final policy buys no extra reviews: initial predictions use the legal 0.2-second prefix and later updates use returned service feedback.
\subsection{A Structural Simplification of Reservations}
Service starts at $s_i$, completes at $s_i+L_i$, and releases the equipment at $s_i+\max(L_i,b_i)$. Execution cost includes $0.1b_i$ with $b_i\ge0.2$. For a punctuality objective, reducing reservation leaves completion unchanged, relaxes admission and cost, and releases equipment no later. If the action budget permits the extra waits needed to mimic a larger-reservation policy, those waits reproduce its later actions. Thus $b_i=0.2$ weakly dominates larger reservations within that policy class. Appendix~\ref{app:extra} supplies sufficient conditions under the 200-action limit.

S1--S3 contain 8/12/16 jobs, with horizons 100/100/125 seconds, budgets 32/34/40 and review limits 4/6/8. For zone distance $d_i^{\rm zone}$, service starts at $s_i=t+d_i^{\rm zone}+0.5$ and costs $2+0.1b_i+0.2d_i^{\rm zone}$. Admission checks the reservation interval and cumulative cost before execution. This simplification does not minimize overrun; a different penalty or reservation rule needs a new analysis. The resulting final action set is execute a feasible job, wait until the next release, or stop.
\subsection{Learning Family Distributions from Natural Feedback}
\subsubsection{Family Shifts as Parameter Uncertainty}
The official mechanism samples records independently with replacement. We preserve it and introduce $\theta_f$ to express uncertainty about the current family's duration law relative to the base model:
@@2@@
Completed tasks inform later members of the same family without assuming an extra common physical shock in the official simulator. Leave-one-training-environment-out group-mean residuals estimate prior scales after subtracting within-group noise and shrinking toward pooled variance:
@@3@@
An 81-point grid $\Theta=\{-2,-1.95,\ldots,2\}$ has initial weights
$\pi_{f,0}(\theta)\propto\exp[-\theta^2/(2\tau_f^2)]$, a finite-support discrete normal approximation. Reset it at every trial.
\subsubsection{Updating with the Minimum-Duration Constraint}
When completed task $j$ returns $L_j$, reconstruct $y_j=\log[(L_j-\beta)/\alpha]$. Let $\mathcal C_f(t)$ contain same-family tasks whose complete feedback has returned. Their truncated-normal likelihood is
@@4@@
The truncation normalizer depends on $\theta$ and cannot be dropped. Bayes' rule gives
@@5@@
Use $\widehat\theta_{f,t}=\sum_{u\in\Theta}u\pi_{f,t}(u)$ to shift the joint model's $Y$ mean, leaving covariance unchanged, then draw future duration scenarios. The prior tempers extreme updates from little feedback; accumulated data increasingly influence the posterior. Recomputing visible-history log-likelihoods avoids double-counting a task.

The update is measurable with respect to $\mathcal F_t$. Subsequent simulation and action selection remain nonanticipative when they use these quantities only. Optimal policies allowed free feedback include policies that ignore it, so optimal information value is nonnegative. Posterior-mean substitution, finite scenarios and heuristic continuation are approximations whose actual gains require experiments. Horizon-censored service has no subsequent decision and its hidden complete duration is not used for updating.
\subsection{Adaptive Action Comparison with Common Scenarios}
For candidate $a$, common scenarios simulate its first action and complete causal continuation, with normalized on-time return $r(a,\omega_m)\in[0,1]$. Start with 16 scenarios and identify the leading surviving action $a^*$. If
@@6@@
stop allocating further evaluation to $a$ and remove it; other candidates advance to 32 and then 64 scenarios. At the cap, select among survivors; break primary ties by completion, tardiness and cost. Generate 64 common paths per decision; savings arise from fewer action--scenario continuations.

The 1.5-standard-error rule is empirical, not a confidence guarantee. A separate three-look, all-action-pair Hoeffding--empirical-Bernstein rule\cite{maurer2009} is distinguished from time-uniform confidence sequences\cite{howard2021}. It often cannot certify a decision within 64 scenarios and remains a statistical control, not a guarantee for the final allocation rule. Figure~\ref{fig:q3trace} combines a returned-feedback mechanism trace with the resulting schedule changes.
\subsection{Environment Isolation and Frozen Experiments}
Training contains 16 environments and 246 source intervals. Duration diagnostics use leave-one-environment-out evaluation; affine calibration uses nested environmental folds. Isolated teacher trajectories generate 632 terminal-value labels. Feedback priors use training out-of-fold residuals only. Transfer evaluation divides training environments into two groups of eight, each fitted using the other group; every held-out group contains P/A/L source pools.

Fifty-five methods complete $3\times5\times30=24{,}750$ validation trials; 18 methods complete 3,240 transfer trials. Candidates must not reduce mean transfer performance relative to the previous method. Among those within 0.2 percentage points of the best validation score, select the smallest action--scenario evaluation count, freezing feedback-adaptive scheduling.

Ten prespecified comparisons then complete 4,500 trials on 30 new seeds. After the initial difference interval includes zero, models and parameters remain fixed; 120 further seeds and four necessary comparisons are registered before a fixed 7,200-trial precision extension. Both samples use new assignments from the existing four test environments, not unseen-environment blind tests. Difference intervals use 10,000 paired seed-block bootstrap resamples, retaining all cases and mappings within each seed\cite{bootstrap}.
\subsection{Results, Ablations and Model Selection}
Table~\ref{tab:q3main} reports weighted on-time completion (\%). Columns use different source pools and assignments, so their absolute levels are not directly comparable.
\begin{table}[htbp]\centering\small\setlength{\tabcolsep}{5pt}
\caption{Principal scheduling comparisons. Dashes denote evaluations not run.}\label{tab:q3main}
\begin{tabular}{lrrrr}\toprule
Method & Validation & Transfer & New 30 seeds & New 120 seeds\\\midrule
Previous adaptive & 87.759 & 73.819 & 83.935 & 83.565\\
Clean no-feedback ablation & 87.766 & 73.819 & 83.917 & 83.598\\
Fixed 64 scenarios & 87.690 & 73.796 & 83.829 & ---\\
Fixed 128 scenarios & 88.072 & --- & 83.525 & ---\\
Feedback + fixed 64 & 88.083 & 74.537 & 84.387 & 84.001\\
\rowcolor{selectedrow}\textbf{Feedback + adaptive} & 88.248 & 74.769 & 84.442 & 83.984\\
Affine duration calibration & 88.412 & 71.753 & 85.081 & ---\\
\bottomrule\end{tabular}\end{table}
On 120 new seeds, the final policy achieves 83.984\% versus 83.565\% previously: a 0.419-point gain with 95\% interval [0.040, 0.742]. Against the clean no-feedback ablation, the gain is 0.385 points [0.008, 0.709]. These comparisons support an average punctuality benefit from natural feedback (Figure~\ref{fig:q3results}).
\begin{figure}[htbp]\centering\includegraphics[width=\linewidth]{figures/07_feedback_results.pdf}
\caption{Feedback gains and computational tradeoffs in the fixed 120-seed extension. Intervals resample assignment-seed blocks, not new environments. Scenario-work savings and measured runtime are separate quantities.}\label{fig:q3results}\end{figure}
With identical feedback, fixed-64 scheduling attains 84.001\%, close to adaptive scheduling's 83.984\%, while the latter uses 51.5\% fewer action--scenario evaluations. Matched-order timing is 59.54/72.13/99.48 ms per trial for previous adaptive, final adaptive and feedback-fixed-64. Distribution updates add overhead: evaluation savings do not make the final policy faster than the previous one.

A terminal residual model reduces out-of-fold MSE from 0.017416 to 0.014299 without improving scheduling. Second-action optimization, CVaR mixtures and other heuristic combinations likewise fail joint selection. Affine duration calibration scores highly on the first new assignments but reduces mean transfer performance by 2.066 points and worsens nested Brier from 0.178178 to 0.195611; it is not adopted on a single-pool score.
\begin{figure}[htbp]\centering\includegraphics[width=\linewidth]{figures/08_feedback_schedule.pdf}
\caption{A fixed illustrative S3 trial: nominal mapping, first additional seed 2026112200. Returned feedback changes family beliefs and job order. The feedback and clean no-feedback policies both attain 90.625\% weighted punctuality here; this example explains mechanism, not average gain. Bands show posterior mean $\pm1$ SD, not confidence intervals.}\label{fig:q3trace}\end{figure}
\subsection{Sensitivity, Failure Modes and Scope}
Five $(\alpha,\beta)$ mappings and three cases give 15 sensitivity conditions. Further comparisons vary prior scale by 0.5/1/2, remove shrinkage, add posterior-variance noise, and change scenario budgets. Broad priors or direct responses to a few residuals can amplify anomalies. Converting all parameter uncertainty into independent duration noise can also change job rankings excessively.

In the 120-seed sample, the final policy's worst-20\% mean return is 51.351\%, versus 51.875\% previously: the lower tail does not improve. Both transfer groups have nondecreasing means, but wide intervals do not establish performance in arbitrary environments. Location shifts, a finite grid and posterior-mean substitution can miss multimodality, scale changes and within-family heterogeneity. Simulated continuations do not themselves learn counterfactual feedback, so this is approximate feedback-adaptive rolling scheduling, not a full Bayes-adaptive dynamic program. Its supported contribution is the observed tradeoff between average punctuality and scenario work on the studied pools.
''')

def discussion():
    put('07_discussion.tex',r'''
\section{Model Evaluation and Overall Conclusions}
\subsection{Contributions and Their Evidence}
The three problems progress from recognizing state, through acquiring information, to acting under uncertainty. Problem 1 combines difference-noise analysis and finite-memory diagnostics to select a position--velocity state with fixed-damping KF, while separating density from empirical coverage. Problem 2 translates loss proxies into request values under budget and delay, corrects action rankings through fixed-continuation paired replay, and limits mismatch through resource transfer tests and online gates. Problem 3 updates duration distributions with returned service feedback, improving average punctuality without additional reviews; adaptive common-scenario comparison reduces continuation work.

Theory and experiments support different claims. Exact discretization, structural observability, positive-semidefinite covariance, finite-horizon Bellman recursion and posterior measurability establish mathematical properties under stated conditions. State usefulness, correction gains and scheduling returns require environmental isolation and paired replay. Parameter searches assist comparison and do not replace independent evaluation.
\subsection{Limitations and Transferable Scope}
Eligible records remain noisy, so normalized distance is a relative score, not measured product-location accuracy. Earlier validation and test sets informed multiple research rounds; frozen re-evaluations are not new independent confirmations. Additional scheduling seeds reassign the same source pools, rather than introduce new environments.

Prediction regions can under-cover; action correction does not dominate across all resources or environments; average scheduling improvements do not imply lower-tail improvements; and fewer simulations do not necessarily reduce wall-clock time. The useful transferable object is the framework linking legal information, probability calibration, resource decisions and feedback learning, not its current parameters or score values. Physical robot deployment would require independent calibration of coordinates, product states and durations, plus tests of how control changes subsequent motion.
''')

if __name__=='__main__':front();q1();q2();q3();discussion()
