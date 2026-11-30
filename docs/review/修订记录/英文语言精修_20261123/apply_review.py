"""Apply the confirmed editorial list with the user's review corrections.

Only manuscript prose is changed. All mathematical spans, numbers, tables and
citation sequences are checked against the immutable pre-edit source snapshot.
"""
from pathlib import Path
from collections import Counter
import json, re, hashlib, difflib

HERE=Path(__file__).resolve().parent
BASE=HERE.parents[1]
P=BASE/'英文终稿'
BEFORE=HERE/'修改前/source'
ITEMS=json.loads((BASE/'语言精修审阅_待确认/审阅条目.json').read_text(encoding='utf-8'))

OVERRIDES={
 'L001': 'Using human operation records from EgoDemo, EgoPro and EgoStandard, we build a three-part modeling framework for state estimation, active observation and feedback scheduling. We evaluate the framework through baseline comparisons, ablation studies and replay experiments.',
 'L004': 'On the available datasets, the framework improves state estimation and active-observation decisions. In the studied scheduling scenarios, naturally returned service-duration feedback improves average on-time performance.',
 'L007': 'We use these human records for state inference and observation replay. The recorded operation durations and their uncertainty also inform the prescribed scheduling scenarios\\cite{problem}.',
 'L010': 'We check timestamp monotonicity, left- and right-hand channel pairing, and the correspondence of quality flags. The actual intervals between successive observations are retained in the recursive updates.',
 'L015': 'Under the stated second-moment and unbiasedness conditions, the Kalman gain minimizes the error covariance within the class of linear fusion estimators. Under a correct linear Gaussian model, the resulting filtered state estimate is also the conditional mean\\cite{kalman}.',
 'L034': 'We model conditional duration from permitted prefixes. At each event time, we compare feasible first actions by simulating complete heuristic continuations\\cite{saa,dynamic}.',
 'L037': 'For a punctuality objective, reducing the reservation leaves completion unchanged and relaxes the admission and cost constraints. It also makes the equipment available no later than under the original reservation.',
 'L038': 'We estimate prior scales from group-mean residuals obtained by leaving out one training environment at a time. We subtract the within-group noise contribution to the variance of the group means and shrink the resulting variance estimates toward the pooled variance:',
 'L041': 'A separate Hoeffding--empirical-Bernstein rule\\cite{maurer2009} uses three scheduled looks and constructs simultaneous bounds for all action pairs. This rule differs from time-uniform confidence sequences\\cite{howard2021}.',
 'L043': 'The difference interval from the first confirmation batch includes zero. We therefore keep the models and parameters fixed and register 120 further seeds and four necessary comparisons before a fixed 7,200-trial precision extension.',
 'L045': 'With matched evaluation order, mean runtime is 59.54, 72.13 and 99.48 ms per trial for the previous adaptive policy, the final adaptive policy and the feedback-fixed-64 policy, respectively.',
 'L046': 'Affine duration calibration performs well on the first batch of new assignments. However, its mean score on the environment-transfer evaluation is 2.066 percentage points below that of the previous adaptive policy, and the nested Brier score worsens from 0.178178 to 0.195611. We therefore do not adopt it based on its score on a single source pool.',
 'L047': 'On the studied source pools, natural feedback improves average on-time performance, while adaptive scenario allocation reduces the number of action--scenario evaluations.',
 'L048': 'The three problems address state estimation, information acquisition and task scheduling, in that order.',
 'L049': 'Difference-noise analysis and finite-memory diagnostics support the position--velocity state and fixed-damping KF in Problem 1. We calibrate the predictive distribution and empirical coverage separately.',
 'L051': 'Returned service durations update the task-family duration distribution in Problem 3. On the studied source pools, this feedback improves average on-time completion without additional paid reviews. Adaptive scenario allocation reduces the number of action--scenario evaluations.',
 'L052': 'The framework organizes information access, probability calibration, resource decisions and feedback learning. These modeling principles may transfer to other settings; the current parameters and score values do not establish performance there.',
 'L054': 'A request issued at checkpoint $k$ first becomes usable at $\\min\\{j>k:t_j\\ge a\\}$. Because the current checkpoint is scored before a new request is issued, even a zero-delay request can first be used at a later checkpoint.',
 'L056': 'The gate uses disagreement among leave-one-environment-out models, $\\hat\\sigma_g(s)=\\operatorname{sd}_e[g_\\phi^{(-e)}(s)]$. A proposed action flip is accepted only when the current state lies within the training support domain and satisfies $|\\widehat G|>\\kappa\\rho\\hat\\sigma_g$.',
}

TERMS={
 'legally disclosed demonstration prefixes':'disclosed demonstration prefixes',
 'legal demonstration prefixes':'permitted demonstration prefixes',
 'legal 0.2-second prefix':'disclosed 0.2-second prefix',
 'from legal prefixes':'from permitted prefixes',
 'Legal Information and Conditional Durations':'Information Access and Conditional Durations',
 'same legal state':'same admissible decision state',
 'finite legal action set':'finite admissible action set',
 'a legal supported action flip':'an admissible action flip within the training support domain',
 'legal history':'admissible history',
 'must be legal under the 200-action rule':'must be permitted under the 200-action rule',
 'Mimicking waits are officially legal':'Mimicking waits are permitted by the official rules',
 'one legal scheduling trial':'one admissible scheduling trial',
}

