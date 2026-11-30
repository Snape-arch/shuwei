from write_translation import put,P

def main():
    put('09_q1_proofs.tex',r'''
\section{Exact Discretization of the Damped State Equation}\label{app:discretization}
Derive one axis first, then extend by $I_3$ for independent equal-intensity axes. Applying an integrating factor to $\mathrm dv=-\gamma v\,\mathrm dt+\sqrt q\,\mathrm dW$ and integrating $\mathrm dp=v\,\mathrm dt$ gives
@@0@@
The stochastic integrals have zero mean. With
$g(u)=((1-e^{-\gamma u})/\gamma,e^{-\gamma u})^\top$, It\^o isometry and its cross-covariance identity yield
@@1@@
These are the entries of~\eqref{eq:Q}, including the common-forcing position--velocity covariance. For any vector $y$,
$y^\top Q(h)y=q\int_0^h(y^\top g(u))^2\,\mathrm du\ge0$,
so $Q$ is positive semidefinite. For finite $h$, $g(u)\to(u,1)^\top$ as $\gamma\to0$. The integral limit gives the constant-velocity covariance entries $h^3/3,h^2/2,h$. This establishes exactness relative to the assumed SDE, not that real movements follow it exactly.

\section{Linear Observation Fusion and Difference Noise}\label{app:kf}
When prediction errors and observation noise are uncorrelated, the covariance of the linear update
$\hat x=\hat x^-+K(z-H_{\mathrm{obs}}\hat x^-)$ has Joseph form. Let
$S=H_{\mathrm{obs}}P^-H_{\mathrm{obs}}^\top+R\succ0$ and
$K_*=P^-H_{\mathrm{obs}}^\top S^{-1}$. Completing the square gives
@@2@@
The last term is positive semidefinite. Thus $K_*$ minimizes error covariance and its trace in this unbiased linear fusion class. With a correct Gaussian model, the linear mean is the conditional mean. Model or parameter mismatch can defeat empirical optimality.

For the two-frame illustration, suppose the true position is locally constant-velocity and independent per-axis noise has variance $r$. Holding the latest observation has MSE $h^2\|v\|^2+3r$. Two-frame extrapolation has noise
$(1+h/\Delta)\varepsilon_t-(h/\Delta)\varepsilon_{t-\Delta}$,
and MSE $3r\{(1+h/\Delta)^2+(h/\Delta)^2\}$. The first method incurs motion bias; the second amplifies noise. Neither dominates unconditionally. This illustration motivates noisy-state estimation; it is not the complete risk of the implemented local regression or KF.

\section{Student Scatter, Density Temperature and Empirical Regions}\label{app:student}
\subsection{Scatter and Covariance}
For independent $G\sim N(0,\Sigma)$ and $U\sim\chi^2_\nu$, let $Z=\mu+G/\sqrt{U/\nu}$. Then $Z$ has multivariate $t_\nu(\mu,\Sigma)$ distribution. Its Gamma representation gives
$\mathbb E(U^{-1})=\Gamma(\nu/2-1)/(2\Gamma(\nu/2))=1/(\nu-2)$ for $\nu>2$. Hence
@@3@@
For $\nu=4$, covariance is $2\Sigma$, or $2T_{d,h}V_{t,h}$ here. This identity does not establish empirical reference coverage.
\subsection{Fitting a Single-Group Temperature}\label{app:temperature}
Fix $\mu_i,V_i\succ0$, define $D_i=(y_i-\mu_i)^\top V_i^{-1}(y_i-\mu_i)$, and use nonnegative weights summing to one. Up to temperature-independent terms, Gaussian NLL for covariance $\kappa V_i$ is
@@4@@
If $m>0$, setting $\eta=\log\kappa$ gives $L_G''(\eta)=m e^{-\eta}/2>0$. The unique unrestricted solution is $\kappa_*=m/3$, clipped to $[0.05,100]$ when constrained. If $m=0$, select the lower bound. For Student4 scatter $TV_i$,
@@5@@
A positive weighted residual gives positive second derivative, so there is at most one interior root; if no root lies in the feasible interval, select the appropriate boundary. This is the pre-shrinkage single-group solution. The implementation additionally shrinks source log-temperatures toward the pooled value at that lead, so the resulting source temperatures are not independent exact NLL minimizers.
\subsection{Empirical and Theoretical Probability Regions}
For a three-dimensional $t_\nu$, the theoretical $\tau$ threshold relative to actual covariance is $3(\nu-2)F_{3,\nu}^{-1}(\tau)/\nu$. We instead use empirical calibration threshold $c_{\tau,d,h}$. Ellipsoid volume is $\tfrac{4\pi}{3}c^{3/2}\det(C_0)^{1/2}$; its equal-volume ball radius is $\sqrt c\det(C_0)^{1/6}$. Multiplying the path threshold by $k_{\mathrm{path}}$ multiplies radius by $\sqrt{k_{\mathrm{path}}}$. The joint-coverage bound requires no independence between checkpoints.

\section{Validity of a Conditional-Covariance Candidate}
For candidate P3, let $U=vv^\top/(\|v\|^2+v_0^2)$,
$A=a_\perp I+(a_\parallel-a_\perp)U$, and $C=A C_0 A^\top+\epsilon I$, with positive scales and $\epsilon$. The eigenvalues of $U$ are $0,0,\rho$, $0\le\rho<1$. The longitudinal eigenvalue of $A$ is $(1-\rho)a_\perp+\rho a_\parallel>0$; transverse eigenvalues are $a_\perp>0$. For $C_0\succeq0$ and nonzero $y$,
$y^\top Cy=(A^\top y)^\top C_0(A^\top y)+\epsilon\|y\|^2>0$.
Matrix validity does not imply transfer benefit; P3 fails the main acceptance criteria.
''')
    put('10_q2_proofs.tex',r'''
\FloatBarrier
\section{Derivations for Observation Planning}\label{app:q2math}
We derive future-reference variance, capture-time updates, moment planning and action-gap correction. State transitions follow Appendix~\ref{app:discretization}.
\subsection{Variance of a Future Recorded Reference}
Let $E_h=e^{-\gamma h}$, $a_h=(1-E_h)/\gamma$, and let a single-axis posterior be
$P_\ell=\left[\begin{smallmatrix}P_{pp}&P_{pv}\\P_{pv}&P_{vv}\end{smallmatrix}\right]$.
From $p_{\ell+h}=p_\ell+a_hv_\ell+w_p$ and independent future forcing,
@@0@@
If $z_{\ell+h}=p_{\ell+h}+\varepsilon_{\ell+h}$ has independent observation-noise variance $r_d$,
@@1@@
This is the filter's working variance. Student4 scatter, density covariance and empirical-region shape are respectively $T_{d,h}V_{t,h}$, $2T_{d,h}V_{t,h}$ and $2V_{t,h}$, serving different evaluations.
\subsection{Processing a Delayed Observation at Capture Time}
The latest returned observation was captured at $\ell$. A new coordinate is captured at $c$ and returned at $a=c+\delta_{\rm obs}$, with no intervening update. Propagate to $c$ and update using $z_c$:
@@2@@
The Joseph covariance and propagation to current scoring time $t$ are
@@3@@
These operations are identical to sequential filtering in capture order over returned measurements. Arrival determines when the update is permitted, but the observation equation remains indexed by $c$. The single-in-transit constraint keeps successive capture times ordered. A request issued at checkpoint $k$ is first usable at $\min\{j>k:t_j\ge a\}$; even zero delay obeys scoring before the new request.
\subsection{Covariance, Motion Information and Squared Loss}
For fixed $F,Q,H,R$ and observation times,
@@4@@
Coordinates do not appear on the right. Induction therefore gives identical covariance trajectories for identical initial covariances and observation schedules, despite different motions. For any conditional error $e$ with finite second moment, write $\mu_e=\mathbb E[e\mid\mathcal I]$:
@@5@@
The cross term vanishes because $\mathbb E[e-\mu_e\mid\mathcal I]=0$. Thus $3v^{\rm ref}$ gives unbiased, variance-matched risk; additional information is needed for conditional bias. The damped mean displacement $a_\omega\hat v_\ell$ motivates its squared norm as a training feature, with fitted nonnegative coefficients.
\subsection{Moment Transitions for Unseen Future Observations}
The working model uses $\widetilde{\mathbb E}\nu_c=0$ and
$\widetilde{\mathbb E}\nu_c\nu_c^\top=S_c$. For the velocity gain block $K_{v,c}$,
@@6@@
With independent identical axes, the increment is $3(P_{pv,c}^-)^2/S_c$. Between updates, the velocity squared moment decays by $e^{-2\gamma h}$. Covariance, this moment, budget and pending-request status define deterministic planning transition $\widetilde{\mathcal T}_k$. Future observation branches are compressed to moments; actual returned innovations reset the filter's state estimates.
\subsection{Finite-Horizon Recursion and Action Differences}
Let $U_k$ be the minimum remaining surrogate cost from checkpoint $k$, with $U_{N+1}=0$. Scoring precedes action, so
@@7@@
\textbf{Backward-induction argument.} Only waiting is allowed at the final checkpoint, giving its scoring loss. If $U_{k+1}$ is minimal for every successor, the bracketed cost is minimal conditional on each current action. Minimizing over the finite legal action set gives $U_k$. Induction from $N$ solves the deterministic surrogate tree. Future-innovation moment compression distinguishes it from the original stochastic decision problem.

Both actions share current loss, leaving request benefit
@@8@@
If arrival is after the window, removing the request leaves all within-window information unchanged, avoids nonnegative cost and preserves budget. Waiting is therefore weakly preferable. When costs are zero and values tie, choose waiting.
\subsection{Paired Action Gaps and Wrong-Action Loss}
Fix continuation rule $\pi_0$ in the main $\lambda_{\rm int}=0$ setting. Force waiting or requesting from the same legal state, then follow $\pi_0$ using each branch's returned history. The common recorded motion yields $G^{\rm replay}=C_W^{\pi_0}-C_R^{\pi_0}$, whose conditional expectation is $G^{\pi_0}$. The correction target is $G^{\rm replay}-G^0$.

Center each of nine online features by its training median and divide by the larger of its IQR and 0.1, giving $\zeta_j$. Feature-wise training quartiles $\xi_{jm}$ form piecewise-linear bases
@@9@@
Let $S_{\rm fit}$ be training no-request MSE. Normalize residuals by $S_{\rm fit}$ and clip to training 1\%/99\% quantiles, giving $\tilde r_i$. Weights balance resource condition, history policy, environment, record, hand, window and sampled time, and sum to one. With design matrix $\Psi$ and $W=\operatorname{diag}(w_i)$,
@@10@@
Here $\Lambda=\operatorname{diag}(0.01,1,\ldots,1)$. Differentiation gives the closed form. Positive-definite $\Lambda$ makes the Hessian positive definite, so the solution is unique. Scale back by $g_\phi(s)=S_{\rm fit}\hat\phi^\top\psi(s)$.

Let $u^*=\mathbf1\{G^{\pi_0}>0\}$ and $\hat u=\mathbf1\{\widehat G>0\}$. With the same continuation,
@@11@@
\textbf{Proof.} Matching actions give zero left-hand side. If $G^{\pi_0}>0$ and $\widehat G\le0$, then $|G^{\pi_0}|\le G^{\pi_0}-\widehat G$. If $G^{\pi_0}\le0$ and $\widehat G>0$, then $|G^{\pi_0}|\le\widehat G-G^{\pi_0}$. These cover all wrong-action cases.

This supports directly learning action differences, not a global improvement theorem for the final replanning policy. Its complete-window behavior is evaluated by replay. The gate uses environment-omission disagreement $\hat\sigma_g(s)=\operatorname{sd}_e[g_\phi^{(-e)}(s)]$; proposed flips require support and $|\widehat G|>\kappa\rho\hat\sigma_g$. This measures environmental fit agreement, not a strict confidence interval.
\subsection{Empirical Path Regions}
With base radius $r_{ik}^{(0)}=\sqrt{2c_{.95,d,h}v_{ik}^{\rm ref}}$, define
@@12@@
Quantiles balance environment, record, hand and window. By the maximum's definition, $m_i\le c$ is equivalent to all scored checkpoints lying within the expanded regions. For coverage events $A_k$, inclusion $\cap_kA_k\subseteq A_j$ and the union bound imply
@@13@@
Path calibration is therefore separate from marginal calibration. Four calibration environments set the multiplier; held-out replay reports actual coverage and radius at discrete checkpoints.
\subsection{Search Criterion and Equivalent Lookahead}
The outer objective $f(\theta)$ is full-window training-CV MSE. Let the GP posterior be $F_\theta\sim N(\mu_\theta,\sigma_\theta^2)$, current minimum $f_*$, and $a=f_*-\xi$. For positive $\sigma_\theta$, substitute $y=(f-\mu_\theta)/\sigma_\theta$:
@@14@@
The last step uses $\int_{-\infty}^z y\varphi(y)\,\mathrm dy=-\varphi(z)$. For zero posterior SD, use $(a-\mu_\theta)_+$. Search uses a fixed Mat\'ern-$5/2$ kernel, unit-cube length scale 0.35, diagonal GP noise $10^{-6}$ and $\xi=0.005$. Each step maximizes EI over 512 random proposals; search methods share logical candidate-evaluation budgets.

At most nine steps remain. For $8/9<r\le1$,
@@15@@
because $(m-1)/m\le8/9$. The selected $r=0.9083682$ is therefore equivalent to a full horizon. The separate grid uses $\rho\in\{0,0.1,\ldots,1\}$ and $\kappa\in\{0,0.25,0.5,0.75,1\}$: 55 points, minimum MSE 2.13174, and a 0.73\% gap for the frozen setting. This diagnostic is not pooled with the 12-candidate search comparison.
''')
    put('12_search_and_details.tex',r'''
\FloatBarrier\section{Search and Parameter Diagnostics}\label{app:q2extras}
Grid, random and GP-EI search each use three seeds and 12 logical candidate evaluations, sharing the first four candidates. Terminal MSE medians are 2.136534, 2.147376 and 2.134465. BO's 0.0969\% gain over grid falls below the 1\% adoption threshold. A separate full-horizon 55-point strength/gate grid reaches 2.131743, versus 2.147376 at the frozen parameters, a 0.7333\% gap. These evaluation budgets remain separate.
\begin{figure}[htbp]\centering\includegraphics[width=\linewidth]{figures/09_search_diagnostics.pdf}
\caption{Actual search records and the discrete parameter grid. Shading is the three-seed minimum--maximum range; the star marks the frozen setting. No interpolated surface is treated as an evaluated outcome.}\end{figure}
\input{tables/parameters}
\input{tables/sensitivity}
\FloatBarrier
''')
    put('13_common_evidence.tex',r'''
\FloatBarrier\section{Duration Error, Natural Degradation and Common Metrics}\label{app:common}
Duration error is independently evaluated on 62 intervals from four reused test environments. Table~\ref{tab:duration} uses source seconds, not mapped scenario service times; coverage refers to nominal 90\% duration intervals. Scheduling completion is not substituted for duration-model error.
\begin{table}[htbp]\centering\small
\caption{Independent held-out source-duration errors.}\label{tab:duration}
\begin{tabular}{lrrrrrr}\toprule Model & Prefix (s) & MAE & RMSE & CRPS & Coverage (\%) & Width (s)\\\midrule
Family prior & 0.2 & 6.841 & 10.711 & 3.740 & 95.83 & 27.259\\
Family prior & 0.6 & 6.841 & 10.711 & 3.740 & 95.83 & 27.259\\
Family prior & 1.0 & 6.841 & 10.711 & 3.740 & 95.83 & 27.259\\
Joint prefix model & 0.2 & 7.065 & 10.847 & 3.834 & 95.83 & 27.528\\
Joint prefix model & 0.6 & 7.123 & 10.918 & 3.885 & 94.64 & 27.346\\
Joint prefix model & 1.0 & 7.252 & 11.085 & 3.960 & 94.64 & 27.581\\
\bottomrule\end{tabular}\end{table}
These are existing evaluations of the frozen base model; the joint prefix model does not outperform the family prior here. Feedback's scheduling benefit is tested on new assignments separately, rather than interpreted as an unseen-environment duration gain.

Task names and original semantic intervals are descriptive offline groups, never online inputs. At 0.5-second validation lead, normalized MDE is 4.3074 for Bottled Water Placement and 2.5582 for Adjust Shelf Labels. Both groups contain only one environment, confounding task and environment. Semantic groups ``place mineral water on the shelf and organize it'' and ``continue taking mineral-water bottles out of a plastic bag and placing them on the table'' have MDE 1.6348 and 5.5266. These expose heterogeneity, not a common stage taxonomy or grounds for held-out-model reselection.

There are 1,000 low-quality hand observations. Split them into contiguous single-hand flagged runs; a run's recorded span is last minus first flagged timestamp, zero for a singleton, not the true occlusion duration. EgoDemo/Pro/Standard have 26/85/75 runs and 159/440/401 flagged observations, with median spans 0.1333/0.0667/0.0667 seconds. Full split-specific counts and quantiles are retained. Natural-degradation coordinate errors use eligible recovery points only, not unreferenced hidden positions.

For common scheduling, 343 of the 349 indexed source intervals satisfy the minimum 1.2-second eligibility condition; the remaining six stay indexed but are not sampled. A work unit is an annotation interval, not a product count. Jobs are sorted by ID and draw independently with replacement from source-family rows in official index order, using Python \texttt{random.Random(seed).choice}. Seeds and hidden source identities are not policy inputs. Public validation seeds are 2026111700--2026111729. Additional locally fixed seeds are not organizer-issued final-test seeds.

The five duration mappings are nominal $(1,0.5)$, changes of $\alpha$ to 0.75/1.5 with $\beta=0.5$, and changes of $\beta$ to 0/1 with $\alpha=1$. They are not a factorial design. Paid reviews occupy one scenario second and cost one unit, exposing cumulative source prefixes 0.6 then 1.0 seconds; waiting alone does not reveal additional samples.

Table~\ref{tab:common} reports nominal official-validation means. Full 55-method, five-mapping trial records retain all common metrics. Unfinished tasks remain in denominators and use $C_i=H_{\rm sc}$ for tardiness; overrun is observed only until termination. Reviews, idle time, censoring, invalid commands and equipment occupancy are not omitted.
\begin{table}[htbp]\centering\small
\caption{Final-policy means on the 30 official validation seeds, nominal mapping.}\label{tab:common}
\begin{tabular}{lrrrrrr}\toprule Case & Completed (\%) & On-time (\%) & Tardiness & Cost & End (s) & Overrun (s)\\\midrule
S1 & 100.00 & 98.33 & 4.27 & 18.18 & 70.89 & 54.97\\
S2 & 94.58 & 88.61 & 118.20 & 25.43 & 97.50 & 78.12\\
S3 & 91.56 & 83.85 & 195.54 & 32.36 & 122.68 & 98.12\\
\bottomrule\end{tabular}\end{table}
All three means have zero paid reviews and reserved idle time. Trial records retain censoring, cost components and occupancy. Although punctuality is the primary objective, nominal mean on-time rate also exceeds 0.50 in each case; this is not a guarantee for new environments.
''')
    put('11_additional_proofs.tex',r'''
\section{Observability, Covariance and Action-Budget Conditions}\label{app:extra}
\subsection{Structural Observability from Position}
For fixed $h>0$ and $\gamma>0$, $a_h=(1-e^{-\gamma h})/\gamma>0$. The first two blocks of the observability matrix are
@@0@@
Subtracting the first block row leaves diagonal blocks $I_3$ and $a_hI_3$, giving rank six. This is structural observability, not a velocity-accuracy guarantee: short intervals can be ill-conditioned and missing or anomalous measurements affect estimation. Position directions have unit eigenvalues, so velocity damping does not establish full-state open-loop asymptotic stability.

If $P\succeq0,Q\succeq0,R\succ0$, prediction and Joseph update are sums of positive-semidefinite congruences and remain positive semidefinite, independently of Gaussian empirical errors. Irregular sampling and missingness do not justify a blanket time-invariant Riccati convergence claim.
\subsection{Minimum Reservations and the 200-Action Limit}
\textbf{Proposition.} For fixed realized task durations, reducing each reservation to 0.2 seconds can nonanticipatively mimic a feasible policy with unchanged on-time completion and no greater cost, provided enough action budget remains for waits until the original equipment-availability times.

\textbf{Proof.} Completion $s_i+L_i$ is unchanged. Availability $s_i+\max(L_i,b_i)$ is no later, while admission $s_i+b_i\le H_{\rm sc}$ and cost are relaxed. If free early, wait until the original availability time, using only returned information and ignoring any newly disclosed extra prefixes. Induction preserves subsequent original decision times, equipment zones and feasible completions; executing the same tasks costs no more. These additional waits must be legal under the 200-action rule.

Our event-driven class explicitly waits until future releases at most $n$ times, executes each job at most once, and reviews it at most twice. Mimicking larger reservations adds at most one wait per executed job. Including stop, at most $5n+1\le81$ commands suffice for $n\le16$. Thus the cap does not prevent this construction. The argument excludes arbitrary policies that split waiting and exhaust 200 commands. Mimicking waits are officially legal but need not be candidates of the particular rolling heuristic; feasible-policy existence does not prove that every earlier heuristic rescheduling improves realized reward.
\subsection{Finite-Grid Posterior and Nonanticipation}
Prior grid weights are positive. For finite $\theta$, positive $\sigma_j$ and eligible returned feedback, the truncated-normal likelihood is positive, and its finite product sums can be normalized. Log-domain evaluation avoids underflow. Fixed priors, conditional parameters from disclosed prefixes and already-returned complete feedback make multiplication, summation and normalization measurable functions of legal history. Resetting at each trial prevents learning from other validation/test trials' truths.

Posterior-mean substitution changes only the joint model's log-duration mean, preserving covariance. It is not full posterior integration of a shared parameter. Truncation destroys ordinary normal conjugacy; grid computation does not use an untruncated closed-form update or imply that every observation reduces posterior variance.
\subsection{Free Information and Algorithmic Benefits}
Bayes-optimal feasible policies allowed free feedback include every policy that ignores it, so optimal expected return cannot decrease. This does not establish nondecreasing performance for finite scenarios, mean substitution or heuristic continuation; frozen experiments test the actual algorithm. Paid, time-consuming reviews require accounting for opportunity cost and do not inherit an unconditional free-information conclusion.

\section{Statistical Comparisons and Additional Scheduling Results}\label{app:q3stats}
Candidate actions share independent simulation scenarios. When at least two actions compete, let return difference $D_m\in[-1,1]$, candidate count $A\ge2$, scheduled sample sizes 16/32/64, $K=3A(A-1)/2$, and failure probability $\alpha_0=0.05$. The statistical control uses
@@1@@
A union bound covers pairs, scheduled looks, tails and choice of bounds within one decision\cite{maurer2009}. If the scenario cap cannot certify near-optimality, report budget termination rather than certification. The final empirical 1.5SE rule does not inherit this guarantee. A finite scheduled-look bound is not a time-uniform confidence sequence\cite{howard2021} and does not control unknown-environment model error.

For a fixed state, finite candidate set and fixed continuation, independent scenarios with returns in $[0,1]$ give the fixed-$M$ SAA bound
@@2@@
This combines per-action Hoeffding bounds and requires no independence between actions within a scenario. If all empirical values are within $\epsilon$, the chosen candidate is within $2\epsilon$ of the best true candidate: $Q(a^*)-Q(\hat a)\le[Q(a^*)-\widehat Q(a^*)]+[\widehat Q(\hat a)-Q(\hat a)]$. The bound addresses finite-candidate estimation under the assumed simulator, not globally optimal continuation or unknown environments; empirical adaptive elimination cannot directly use this fixed-$M$ result.
\begin{figure}[htbp]\centering\includegraphics[width=.95\linewidth]{figures/10_mapping_sensitivity.pdf}
\caption{Final versus previous adaptive scheduling across the five official mappings and three cases; values are paired percentage-point gains.}\end{figure}

\FloatBarrier\section{Software, Reproducibility and Assistance}\label{app:software}
Implementation uses Python, NumPy, SciPy, pandas and scikit-learn, with C/C++ kernels for state recursion and scenario continuation. Matplotlib generates editable vector PDF/SVG figures; the official LaTeX class and XeLaTeX generate this report. Supporting material includes authored source, frozen configurations, principal results, event-log indexes and environment details; complete research records are archived separately. Data can be regenerated from the official raw archives. Evaluation tables containing future targets are not policy inputs.

After installing the pinned Python dependencies, check the three causal interfaces and one legal scheduling trial from the supporting archive's research directory:
\begin{verbatim}
python -X utf8 smoke_interfaces.py
\end{verbatim}
In the paper project, rebuild the figures from bundled frozen tables and compile the PDF with:
\begin{verbatim}
python scripts/make_figures.py
python scripts/build_english.py
\end{verbatim}
These interface checks are not full retraining. Record-level replay requires the official raw archives and regenerated caches described in the supporting reproduction guide.

OpenAI Codex assisted discussion organization, implementation and execution, numerical and information-access checks, figure generation, English translation and typesetting. Use records are retained; reproducible programs and frozen results determine model facts and numerical claims.
''')
    tables={
      'mean_models.tex':r'''\begin{table}[htbp]\centering\small
\caption{Equal-budget state and mean comparisons. Lower J is better; reused-test values are exploratory.}\label{tab:means}
\begin{tabular}{lrrr}\toprule Model & Environment CV J & Validation J & Reused-test J\\\midrule
Random walk (3D) & 3.0815 & 3.9223 & 3.6778\\
Constant velocity (6D) & 3.2376 & 5.0147 & 3.4182\\
Constant acceleration (9D) & 10.9388 & 17.1837 & 10.8259\\
\rowcolor{selectedrow}\textbf{Fixed damping (6D)} & 2.4793 & 3.3040 & 2.8655\\
Conditional damping & 2.3684 & 3.3238 & 2.6033\\
AR2 & 2.5042 & 3.4195 & 2.6783\\
\bottomrule\end{tabular}\end{table}''',
      'parameters.tex':r'''\begin{table}[htbp]\centering\small
\caption{Final motion parameters and conditional descriptive 95\% intervals. Counts are source-specific fitting environments; the r column is scaled by $10^{-4}$.}\label{tab:parameters}
\begin{tabular}{lrr}\toprule Source (environments) & q: estimate [interval] & $r/10^{-4}$: estimate [interval]\\\midrule
EgoDemo (9) & 140.41 [98.91, 185.28] & 3.300 [0.935, 6.421]\\
EgoPro (2) & 570.52 [134.85, 993.35] & 15.168 [0.104, 30.682]\\
EgoStandard (4) & 75.45 [55.88, 87.66] & 1.395 [0.342, 2.461]\\
\bottomrule\end{tabular}\end{table}''',
      'sensitivity.tex':r'''\begin{table}[htbp]\centering\small
\caption{Local frozen-model perturbations: relative J change; negative values improve error.}\label{tab:sensitivity}
\begin{tabular}{lrr}\toprule Perturbation & Out-of-fold J change & Validation J change\\\midrule
$\gamma=3$ & -1.579\% & +0.594\%\\
$\gamma=5$ & +2.067\% & +0.781\%\\
$Q\times0.5$ & +0.356\% & +0.484\%\\
$Q\times2$ & -0.223\% & -0.321\%\\
$R\times0.5$ & -0.223\% & -0.321\%\\
$R\times2$ & +0.356\% & +0.484\%\\
\bottomrule\end{tabular}\end{table}'''}
    for name,text in tables.items():(P/'tables'/name).write_text(text+'\n',encoding='utf-8')
if __name__=='__main__':main()
