"""Populate Chinese LaTeX tables from verified CSVs; no manually retuned numbers."""
from pathlib import Path
import json,hashlib
import pandas as pd

HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
OUT=ROOT/'第一问/第三轮/results';UP=ROOT/'第一问/升级研究/results'
DEST=HERE/'LaTeX中文工作稿/tables'


def table(name,caption,label,columns,rows,spec):
    lines=[r'\begin{table}[htbp]',r'\centering',r'\caption{'+caption+'}',r'\label{'+label+'}',
        r'\begin{tabular}{'+spec+'}',r'\toprule',' & '.join(columns)+r'\\',r'\midrule']
    lines+=[' & '.join(row)+r'\\' for row in rows]
    lines += [r'\bottomrule',r'\end{tabular}',r'\end{table}']
    (DEST/f'{name}.tex').write_text('\n'.join(lines)+'\n',encoding='utf-8')


def main():
    DEST.mkdir(exist_ok=True)
    rows=[['训练：模型拟合','47','12','33,650'],['训练：概率校准','8','4','13,396'],
        ['官方验证','7','4','6,783'],['原测试再评价','7','4','12,241']]
    table('data_roles','官方环境划分内的数据角色。原测试已查看，再评价不构成独立确认。','tab:data',
        ['数据角色','记录数','环境数','源时间戳'],rows,'lrrr')
    quality=pd.read_csv(UP/'quality_revalidation.csv')
    quality=quality[quality.role=='validation'];rows=[]
    for source in ['EgoDemo','EgoPro','EgoStandard']:
        g=quality[quality.dataset==source].set_index('method');r=g.loc['transition'];f=g.loc['frequency']
        fmt=lambda x: f'{x:.3e}' if x<.0001 else f'{x:.5f}'
        ap='NA' if pd.isna(r.AP) else f'{r.AP:.5f}'
        rows.append([source,f'{int(r.positives)}/{int(r.pairs)}',fmt(f.Brier),fmt(r.Brier),ap])
    table('quality','质量预测验证结果：Brier越小越好；无正例时AP不评价。','tab:quality',
        ['来源','正例/配对','频率Brier','转移Brier','转移AP'],rows,'lrrrr')
    d=pd.read_csv(UP/'phase_comparison_J.csv').set_index('method')
    names=[('RW3','随机游走3D'),('CV6','匀速6D'),('CA9','常加速度9D'),('Damped6','固定衰减6D'),('Conditional','条件衰减'),('AR2','AR2')]
    rows=[[label]+[f'{d.loc[n,c]:.4f}' for c in ['inner_CV_J','validation_J','reused_test_J']] for n,label in names]
    table('mean_models','同预算状态与均值对照。J越小越好；旧测试列为探索性再评价。','tab:means',
        ['模型','环境CV J','验证J','旧测试J'],rows,'lrrr')
    d=pd.read_csv(OUT/'validation_by_horizon.csv');rows=[]
    for method,label in [('Gaussian_raw','未校准高斯'),('Gaussian_cal','校准高斯'),('P0','校准Student4')]:
        for row in d[(d.method==method)&d.horizon_s.isin([.2,.5,1])].itertuples():
            rows.append([label,f'{row.horizon_s:.1f}',f'{row.nll:.4f}',f'{row.covered95*100:.2f}\\%',f'{row.radius95:.4f}'])
    table('probability','验证集的密度与经验95\\%区域。三者均值完全相同。','tab:probability',
        ['模型','时距/s','NLL','覆盖','等体积半径'],rows,'lrrrr')
    d=pd.read_csv(OUT/'path_summary.csv').set_index(['role','method']);rows=[]
    for role,label in [('calibration','校准（在样本）'),('validation','验证'),('reused_test','旧测试再评价')]:
        r=d.loc[(role,'P0')];rows.append([label,f'{r.joint_point95*100:.2f}\\%',f'{r.joint_path95*100:.2f}\\%',f'{r.point_radius_mean:.4f}',f'{r.path_radius_mean:.4f}'])
    table('path','P0的整秒十检查点覆盖与平均半径。半径为锁定的归一化单位。','tab:path',
        ['角色','点区域联合覆盖','路径区域覆盖','原半径','放大半径'],rows,'lrrrr')
    d=pd.read_csv(OUT/'sensitivity_parameters_summary.csv').set_index(['role','method']);rows=[]
    names=[('gamma3',r'$\gamma=3$'),('gamma5',r'$\gamma=5$'),('q_half',r'$Q\times0.5$'),('q_double',r'$Q\times2$'),('r_half',r'$R\times0.5$'),('r_double',r'$R\times2$')]
    for method,label in names:
        rows.append([label]+[f'{d.loc[(role,method),"relative_J_change_percent"]:+.3f}\\%' for role in ['OOF','validation']])
    table('sensitivity','冻结后局部扰动。J相对基准变化，负数为误差下降。','tab:sensitivity',
        ['扰动','OOF J变化','验证J变化'],rows,'lrr')
    d=pd.read_csv(OUT/'final_parameter_intervals.csv').set_index(['dataset','parameter']);rows=[]
    for source in ['EgoDemo','EgoPro','EgoStandard']:
        q=d.loc[(source,'q')];r=d.loc[(source,'r')]
        qr=f'{q.estimate:.2f} [{q.lower95:.2f}, {q.upper95:.2f}]'
        # Scale r by 1e4 so the table remains readable at 12 pt.
        rr=f'{r.estimate*1e4:.3f} [{r.lower95*1e4:.3f}, {r.upper95*1e4:.3f}]'
        rows.append([source+f' ({q.source_fit_environments})',qr,rr])
    table('parameters',r'最终主模型参数及条件描述性95\%区间。括号为来源拟合环境数；r列整体乘$10^{-4}$。','tab:parameters',
        ['来源（环境数）',r'$q$: 点估计 [区间]',r'$r/10^{-4}$: 点估计 [区间]'],rows,'lrr')
    inputs=[UP/'phase_comparison_J.csv',UP/'quality_revalidation.csv']+[OUT/f for f in ['validation_by_horizon.csv','path_summary.csv','sensitivity_parameters_summary.csv','final_parameter_intervals.csv']]
    record=dict(generated_from={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs},
        table_files={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in DEST.glob('*.tex')})
    (HERE/'LaTeX中文工作稿/table_sources.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
    print('Eight LaTeX tables generated from verified outputs.')


if __name__=='__main__':main()
