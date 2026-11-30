from pathlib import Path
import collections,hashlib,json,re,zipfile

W=Path(r'C:/Users/34712/Desktop/数维杯')
D=W/'C题最终交付_SWBMCM2635565_复核更新版'
SOURCE=D/'01_正式提交/CSWBMCM2635565fj.zip'
OUT=D/'07_精简支撑材料'
STAGE=OUT/'支撑材料'
assert not OUT.exists(),'Use a new staging directory; do not overwrite user files.'
STAGE.mkdir(parents=True)
RUNTIME=STAGE/'03_可运行程序'
RUNTIME.mkdir()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
protected={str(p.relative_to(D)):sha(p) for base in [D/'01_正式提交',D/'04_AI使用说明',D/'02_Overleaf与图件'] for p in base.rglob('*') if p.is_file()}
(OUT/'受保护文件_整理前.json').write_text(json.dumps(protected,ensure_ascii=False,indent=2),encoding='utf-8')

files={};excluded=[]
with zipfile.ZipFile(SOURCE) as z:
    assert z.testzip() is None
    entries=[n for n in z.namelist() if not n.endswith('/')]
    prefix='CSWBMCM2635565fj/' if all(n.startswith('CSWBMCM2635565fj/') for n in entries) else ''
    for n in entries:
        rel=n.removeprefix(prefix)
        p=Path(rel);ext=p.suffix.lower();parts=p.parts
        keep=False
        if '__pycache__' not in parts and '.venv' not in parts and 'generated' not in parts:
            if rel in {'run_delivery.py','INSTALL_AND_RUN.cmd','requirements_locked.txt'}:keep=True
            elif rel.startswith('figure_project/') and 'figures' not in parts:keep=True
            elif rel.startswith('audit_evidence/evaluation_history/'):keep=True
            elif rel in {'audit_evidence/q3/trials_validation.parquet','audit_evidence/q3/trials_precision.parquet'}:keep=True
            elif rel.startswith('research/') and not any(s in parts for s in ['项目交接','论文写作准备','定稿包','figures']):
                if ext in {'.py','.c','.cpp','.inc','.dll','.pkl','.json','.parquet'}:keep=True
                elif ext=='.csv':
                    keep=('C题数据处理' in parts or any(t in p.name for t in ['summary','by_horizon','paired_effects','effects_vs_clean','phase_comparison_J','matched_timing','training_family_support']))
        if keep:files[rel]=z.read(n)
        else:excluded.append(rel)
    ai=z.read(prefix+'AI_TOOL_USAGE.md')

for name,raw in files.items():
    dst=RUNTIME/name;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(raw)
ai_dir=STAGE/'02_AI说明';ai_dir.mkdir()
(ai_dir/'AI_TOOL_USAGE.md').write_bytes(ai)
meta=D/'04_AI使用说明/工具元数据.json'
if meta.exists():(ai_dir/meta.name).write_bytes(meta.read_bytes())

interaction=STAGE/'01_交互记录';interaction.mkdir()
ai_text=ai.decode('utf-8-sig').replace('\r\n','\n').replace('\r','')
start=ai_text.index('## 代表性实际提示词与输出')
end=ai_text.index('## 采纳、舍弃与核对')
excerpt=ai_text[start:end].strip()
(interaction/'已留存交互摘录.md').write_text('''# 已留存的代表性交互摘录

来源：当前支撑包中由队伍修改的AI_TOOL_USAGE.md。本文件仅摘录其中已经留存的提示词与输出说明；不是完整聊天导出，也没有补写未留存的逐轮回复。AI声明原文件以原字节保存在02_AI说明中。

'''+excerpt+'\n',encoding='utf-8')

