from pathlib import Path
from collections import Counter
import hashlib,re,zipfile

W=Path(r'C:/Users/34712/Desktop/数维杯')
D=W/'C题最终交付_SWBMCM2635565_复核更新版'
Z=D/'01_正式提交/CSWBMCM2635565fj.zip'
S=D/'03_源代码与运行'
OUT=D/'05_核验记录'
pat=re.compile(r'AI[- ]assisted|AI\s*辅助|AI实际参与|AI工具使用|OpenAI Codex|GPT-6\.1 Sol|gpt-6\.1-sol',re.I)
code_ext={'.py','.c','.cpp','.inc','.cmd','.ps1','.bat','.sh'}
text_ext={'.md','.txt','.json','.tex','.bib','.csv'}
references={
 'FILE_MANIFEST.json','audit_evidence/evaluation_history/REVIEW_CHECKS.json',
 'provenance/model_metadata_update/第一问/第三轮/results/final_delivery_manifest.json',
 'provenance/original_hash_manifests/第一问/第三轮/results/final_delivery_manifest.json',
 'research/第一问/第三轮/results/final_delivery_manifest.json',
}
groups={'代码与脚本':[],'说明与配置':[],'仅路径或哈希引用':[],'无显式标注的历史脚本':[]}
before=hashlib.sha256(Z.read_bytes()).hexdigest()
with zipfile.ZipFile(Z) as z:
    for name in sorted(z.namelist()):
        ext=Path(name).suffix.lower()
        if ext not in code_ext|text_ext:continue
        raw=z.read(name)
        try:lines=raw.decode('utf-8-sig').splitlines()
        except UnicodeError:continue
        hits=[(i,l.strip()) for i,l in enumerate(lines,1) if pat.search(l)]
        if not hits and ext not in code_ext:continue
        actual=S/name
        assert actual.is_file() and actual.read_bytes()==raw,name
        item=dict(name=Path(name).name,entry=name,line=hits[0][0] if hits else None,
                  snippet=hits[0][1] if hits else '',local=actual.as_posix())
        group=('仅路径或哈希引用' if name in references else
               '代码与脚本' if ext in code_ext and hits else
               '无显式标注的历史脚本' if ext in code_ext else '说明与配置')
        groups[group].append(item)
assert len(groups['代码与脚本'])==158
assert len(groups['说明与配置'])==10

md=['# 最终支撑包：AI辅助标注文件清单','',
    '核对日期：2026-11-23。直接扫描最终支撑ZIP，并逐文件核对与解压目录内容一致。',
    '',f'- ZIP：`{Z.as_posix()}`',f'- SHA-256：`{before}`',
    '- 158个代码／脚本文件带显式标注；10个说明／配置文件直接记载AI使用，共168项。',
    '- 另列5个仅引用AI说明文件名或哈希的清单，以及6个没有显式标注的历史启动脚本／原始审计快照。',
    '- 数量包含历史版本和归档副本；不等于168个独立算法，也不表示带标注文件的每一行均由AI生成。',
    '- 所有“包内路径”均相对于ZIP根目录；本地路径指向交付目录03_源代码与运行。',
    '- 历史协议中的旧型号待填文字按原记录保留；当前工具信息以AI_TOOL_USAGE.md和现行源文件头为准。','',
    '## 标注内容','',
    '现行源文件的注释记录 OpenAI Codex、GPT-6.1 Sol（gpt-6.1-sol）、OpenAI 和模型发布日期2026-09-29，另有辅助范围或工作日期。部分文件使用模块文档字符串或C/C++块注释，命令脚本使用REM注释。','',
    '## 代码标注目录分布','', '| 包内目录 | 文件数 |','| --- | ---: |']
counts=Counter(str(Path(x['entry']).parent).replace('\\','/') for x in groups['代码与脚本'])
for directory,count in sorted(counts.items()):md.append(f'| `{directory}` | {count} |')
txt=[f'最终支撑包AI辅助标注清单\nZIP: {Z}\nSHA256: {before}\n']
for group,items in groups.items():
    md+=['',f'## {group}（{len(items)}项）','']
    if group=='仅路径或哈希引用':
        md+=['这些文件出现AI相关文件名，仅用于哈希／路径追溯，不能据此认定其自身有AI辅助声明。','']
    elif group=='无显式标注的历史脚本':
        md+=['这是完整性核对的补充，不计入168项标注文件。五个build.ps1为历史论文启动脚本；timing_v3.py是保留原字节和哈希的审计快照。现行研究脚本中另有带标注版本。未标注本身不证明未使用AI。','']
    md+=['| 文件名 | ZIP内相对路径 | 首处标注行 | 本地文件 |','| --- | --- | ---: | --- |']
    txt+=['',f'[{group}]']
    for x in items:
        line=str(x['line']) if x['line'] else '—'
        target=x['local']+(f":{x['line']}" if x['line'] else '')
        md.append(f"| `{x['name']}` | `{x['entry']}` | {line} | [打开文件]({target}) |")
        txt += [f"文件名: {x['name']}",f"包内路径: {x['entry']}",f"本地路径: {x['local']}",f"首处标注行: {line}"]
        if x['snippet']:txt.append(f"首处内容: {x['snippet']}")
        txt.append('')
md_path=OUT/'支撑材料_AI标注文件清单.md'
txt_path=OUT/'支撑材料_AI标注文件清单.txt'
md_path.write_text('\n'.join(md)+'\n',encoding='utf-8')
txt_path.write_text('\n'.join(txt)+'\n',encoding='utf-8')
assert hashlib.sha256(Z.read_bytes()).hexdigest()==before
print('COUNTS', {k:len(v) for k,v in groups.items()})
print(md_path)
print(txt_path)