def math(s):return re.findall(r'(?<!\\)\$(?:\\.|[^$])*?(?<!\\)\$|\\\(.*?\\\)',s,re.S)
def nums(s):return Counter(re.findall(r'\d+(?:[.,]\d+)*',s))
def cites(s):return re.findall(r'\\(?:cite\w*|ref|eqref|autoref)\*?(?:\[[^\]]*\])?\{[^}]*\}',s)
def displays(s):
 pat=r'\\begin\{(?P<env>equation\*?|align\*?|gather\*?|multline\*?)\}.*?\\end\{(?P=env)\}|\\\[.*?\\\]'
 return [m.group(0) for m in re.finditer(pat,s,re.S)]

files=sorted(str(f.relative_to(BEFORE)).replace('\\','/') for f in BEFORE.rglob('*') if f.is_file())
old={f:(BEFORE/f).read_text(encoding='utf-8') for f in files}
new=dict(old); decisions=[]; extra=[]
for item in ITEMS:
 f=item['file'];a=item['original'];b=OVERRIDES.get(item['id'],item['revised'])
 assert new[f].count(a)==1,(item['id'],f)
 new[f]=new[f].replace(a,b,1)
 decisions.append(dict(id=item['id'],file=f,original=a,final=b,
  decision='按用户审阅修正后采用' if item['id'] in OVERRIDES else '采用原建议',
  rationale=item['reason']))

for f in files:
 if not f.endswith('.tex'):continue
 for a,b in TERMS.items():
  if a in new[f]:
   extra.append(dict(file=f,kind='信息访问术语统一',original=a,final=b,count=new[f].count(a)))
   new[f]=new[f].replace(a,b)

for d in decisions:
 for a,b in TERMS.items():d['final']=d['final'].replace(a,b)

def change(f,a,b,why):
 assert new[f].count(a)==1,(f,a)
 new[f]=new[f].replace(a,b,1)
 extra.append(dict(file=f,kind='上下文与术语复核',original=a,final=b,reason=why))

# Keep the second covariance formula as a separate mathematical sentence;
# only its prose introducer changes, not punctuation inside the formula.
change('sections/04_problem_one.tex','and the covariance of the integrated common forcing is',
       'The covariance of the integrated common forcing is',
       '前一公式已有句点，后续公式引导语另起完整数学句。')
change('sections/07_discussion.tex','State usefulness, correction gains and scheduling returns require environmental isolation and paired replay.',
       'The usefulness of the state representation, the gains from action correction and the on-time scheduling performance require environment isolation and paired replay for evaluation.',
       '与审阅中scheduling returns的指标含义一致，保留环境隔离和配对评价要求。')
change('sections/06_problem_three.tex','a 0.419-point gain','a 0.419-percentage-point gain',
       '准时率差使用百分点，数值不变。')
change('sections/06_problem_three.tex','the gain is 0.385 points [0.008, 0.709]',
       'the gain is 0.385 percentage points [0.008, 0.709]',
       '统一百分点单位，区间及对照组不变。')
change('main.tex',r'\makeatletter\setlength{\@fptop}{0pt}',
       r'\makeatletter\setlength{\@fptop}{0pt}'+'\n'+r'\clubpenalty=\@M\widowpenalty=\@M',
       '避免段首孤行或跨页孤词；正文大小、行距和页边距不变。')
change('sections/06_problem_three.tex',r'\begin{table}[htbp]\centering\small\setlength{\tabcolsep}{5pt}',
       r'\begin{table}[H]\centering\small\setlength{\tabcolsep}{5pt}',
       '固定主要调度比较表的位置，防止跨页时插入结果段中间。')
change('sections/06_problem_three.tex',r'\begin{figure}[htbp]\centering\includegraphics[width=\linewidth]{figures/07_feedback_results.pdf}',
       r'\begin{figure}[H]\centering\includegraphics[width=\linewidth]{figures/07_feedback_results.pdf}',
       '结果图置于完整结果段之后，避免图件隔开半句。')

