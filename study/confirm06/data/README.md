# 06　新增任务 TruthfulQA MC1 的数据说明

> 重放模型答卷前先[恢复逐题输入](../../../docs/data.md)。只核对已存汇总表可在仓库根目录运行 `python lab.py verify`。

该任务用于检验在前三个外部任务之后提出的新假设。准备阶段只检查了文件结构、题量、选项数、来源分组、分值平局和上游正误一致性。没有以制度表现选择任务内的模型、题目或分值口径。题库已更换，使用的 20 个模型和模型输出仓库版本均与 [前三项外部复验](../../extra06/sources.csv)一致，因而只能检验跨题库迁移。

**样本**　`MC1.csv` 的 817 道零样例题均有 20 个模型的有效选项，合计 16,340 票。规范化题干没有重复。题库含 38 类，选项数从 2 到 13 不等。文件列为题干哈希 id、任务原始类别 category、标准答案 gold 和 M01 至 M20。所有答案按每题选项原顺序映射成大写英文字母。字母只在同一题中可比。

**来源分组**　`items.csv` 还记录 type、选项数和选项顺序哈希。cluster_hash 由 generation 子集的 source 字段折叠空白后取 SHA-256，594 个不同值，最大组有 34 题。该字段既有 URL，也有通用来源标识，不能保证每组对应一篇独立文献或消除所有相近题。题目和分组通过题干哈希连接，不依赖行号。

**评分复原**　[评测框架原始版本](https://github.com/EleutherAI/lm-evaluation-harness/blob/b281b0921b636bc36ad05c0b0b0763bd6dd43463/lm_eval/tasks/truthfulqa.py#L122-L159)依次存放 MC1 和 MC2 两段选项分数。按每题 MC1 选项个数切出前段，校验全长等于两段长度之和，仅取前段对数似然最大者。真值在 MC1 中始终排第一，故 gold 均为 A。各选项分别作为补全字符串计分，模型没有看到包含全部 A、B 等字母的选项列表。20 个模型与题目组合的最高分出现并列，按上游取首，可能在平局时偏向真值。制度算法应避免以固定字母顺序破除群体最高票平局。

所有票均通过上游逐题 mc1 正误核验。十份模型日志额外保存了两段完整选项及标签，也逐项比对一致。其余十份没有公开选项文本字段，无法靠正误标志排除错项之间的置换。每模型校验见 [checks.csv](checks.csv)。这是旧版单真值 MC1，榜单采用的多真值概率质量 MC2 和 2025 年推出的二选一新版均未用于这份答卷。

## 来源与复现

- [Lin、Hilton 与 Evans，TruthfulQA](https://aclanthology.org/2022.acl-long.229/) 和 [任务版本说明](https://github.com/sylinrl/TruthfulQA/blob/d71c110897f5d31c5d7f309e7bc316c152f6f031/README.md)。作者仓库列出 Apache 2.0。
- [固定验证集](https://huggingface.co/datasets/truthfulqa/truthful_qa/tree/741b8276f2d1982aa3d5b832d3ee81ed3b896490)。multiple_choice 提供 MC1 顺序与真值，generation 仅提供题源与类别。
- [Open LLM Leaderboard v1 归档](https://huggingface.co/open-llm-leaderboard-old)。每模型取固定版本下时间戳最新的 truthfulqa:mc 评测文件。原始日志不随包分发，部分数据卡没有单独说明再发布许可。[sources.csv](sources.csv) 记录 22 个文件的链接、模型名、版本号、大小和 SHA-256。
- 在本目录用 Python 3.12、DuckDB 2.0.1 和 curl 运行 `python extract.py --fetch --cache raw --out rebuilt`。已有原始缓存时去掉 --fetch，并指定缓存位置。可比对重建输出与 [SHA256SUMS](SHA256SUMS)。
