from pathlib import Path
import hashlib,json,zipfile
W=Path(r'C:/Users/34712/Desktop/数维杯');D=W/'C题最终交付_SWBMCM2635565_复核更新版'
S=D/'07_精简支撑材料/支撑材料';R=S/'03_可运行程序';research=R/'research'
with zipfile.ZipFile(D/'01_正式提交/CSWBMCM2635565fj.zip') as z:
    manifest=json.loads((research/'第二问/完成研究/results/final_freeze.json').read_text(encoding='utf-8'))
    for rel,h in manifest['files'].items():
        dst=research/rel
        if not dst.exists():
            name='CSWBMCM2635565fj/research/'+rel.replace('\\','/')
            dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(z.read(name))
        assert hashlib.sha256(dst.read_bytes()).hexdigest()==h
text='''# 已留存的代表性交互摘录

以下提示词摘自本次对话中仍可核对的用户原始请求，省略处以“……”标明。没有生成完整聊天导出；“输出／采用内容”是研究文件索引说明，不冒充AI原始逐轮回复。队伍修改后的AI声明原文件原样保存在02_AI说明，未随本清单改写。

| 环节 | 用户请求原文摘录 | 输出／采用内容索引 |
| --- | --- | --- |
| 第一问实现 | “开始按照第一版的状态定义和建模思路完成第一部分代码和多基线对比实验，并作结果分析，最后告诉我状态定义是否合理，KF几种自适应改造是否有效，原因分别是啥。” | 第一问状态估计、基线与自适应候选程序；最终接口见research/第一问/第三轮/scripts/final_predictor.py。 |
| 第二问实现 | “这是第二问初步建模方案，你看一下，然后做完善和评估，然后开始实验……” | 第二问延迟观测、规划与行动价值修正；最终接口见research/第二问/完成研究/scripts/final_policy.py。 |
| 第三问实现 | “第三问建模思路，依旧结合赛题要求看看建模要求可行性进行完善然后开始根据敲定后的第一版建模按照逻辑结构开始完成所有实验方案和对比消融等等” | 第三问时长、反馈后验和调度对比；最终策略见research/第三问/第三轮研究/scripts/policy_v3.py。 |
| 文献核查 | “现在先把必要的参考文献整理好，一定要一篇篇核查其存在性” | 文献存在性与出处核查；论文和声明本轮均未修改。 |
| 英译和图件 | “完成两个任务第一个全文翻译成英文，根据论文规范文件逐项校对，然后第二个开始改图表……” | 英文与图件整理；图件脚本位于figure_project/scripts/make_figures.py。 |
| 最后语言修改 | “最后一稿修改，审核后全部结束然后形成最终版” | 按用户提供的剩余语言清单修订；本轮未再次调整论文文字。 |
| 支撑材料 | “支撑材料全部整理好，按照那个规范文件的要求，把什么代码那些的东西全部弄好，然后最终交付的东西全部放到一个新建的目录不要和之前的混在一起，包括ai说明文件啥的也弄好。一定确认是可以运行的。” | 依赖、标注、模型和输入整理，使用run_delivery.py进行隔离环境复现。 |

表中研究路径均相对于03_可运行程序。本文件是代表性实际请求与可核查产物索引，不代表所有交互已完整保存。
'''
(S/'01_交互记录/已留存交互摘录.md').write_text(text,encoding='utf-8')
p=S/'README.md';s=p.read_text(encoding='utf-8');s=s.replace('已留存的代表性实际提示词与输出说明，摘自队伍当前修改稿。不是完整聊天导出，未补造逐轮回复。','从本对话可核对的实际用户请求摘录及产物索引；不是完整聊天导出，产物说明不冒充AI原始逐轮回复。')
p.write_text(s,encoding='utf-8')
mutable={'research/接口核验.json','research/第三问/第三轮研究/results/protocol_checks.json'}
for n in mutable:
    p=R/n
    if p.exists():assert p.resolve().is_relative_to(R.resolve());p.unlink()
manifest={p.relative_to(R).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(R.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and 'generated' not in p.parts and p.name!='FILE_MANIFEST.json'}
(R/'FILE_MANIFEST.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print('RESTORED FREEZE INPUT; MANIFEST',len(manifest))
