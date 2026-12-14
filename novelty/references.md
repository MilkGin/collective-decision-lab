# 13 与 06 的文献地图

2026-12-13 · A 优先核对新颖性，B 用于方法、基线或边界。核读标注指本次核查到的部分。题名链接通往 DOI、会议页面或 arXiv。列出 arXiv 时按所用版本著录，未据此判断发表状态。

快速入口　[研究建议](README.md) · [可筛选表](references.csv) · [BibTeX](references.bib) · [RIS](references.ris) · [检索式](search_log.csv)

## 13　A · 最先读

### 13.01　Lee 与 Xu（2026）

[Use of aggregated relational data in agent-based modeling](https://doi.org/10.1016/j.socnet.2025.09.004)<br>
Social Networks · 84 · 164-179<br>
核读范围　正文 §4–7 · `LeeXu2026`

把聚合关系数据用于主体模型，讨论接触范围和群体规模等设定如何影响 Axelrod 模型结果。 **用途**　最直接的应用近邻。要给出同一份观测下所有相容布局的决策界限，单说不同网络会产生不同结果已经很弱。

### 13.02　Mossel 与 Ross（2019）

[Shotgun Assembly of Labeled Graphs](https://doi.org/10.1109/tnse.2017.2776913)<br>
IEEE Transactions on Network Science and Engineering · 6(2) · 145-157<br>
核读范围　正文 预印本引理 2.1、2.4 · `MosselRoss2019`

研究给定重叠局部邻域能否拼回标记图，给出阻碍重建和可重建的条件。 **用途**　界定观测等价类。无法重建整图仍可能精确判断一次行动。

### 13.03　Eckles 等（2022）

[Seeding with Costly Network Information](https://doi.org/10.1287/opre.2022.2290)<br>
Operations Research · 70(4) · 2318-2348<br>
核读范围　正文 预印本的查询模型与主结果 · `EcklesEtAl2022`

把网络查询纳入播种成本，研究有限查询下选种的影响力保证和下界。 **用途**　先固定披露协议，问隐藏布局会不会改变已有方案的取舍。若改成主动查询，须同其预算比较。

### 13.04　Breza 等（2023）

[Consistently estimating network statistics using aggregated relational data](https://doi.org/10.1073/pnas.2207185120)<br>
Proceedings of the National Academy of Sciences · 120(21) · e2207185120<br>
核读范围　正文 推论 1–2、图 1 · `BrezaEtAl2023`

说明一定模型和集中条件下，按人报告各类联系数可一致估计一批网络统计量。 **用途**　交代成立条件和观测单位。有限布局的最坏情形不能推翻概率模型下的一致性。

### 13.05　Karhumaki 等（2013）

[On a generalization of Abelian equivalence and complexity of infinite words](https://doi.org/10.1016/j.jcta.2013.08.008)<br>
Journal of Combinatorial Theory, Series A · 120(8) · 2189-2206<br>
核读范围　正文 预印本定义与引言 · `KarhumakiEtAl2013`

按所有长度至多 k 的子词计数定义 k-Abelian 等价。 **用途**　五位连续窗口的直接组合学先例。这里改为环形窗口，再求随机扩散量的可达端点。

### 13.06　Akbarpour 等（2025）

[Just a Few Seeds More: The Value of Network Data for Diffusion](https://doi.org/10.1257/aer.20180798)<br>
American Economic Review · 115(11) · 3713-3748<br>
核读范围　摘要 · `AkbarpourEtAl2025`

在一大类随机网络的独立级联中，额外随机播种与最优播种的比较可能使网络信息价值很小。 **用途**　若有额外预算，必须比较多投几个种子。不能把给定布局的最坏损失直接解读成值得买数据。

## 13　B · 方法和外推边界

### 13.07　Giardini 与 Vilone（2021）

[Opinion Dynamics and Collective Risk Perception: An Agent-Based Model of Institutional and Media Communication About Disasters](https://doi.org/10.18564/jasss.4479)<br>
Journal of Artificial Societies and Social Simulation · 24(1) · 4<br>
核读范围　正文 §3、图 5–6 · `GiardiniVilone2021`

建立灾害风险感知的主体模型，包含异质主体及机构和媒体沟通。 **用途**　说明模拟来源，并单列交互方向、广播强度及目标函数等自定设定。

### 13.08　Breza 等（2020）

[Using Aggregated Relational Data to Feasibly Identify Network Structure without Network Data](https://doi.org/10.1257/aer.20170861)<br>
American Economic Review · 110(8) · 2454-2484<br>
核读范围　摘要 · `BrezaEtAl2020`

用每位受访者各类联系人数拟合网络形成模型，并重访两项实地研究。 **用途**　区分逐人回答、去掉身份后的邻居构成频数、全网类型边数。

### 13.09　Tseng（2026）

[Identifiable link probabilities from aggregated relational data: when does one network suffice?](https://arxiv.org/abs/2609.07077)<br>
arXiv · arXiv:2609.07077<br>
核读范围　摘要 · `Tseng2026`

考察单张网络的聚合关系数据，即使概率模型可识别，恢复连接概率仍可能有非消失误差。 **用途**　区分统计可识别、单次可估性和决策可识别，核查后续版本。

### 13.10　Gleeson（2013）

[Binary-State Dynamics on Complex Networks: Pair Approximation and Beyond](https://doi.org/10.1103/physrevx.3.021004)<br>
Physical Review X · 3(2) · 021004<br>
核读范围　正文 成对近似与主方程 · `Gleeson2013`

比较节点状态和邻居构成的不同近似，研究近似何时准确。 **用途**　将邻居构成作为强基线，避免把增加统计量作为主要贡献。

### 13.11　Lacker 等（2023）

[Local weak convergence for sparse networks of interacting processes](https://doi.org/10.1214/22-aap1830)<br>
The Annals of Applied Probability · 33(2) · 843-888<br>
核读范围　摘要 · `LackerEtAl2023`

研究带标记稀疏图上最近邻相互作用过程的局部弱收敛。 **用途**　引出固定时间与增长时间的区别，环上的有限时间端点还需单独给出。

### 13.12　Raghavan 与 Zhang（2021）

[Weighted target set selection on trees and cycles](https://doi.org/10.1002/net.21972)<br>
Networks · 77(4) · 587-609<br>
核读范围　摘要 · `RaghavanZhang2021`

研究树和环上的带权目标集选择，在环上给出线性时间算法。 **用途**　避免泛称首次精确求解环上扩散。目标集优化和隐藏种子分布的界限是两类问题。

### 13.13　Marshall 等（2011）

[Inequalities: Theory of Majorization and Its Applications](https://doi.org/10.1007/978-0-387-68276-1)<br>
Springer New York<br>
核读范围　书目 专著目录 · `MarshallEtAl2011`

主序、凸凹函数与向量均衡化的经典工具。 **用途**　均衡和集中两端的论证可用主序解释，附录给出直接交换证明。

### 13.14　Blackwell（1953）

[Equivalent Comparisons of Experiments](https://doi.org/10.1214/aoms/1177729032)<br>
The Annals of Mathematical Statistics · 24(2) · 265-272<br>
核读范围　摘要 · `Blackwell1953`

用决策问题比较信息实验，也讨论限制可选行动数的比较。 **用途**　说明固定任务族为什么弱于一切决策任务，避免误用一般充分性。

### 13.15　Montiel Olea 等（2026）

[Decision Theory for Treatment Choice Problems with Partial Identification](https://doi.org/10.1093/restud/rdag015)<br>
Review of Economic Studies · 93(6) · 3981-4011<br>
核读范围　摘要 · `MontielOleaEtAl2026`

研究部分识别下的治疗选择，包括高斯似然下随机化决策的作用。 **用途**　给极小极大遗憾提供参照。本文的无噪声区间公式可直接推导。

### 13.16　Ehm 等（2016）

[Of Quantiles and Expectiles: Consistent Scoring Functions, Choquet Representations and Forecast Rankings](https://doi.org/10.1111/rssb.12154)<br>
Journal of the Royal Statistical Society Series B: Statistical Methodology · 78(3) · 505-562<br>
核读范围　正文 预印本定理 1、§3.3 · `EhmEtAl2016`

用基本阈值评分的混合表示一致评分规则，并讨论 Murphy 图。 **用途**　解释为什么成本均匀积分的收益与平方损失会重复计分，应看逐成本曲线。

### 13.17　Vickers 与 Elkin（2006）

[Decision Curve Analysis: A Novel Method for Evaluating Prediction Models](https://doi.org/10.1177/0272989x06295361)<br>
Medical Decision Making · 26(6) · 565-574<br>
核读范围　正文 净收益与阈值概率 · `VickersElkin2006`

以不同阈值下净收益比较决策策略。 **用途**　借用展示方式。医学风险概率换算不能直接套在意见差上。

### 13.18　Schröder 等（2026）

[Causal Inference on Networks under Misspecified Exposure Mappings: A Partial Identification Framework](https://arxiv.org/abs/2602.03459)<br>
arXiv · arXiv:2602.03459<br>
核读范围　正文 问题设定与识别界 · `SchroederEtAl2026`

研究网络暴露映射错设时的因果效应部分识别。 **用途**　若扩展到干预估计，需处理潜在结果。此处只界定给定模拟器的函数值。

### 13.19　Beaman 等（2021）

[Can Network Theory-Based Targeting Increase Technology Adoption?](https://doi.org/10.1257/aer.20200295)<br>
American Economic Review · 111(6) · 1918-1943<br>
核读范围　摘要 · `BeamanEtAl2021`

实地研究网络选点和技术采纳，证据与需要多次接触的复杂传播相容。 **用途**　为独立边以外的扩展选机制。不能把环上数值当作实地收益。

### 13.20　Witsenhausen（1976）

[The zero-error side information problem and chromatic numbers (Corresp.)](https://doi.org/10.1109/tit.1976.1055607)<br>
IEEE Transactions on Information Theory · 22(5) · 592-593<br>
核读范围　摘要 · `Witsenhausen1976`

研究接收者有旁信息时，零错误传递所需的字母表大小与图着色。 **用途**　图着色的历史来源。本文双方均知道摘要，编码时未知将来查询的期限和成本。

### 13.21　Doshi 等（2010）

[Functional Compression Through Graph Coloring](https://doi.org/10.1109/tit.2010.2050835)<br>
IEEE Transactions on Information Theory · 56(8) · 3901-3917<br>
核读范围　摘要 · `DoshiEtAl2010`

讨论相关源的有损与无损函数压缩，用图着色刻画可合并的消息。 **用途**　把消息数写成色数已有先例，贡献需要来自网络动力学诱导的具体结构。

### 13.22　Basu 等（2020）

[Functional Epsilon Entropy](https://doi.org/10.1109/dcc47342.2020.00041)<br>
2020 Data Compression Conference (DCC) · 332-341<br>
核读范围　摘要 · `BasuEtAl2020`

研究有旁信息且要求控制最大失真的函数编码，以超图描述最小码率。 **用途**　最接近的误差准则。此处按一次给定摘要的确定性最坏遗憾计固定长度，不主张新编码框架。

## 06　A · 最先读

### 06.01　Yang 等（2025）

[LLM Evaluation Panel Selection Based on Cross Assessment and Similarity Matrix](https://doi.org/10.65286/icic.v21i4.11558)<br>
International Conference on Intelligent Computing (ICIC 2025), Poster Volume IV<br>
核读范围　正文 §3.1–3.3、表 1 · `YangEtAl2025`

由预先选定的强模型交叉评分，再结合相似度选评审组。 **用途**　直接覆盖互评选人。须检验本轮取得的席位是否带来下一轮定标权，并与固定参考组对照。

### 06.02　Kaniovski 与 Zaigraev（2026）

[Dynamics of jury competence with correlated judgments](https://doi.org/10.1007/s11238-026-10135-6)<br>
Theory and Decision · 101(4) · 659-678<br>
核读范围　摘要 · `KaniovskiZaigraev2026`

以个体学习轨迹及判断正相关建立动态陪审团模型，比较短期和长期群体能力。 **用途**　排除宽泛的动态相关陪审团主张。这里冻结个体能力，允许评分者和成员更换。

### 06.03　Barberà 等（2001）

[Voting for Voters: A Model of Electoral Evolution](https://doi.org/10.1006/game.2000.0827)<br>
Games and Economic Behavior · 37(1) · 40-78<br>
核读范围　摘要 · `BarberaEtAl2001`

在任成员表决接纳新成员，入会会改变未来的选民集合，研究策略与均衡。 **用途**　制度先例。加入外部真值、客观表现、固定答案和整届替换，明确谁拥有评分权。

### 06.04　Jaffe 等（2016）

[Unsupervised Ensemble Learning with Dependent Classifiers](https://proceedings.mlr.press/v51/jaffe16.html)<br>
Proceedings of the 19th International Conference on Artificial Intelligence and Statistics · 51 · 351-360<br>
核读范围　正文 预印本模型与算法 · `JaffeEtAl2016`

无标签集成学习允许分类器分组依赖，估计依赖结构并组合预测。 **用途**　同源错误已有校正方法。二分类实验应加入依赖修正的无标签基线。

### 06.05　Yin 等（2008）

[Truth Discovery with Multiple Conflicting Information Providers on the Web](https://doi.org/10.1109/tkde.2007.190745)<br>
IEEE Transactions on Knowledge and Data Engineering · 20(6) · 796-808<br>
核读范围　摘要 · `YinEtAl2008`

TruthFinder 迭代估计信息源可信度和冲突事实的真实性。 **用途**　递归地从共识估计可靠性已有先例，应与同批数据的迭代赋权和跨批次交接分开。

### 06.06　Terletska（2026）

[From Agreement to Action: A Reliability Contract for Multi-Judge LLM Assurance](https://doi.org/10.1609/aaaiss.v10i1.43436)<br>
Proceedings of the AAAI Symposium Series · 10(1) · 433-437<br>
核读范围　摘要 · `Terletska2026`

在 JudgeBench 完整样本的 64 次多数票错误中有 7 次全票相同，同时考察了校准和弃答。 **用途**　直接约束风险主张。分开报告全票错占所有题、占全票题和占错题的比例。

### 06.07　DeShong 等（2026）

[Screening LLM Judges Without Ground Truth: A Preliminary Evaluation of an AI Dental Hygiene Coach](https://arxiv.org/abs/2610.24335)<br>
arXiv · arXiv:2610.24335<br>
核读范围　正文 筛查流程与局限 · `DeShongEtAl2026`

以托管评审为参照，通过相似度、偏差和稳健性筛查候选评审，使用合成案例。 **用途**　固定外部参照已被采用。把可更换的参照组设置为唯一政策差别。

## 06　B · 方法和外推边界

### 06.08　Almaatouq 等（2020）

[Adaptive social networks promote the wisdom of crowds](https://doi.org/10.1073/pnas.1917687117)<br>
Proceedings of the National Academy of Sciences · 117(21) · 11379-11386<br>
核读范围　正文 实验 E1、E2 与模拟 · `AlmaatouqEtAl2020`

研究人类如何根据反馈调整社会学习网络及其对集体准确率的影响。 **用途**　动态影响权的近邻。历史答卷不允许改变答案，不能推论人类学习和意见变化。

### 06.09　Lev 等（2024）

[Impartial Peer Selection: An Annotated Reading List](https://doi.org/10.1145/3699824.3699834)<br>
ACM SIGecom Exchanges · 22(1) · 113-117<br>
核读范围　摘要 综述入口 · `LevEtAl2024`

整理同伴互选中参与者自身有入选动机时的公正性研究。 **用途**　定位自评与策略操纵问题。删去本人的一票不能自动保证机制公正。

### 06.10　Alon 等（2009）

[Sum of Us: Strategyproof Selection from the Selectors](https://arxiv.org/abs/0910.4699)<br>
arXiv · arXiv:0910.4699<br>
核读范围　摘要 · `AlonEtAl2009`

研究代理人从自身群体中选出 k 人且可能策略性报告支持关系的问题。 **用途**　可作跨组评价的出发点，受欢迎程度与客观正确率需分别度量。

### 06.11　Miller 等（2005）

[Eliciting Informative Feedback: The Peer-Prediction Method](https://doi.org/10.1287/mnsc.1050.0379)<br>
Management Science · 51(9) · 1359-1373<br>
核读范围　摘要 · `MillerEtAl2005`

借助同伴报告构造促进诚实反馈的评分方法。 **用途**　交代真实激励与离线固定答案的边界。不能从答卷回放推断诚实报告。

### 06.12　Ladha（1992）

[The Condorcet Jury Theorem, Free Speech, and Correlated Votes](https://doi.org/10.2307/2111584)<br>
American Journal of Political Science · 36(3)<br>
核读范围　摘要 · `Ladha1992`

将孔多塞陪审团定理引向相关投票。 **用途**　相关性影响多数票是经典结果，应把贡献落到换届分配规则。

### 06.13　Kaniovski 与 Zaigraev（2011）

[Optimal jury design for homogeneous juries with correlated votes](https://doi.org/10.1007/s11238-009-9170-2)<br>
Theory and Decision · 71(4) · 439-459<br>
核读范围　摘要 · `KaniovskiZaigraev2011`

在同质相关陪审团中研究表决门槛选择。 **用途**　设计固定席位、固定门槛的比较，隔离跨期选人的效果。

### 06.14　Budescu 与 Chen（2015）

[Identifying Expertise to Extract the Wisdom of Crowds](https://doi.org/10.1287/mnsc.2014.1909)<br>
Management Science · 61(2) · 267-280<br>
核读范围　摘要 · `BudescuChen2015`

按个人对群体预测的贡献识别专家并组合小群体。 **用途**　比较历史准确率和边际贡献这两种有反馈的选人方法。

### 06.15　Goldstein 等（2014）

[The wisdom of smaller, smarter crowds](https://doi.org/10.1145/2600057.2602886)<br>
Proceedings of the fifteenth ACM conference on Economics and computation · 471-488<br>
核读范围　摘要 · `GoldsteinEtAl2014`

以历史表现挑选可胜过大群体的小群体。 **用途**　一次性选定小组必须入场，避免把能力筛选误归给重复换届。

### 06.16　Parisi 等（2014）

[Ranking and combining multiple predictors without labeled data](https://doi.org/10.1073/pnas.1219097111)<br>
Proceedings of the National Academy of Sciences · 111(4) · 1253-1258<br>
核读范围　摘要 · `ParisiEtAl2014`

以条件独立等假设从无标签预测中估计可靠性排序并组合。 **用途**　无标签谱方法基线，多选题适配须注明假设变化。

### 06.17　Karger 等（2014）

[Budget-Optimal Task Allocation for Reliable Crowdsourcing Systems](https://doi.org/10.1287/opre.2013.1235)<br>
Operations Research · 62(1) · 1-24<br>
核读范围　正文 预印本任务图与迭代算法 · `KargerEtAl2014`

在预算约束下共同设计众包任务分配与答案估计，考虑短期参与者。 **用途**　强制计算候选回答和评审所用全部票数，比较同预算重新分配。

### 06.18　Kim 等（2025）

[Correlated Errors in Large Language Models](https://arxiv.org/abs/2506.07962)<br>
arXiv · arXiv:2506.07962<br>
核读范围　正文 相关错误度量 · `KimEtAl2025`

在超过 350 个模型的样本中研究共同犯错和错时同答。 **用途**　构造同题错选项打乱实验，分开题目难度和相同错答的贡献。

### 06.19　Kohli（2026）

[Nine Judges, Two Effective Votes: Correlated Errors Undermine LLM Evaluation Panels](https://arxiv.org/abs/2605.29800)<br>
arXiv · arXiv:2605.29800<br>
核读范围　正文 九模型实验 · `Kohli2026`

估算九评审组的有效票数及相关错误造成的信息损失。 **用途**　可加作依赖诊断，标题中的票数仅适用于其数据和估计口径。

### 06.20　Morante 与 García-Rubio（2026）

[Correlation limits the reliability of ensemble decision making with large language models](https://doi.org/10.1007/s44564-026-00040-z)<br>
Discover Informatics · 1(1) · 35<br>
核读范围　摘要 · `MoranteGarciaRubio2026`

将相关二元投票模型与语言模型集成可靠性联系起来。 **用途**　静态投票基线，平均相关系数不足以确定换届过程的吸引域。

### 06.21　Turkmen 等（2026）

[Don't Always Pick the Highest-Performing Model: An Information Theoretic View of LLM Ensemble Selection](https://arxiv.org/abs/2602.08003)<br>
arXiv · arXiv:2602.08003<br>
核读范围　正文 目标函数和选择算法 · `TurkmenEtAl2026`

在预算下以预测集合与真值的互信息选择模型，考察相关性和收益饱和。 **用途**　有标注时加入多样性筛选，区分选择目标与评分权交接。

### 06.22　Xu 等（2026）

[A Judge-Aware Ranking Framework for Evaluating Large Language Models without Ground Truth](https://arxiv.org/abs/2601.21817)<br>
arXiv · arXiv:2601.21817<br>
核读范围　正文 评审可靠性模型 · `XuEtAl2026`

在无真值的模型比较中显式建模评审差异和排名不确定性。 **用途**　候选模型和评审模型应分开。成对偏好结果不能直接套在多选题上。

### 06.23　Zhu 等（2026）

[A Finite-Calibration Regime Map for LLM Judge Panels](https://arxiv.org/abs/2606.01034)<br>
arXiv · arXiv:2606.01034<br>
核读范围　正文 校准与选择协议 · `ZhuEtAl2026`

用有限标注比较不同评审组合与校准器，讨论验证开销。 **用途**　黄金题预算应拆分训练、选规则和最终评估。

### 06.24　Li（2026）

[Calibrate, Don't Curate: Label-Efficient Estimation from Noisy LLM Judges](https://arxiv.org/abs/2605.09702)<br>
arXiv · arXiv:2605.09702<br>
核读范围　正文 实验设计 · `Li2026`

在概率校准目标下比较全体评审与准确率前 k 名。 **用途**　全员是重要基线。概率校准与本轮的硬投票准确率应分别报告。

### 06.25　Wang 等（2024）

[MMLU-Pro: A More Robust and Challenging Multi-Task Language Understanding Benchmark](https://arxiv.org/abs/2406.01574)<br>
arXiv · arXiv:2406.01574<br>
核读范围　摘要 与公开逐题记录 · `WangEtAl2024`

MMLU-Pro 多学科多选题基准，提供本轮使用的历史答案。 **用途**　可验证正确性和制度反事实，无法直接外推到开放式互评、人类投票或策略反应。

## 书目信息说明

Yang 等的会议论文按 PDF 首页列出七位作者。Crossref 只列了首位，页面与索引页码不一致，省去页码。Ladha 条目未补猜页尾。Jaffe 等用 AISTATS 正式书目。若核读作者稿并能确认同名正式版，优先列正式版，章节号以核读版本为准。
