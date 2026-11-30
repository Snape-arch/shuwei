# 运行与数据恢复

## 可以直接检查的部分

`python tools/check_archive.py` 不依赖数据和第三方 Python 包。它核对归档文件哈希，并解析最终 `code` 中的 Python 源码。

`code/figure_project/scripts/make_figures.py` 从已保留的实验结果表重画 10 组图，不需要原始观测。请先按根目录 README 安装依赖。输出位于 `code/figure_project/figures`，这些图不代表重新执行了实验。

论文可把 `paper/CSWBMCM2635565_Overleaf.zip` 导入 Overleaf，选择 XeLaTeX 和 `main.tex`。最终 PDF 已保留。中文版工程是较早的阶段稿。

## 完整数值复现所需输入

以下六个样本缓存按队伍要求未上传：

```text
code/research/C题数据处理/processed/splits/train_hand_observations.parquet
code/research/C题数据处理/processed/splits/validation_hand_observations.parquet
code/research/C题数据处理/processed/splits/test_hand_observations.parquet
code/research/第三问/第一版研究/results/prefix_units_train.parquet
code/research/第三问/第一版研究/results/prefix_units_validation.parquet
code/research/第三问/第一版研究/results/prefix_units_test.parquet
```

`verify` 的第三问接口试验也使用前缀库，不能在没有数据时声称该试验通过。入口会在运行前明确列出缺失输入。

恢复已有预处理文件时，请放入以上对应位置；必须使用相同官方数据、记录划分、字段及数值精度。不要用任意合成数据代替论文实验输入。

## 从官方原始包重建

数据来源为比赛提供的 C 题附件。官方题面与后续补充要求已归档，仓库不托管数据下载镜像。取得原始包后：

1. 把内层 `Restocking_Problem_and_Data_EN.zip` 放到 `code/research/C_Problem_Data/C_Problem_Data/`。该路径按原预处理程序约定保留。
2. 如压缩包需要口令，在本地设置环境变量 `SHUWEI_DATA_PASSWORD`，使用比赛实际给出的口令。不要把口令提交到 Git。
3. 在仓库根目录依次运行下列命令。Windows 解包步骤使用系统 `tar`，也可以人工按同样结构解压。需有足够空间容纳完整原始数据和预处理结果。

```powershell
python code/research/C题数据处理/scripts/inspect_package.py
python code/research/C题数据处理/scripts/extract_raw.py
Copy-Item research/C题数据处理/official_updates/record_split.csv code/research/C题数据处理/metadata/Restocking_Problem_and_Data_EN/Restocking_Tasks_and_Constraints/record_split.csv
Copy-Item research/C题数据处理/official_updates/source_segment_index.csv code/research/C题数据处理/metadata/Restocking_Problem_and_Data_EN/Restocking_Tasks_and_Constraints/source_segment_index.csv
python code/research/C题数据处理/scripts/prepare_data.py
python code/research/第三问/第一版研究/scripts/q3_data.py --stage train
python code/research/第三问/第一版研究/scripts/q3_data.py --stage validation
python code/research/第三问/第一版研究/scripts/q3_data.py --stage test
```

上面的两条 `Copy-Item` 使用仓库中的官方补充版 `source_segment_index.csv` 和 `record_split.csv`，在观测预处理和前缀提取前覆盖可能由解包写入的旧元数据。其余第三问官方任务约束文件已经保留。

随后运行 `code/run_delivery.py --mode verify`，再执行 `--mode all`。完整复现入口将重算主要结果并与冻结表对比；冻结模型保持不变，不重训全部历史候选。归档前使用原本地最小缓存运行的复核结果见 `docs/archive/current_verification`；测试后这些样本缓存已移除。上述原始包重建步骤属于恢复流程，未在本次重新下载大数据后运行。

## 目录与历史边界

`code` 是最终交付版，含所需早期依赖模块、C/C++ 数值内核和 Windows x64 DLL。其他系统可能需要 C 编译器，详见 `code/research/delivery_native.py`。只有 Windows x64 / Python 3.14.2 是历史交付验证过的平台。

`research/第一问`、`research/第二问`、`research/第三问` 保存研究过程和基线程序，依赖原始／中间输入；部分早期工具有本机路径。`archive` 中的打包和修订脚本是历史证据，不是当前运行入口。

`FILE_MANIFEST.json` 已为当前去数据版重新生成；`NATIVE_MANIFEST.json` 和科学模型冻结文件原样保留。恢复的样本文件不在归档哈希清单中，因此不会被误报成仓库缺失文件。
