# 13 与 06 的论文证据和复现实验

> 第三阶段，13 的理论与网络实验、06 的跨任务复验。[方向索引](../README.md) · [隔离复算](../docs/reproduction.md) · [数据说明](../docs/data.md)

2026 年 12 月 13 日　｜　[六页报告 PDF](paper-evidence.pdf) · [离线网页版](paper-evidence.html) · [55 条文献 BibTeX](references.bib)

**先写 13 号的理论初稿。** 同样的局部统计能支持哪些未来决策，可以在三族网络上给出精确判据和渐近界。06 号的两轮主检验均未支持预期的正向交互，值得保留跨任务复验和评分机制分析。下列材料包括实际运行的结果、失败的检验、预先写下的内部方案和事后补充分析。

## 13　能否仅凭网络的局部摘要批准干预

已知图的拓扑，数据持有者知道种子位置。公开带种子标记的局部邻域类型频数，先发一条定长消息，再获知所问的传播期限与行动成本。目标是控制批准或拒绝的收益损失。若期限和成本在发消息时已经确定，直接发一位最佳行动即可。

| 证据与入口 | 可复核的结果 | 对写作的影响 |
|---|---|---|
| [主证明和穷举](theory13/README.md) · [事前协议](theory13/protocol.md) | 环、路径、每个脊柱点挂一片无种子叶的梳状树。固定观察半径与开边率，零遗憾所需最坏附加位数按脊柱长度的平方根增长。固定正容差下存在与规模无关的上界。容差按规模的负幂缩小时为对数平方阶。 | 重点展示同一摘要下可实现的整数布局构造。936 组小规模参数只提供计算核验。 |
| [与既有文献的区别](review13/README.md) · [二阶项推导](review13/second_order.md) | 核查中进一步推出带规模条件的二阶候选结果。已有指数衰减度量熵和有损函数编码工作。 | 送审前优先请同行检查下界构造、二阶项和等价文献。 |
| [60 张树的全部布局](decision13/README.md) · [统一条件的对照](decision13/common.csv) | 243,600 个布局。同一批树，开边率 0.5。只问第 2 步，两族均无超限类。改问第 4 步，位于超限类的布局平均占 62.23% 和 20.89%。 | 统一条件的对照为追加分析。超限表示有成本使该类无法保证损失至多 1 个覆盖百分点，实际损失还取决于成本和真实布局。 |
| [四张公开图](field13/README.md) · [位数证书](field13/certificates.csv) | 84,549 个三种子布局。开边率 0.5、第 2 步，分层摘要在三图上存在反例。四图均未达到 5% 的普遍性门槛。若分层摘要已知，支持所有概率、期限和成本还需 0、2、1、1 位。 | 后一项为事后精确计算。摘要本身分别需 12、9、13、15 位，与从零开始的最优位数相同。没有实地传播观测。 |
| [原始意见动力学的外推](ore13/README.md) | 48 张新图中 44 张的同图排序增益为正。三项规则按绝对成本批准时的收益随成本改变。 | 该模型测量终局意见差的变化，适合作为附录。 |

**可展示的反例。** Davis 二部图上，两个拥有完全相同一跳邻域频数的布局，其期望覆盖率分别为 58.19% 和 55.06%。成本为 56.5% 时，一个应批准，另一个应拒绝。两组都含活动节点。若限制只选三名参与者，最大遗憾降至 0.139 个百分点。见[具体节点与限制检验](field13/README.md)。

## 06　谁来给下一届候选人评分

用 20 个模型的固定选择题答卷回放。主检验比较现任与随机抽取评委的表现，再看这个差距随评分历史变长如何变化。准确率只用于独立校准和事后评价，主选举按同伴答案吻合度计分。

| 证据与入口 | 主要结果，单位为准确率百分点 |
|---|---|
| [三任务交叉评分](jury06/README.md) · [方案](jury06/PLAN.md) · [区间](jury06/inference.csv) | ARC-Challenge、HellaSwag、WinoGrande 三库共 12,432 道去重题，54 个完整题块。现任优势由最近一轮的 +0.683 增至累计历史的 +0.902。前者减后者为 −0.219，95% Welch 区间 [−0.448, +0.011]，分层题块重抽区间 [−0.404, −0.057]。原假设要求至少 +0.5。 |
| [自评机制和第四任务](confirm06/README.md) · [第二轮方案](confirm06/PLAN.md) | 看到前三库的探索差异 +0.908 后，固定自评对交互的影响作为下一项指标。在 TruthfulQA MC1 的 7 个完整题块上为 +0.054，95% t 区间 [−0.148, +0.255]。仍用相同模型。 |
| [独立逐题复算](audit06/README.md) · [区间复核](audit06/intervals.csv) | 另写 C++ 和 Python 程序复算 37 种规则、5,778 个汇总值，最大比例误差约 5.55 × 10⁻¹⁶。 |
| [前三库来源](extra06/README.md) · [第四库来源](confirm06/data/README.md) | 逐题输入另存，仓库保留来源版本和原文件校验值。按数据说明可从上游重建。未打包完整题干及原始模型日志。 |

三任务等权。重复题序在块内先平均。区间只反映这些模型和分组条件下的题块差异。没有测量人在得知规则后如何作答，也未检验模型能否策略性改变行为。下一步若继续，优先取得评分者与候选人分离、拥有独立真值的评审数据。

## 阅读和复算顺序

- [55 条合并书目](references.bib) 包括[前轮 47 条中文注释](prior47.csv)和[补充 8 条的对照说明](review13/README.md)。补充检索记录见 [search.csv](review13/search.csv)。基准数据的原始论文与版本按各数据目录列出。
- 方案及其 SHA-256 在本地保存，未在第三方平台注册。1 个覆盖百分点、5% 布局比例、0.5 个准确率百分点均为这次筛选论文主张采用的判断线，缺乏外部成本依据。复算时先保留原始副本，运行脚本可能改写同名结果表。
- 在项目根目录执行第一条命令。最后两项检查需先恢复[逐题输入](../docs/data.md)。[check_report.py](check_report.py) 从表格核对关键数字，完整独立复算的方法在各目录 README 中。

```bash
python lab.py verify
cd study
python check_report.py
(cd extra06 && python verify.py)
(cd confirm06/data && sha256sum -c SHA256SUMS)
```

本次运行使用 Python 3.12、NumPy 2.3.5、pandas 2.2.3、SciPy 1.17.0 和 g++ 14.2。公开图另按 [requirements.txt](field13/requirements.txt) 安装依赖。理论验证只用标准库。重算意见模拟需要 OpenMP。重取外部答卷另需 DuckDB 和 curl。下列命令用于已恢复答卷的 study 目录副本，会写入当前副本。日常工作优先使用仓库根目录的 lab.py。

```bash
set -e
(cd theory13 && python bounds.py && python verify.py)
(cd review13 && python second_order.py)
(cd decision13 && python exact.py && python common.py && python sharpen.py && python summarize.py)
(cd field13 && bash reproduce.sh)
(cd ore13 && bash compute.sh && python evaluate.py)
(cd jury06 && python replay.py && python replay.py stress && python effects.py && python bridge.py && python interpret.py)
(cd confirm06 && python holdout.py && python compare.py)
(cd audit06 && python literal.py)
python check_report.py
```

[报告文字源文件](report/summary.md) 和绘图脚本放在 report 目录。在 study 目录运行 `bash report/print.sh` 需要 Matplotlib、Pandoc、Playwright、Chromium 及 Noto Sans / Serif CJK 字体。直接读 PDF 或 HTML 无需以上工具。
