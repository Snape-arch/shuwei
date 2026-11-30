from pathlib import Path
import re,json,hashlib,shutil
ROOT=Path(__file__).resolve().parents[2];BASE=ROOT/'最终整合';P=BASE/'论文';REV=BASE/'修订记录/最终摘要与参赛号码';REV.mkdir(parents=True,exist_ok=True)
TEAM='SWBMCM2635565';USER=Path('C:/Users/34712/Desktop/3.txt')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    changed=['main.tex','sections/11_additional_proofs.tex']
    if not (REV/'备份清单.json').exists():
        for rel in changed:
            dest=REV/'修改前'/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(P/rel,dest)
        shutil.copy2(P/'中文版总稿.pdf',REV/'修改前_中文版总稿.pdf');shutil.copy2(BASE/'数维杯C题_Overleaf中文版总稿.zip',REV/'修改前_Overleaf源码.zip')
        protected={p.relative_to(P).as_posix():sha(p) for p in P.rglob('*') if p.is_file() and p.suffix in ['.tex','.bib','.cls','.cfg','.pdf','.svg'] and p.relative_to(P).as_posix() not in changed and 'build' not in p.parts and p.name!='中文版总稿.pdf'}
        (REV/'备份清单.json').write_text(json.dumps(dict(protected=protected,changed_before={r:sha(P/r) for r in changed}),ensure_ascii=False,indent=2),encoding='utf-8')
    shutil.copy2(USER,REV/'收到的摘要_原样.txt');s=USER.read_text(encoding='utf-8-sig').strip();abstract,keywords=s.split('**关键词：**',1);changes=[]
    def fix(a,b,why):
        nonlocal abstract
        assert a in abstract;abstract=abstract.replace(a,b);changes.append(dict(original=a,revised=b,reason=why))
    fix('选取左右手第0号关键点的位置与速度构建六维状态空间','分别选取左右手第0号关键点的位置与速度，构建每手六维状态空间','左右手分别六维')
    fix('模型的归一化环境宏平均距离误差由3.9223降至3.3040','模型的验证集归一化环境宏平均距离误差由3.9223降至3.3040','标明所述数据划分')
    fix('使验证集负对数似然平均降低0.7694 nats/目标','在保持预测均值与经验区域不变时，相较校准高斯模型，验证集负对数似然平均降低0.7694 nats/目标','补全密度对照基线及共同设置')
    fix('实验表明，相较于经验风险动态规划','实验表明，在主资源场景下，相较于经验风险动态规划','不推广到所有资源条件')
    fix('与固定64情景方案相比','与采用相同反馈机制的固定64情景方案相比','51.5%是同反馈情景分配消融')
    abstract=re.sub(r'\*\*(.*?)\*\*',lambda m:r'\textbf{'+m[1]+'}',abstract.strip()).replace('%',r'\%')
    old=(REV/'修改前/main.tex').read_text(encoding='utf-8');a=old.index(r'\abstract{');b=old.index(r'\keywords{',a);end=old.index('\n',b)
    new=old[:a]+'\\abstract{\n'+r'\begingroup\linespread{1.0}\selectfont'+'\n'+abstract+'\n'+r'\par\endgroup'+'\n}\n'+r'\keywords{'+keywords.strip()+'}'+old[end:]
    new=re.sub(r'\\baominghao\{[^}]*\}',lambda m:r'\baominghao{'+TEAM+'}',new);(P/'main.tex').write_text(new,encoding='utf-8')
    appendix=(REV/'修改前/sections/11_additional_proofs.tex').read_text(encoding='utf-8').replace('并补入实际队号','并核对参赛号码');(P/'sections/11_additional_proofs.tex').write_text(appendix,encoding='utf-8')
    manifest=json.loads((REV/'备份清单.json').read_text(encoding='utf-8'));assert all(sha(P/p)==h for p,h in manifest['protected'].items())
    (REV/'采用摘要.tex').write_text(abstract,encoding='utf-8')
    (REV/'摘要修改记录.json').write_text(json.dumps(dict(team=TEAM,changes=changes,abstract_chinese_characters=len(re.findall('[\u4e00-\u9fff]',abstract)),protected_manuscript_files=len(manifest['protected']),other_chapters_preserved=True),ensure_ascii=False,indent=2),encoding='utf-8')
    print('FINAL ABSTRACT AND TEAM APPLIED',TEAM,len(re.findall('[\u4e00-\u9fff]',abstract)),flush=True)
if __name__=='__main__':main()
