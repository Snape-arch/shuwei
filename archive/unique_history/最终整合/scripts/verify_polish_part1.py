from pathlib import Path
import hashlib,json,re,subprocess,shutil,zipfile
from PIL import Image,ImageDraw

ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'最终整合';REV=BASE/'修订记录/第一轮文字打磨';P=BASE/'论文'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    backup=json.loads((REV/'备份清单.json').read_text(encoding='utf-8'))
    assert all(sha(P/p)==h for p,h in backup['protected'].items())
    frozen=json.loads((BASE/'核验/整合前冻结基线.json').read_text(encoding='utf-8'))['files']
    assert all(sha(ROOT/p)==h for p,h in frozen.items())
    aux=(P/'build/main.aux').read_text(encoding='utf-8')
    # The two unlabeled prediction equations occupy 4.6 and 4.7 in the align block.
    nums=re.findall(r'\\newlabel\{[^}]+\}\{\{(4\.\d+)\}',aux)
    assert set(nums)=={'4.1','4.2','4.3','4.4','4.5','4.8','4.9','4.10','4.11','4.12','4.13'},nums
    q1=(P/'sections/04_problem_one.tex').read_text(encoding='utf-8')
    assert not any(s in q1 for s in ['保留公式',r'\tag{','**','\u200b'])
    pageinfo={};qa=REV/'Overleaf排版核查';qa.mkdir(exist_ok=True)
    for name,pdf,auxpath in [('中文版',P/'中文版总稿.pdf',P/'build/main.aux'),('Overleaf版',BASE/'Overleaf版预览.pdf',ROOT/'tmp/overleaf_portable_compile/main.aux')]:
        txt=subprocess.check_output(['pdftotext','-layout',str(pdf),'-']).decode('utf-8')
        pages=[p for p in txt.split('\f') if p.strip()]
        assert 'Key word:' in pages[0] and '目录' in pages[1] and '1.1' in pages[2]
        a=auxpath.read_text(encoding='utf-8');n=int(re.search(r'\\newlabel\{end:main\}\{\{[^}]*\}\{(\d+)\}',a)[1]);assert n<=25
        if name=='中文版':
            for i in range(1,14):assert f'(4.{i})' in txt,(i,'missing equation number')
        pageinfo[name]=dict(main_pages_including_summary_toc_references=n,total_pages=len(pages),summary_one_page=True,toc_page=2,sha256=sha(pdf))
    subprocess.run(['pdftoppm','-r','65','-png',str(BASE/'Overleaf版预览.pdf'),str(qa/'page')],check=True,capture_output=True)
    images=sorted(qa.glob('page-*.png'));assert len(images)==pageinfo['Overleaf版']['total_pages']
    for start in range(0,len(images),12):
        group=images[start:start+12];sheet=Image.new('RGB',(855,420*((len(group)+2)//3)),'#DEE5EA');draw=ImageDraw.Draw(sheet)
        for k,path in enumerate(group):
            im=Image.open(path).convert('RGB');im.thumbnail((265,385));x=k%3*285;y=k//3*420;sheet.paste(im,(x+(285-im.width)//2,y+22));draw.text((x+9,y+5),f'Page {start+k+1}',fill='black')
        sheet.save(qa/f'contact_{start//12+1}.png')
    dest=BASE/'数维杯C题_Overleaf中文版总稿_文字打磨v2.zip';shutil.copy2(BASE/'数维杯C题_Overleaf中文版总稿.zip',dest)
    with zipfile.ZipFile(dest) as z:
        assert z.testzip() is None and 'main.tex' in z.namelist()
        for name in z.namelist():assert z.read(name)==(BASE/'Overleaf项目'/name).read_bytes()
        count=len(z.namelist())
    changes=json.loads((REV/'必要修订逐条记录.json').read_text(encoding='utf-8'))
    report=dict(passed=True,protected_manuscript_files=len(backup['protected']),frozen_research_files=len(frozen),all_protected_hashes_unchanged=True,equations='4.1--4.13',restored_equation_numbers_verified=True,pages=pageinfo,zip=dict(path=str(dest),files=count,sha256=sha(dest),crc_passed=True),local_xelatex_compile_passed=True,online_overleaf_compile_tested=False,visual_review_pending=True)
    (REV/'修订交付核验.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    rows=[('摘要与关键词','采用润色稿；校正每手六维及收益归因'),('1.1 问题背景','采用润色稿，保留赛题引用'),('1.2 问题重述','采用润色稿，按三问组织段落'),('1.3 总体分析','采用润色稿，保留统一框架图'),('第二章 模型假设','采用六条假设，修正低质量更新与训练标签的表述'),('第三章 符号说明','本次未提供替换稿，原文保留'),('4.1 分析与思路','采用润色稿'),('4.2 预处理','采用润色稿，核对时间单位、两类尺度与信息可用性'),('4.3 状态定义','采用润色稿，修正瞬时速度的导数表述；恢复状态和观测公式'),('4.4 有限运动记忆','采用两级子节；恢复记忆统计、SDE、F、Q和KF递推'),('4.5 观测质量','采用润色稿；核对Beta平滑，将PR-AUC改为实际使用的AP'),('4.6 概率与区域','采用润色稿；恢复协方差、Student散布和区域公式'),('4.7 实验设计','采用润色稿；明确J汇总规则和既有测试集复评性质'),('4.8 结果与选择','采用润色稿；保留对比表与证据图，明确P0和候选P3'),('4.9 稳健性与小结','采用润色稿；恢复联合覆盖界，覆盖对象明确为合格参考记录'),('第二、三问正文及全部附录','与替换前逐文件哈希一致')]
    lines=['# 第一轮文字打磨：逐节审核与交付记录','','更新日期：2026-11-22。以提供的《总稿改动第一部分.txt》为替换依据，大部分文字直接采用。公式从原LaTeX恢复；未为压缩页数删减已提供的正文。','','## 逐节处理','','| 部分 | 审核与处理 |','|---|---|']+[f'| {a} | {b} |' for a,b in rows]
    lines+=['','## 必要内容修订','','以下修改用于使新文字与既有实现、实验及统计口径一致，逐条原文与替换文见[JSON记录](必要修订逐条记录.json)。','']
    for i,c in enumerate(changes,1):lines.extend([f'{i}. **{c["section"]}**：{c["reason"]}。',f'   - 原文：{c["original"]}',f'   - 替换：{c["revised"]}',''])
    lines+=['## 公式与排版','','- 编号公式4.1—4.13均恢复，使用自动编号；不再保留手写tag或“保留公式”占位。','- 清理数学模式中的中文顿号、零宽字符、重复标题及Markdown标记；表号和文献改为自动引用。','- γ为零时按连续极限解释，含除法的离散参数定义注明γ>0。','- 正文保持12号字，行距系数1.2；摘要1.0、参考文献1.05，保留摘要单页和目录第二页。']
    for n,v in pageinfo.items():lines.append(f'- {n}：主文含摘要、目录及参考文献{v["main_pages_including_summary_toc_references"]}页，总计{v["total_pages"]}页。')
    lines+=['','## 交付与追溯','','- [最新版Overleaf ZIP](../../数维杯C题_Overleaf中文版总稿_文字打磨v2.zip)：根目录main.tex，选择XeLaTeX。','- [中文版PDF](../../论文/中文版总稿.pdf)；[Overleaf字体版预览](../../Overleaf版预览.pdf)。',f'- {len(backup["protected"])}项未授权改写的论文文件与{len(frozen)}项原研究冻结文件均逐项比对哈希，通过。', '- 原论文和原Overleaf包保存在本目录“修改前”备份中；完整研究归档及精简代码包仍是此前研究快照，本次未重打包大型实验资料。','- 已完成本地Windows字体版和Overleaf可用字体版XeLaTeX编译；未登录Overleaf进行线上编译。','']
    (REV/'逐节审核与修改说明.md').write_text('\n'.join(lines),encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False),flush=True)
if __name__=='__main__':main()