# Confirm contextual scientific safeguards independently of token parity.
q3=new['sections/06_problem_three.tex'];q2=new['sections/05_problem_two.tex'];p3=new['sections/11_additional_proofs.tex']
anchors={
 'transfer_selection_condition':'Candidates must not reduce mean transfer performance relative to the previous method.' in q3,
 'test_is_reused':'frozen-model re-evaluation, not a new independent confirmation' in new['sections/04_problem_one.tex'],
 'same_pool_not_new_environment':'not unseen-environment blind tests' in q3,
 'empirical_1_5SE_no_confidence_guarantee':'The 1.5-standard-error rule is empirical, not a confidence guarantee.' in q3,
 'tail_not_improved':'the lower tail does not improve' in q3,
 'adaptive_not_faster_than_old':'do not make the final policy faster than the previous one' in q3,
 'moment_surrogate_not_stochastic_optimum':'not the original stochastic observation problem' in q2,
 'single_in_transit_capture_order':'Under the single-in-transit rule' in q2,
 'zero_delay_next_checkpoint':'even a zero-delay request can first be used at a later checkpoint' in new['sections/10_q2_proofs.tex'],
 'minimum_reservation_action_budget':'provided enough action budget remains' in old['sections/11_additional_proofs.tex'] and 'If enough action budget remains' in p3,
 'free_information_not_algorithm_guarantee':'does not establish nondecreasing performance for finite scenarios' in p3,
 'posterior_not_normal_conjugacy':'Truncation destroys ordinary normal conjugacy' in p3,
 'no_censored_complete_feedback':'We do not use its hidden complete duration to update the posterior.' in q3,
 'codex_assistance_retained':'OpenAI Codex assisted' in p3,
 'q1_q2_actual_interface':'directly initialize Problem 2' in new['sections/01_introduction.tex'],
 'q3_separate_duration_model':'Problem 3 builds a separate duration model' in new['sections/01_introduction.tex'],
}
assert all(anchors.values()),anchors

checks=[];diffs=[]
for f in files:
 c=dict(file=f,numerical_tokens_identical=nums(old[f])==nums(new[f]),
        inline_math_identical=math(old[f])==math(new[f]),
        display_math_identical=displays(old[f])==displays(new[f]),
        references_and_labels_identical=cites(old[f])==cites(new[f]),
        table_bodies_identical=re.findall(r'\\begin\{(?:tabular|longtable)\}.*?\\end\{(?:tabular|longtable)\}',old[f],re.S)==re.findall(r'\\begin\{(?:tabular|longtable)\}.*?\\end\{(?:tabular|longtable)\}',new[f],re.S))
 assert all(v for k,v in c.items() if k!='file'),c
 checks.append(c)
 if f.endswith('.tex'):assert not re.search(r'\blegall?y?\b',new[f],re.I),f
 if new[f]!=old[f]:diffs.extend(difflib.unified_diff(old[f].splitlines(True),new[f].splitlines(True),fromfile='before/'+f,tofile='after/'+f))

# Reruns are safe only when the live manuscript is exactly before or exactly
# the approved result; unexpected user edits are never overwritten.
for f in files:
 current=(P/f).read_text(encoding='utf-8')
 assert current in [old[f],new[f]],('Unexpected live manuscript edits',f)
for f in files:
 if old[f]!=new[f]:(P/f).write_text(new[f],encoding='utf-8')

out=dict(passed=True,adopted=len(decisions),review_overrides=len(OVERRIDES),
  unchanged_bibliography=old['references_core.bib']==new['references_core.bib'],
  contextual_safeguards=anchors,per_file=checks,
  mathematical_display_blocks=sum(len(displays(s)) for s in new.values()),
  supplementary_edits=extra,model_or_experiment_changed=False)
(HERE/'落实条目.json').write_text(json.dumps(decisions,ensure_ascii=False,indent=2),encoding='utf-8')
(HERE/'反向核对.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
(HERE/'完整源码差异.diff').write_text(''.join(diffs),encoding='utf-8')
(P/'QA/language_review_checks.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')

report=['# 英文语言修订落实记录','',
'根据用户确认，落实原67条逐句建议，并按《英文论文修改审阅意见与修订清单》修正13类重点问题、统一信息访问术语和完成6项上下文微调。',
'', '旧稿和旧Overleaf包保存在本目录“修改前”；当前英文源仍在“最终整合/英文终稿”。',
'', '先验尺度的表述对照了第三问 `register_feedback.py`：扣除项是组均值方差中的组内噪声贡献，而不是从残差样本直接减去噪声数值。文献、公式、表内数据和冻结实验均保留。',
'', '以下列出最终采用的句子；完整段落在当前论文中整合，差异见“完整源码差异.diff”。','']
for d in decisions:
 report += [f'## {d["id"]} · {d["decision"]}','',f'文件：`{d["file"]}`。','',
            '**原句**','',d['original'],'','**最终采用**','',d['final'],'']
report+=['## 补充处理','']
for e in extra:report += [f'- `{e["file"]}`：{e["original"]} → {e["final"]}。']
report+=['','## 核对结果','',
'所有文件的数字词元、行内数学、独立公式、引用/交叉引用次序及表格内容一致；参考文献原文件未变。模型选择的迁移约束、既有测试/同源池限制、尾部与耗时限制、动作预算条件和Codex辅助披露均保留。']
(HERE/'语言修订落实说明.md').write_text('\n'.join(report)+'\n',encoding='utf-8')
print(json.dumps(dict(passed=True,adopted=len(decisions),overrides=len(OVERRIDES),display_math_blocks=out['mathematical_display_blocks'],extra_edits=len(extra)),ensure_ascii=False))
