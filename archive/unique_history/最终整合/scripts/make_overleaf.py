from pathlib import Path
import shutil,re,json,subprocess,zipfile,hashlib
ROOT=Path(__file__).resolve().parents[2];BASE=ROOT/'最终整合';SRC=BASE/'论文';PROJECT=BASE/'Overleaf项目';QA=BASE/'核验/Overleaf';QA.mkdir(parents=True,exist_ok=True)
def main():
    PROJECT.mkdir(exist_ok=True)
    for d in ['sections','tables','figures']:(PROJECT/d).mkdir(exist_ok=True)
    inputs=[SRC/'main.tex',SRC/'swmcmthesis.cls',SRC/'swmcmthesis.cfg',SRC/'references_core.bib']+list((SRC/'sections').glob('*.tex'))
    text='\n'.join(p.read_text(encoding='utf-8') for p in inputs if p.suffix=='.tex')
    for name in re.findall(r'\\includegraphics(?:\[[^]]*\])?\{([^}]+)\}',text):
        path=SRC/name;assert path.is_file(),name;inputs.append(path)
        svg=path.with_suffix('.svg')
        if svg.exists():inputs.append(svg)
    for name in re.findall(r'\\input\{(tables/[^}]+)\}',text):
        path=SRC/(name+'.tex');assert path.is_file();inputs.append(path)
    for p in sorted(set(inputs)):
        target=PROJECT/p.relative_to(SRC);target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target)
    maintex=(PROJECT/'main.tex').read_text(encoding='utf-8').replace('Times New Roman','TeX Gyre Termes').replace('fontset=windows','fontset=fandol')
    maintex=maintex.replace('% Chinese integrated manuscript; numerical model snapshots remain unchanged.','% Overleaf editing version: portable TeX Live fonts; content and numerical results unchanged.')
    (PROJECT/'main.tex').write_text(maintex,encoding='utf-8')
    (PROJECT/'latexmkrc').write_text("$pdf_mode = 5;\n$xelatex = 'xelatex -interaction=nonstopmode -file-line-error -synctex=1 %O %S';\n",encoding='utf-8')
    readme='''# Overleaf 中文论文编辑包

## 导入

1. Overleaf首页选择 New Project → Upload Project，上传本ZIP，不用逐个上传文件。
2. 主文件选择 `main.tex`，编译器选择 **XeLaTeX**；TeX Live选择2025或较新可用版本。
3. 点击 Recompile。修改参考文献后若未立即更新，可使用 Recompile from scratch。

## 逐项修改的位置

| 内容 | 文件 |
|---|---|
| 题目、队号、摘要、关键词、字体及整体设置 | `main.tex` |
| 背景、三问重述、统一总体分析 | `sections/01_introduction.tex` |
| 模型假设 | `sections/02_assumptions.tex` |
| 三问统一符号 | `sections/03_notation.tex` |
| 第一问 | `sections/04_problem_one.tex` |
| 第二问 | `sections/05_problem_two.tex` |
| 第三问 | `sections/06_problem_three.tex` |
| 模型评价与总体结论 | `sections/07_discussion.tex` |
| 第一问证明 | `sections/09_q1_proofs.tex` |
| 第二问证明 | `sections/10_q2_proofs.tex` |
| 补充证明、第三问统计及软件说明 | `sections/11_additional_proofs.tex` |
| 搜索、时长误差与共同指标附录 | `sections/12_search_and_details.tex`、`13_common_evidence.tex` |
| 独立表格 | `tables/`；部分表格直接写在对应章节中 |
| 图件 | `figures/`中的PDF；同名SVG保留供外部编辑后重新导出 |
| 参考文献 | `references_core.bib`，正文用 `\\cite{引用键}` |

官方模板文件为 `swmcmthesis.cls`、`swmcmthesis.cfg`。通常不用修改它们。目录、图表编号和引用编号自动生成。

## 字体与版本

原Windows稿的中文字体改为TeX Live自带Fandol，英文改为Times风格的TeX Gyre Termes，避免依赖Windows系统字体；正文数值、模型和文字不改。字体差异可能使分页与原Windows PDF略有不同。

这是便于Overleaf逐节编辑的中文工作版。正式英文提交前，按比赛要求统一英文和Times New Roman，补入实际队号并再次检查主文页数。当前队号为占位符。

包内只放论文所需源码、文献、官方模板和实际使用的图表，不含实验代码、大数据或临时编译文件。

官方中文排版说明：https://www.overleaf.com/learn/latex/Chinese_
'''
    team=re.search(r'\\baominghao\{([^}]+)\}',maintex)[1]
    if 'X' not in team:
        readme=readme.replace('补入实际队号并再次检查主文页数。当前队号为占位符。',f'核对参赛号码并再次检查主文页数。当前参赛号码为 `{team}`。')
    (PROJECT/'README_Overleaf.md').write_text(readme,encoding='utf-8')
    stage=ROOT/'tmp/overleaf_portable_compile';stage.mkdir(parents=True,exist_ok=True);shutil.copytree(PROJECT,stage,dirs_exist_ok=True)
    commands=[['xelatex','-interaction=nonstopmode','-halt-on-error','-file-line-error','main.tex'],['bibtex','main']]+[['xelatex','-interaction=nonstopmode','-halt-on-error','-file-line-error','main.tex']]*2
    for i,cmd in enumerate(commands):
        r=subprocess.run(cmd,cwd=stage,capture_output=True);(QA/f'compile_{i+1}.log').write_bytes(r.stdout+r.stderr)
        if r.returncode:raise RuntimeError(r.stdout.decode('utf-8',errors='replace')[-2200:])
    log=(stage/'main.log').read_text(encoding='utf-8',errors='replace');assert all(x not in log for x in ['Overfull','Missing character','undefined']),[line for line in log.splitlines() if any(x in line for x in ['Overfull','Missing character','undefined'])]
    shutil.copy2(stage/'main.pdf',BASE/'Overleaf版预览.pdf')
    files=[p for p in PROJECT.rglob('*') if p.is_file()];dest=BASE/'数维杯C题_Overleaf中文版总稿.zip'
    with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for p in files:z.write(p,p.relative_to(PROJECT).as_posix())
    with zipfile.ZipFile(dest) as z:
        assert z.testzip() is None and 'main.tex' in z.namelist();assert len(z.namelist())==len(set(z.namelist()))
        for p in files:assert hashlib.sha256(z.read(p.relative_to(PROJECT).as_posix())).hexdigest()==hashlib.sha256(p.read_bytes()).hexdigest()
    report=dict(passed=True,zip=str(dest),bytes=dest.stat().st_size,files=len(files),sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),main_file='main.tex',compiler='XeLaTeX',fontset='Fandol + TeX Gyre Termes',original_manuscript_unchanged=True,local_portable_font_compile_passed=True,overleaf_online_compile_tested=False,source_inputs=[str(p.relative_to(PROJECT)) for p in files])
    (QA/'核验.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(report,ensure_ascii=False),flush=True)
if __name__=='__main__':main()