header='''# AI-assisted packaging: OpenAI Codex / GPT-6.1 Sol (gpt-6.1-sol), OpenAI.
# Model release: 2026-09-29. Reorganization only; numerical source unchanged.
'''
(STAGE/'run_delivery.py').write_text(header+'''from pathlib import Path
import subprocess,sys
if __name__=='__main__':
    root=Path(__file__).resolve().parent
    entry=root/'03_可运行程序/run_delivery.py'
    args=sys.argv[1:]
    if '--output' not in args:args+=['--output',str(root/'generated')]
    raise SystemExit(subprocess.call([sys.executable,'-X','utf8',str(entry),*args],cwd=entry.parent))
''',encoding='utf-8')
(STAGE/'INSTALL_AND_RUN.cmd').write_bytes(b'@echo off\r\nREM AI-assisted: OpenAI Codex / GPT-6.1 Sol, OpenAI, released 2026-09-29.\r\ncall "%~dp003_\xe5\x8f\xaf\xe8\xbf\x90\xe8\xa1\x8c\xe7\xa8\x8b\xe5\xba\x8f\\INSTALL_AND_RUN.cmd"\r\nexit /b %errorlevel%\r\n')
# Use an ASCII directory discovery from Python for the top-level Windows launcher.
(STAGE/'INSTALL_AND_RUN.cmd').write_text('''@echo off
REM AI-assisted: OpenAI Codex / GPT-6.1 Sol, OpenAI; model released 2026-09-29.
setlocal
cd /d "%~dp0"
python -c "from pathlib import Path;import subprocess,sys;p=next(Path.cwd().glob('03_*'))/'INSTALL_AND_RUN.cmd';sys.exit(subprocess.call([str(p)],shell=True))"
exit /b %errorlevel%
''',encoding='ascii')
(STAGE/'README.md').write_text('''# SWBMCM2635565：精简支撑材料

本包只整理支撑材料；没有修改队伍当前的论文、正式AI声明或原上传ZIP。

## 三类内容

1. **01_交互记录**：已留存的代表性实际提示词与输出说明，摘自队伍当前修改稿。不是完整聊天导出，未补造逐轮回复。
2. **02_AI说明**：当前上传ZIP内的AI_TOOL_USAGE.md原样副本，以及现有工具元数据原样副本。没有重新撰写声明，也没有从旧稿重新生成AI报告。
3. **03_可运行程序**：三问带AI标注的程序、必要的早期依赖模块、C/C++源码和Windows数值库、冻结模型／参数、最小输入缓存、主要结果对照表、绘图脚本及输入。audit_evidence保留两张必要调度对照表和论文所引用的冻结历史记录。

模型、输入与结果对照表属于运行依赖：只保留.py/.c而删除这些文件，会使复现失效。原始官方5.8 GB数据包不重复打包。

## 运行

已验证的平台：Windows x64，Python 3.14.2。依赖锁位于03_可运行程序/requirements_locked.txt。

在解压根目录执行：

```text
python -m venv .venv
.venv\\Scripts\\python.exe -m pip install -r 03_可运行程序/requirements_locked.txt
.venv\\Scripts\\python.exe -X utf8 run_delivery.py --mode verify
.venv\\Scripts\\python.exe -X utf8 run_delivery.py --mode all
```

也可双击根目录INSTALL_AND_RUN.cmd；首次安装依赖需要联网。根目录入口转到程序目录执行，原论文中的run_delivery.py命令仍可使用。论文中提到的程序内部相对路径以03_可运行程序为基准。

verify检查三问接口和一个合法调度试验。all复现第一问验证／既有测试预测和Gaussian/Student比较、第二问六种策略7,110次窗口评分、第三问450次验证及1,800次固定精度追加试验，并重建10组图。它不重训全部历史候选，也不重跑全部研究试验。全量原始预处理及历史候选重训仍需官方原始包和研究阶段输入。没有将历史测试复用改称独立盲测。

## 各问入口

| 内容 | 程序目录中的相对路径 |
| --- | --- |
| 第一问最终接口 | research/第一问/第三轮/scripts/final_predictor.py |
| 第二问最终接口 | research/第二问/完成研究/scripts/final_policy.py |
| 第三问最终策略 | research/第三问/第三轮研究/scripts/policy_v3.py |
| 三问复现与对比 | run_delivery.py |
| 图件重建 | figure_project/scripts/make_figures.py |

早期模块保留是为了最终实现的导入、基线对比或原冻结协议核验；未重复保留项目交接副本和旧论文工程。大体量逐步事件、旧生成图、语义分组明细、过程日志、虚拟环境和缓存已从本包排除；完整研究归档仍在原目录中。
''',encoding='utf-8')

manifest={p.relative_to(RUNTIME).as_posix():sha(p) for p in sorted(RUNTIME.rglob('*')) if p.is_file()}
(RUNTIME/'FILE_MANIFEST.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
report=dict(source_zip=str(SOURCE),source_zip_sha256=sha(SOURCE),source_zip_bytes=SOURCE.stat().st_size,
            runtime_files=len(files),runtime_source_files=sum(Path(n).suffix in {'.py','.c','.cpp','.inc'} for n in files),
            ai_declaration_sha256=hashlib.sha256(ai).hexdigest(),ai_declaration_byte_preserved=True,
            excluded_files=len(excluded),protected_files=len(protected),excluded=excluded)
(OUT/'精简筛选记录.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k!='excluded'},ensure_ascii=False,indent=2))
