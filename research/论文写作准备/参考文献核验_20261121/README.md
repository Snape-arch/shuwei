# 三问参考文献入口

核验日期：2026-11-21。

已逐项核查40项条目的存在性和书目身份，包括论文、专著、软件、教材和赛题资料。30项有经过核对的DOI；其余采用正式论文集、作者教材、斯坦福目录、软件版本页或本地官方赛题作为依据。没有以“链接打不开”判定文献不存在，也没有给无DOI条目补造DOI。

建议主库18项：16项学术文献、1项CP-SAT软件、1项官方赛题资料。另22项保留为备选及旧建议核查记录。它们不是都要放进最终论文；最终参考文献表应只保留正文或附录实际引用的条目。

1. [逐条核验结果](参考文献逐条核验.md)：每项的完整书目、DOI／原始来源、适用位置与引用边界。
2. [引用位置与写作建议](引用位置与论述边界.md)：按三问研究逻辑安排引用，并给出可直接使用的表述。
3. [纠错记录](纠错与未采用说明.md)：旧建议的作者错误、出版年份辨析、缺失字段补齐以及不应照搬的引用。
4. [建议主库 references_core.bib](references_core.bib)：推荐用于合稿，18项；现稿原有8个引用键全部保留。
5. [完整核验库 references_verified_all.bib](references_verified_all.bib)：40项，供检索和后续按需选用。
6. [备选库 references_optional.bib](references_optional.bib)：22项；与主库无重复，与完整库有重合，不能将三个库同时加载。
7. [当前模板可用的参考文献块](参考文献_可粘贴.tex)：`thebibliography`格式，可直接替换现稿的手工文献块。
8. [机器可读核验目录](audit/verified_catalog.json)：规范化书目信息、原始来源与用途。

本次仅整理引用资料和入口，冻结论文及实验文件保持原版本。合稿时按实际引用次序统一编号；备选库中的真实文献，不等于已经实现了其中的方法。

## 怎样接入LaTeX

现稿使用手工`thebibliography`，可以直接复制`参考文献_可粘贴.tex`中的环境，替换原环境。该文件只含主库18项，不含正文应出现的引用语句；具体放置位置见引用建议。

若改用BibTeX，移除手工`thebibliography`环境，将`references_core.bib`复制到主文件旁，再按模板要求设置样式：

```tex
% 以下plain仅作可用示例，最终以所选模板的样式要求为准。
\bibliographystyle{plain}
\bibliography{references_core}
```

正文使用`\cite{kalman,sarkka}`等引用。只选择一种文献生成方式。正常提交稿不要使用`\nocite{*}`强行列出没有被引用的条目。

## 核验证据与复查

`audit/crossref/`保存29项成功的Crossref原始注册响应；`audit/primary_pages/`保存会议页面、官方软件引用页、版本记录、教材目录及CP-SAT-LP论文的DataCite响应。`verified_catalog.json`将每项条目映射到核验来源。原始服务响应可能只给出缩写作者、起始页或网上首发日期，规范条目按官方页面／原文核对后的值填写。

源文件和生成脚本放在`scripts/`，联网抓取和离线生成分开：

```powershell
python scripts/fetch_crossref.py
python scripts/fetch_primary_sources.py
python scripts/build_reference_pack.py
```

原始接口中的429、Crossref对DataCite DOI的404以及个别站点证书错误保留在记录中。有效来源已补齐：例如CP-SAT-LP由DataCite登记，并能在Dagstuhl官方论文集中逐项核对。`herroelen_rejected_candidate.json`是本次检查中被拒绝的错误候选DOI，不属于文献库；它对应另一篇论文。

检查结果见[audit/validation_summary.json](audit/validation_summary.json)。
