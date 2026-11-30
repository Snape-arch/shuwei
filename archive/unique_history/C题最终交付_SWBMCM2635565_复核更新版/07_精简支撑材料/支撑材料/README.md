# SWBMCM2635565：精简支撑材料

本包只整理支撑材料；没有修改队伍当前的论文、正式AI声明或原上传ZIP。

## 三类内容

1. **01_交互记录**：从本对话可核对的实际用户请求摘录及产物索引；不是完整聊天导出，产物说明不冒充AI原始逐轮回复。
2. **02_AI说明**：当前上传ZIP内的AI_TOOL_USAGE.md原样副本，以及现有工具元数据原样副本。没有重新撰写声明，也没有从旧稿重新生成AI报告。
3. **03_可运行程序**：三问带AI标注的程序、必要的早期依赖模块、C/C++源码和Windows数值库、冻结模型／参数、最小输入缓存、主要结果对照表、绘图脚本及输入。audit_evidence保留两张必要调度对照表和论文所引用的冻结历史记录。

模型、输入与结果对照表属于运行依赖：只保留.py/.c而删除这些文件，会使复现失效。原始官方5.8 GB数据包不重复打包。

## 运行

已验证的平台：Windows x64，Python 3.14.2。依赖锁位于03_可运行程序/requirements_locked.txt。

在解压根目录执行：

```text
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r 03_可运行程序/requirements_locked.txt
.venv\Scripts\python.exe -X utf8 run_delivery.py --mode verify
.venv\Scripts\python.exe -X utf8 run_delivery.py --mode all
```

也可双击03_可运行程序目录中的INSTALL_AND_RUN.cmd；首次安装依赖需要联网。根目录入口转到程序目录执行，原论文中的run_delivery.py命令仍可使用。论文中提到的程序内部相对路径以03_可运行程序为基准。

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
