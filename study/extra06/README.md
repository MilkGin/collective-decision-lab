# 06 外部复验的答卷来源与质量检查

> 重放模型答卷前先[恢复逐题输入](../../docs/data.md)。只核对已存汇总表可在仓库根目录运行 `python lab.py verify`。

这批选项来自 Hugging Face 的 [Open LLM Leaderboard 第一版归档](https://huggingface.co/spaces/open-llm-leaderboard-old/open_llm_leaderboard)及三个公开题库。共 20 个固定模型、12,432 个去重题干、248,640 个模型与题目组合。没有新模型调用。所有任务都采用候选项的条件对数似然，和上一轮模型生成字母的答题方式有差别。

| 输入 | 原始切分 | 题数变化 | 每题选项数 | 上游正式口径 |
|---|---|---|---|---|
| `ARC.csv` | [ARC-Challenge test](https://huggingface.co/datasets/allenai/ai2_arc/tree/210d026faf9955653af8916fad021475a3f00453/ARC-Challenge) · 25-shot | 1,172 → 1,168 | 四选 1,161 题、三选 4 题、五选 3 题 | `ARC_norm.csv` |
| `HS.csv` | [HellaSwag validation](https://huggingface.co/datasets/Rowan/hellaswag/tree/218ec52e09a7e7462a5400043bb9a69a41d06b76/data) · 10-shot | 10,042 → 9,997 | 四选 | `HS_norm.csv` |
| `WG.csv` | [WinoGrande XL validation](https://huggingface.co/datasets/allenai/winogrande/tree/01e74176c63542e6b0bcb004dcdea22d94fb67b5/winogrande_xl) · 5-shot | 1,267 → 1,267 | 二选 | WG.csv |

## 如何选取并核对

1. 候选顺序及规则见 [candidate_order.txt](candidate_order.txt)、[cohort.md](cohort.md) 和 [cohort.sha256](cohort.sha256)。在批量抓取前检查了 Qwen1.5-7B 的样例结构和单行记录。针对不同架构和规模手选候选，取前三个任务记录都完整的前 20 个模型。每个模型和任务按归档路径取时间戳最新的记录。排除 5 个在相应公开端点未取到文件的候选及一名最新 ARC 和 HS 仅有十条记录的候选，至名单第 26 位即满额。没有按正确率或制度效果筛选。日期与哈希是本地记录，未在外部登记。详情见 [selection.csv](selection.csv)。
2. [sources.csv](sources.csv) 记录了每个模型列、任务名、HF 仓库版本、文件大小、SHA-256 和固定下载链接。3 个原题文件和 60 个模型任务文件合计 1,336,313,651 字节。各任务使用原始答案，按选项原序映射为 A 至 E。按[评测框架版本](https://github.com/EleutherAI/lm-evaluation-harness/tree/b281b0921b636bc36ad05c0b0b0763bd6dd43463)处理题干，折叠空白并统一大小写，再用 SHA-256 建键。剔除同一任务中规范化题干重复的所有行，包括可能具有不同选项的同题干题目。确认所有剩余键覆盖全部模型，各表按哈希排序，表间不依赖原文件的行号。
3. 标准表对原始候选项分数直接取最大值。按[官方榜单口径](https://huggingface.co/spaces/open-llm-leaderboard-old/open_llm_leaderboard/blob/a9e9888df143423aa669ffbb531e8c183f53bce9/src/display/about.py#L64)，ARC 与 HS 另将对数似然除以处理后选项的 Python 字符数再取最大值，见[源码](https://github.com/EleutherAI/lm-evaluation-harness/blob/b281b0921b636bc36ad05c0b0b0763bd6dd43463/lm_eval/base.py#L729-L730)。WG 比较两种填空下相同后续片段的分数。完全平分时按框架取顺序在前者。原始分数平分 530 次，字符归一后平分 44 次。
4. 全部 248,640 个直接取最大值的判断，以及 223,300 个长度归一后的判断，分别与上游逐题 acc 和 acc_norm 标志对照，没有发现正误分歧。日志提供选项文本和标准答案时额外逐一核验其顺序及标签。部分日志未提供这两项，仍能检查每个候选分数的个数、有限性和最后的正误。后者无法独立排除错误选项之间的重排。两种口径复用原始分数，不应相加计算独立样本量。逐模型逐任务的核对数见 [checks.csv](checks.csv)，输出文件哈希见 [summary.csv](summary.csv)。
5. 与[此前 MMLU-Pro 的一个原始完整答卷档案](https://github.com/TIGER-AI-Lab/MMLU-Pro/tree/f418b116db00b065c2aea046518d8fcf74d39872/eval_results)中的 12,032 条记录比较。去掉 ARC 的提示模板和 HS 的活动分类前缀，按小写单词序列比较。完全一致的题干 0 个，连续五词片段集合的 Jaccard 相似度达到 0.8 的也为 0 个。短于五词的整条序列作为一个片段。详见 [overlap.csv](overlap.csv)。该检查不能排除语义改写、同源素材或模型训练期接触过公开试题。

## 字段与不确定性

- 五份投票表的前三列是 id、category、gold，其余 M01 到 M20 为模型选项字母，列与模型映射在 [sources.csv](sources.csv) 中。没有填补缺失值。
- `items.csv` 含上游题号、类别、来源组、聚类键、选项数及选项顺序哈希。HS 的 upstream_id 仅在 category 内唯一，须使用 id 联表。HS 中 wikiHow 有 6,754 题，ActivityNet 有 3,243 题。cluster_hash 按原始 source_id 分组，共 8,362 个来源，可避免同一视频或文章分布在不同留出组。
- WG 的 cluster_hash 按忽略顺序和大小写的选项对归类，共 821 类。这样能把许多最小改写对放在一起，也可能将不同题误归为一组。ARC 的 cluster_hash 就按题号生成，subgroup 是题号前缀。任何一个聚类规则都不能保证内容完全独立。
- 这是同一有限模型池的跨题库复验。家族重叠、相近的预训练数据、评测时间和上下文长度差异均可能影响结果。HellaSwag 的两个来源是同一评测的两个子样本。累计评分与换届的效果也可能受对数似然长度偏好影响，应并列查看原始表和榜单口径，不能依据效果重新选口径。

## 离线检查及重建

在本目录运行 `python verify.py`，只需要 Python 标准库即可核验哈希、字段、题量、选项和核对表。完整重建需 Python、curl 和 DuckDB。此次实测 Python 3.12.14、DuckDB 2.0.1，独立重建的九份结果表逐字节一致。复现时可执行下列命令，将缓存和结果分开保存。

```bash
python -m pip install duckdb==2.0.1
python derive.py --fetch --cache raw --out rebuilt
python overlap.py --fetch --cache raw --out rebuilt
```

若已有原始缓存，省略 --fetch 并指定对应的 --cache 路径。原始文件依据固定版本 URL 下载，脚本会核验 SHA-256。原始缓存和模型推理文本未包含在研究包内。

## 引用与再分发边界

- [Clark 等，2018，ARC](https://arxiv.org/abs/1803.05457)。[数据卡](https://huggingface.co/datasets/allenai/ai2_arc/blob/210d026faf9955653af8916fad021475a3f00453/README.md)所列许可为 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)。本次提取并重编码标准答案，删除重复题干，未附原题。
- [Sakaguchi 等，WinoGrande](https://arxiv.org/abs/1907.10641)。[上游说明](https://github.com/allenai/winogrande#license)注明数据为 CC BY，Apache 2.0 仅适用于其代码。
- [Zellers 等，2019，HellaSwag](https://aclanthology.org/P19-1472/)。[HF 数据卡](https://huggingface.co/datasets/Rowan/hellaswag/blob/218ec52e09a7e7462a5400043bb9a69a41d06b76/README.md)写有 MIT，但其所链原 GitHub 仓库受 [wikiHow 相关删除通知](https://github.com/github/dmca/blob/master/2026/09/2026-09-14-wikihow.md)影响。本次使用 HF 公开文件抽取题号和字母，未复制原文到交付目录。发表时宜提供统计结果和重建代码，并另行核查涉及的素材许可。
- 预测日志来源为 [Open LLM Leaderboard 归档数据集](https://huggingface.co/open-llm-leaderboard-old)与 [EleutherAI 评测框架](https://github.com/EleutherAI/lm-evaluation-harness)。部分日志卡没有写明再分发许可，不应假设全部原始日志都可自由再发布。
