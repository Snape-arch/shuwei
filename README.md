# 数维杯 C 题研究归档

2026 年数维杯秋季赛 C 题，参赛号 **SWBMCM2635565**。

论文题目：*State Estimation, Active Observation and Feedback Scheduling for Restocking under Incomplete Information*。

## 从这里开始

| 内容 | 位置 |
| --- | --- |
| 最终英文论文（含附录与 AI 报告） | [paper/CSWBMCM2635565.pdf](paper/CSWBMCM2635565.pdf) |
| 可直接导入 Overleaf 的原最终工程 | [paper/CSWBMCM2635565_Overleaf.zip](paper/CSWBMCM2635565_Overleaf.zip) |
| 展开的 LaTeX 源码 | [paper/manuscript](paper/manuscript) |
| 最终三问程序、参数、数值内核和实验对照 | [code](code) |
| 第一至三问完整研究源码、协议、结果表与建模记录 | [research](research) |
| 中文论文阶段稿 | [paper/chinese_draft](paper/chinese_draft) |
| 交互摘录、AI 说明 | [docs/ai](docs/ai) |
| 备赛经验与审阅记录 | [docs](docs) |
| C 题题面、比赛规范与补充要求 | [problem](problem) |
| 去重保留的早期修订与打包工具 | [archive](archive) |

最终 PDF 和 Overleaf ZIP 均取自最后工作目录中的最终版本，原文件字节未改。论文结构、公式、结果、附录和队伍修改过的 AI 声明均保留。`archive` 是历史参考；运行以 `code` 为准，阅读以 `paper/CSWBMCM2635565.pdf` 为准。

## 数据范围

按队伍要求，**不上传原始数据集、原始压缩包、观测缓存和任务前缀样本库**。仓库保留代码、拟合模型、冻结参数、官方任务规则／划分索引、实验统计表、绘图输入和核验记录。签名承诺书与个人签名文件不公开归档。

因此，下载本仓库后可以检查归档完整性、阅读论文、重画已有结果图；三问完整数值复现需要重新取得官方数据并恢复输入。历史记录中“最小输入已随包提供”的表述对应当时的比赛支撑包，不适用于这个去掉数据的 GitHub 归档。详见 [运行与数据恢复说明](docs/RUNNING.md)。

## 检查归档

在仓库根目录执行（仅需 Python 标准库）：

```shell
python tools/check_archive.py
```

此命令核对归档 SHA-256、最终程序语法及数据排除情况；它不是三问完整实验测试。

## 运行与绘图

原交付程序验证环境为 Windows x64 / Python 3.14.2；依赖版本见 `code/requirements_locked.txt`。

```shell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r code/requirements_locked.txt
.venv\Scripts\python.exe code/figure_project/scripts/make_figures.py
```

恢复数据后：

```shell
.venv\Scripts\python.exe -X utf8 code/run_delivery.py --mode verify
.venv\Scripts\python.exe -X utf8 code/run_delivery.py --mode all
```

本次整理时临时放入本地最小输入，重新运行了 `--mode all`：三问主要结果与冻结对照一致，并重建了 10 组图；推送前已移除这些输入。新核验见 `docs/archive/current_verification`，比赛交付阶段的旧核验见 `docs/verification_history`。重新下载仓库后，完整实验仍需要恢复数据。

## 归档说明

- [文件来源映射](docs/archive/SOURCE_COPY_MAP.json)记录原本地文件和归档位置；个别适配改动列于 [整理记录](docs/ARCHIVE_NOTES.md)。
- `.gitignore` 排除新产生的虚拟环境、数据文件和运行缓存；结果表与绘图证据仍有保留。
- 题面、模板、引用材料和随原论文工程保留的字体属于其各自权利人。此归档不额外授予这些材料的使用许可；本仓库未新增整体开源许可。
