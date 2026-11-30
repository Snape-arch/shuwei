from pathlib import Path
import shutil,json,hashlib,re
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'最终整合';PAPER=OUT/'论文'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    old=ROOT/'论文写作准备/第一二问_中文定稿_v3'
    for d in ['figures','tables']:
        shutil.copytree(old/d,PAPER/d,dirs_exist_ok=True)
    shutil.copy2(old/'swmcmthesis.cls',PAPER/'swmcmthesis.cls')
    shutil.copy2(old/'swmcmthesis.cfg',PAPER/'swmcmthesis.cfg')
    shutil.copy2('C:/Users/34712/Downloads/数维杯C题_最终创新评估_数学证明与可视化规划.md',OUT/'资料/总体评估_收到版.md')
    q2=(old/'sections/05_problem_two.tex').read_text(encoding='utf-8')
    # Replace inline flow drawing, retaining the model and interpretation.
    q2=re.sub(r'\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}',r'\\includegraphics[width=\\linewidth]{figures/q2_decision_logic.pdf}',q2,count=1,flags=re.S)
    q2=q2.replace(r'\includegraphics[width=\linewidth]{figures/q2_v2_mechanism.pdf}',r'\includegraphics[width=\linewidth]{figures/q2_results_integrated.pdf}')
    q2=q2.replace('行动排序与资源迁移。左：固定续行配对标签的高影响符号准确率；右：始终使用校正相对协方差DP的七条件MSE降幅。','误差、环境差异、资源迁移与路径区域的代价。训练资源切换的判据与保留集表现分开呈现；路径覆盖提高同时伴随半径扩大。')
    q2=re.sub(r'\\[Nn]eedspace\{[^\n]*\}\s*','',q2)
    (PAPER/'sections/05_problem_two.tex').write_text(q2,encoding='utf-8')
    q3=(ROOT/'第三问/第三轮研究/论文/chapter6.tex').read_text(encoding='utf-8').replace('../figures/','figures/q3_').replace('p_i','L_i').replace('p_j','L_j')
    q3=q3.replace('$H$',r'$H_{\mathrm{sc}}$').replace(r's_i+b_i\le H',r's_i+b_i\le H_{\mathrm{sc}}')
    q3=q3.replace('s_i^2',r'\sigma_i^2').replace('s_j',r'\sigma_j').replace(r'L_j(\theta)',r'\mathcal L_j(\theta)').replace('L_j(u)',r'\mathcal L_j(u)')
    q3=q3.replace('在题目规定的准时率目标下，缩小预留',r'在准时率目标且动作预算不阻断模仿策略时，缩小预留').replace('因而$b_i=0.2$在可达最优准时收益上条件弱支配较大预留。',r'因而在上述策略类中，$b_i=0.2$条件弱支配较大预留。附录\ref{app:extra}补充200动作上限下的充分条件。')
    q3=q3.replace('这一化简不要求超时量同时改善。',r'三组任务分别含8、12、16项，时限为100、100、125秒，费用预算为32、34、40，复核上限为4、6、8次。区域距离为$d_i^{\rm zone}$时，服务开始于$s_i=t+d_i^{\rm zone}+0.5$，执行费用为$2+0.1b_i+0.2d_i^{\rm zone}$；执行前检查预留区间和累计预算。'+ '\n'+ '这一化简不要求超时量同时改善。')
    (PAPER/'sections/06_problem_three.tex').write_text(q3,encoding='utf-8')
    for p in (ROOT/'第三问/第三轮研究/figures').glob('*.pdf'):shutil.copy2(p,PAPER/'figures'/('q3_'+p.name))
    q1app=(old/'sections/09_appendices.tex').read_text(encoding='utf-8');q1app=q1app[:q1app.index('\\section{AI辅助')]
    q1app=q1app.split('\n完整同预算状态表')[0]+'\n'
    q1app=q1app.replace('后续统一英文合稿时，再按篇幅将细节与实际源程序放入附录或允许的支撑材料。','完整候选、逐窗口结果与实际源程序见随文研究材料。')
    (PAPER/'sections/09_q1_proofs.tex').write_text(q1app,encoding='utf-8')
    shutil.copy2(old/'sections/10_q2_derivations.tex',PAPER/'sections/10_q2_proofs.tex')
    bib=(ROOT/'第三问/第三轮研究/论文/references_core.bib').read_text(encoding='utf-8');(PAPER/'references_core.bib').write_text(bib,encoding='utf-8')
    manifests=['第一问/results/frozen_manifest.json','第一问/升级研究/results/v2_frozen_manifest.json','第一问/第三轮/results/frozen_manifest.json','第二问/results/policy_freeze.json','第二问/完成研究/results/final_freeze.json','第三问/第二轮研究/results/policy_freeze_v2.json','第三问/第三轮研究/results/freeze_v3.json']
    paths={}
    for name in manifests:
        p=ROOT/name;paths[name]=sha(p);d=json.loads(p.read_text(encoding='utf-8'))
        for key in ['files','previous','first_round_files']:
            for rel,h in d.get(key,{}).items():
                options=[ROOT/rel,p.parents[1]/rel,p.parent/rel];found=next((z for z in options if z.is_file() and sha(z)==h),None)
                if found is None:raise ValueError((name,key,rel))
                paths[found.relative_to(ROOT).as_posix()]=h
    (OUT/'核验/整合前冻结基线.json').write_text(json.dumps(dict(files=paths,original_sources_preserved=True),ensure_ascii=False,indent=2),encoding='utf-8');print('PREPARED',len(paths),'frozen files')
if __name__=='__main__':main()
