# 多智能体系统的网络结构、通信拓扑与可靠性：欠探索的数学选题（含极值渗流/随机图近邻）

调研日期：2026-12-16。本笔记只做文献核查与选题拟定，**没有运行任何实验、计算或证明**；所有"第一周结果"均为计划，不含数值结论。

**核查等级标注**（每条事实后标注）：
- 【全文】＝下载了 arXiv PDF 并读到了所引段落；引号内为原文。
- 【摘要】＝通过 arXiv API 核对了标题、作者、日期与摘要原文。
- 【网页】＝用抓取工具读了该网页，内容经小模型转述，引号内的短语以转述为准。
- 【检索摘要】＝只见到搜索引擎返回的摘要，未打开原文，可信度最低。
- 【记忆】＝仅凭记忆、未核实，只出现在 Gaps 或 Inferences 中。

**候选题索引**（按"与团队工具箱契合度 × 文献稀薄度 × 开放性证据强度"的主观排序；排序本身是推断）：

| 编号 | 候选题 | 所在小节 | 开放性证据 | 拥挤度 | 工具箱迁移 |
|---|---|---|---|---|---|
| C1 | 2D 规则网格（有界扇入分层管线）上噪声广播不可能性：补齐中间噪声区间 (δ0, ≈0.105) | 关键问题二 | 两篇论文原文明说 open | 极稀薄（约 4–5 篇） | 高（渗流＋精确 LP 证书＋区间算术＋Lean） |
| C2 | 固定边数的 uniformly most reliable graphs：Heawood / Möbius–Kantor、corank 5–6 猜想、立方候选库 | 关键问题五 | 多篇原文列出猜想 | 稀薄（40 年约数十篇，2022–2026 约 7 篇） | 高（小图穷举＋多项式精确比较＋Lean） |
| C3 | 鲁棒性最优度分布的"无穷相变级联"（Barth–Gross）严格化 | 关键问题五 | 物理论文仅局部稳定性论证 | 极稀薄 | 极高（就是团队现有工具），但有与已做工作重叠的风险 |
| C4 | 代际社会学习的 aggregative efficiency 极值问题（每代至多聚合几个信号） | 关键问题二 | 原文数值猜测＋明说 open | 稀薄（经济理论约十余篇） | 中高（小网络穷举＋精确高斯递推） |
| C5 | 辩论＝图上相互作用 Pólya 罐：在边/轮数预算下多数表决正确率的极值图 | 关键问题一 | 无人陈述该极值问题（推断） | LLM 侧拥挤但无定理；数学侧稀薄 | 中高（小图精确马氏链＋稀疏图分支过程） |
| C6 | 一比特接力链的 information velocity（交接链/传话游戏的干净模型） | 关键问题四 | 多篇原文明说 open | 稀薄（约 10 篇） | 中（信息论为主） |
| C7 | 智能体链的 hazard 模型与不完美校验器的最优放置（链/DAG，相关失效） | 关键问题三 | 有缺口但 2026 年快速变挤 | 快速变挤 | 中低（DP/组合优化，可 Lean） |
| C8 | 细致平衡约束下、给定行和的 R0 与最终规模的 sharp 界（Bizzotto–Ball–Britton 缺口） | 关键问题五 | 摘要原文明说 not sharp | 极稀薄，但团队可能已覆盖 | 极高 |

建议避开（理由见各节）：G(n,p) 上 majority dynamics 猜想（2026 年已被推进到 pN ≥ N^ε）；纯经验的拓扑学习方法（G-Designer 一类）；LLM 评审团相关误差（2026 年论文密集）。

## 关键问题一：LLM 多智能体系统的通信拓扑——有没有关于"预算下最优拓扑"的定理或猜想？

### Takeaway
2024–2026 年学习/优化通信图的 LLM 论文很多，但我核查到的都把"最优拓扑"写成一个待学习的目标函数，而没有给出预算约束下的最优性定理或明确猜想；唯一干净的理论模型是 Choi–Zhu–Li 的 Dirichlet–多项式（Pólya 罐）辩论模型及其鞅定理，它在一般图上的极值问题无人陈述，是可切入的缺口（C5）。

### Cited Findings
**LLM 拓扑方法（动机，无定理）**
- G-Designer（Zhang 等，2024，ICML 2025）用变分图自编码器为每个任务解码一个通信图，并加稀疏正则；检索摘要中未见任何最优性定理。【检索摘要＋摘要核对标题作者】— [arXiv:2410.11782](https://arxiv.org/abs/2410.11782)
- AgentPrune（ICLR 2025）把系统看成时空消息传递图并做一次性剪枝以省 token；检索摘要称其片段中没有定理或预算保证。【检索摘要】— [ICLR 2025 论文 PDF](https://proceedings.iclr.cc/paper_files/paper/2025/file/bbc461518c59a2a8d64e70e2c38c4a0e-Paper-Conference.pdf)
- 立场论文 Yang 等（2025）把拓扑综合写成 G* = argmax R(T,G) − λ·C(G)（任务回报减通信成本），这是表述而非结果；摘要自称 MAS 拓扑"remains largely unexplored"。【摘要；公式来自检索摘要】— [arXiv:2505.22467](https://arxiv.org/abs/2505.22467)
- Shen 等（2025）用因果框架做经验研究，结论是"moderately sparse topologies ... typically achieve optimal task performance"，属经验发现。【摘要】— [arXiv:2505.23352](https://arxiv.org/abs/2505.23352)
- HieraMAS（Yao、Li、Shen，2026）给的是 Hoeffding 型"选出最优图所需样本数"界，前提是候选池里已含最优图；不是消息预算下界。【检索摘要＋摘要核对标题作者】— [arXiv:2602.20229](https://arxiv.org/abs/2602.20229)
- Kim 等 "Towards a Science of Scaling Agent Systems"（2025-12，v3 于 2026-04）：v3 摘要报告 260 个配置、五种架构、交叉验证 R²=0.373 的**预测模型**，并称"architectures without centralized verification tend to propagate errors more than those with centralized coordination"；是拟合而非定理。【摘要】— [arXiv:2512.08296](https://arxiv.org/abs/2512.08296)
- 同一论文早期版本的检索摘要给出"独立架构误差放大 17.2×、集中式 4.4×"与 180 个配置、R²=0.524；这些数字与 v3 摘要不一致，说明版本间有改动，引用时需指明版本。【检索摘要】— [arXiv:2512.08296v2 HTML](https://arxiv.org/html/2512.08296v2)

**唯一干净的理论模型：辩论的鞅定理**
- Choi、Zhu、Li（NeurIPS 2025）把通信结构建成无向图 G，每个智能体的信念为 Dirichlet 参数 α，回答从 Dirichlet–复合–多项式分布抽样，观察邻居（含自己）回答的计数向量 c 后按 α ← α + c 更新。【全文】— [arXiv:2508.17536](https://arxiv.org/abs/2508.17536)
- 其 Theorem 2：若邻居上一轮对正确答案的平均信念等于自己的信念，则 {p_{i,t}} 是鞅，E[p_{i,t} | α_{t−1}] = p_{i,t−1}；作者指出这与经典 Pólya 罐密切相关，并说该等式在"agents are homogeneous and fully-connected"时成立。【全文】— [arXiv:2508.17536](https://arxiv.org/abs/2508.17536)
- 摘要的结论是辩论"induces a martingale over agents' belief trajectories, implying that debate alone does not improve expected correctness"。【摘要】— [arXiv:2508.17536](https://arxiv.org/abs/2508.17536)
- 后续工作对该结论有争议：检索摘要称一篇 ACL 2026 Findings 论文主张置信度加权更新可打破鞅限制，另有 Hu 等（2025）在其假设下证明辩论优于初始多数表决。【检索摘要，未核实原文】— [ACL Findings 2026.1694](https://aclanthology.org/2026.findings-acl.1694.pdf)

**数学侧最近邻：图上的相互作用罐**
- Kaur、Sahasrabudhe（J. Appl. Probab. 2025）研究有限有向网络上的相互作用罐，分类了颜色比例几乎必然收敛到确定极限的抽样/强化方案与网络，并给出同步条件与涨落。【摘要】— [arXiv:2312.02096](https://arxiv.org/abs/2312.02096)
- Melchionna（2023）的耦合 Pólya 罐观点传播模型：证明系统由离散随机热方程支配并达成共识。【摘要】— [arXiv:2307.00615](https://arxiv.org/abs/2307.00615)
- 2026 年还有两篇 Bandyopadhyay–Das（无穷图、有限祖先 DAG 上的相互作用罐）与 Qin（可数网络上弱强化罐的均匀化）。【仅核对标题作者日期】— [arXiv:2611.08611](https://arxiv.org/abs/2611.08611)；[arXiv:2608.21931](https://arxiv.org/abs/2608.21931)；[arXiv:2610.11780](https://arxiv.org/abs/2610.11780)

### Inferences
**候选 C5：辩论作为图上相互作用 Pólya 罐的极值拓扑**
- (1) 问题陈述（我的拟定）：n 个智能体、K 个答案，初始 α_i 独立同分布，按 Choi–Zhu–Li 的更新在图 G 上跑 T 轮。记 A_T(G) 为第 T 轮回答的相对多数为正确答案的概率。(a) 证明或证伪："对所有连通图 G 与所有 T，A_T(G) ≤ A_0"（辩论永不胜过直接表决）；鞅定理只控制期望信念，多数表决正确率是其非线性泛函，所以这不是推论。(b) 在 m 条边、T 轮的预算下，刻画使 A_T(G) 最大的图；对异质智能体（α 不同）给出星形/分层何时严格优于空图的阈值。(c) 在稀疏随机图上用局部树极限给出 A_T 的不动点方程。
- (2)(3) 最近文献与开放性：见上。我没有找到任何论文陈述 (a) 或 (b)；Theorem 2 的条件在非完全图上一般不成立，原文只在同质全连接情形断言等式成立，这本身就是缺口。"无人陈述"是基于一轮检索的推断，不是穷尽性结论。
- (4) 拥挤度：LLM 侧每月都有拓扑/辩论论文，但几乎全是经验性的；数学侧相互作用罐约二十余篇，关注收敛与同步而非"表决正确率的极值图"。
- (5) 可行性：n ≤ 7 的所有图可穷举，状态是整数向量，小 T 下可用有理数精确计算 A_T(G)；第一周目标是 n ≤ 6、K = 2、T ≤ 3 的全表，从中找到 (a) 的反例或提出精确猜想，并对完全图给出闭式。迁移：小图穷举与精确算术直接可用，稀疏随机图上的分支过程不动点可用；非齐次核只在异质群体的平均场极限里用得上。LLM API 只需少量调用来检验模型假设。
- (6) 主要风险：答案可能平凡（同质时空图最优）；DCM 模型对真实 LLM 的保真度受质疑，论文可能两头不讨好（数学上太玩具、LLM 上太理想化）。

其他推断：
- "消息/token 预算下最优拓扑"在 LLM 文献中只以目标函数形式出现；我没有见到任何以定理或猜想形式陈述的版本，因此若要做这一方向，只能自建模型（C5、或关键问题二的 C1/C4）。

### Gaps
- 未打开 GPTSwarm、MacNet、AgentPrune 的正文与附录，不能排除其中有局部性的命题；"无定理"的判断来自检索摘要。
- Hu 等（2025）"辩论优于多数表决"的定理、以及 ACL 2026 那篇打破鞅限制的论文，我都没有核实原文与假设。
- 未检索 DeGroot 模型在边预算下的谱隙极值问题（与 fastest mixing Markov chain、Ramanujan 图相关，【记忆】），无法判断它是否仍开放。

## 关键问题二：经典但稀薄的近邻——社会学习的网络设计、噪声广播与含噪元件的可靠计算

### Takeaway
最强的一个候选在这里：Makur–Mossel–Polyanskiy 关于 2D 规则网格上噪声广播不可能的猜想，小噪声端已被 Bresler–Guo–Polyanskiy 用精确有理证书解决，原文明说中间区间 (δ0, ≈0.105) 仍开放且缺少单调性结果，这正是区间算术/精确 LP 证书能做的事（C1）。社会学习侧，Dasaratha–He 的"每代至多聚合约两个信号"只对对称网络证明，一般网络只有数值证据（C4）。

### Cited Findings
**C1 相关：有界度 DAG / 2D 网格上的广播**
- 模型（Makur、Mossel、Polyanskiy，2018）：单源无穷 DAG，第 k 层每个节点读取上一层的输入并发出一个比特，每条边以概率 δ 翻转，目标是从任意深的一层以优于 1/2 的错误率恢复源比特；作者称它是"a natural model of noisy computation"。【摘要】— [arXiv:1803.07527](https://arxiv.org/abs/1803.07527)
- 同文证明存在有界度、层大小 ω(log k) 的 DAG 在 δ 足够小时可恢复，相对树有"doubly-exponential advantage"；并证明 2D 规则网格在全 AND 或全 XOR 时对任何 δ ∈ (0,1/2) 都不可恢复。【摘要】— [arXiv:1803.07527](https://arxiv.org/abs/1803.07527)
- 随机 DAG（Makur、Mossel、Polyanskiy，IEEE Trans. IT 2020）：入度 d ≥ 3、层大小 Ω(log k)、多数函数时确定了临界噪声阈值；d = 2 时对 NAND 有类似结果；并用扩展图给出层大小 Θ(log k) 的显式有界度 DAG。【摘要】— [arXiv:1811.03946](https://arxiv.org/abs/1811.03946)
- 猜想原文（2D 网格论文，2020，2022 修订）："we conjecture that it is impossible to propagate information in a 2D regular grid regardless of the noise level δ and the choice of common Boolean processing function"。【全文】— [arXiv:2010.01390](https://arxiv.org/abs/2010.01390)
- 该文证明了全 AND（用有向键渗流）与全 XOR（用线性码）的不可能性；NAND 写成 Conjecture 1，Theorem 3 只给充分条件：若存在满足三条性质的 cyclic potential function（上鞅），则 NAND 不可能。【全文】— [arXiv:2010.01390](https://arxiv.org/abs/2010.01390)
- 作者自述数值证据不严格："the computer-assisted part of this argument is not rigorous without further careful analysis, because we use floating-point arithmetic to solve the LP"，并说"If we could instead solve an integer LP ... or utilize interval arithmetic, then our feasible solution α∗(δ) would be deemed rigorous"。【全文】— [arXiv:2010.01390](https://arxiv.org/abs/2010.01390)
- 作者还写明没有单调性："we do not know any rigorous monotonicity result which shows that broadcasting is impossible on the NAND 2D regular grid for δ′ ... if it is impossible for a smaller δ"。【全文】— [arXiv:2010.01390](https://arxiv.org/abs/2010.01390)
- 16 个二元门里只需处理四个非平凡情形；结论节列出的未来方向包括：(1) 严格执行 NAND 的方案；(2) 证明 IMP 处理函数的不可能性；(3) 研究 3D 规则网格多数函数下广播是否**可行**；(4) 2D 45° 网格三输入多数。【全文】— [arXiv:2010.01390](https://arxiv.org/abs/2010.01390)
- 关于 3D：原文"it is an interesting open problem to establish the feasibility of broadcasting in the 3D regular grid with majority processing functions"，建议改造 Toom 证明的简化版。【全文】— [arXiv:2010.01390](https://arxiv.org/abs/2010.01390)
- Bresler、Guo、Polyanskiy（2022，v3 于 2023-05）给出一元"多项式系数线性规划"局部可行性的多项式时间算法（d ≥ 2 时 NP-hard），并以计算机辅助证明：存在 δ0 > 0，使 NAND 一维 PCA 对所有 0 < δ < δ0 遍历；且存在 δ0′ > 0，使 2D 网格上对所有 0 < δ < δ0′、**任意**处理函数广播都不可能，"as conjectured by Makur, Mossel and Polyanskiy"。【摘要】— [arXiv:2204.06357](https://arxiv.org/abs/2204.06357)
- 同文 Remark 4 明说只是部分解决："Our result above resolves this conjecture only partially"，理由是"there are no known monotonicity (in the noise magnitude) results for these problems, so it remains possible in principle that an intermediate amount noise could somehow help information propagate"。【全文】— [arXiv:2204.06357](https://arxiv.org/abs/2204.06357)
- 大噪声端：同文称 Evans–Schulman 给出 δ > ≈0.146 时任意二输入门排列都不可能，并用"信息–渗流"联系加有向键渗流阈值的严格下界 0.6231 把 2D 网格的界改进到 δ > ≈0.105；随后写"It remains open to close the gap between our results for small δ < δ0 and these ones for large δ > δ1"。【全文】— [arXiv:2204.06357](https://arxiv.org/abs/2204.06357)
- 同文还给了一个延拓方案：从 δ0 起反复运行算法，每次从上一次保证可行的右端点继续，若右端点最终超过 δ1 则全区间可行；并指出一般的"处处可行性"是 NP-hard。【全文】— [arXiv:2204.06357](https://arxiv.org/abs/2204.06357)
- 附录 C 给出了显式势函数，系数是 δ 的一次式（如 (−4 + 4δ){000} + ...）；正文称输出解是有理系数的 δ 的函数，可行区间端点是显式多项式的最小正根。【全文】— [arXiv:2204.06357](https://arxiv.org/abs/2204.06357)
- 同文另一开放问题：soldier's rule 在任意小噪声下的遍历性，"It remains open whether we can improve the running time for this specific instance of PLP and prove that the soldier's rule is ergodic under BSC noise"。【全文】— [arXiv:2204.06357](https://arxiv.org/abs/2204.06357)
- "信息–渗流"联系的出处是 Polyanskiy–Wu 的强数据处理不等式论文（BGP 引其 Theorem 5）。【仅核对标题作者；引用关系来自 BGP 全文】— [arXiv:1508.06025](https://arxiv.org/abs/1508.06025)

**C4 相关：贝叶斯社会学习的聚合效率**
- Dasaratha、He（首发 2019，v11 于 2026-10）定义 aggregative efficiency 指标；在对称代际网络（每人观察上一代 d 个邻居、同代任两人共享 c 个共同邻居）中给出精确表达式。Corollary 1：任何 d ≥ 2、c < d 的对称网络与最大代际网络的聚合效率同为 (2 − 1/K)·(1/K)，即每代最终聚合 2 − 1/K 个信号。【全文】— [arXiv:1911.10116](https://arxiv.org/abs/1911.10116)
- 原文结论："No matter the size of the generations, social learning accumulates no more than two signals per generation asymptotically"；若观察过去 L ≥ 1 代的所有前人，每代聚合的信号数渐近不超过 4，且该界对任意 K 与 L 成立。【全文】— [arXiv:1911.10116](https://arxiv.org/abs/1911.10116)
- 对称性之外只有部分结果与数值："Numerical results suggest these forces are broader still: in a variety of random networks, the number of signals aggregated per generation always drops below 2 after early generations"；并明说"it is an open question whether similar results obtain when agents only know the distribution over networks"。【全文】— [arXiv:1911.10116](https://arxiv.org/abs/1911.10116)
- 该文引言把"各种社会网络结构如何影响信号聚合效率（学习速率）"称为这一文献的主要开放问题。【检索摘要】— [arXiv:1911.10116v8](https://arxiv.org/abs/1911.10116v8)
- Huang、Strack、Tamuz（Econometrica 2024）：长寿命理性智能体在强连通网络上重复互动，均衡学习速度有一个只依赖私人信号分布的上界，与网络大小和形状无关。【全文】— [arXiv:2112.14265](https://arxiv.org/abs/2112.14265)
- 同文明说下界未知："Currently, we cannot show that equilibrium speed of learning on any connected network is faster than that of a single agent"，且"it remains unknown whether the asymptotic speed of learning is strictly greater than that of one agent who learns on his own"。【全文】— [arXiv:2112.14265](https://arxiv.org/abs/2112.14265)
- 相关前作：Harel、Mossel、Strack、Tamuz "Rational Groupthink"；Dasaratha–He "Network Structure and Naive Sequential Learning"（Theoretical Economics 2020）；Mossel、Neeman、Tamuz 的 majority dynamics 与信息聚合。【仅核对标题作者与期刊】— [arXiv:1412.7172](https://arxiv.org/abs/1412.7172)；[arXiv:1703.02105](https://arxiv.org/abs/1703.02105)；[arXiv:1207.0893](https://arxiv.org/abs/1207.0893)
- DeGroot 侧：Cheng 等 "Degree-Weighted Social Learning"（2023，v3 于 2025-12）发现更偏向高度数邻居的规则损害 wisdom 但对收敛速度的影响非单调；检索未返回任何"边预算下最优图"的极值定理。【检索摘要＋核对标题作者】— [arXiv:2311.07010](https://arxiv.org/abs/2311.07010)

### Inferences
**候选 C1：2D 网格噪声广播的中间噪声区间**
- (1) 问题陈述：2D 规则网格 DAG（第 k 层 k+1 个顶点，内部顶点两个父节点，边为独立 BSC(δ)，所有二输入顶点用同一布尔函数 f）。目标定理："对所有 δ ∈ (0, 1/2)，全 NAND 网格上 lim_k TV(P⁺_{X_k}, P⁻_{X_k}) = 0。"分解为可证伪的子命题：(a) 由 BGP 附录 C 的显式势函数算出一个显式 δ0（原文只断言存在，我没有在文中找到数值）；(b) 构造覆盖 [δ0, 0.105] 的有限条精确有理/区间证书链；(c) 对 IMP 重复；(d) 若某个中间 δ 的 LP 在所有可及秩下都不可行，则是"中间噪声反而有利"的反常证据。0.105 这个端点按我对原文残缺公式的还原是 δ > (1 − √0.6231)/2，写作时需对照原文核对。
- (4) 拥挤度：直接相关的只有 MMP 三篇加 BGP 一篇，再加 1D PCA 遍历性的老文献；我没有检索到 2024–2026 年的后续。风险是 MIT/Purdue 的原作者组可能在做。
- (5) 可行性：纯 CPU。MMP 的数值实验用 r = 4、秩 3 的 counting form，LP 规模很小；BGP 已有输出有理函数解的算法与延拓方案。第一周：复现 MMP Table I 的浮点 LP，改用精确有理 LP 求解并对若干有理 δ 给出可机器验证的证书，同时从 BGP 附录 C 算出显式 δ0。迁移：有向渗流（AND 情形与大噪声界）、区间算术证书、把"证书 ⇒ 定理"的验证部分放进 Lean，均直接可用；非齐次核与分支过程不动点基本用不上。
- (6) 风险：延拓步长可能随 δ 增大而急剧缩小或需要更高的秩，使 LP 爆炸（BGP 提示一般情形 NP-hard，soldier's rule 实例就因太慢而失败）；BGP 的 Theorem 4 所用的边界条件与"space-homogeneous"设定是否与 MMP 的 Conjecture 1 完全一致，我没有逐条核对。
- 与智能体的关系：这是"每个智能体读两个上游输出、每条消息独立出错、无全局校验"的分层管线能否长期保住一个比特的精确模型；结论（2D 不行、随机 DAG 需 Ω(log k) 宽度）直接给出管线宽度的下界型陈述。

**候选 C4：代际网络聚合效率的极值问题**
- (1) 问题陈述：在 Dasaratha–He 的模型里，每代 K 人、只观察上一代的子集。(a) 证明或证伪："任何（不要求对称的）此类网络渐近每代聚合的信号数 ≤ 2"；(b) 在每人观察数 ≤ d 的预算下求上确界及达到它的观察模式；(c) 网络只知分布时是否仍有常数界（原文明列为 open）。
- (4) 拥挤度：经济理论里做学习速率的约十余篇（Harel 等、Huang–Strack–Tamuz、Dasaratha–He 等），极值/设计视角几乎没有。
- (5) 可行性：高斯信号下信念是线性的，聚合信号数可由协方差递推用有理数精确算出；K ≤ 5 的周期性二部观察模式可穷举。第一周：复现 Corollary 1 的 2 − 1/K，穷举 K ≤ 4 的所有周期 1、2 模式，寻找超过 2 的反例或支持猜想。迁移：小结构穷举与精确算术、证书化直接可用；随机正则观察网络可接分支过程近似。
- (6) 风险：模型假设全理性且网络为共同知识，对 LLM 的解释力是间接的（更像"后继模型版本读取上一代输出"的理想化上界）；发表去向偏经济理论，评审口味不同；v11 在 2026-10 仍在更新，作者可能自己补上一般情形。原文提到在某些代、对"silos"结构可聚合三个以上信号，我没有读清这是否已构成对 (a) 的短期反例。

其他推断：
- "含噪元件的可靠计算"这条线对智能体管线最贴切的现代形式就是 MMP 的 DAG 广播；它把"拓扑（树/网格/随机 DAG/扩展图）"与"可容忍噪声阈值"精确挂钩，比 LLM 文献中的任何模型都干净。

### Gaps
- von Neumann、Pippenger、Hajek–Weller、Evans–Schulman 的原始论文没有打开；Evans–Schulman 的阈值只经 BGP 转引。【记忆】中 Evans–Schulman 还有 k 输入门公式的最大可容忍噪声结果，未核实。
- 未检索到"边预算下 DeGroot 学习最优网络"或"Golub–Jackson wisdom 条件的极值版本"的专门论文；这可能是真的空白，也可能是检索词不对。
- 未检索"抗谣言级联的稳健网络设计"这一子题。
- Golub–Sadler 综述未打开，没有从中摘录开放问题。

## 关键问题三：智能体链/DAG 的误差传播与可靠性——什么是已证的、什么只是拟合、什么极值问题开放？

### Takeaway
长任务成功率的模型目前几乎全是拟合（Ord 的常数 hazard、Hamilton 的 Weibull、METR 的 logistic），2026 年 11 月才出现第一批可识别性定理；校验器放置在 HPC 文献里对链有多项式时间最优解，但"校验器会误报、与生成器误差相关、可检出性沿链衰减、DAG"这些智能体特有的组合尚无干净定理（C7）。这一方向 2026 年下半年明显变挤。

### Cited Findings
**成功率随任务长度的模型：拟合与争论**
- Kwa 等（METR，2025-03，v4 于 2026-07）"Measuring AI Ability to Complete Long Software Tasks"提出 50% 时间跨度指标。【仅核对标题作者日期】— [arXiv:2503.14499](https://arxiv.org/abs/2503.14499)
- METR 的时间跨度是对"成功率–人类完成时间"拟合 logistic 曲线得到的。【检索摘要】— [METR time horizons](https://metr.org/time-horizons/)
- Ord（2025-05）提出常数 hazard（指数生存）模型：任务可视为一长串必须全部成功的子任务，此时 50% 时间跨度就是半衰期；摘要承认该模型是否适用于其他任务集"unknown and an important subject for further work"。【全文】— [arXiv:2505.05115](https://arxiv.org/abs/2505.05115)
- Hamilton（2026-01-23，02-03 更新）对 METR 数据拟合 Weibull：所有模型与人类的形状参数都小于 1，人类约 0.37，前沿模型在 0.6–0.9；BIC 上 Weibull 与 logistic 各胜 7 个模型；作者称要区分尾部差异大约需要 10,000–20,000 个任务。【网页】— [Hamilton 博文](https://gushamilton.github.io/lab/2026/01/23/petos-paradox-ai-agents/)
- Ord（2026-02-04）据此改口，认为 hazard 随任务进行而下降；Weibull 预测的 99% 时间跨度约为 log-logistic 预测的 1/20，而哪个模型正确他说不知道。【网页】— [Ord 博文](https://tobyord.com/writing/hazard-rates-for-ai-agents-decline)
- Herdağdelen（LessWrong，2026-11-16）指出下降的 hazard 可以是混合的假象：模拟"每个任务 hazard 恒定、但难度按估计的离散度分布"得到合并后的 Weibull 形状 0.57，接近 METR 数据的 0.59。【网页】— [LessWrong 帖子](https://www.lesswrong.com/posts/qHztdHtoXixCWAr7z/a-nother-look-at-metr-s-time-horizon-tasks-of-the-same)

**已出现的定理（2026 年下半年）**
- Zhao（2026-11-24）证明可识别性结果："every log-logistic horizon curve with slope beta <= 1 is a mixture of constant-hazard curves, and in a proportional-hazards frailty model every within-task Weibull shape k >= beta produces the same curve"；重复运行可恢复识别："the probability that two runs both succeed is the single-run curve shifted by 1/k on the log2 time axis"；但解读为任务内 hazard 还需"prefix assumption"，而终点数据无法检出对它的违反。【摘要】— [arXiv:2611.32415](https://arxiv.org/abs/2611.32415)
- Itkin（2026-06，v2 于 09 月）把校验建成带接地校正节点的图上延迟共识：给出闭式稳定阈值（延迟为 2 时是黄金比的倒数），并证明一个 coherence 代理目标是超模的，贪心放置达到最优削减量的 1 − 1/e。【摘要】— [arXiv:2606.27409](https://arxiv.org/abs/2606.27409)
- 同文自我限定：该保证不能直接转移到常数强迫下的均方误差，稳定性结果也"not a theorem of bounded nonlinear oscillation"。【全文】— [arXiv:2606.27409](https://arxiv.org/abs/2606.27409)
- Anand、Singh（2026-11）研究带隐藏工具退化的校验分配：在显式单调性条件下刻画双动作阈值策略，受限情形下刻画四动作策略，并称在限制之外找到反例；摘要自述"This is conditional model analysis, not a general mean-field-game result or empirical evidence about deployed LLM systems"。【摘要】— [arXiv:2611.03192](https://arxiv.org/abs/2611.03192)

**经验性的误差传播模型（动机）**
- Singh、Pawar "The Hallucination Snowball"把幻觉建成四状态一阶马氏过程（Raw Fact → Derived → Narrative → Invisible），逐边界逃逸概率 24.6%、48.3%、89.3% 是在一个四智能体金融管线上测得的；交接处设门把幻觉存活率从 58.4% 降到 16.2%。【摘要】— [arXiv:2608.14588](https://arxiv.org/abs/2608.14588)
- Sherlock（Ro 等，2025-11）用故障注入的反事实分析找易错节点再放校验器，是系统论文。【检索摘要＋核对标题作者】— [arXiv:2511.00330](https://arxiv.org/abs/2511.00330)

**经典近邻：HPC 的静默错误校验与检查点**
- Benoit、Cavelan、Robert、Sun "Two-level checkpointing and partial verifications for linear task graphs"：对任务链给出多项式时间的动态规划最优解；partial verification 代价低但召回率 r < 1，保证型校验是 r = 1 的特例。【检索摘要】— [HAL hal-01252400](https://hal.archives-ouvertes.fr/hal-01252400)
- 检索摘要称这些模型只定义召回率、假设检出总是正确（即不建模误报）。【检索摘要】— [PMBS15 论文页](https://www.dcs.warwick.ac.uk/pmbs/pmbs15/PMBS15/abstracts/paper12.html)
- Aupy 等（2013）在静默错误下求使浪费最小的最优检查点周期，考虑检出延迟服从指数分布或由校验机制检出两种模型。【摘要】— [arXiv:1310.8486](https://arxiv.org/abs/1310.8486)

**相关误差使冗余失效**
- Turkmen、Buyukates、Bastopcu（2026-02）用高斯 copula 建模 LLM 的相关误差，给出集成性能的信息论误差下限，并把预算下的集成选择写成互信息最大化。【摘要】— [arXiv:2602.08003](https://arxiv.org/abs/2602.08003)
- Kohli（2026-05）"Nine Judges, Two Effective Votes"：相关误差把九人评审团缩到约两张有效票。【检索摘要＋核对标题作者】— [arXiv:2605.29800](https://arxiv.org/abs/2605.29800)

### Inferences
**候选 C7：不完美校验器在链/DAG 上的最优放置**
- (1) 问题陈述（拟定）：n 步链，第 i 步以概率 q_i 静默出错（q_i 可由 Weibull 型下降 hazard 给出）；k 个校验器，召回率 r、误报率 f，误差一旦越过 j 个交接则召回率乘以衰减因子（Singh–Pawar 式）；校验器与生成器的误差相关系数 ρ。目标是在总调用预算下最大化最终正确概率。待证命题：(a) r = 1、f = 0、ρ = 0 时最优位置使相邻校验器之间的累计 hazard 质量相等；(b) 有可检出性衰减时最优位置严格前移，并给出前移量的闭式；(c) 存在阈值 ρ*，超过后增加同族校验器不如把预算用于重跑；(d) 一般 DAG 上判定最优放置 NP-hard，并刻画目标函数何时子模。
- (2)(3)：HPC 文献解决了"链＋召回率＜1＋无误报"；Itkin 的近似保证只针对代理目标；Anand–Singh 是受限策略类。把误报、相关性、衰减、DAG 合在一起的定理我没有找到（推断，基于一轮检索）。
- (4) 拥挤度：2026-06 至 2026-11 至少有四篇 arXiv 论文（Itkin、Singh–Pawar、Anand–Singh、Zhao）直接落在这一带，另有 Cognitive Cells 等；门槛低、增速快。可识别性一侧已被 Zhao 的定理基本占住，不建议再做。
- (5) 可行性：纯 CPU；链上是小型 DP，n ≤ 12 的 DAG 可穷举。第一周：把 Benoit 等的 DP 推广到含误报与衰减，证明 (a) 并给出 (b) 的两校验器闭式。迁移：精确穷举、区间证书、Lean 可用；渗流与核方法基本不迁移（除非把"误差在 DAG 上的传播"改写成有向渗流，那就并入 C1）。
- (6) 风险：被抢先；模型参数多，容易被评为"又一个 stylised model"；结论可能只是 HPC 结果的直接改写。

其他推断：
- "已证/仅拟合"的划分：常数 hazard、Weibull k ≈ 0.6、logistic 都是拟合；Herdağdelen 的模拟与 Zhao 的定理共同说明，仅凭终点成败数据不能区分"任务内 hazard 下降"与"任务间异质性"。
- Kim 等的"误差放大倍数"是经验度量，目前没有模型能从拓扑推出它；若要给出理论，C1 的 DAG 广播框架是最现成的。

### Gaps
- arXiv API 返回的 2608.14588 的发布日期是 2026-06-22，2608.28606（Cognitive Cells）是 2026-07-08，与编号隐含的 2026 年 8 月不符；我无法解释这一异常，引用这两篇时请再核对。
- Cognitive Cells（arXiv:2608.28606）关于"最优修复间距 k*"的推导只见于检索摘要，未读原文。
- Benoit 等的 DP 递推式与"无误报"假设没有读原文确认；Toueg–Babaoglu 的检查点选择、Young/Daly 公式属【记忆】，未核实。
- 没有找到"相关失效下串并联智能体系统可靠性"的专门数学论文；经典可靠性理论（相依元件、共因失效）未检索。
- METR 2026-11-20 的 Q4 能力更新只在检索结果列表中出现，未打开。

## 关键问题四：组织记忆与交接链（传话游戏式失真、跨代摘要压缩）——有没有稀薄的理论？

### Takeaway
LLM 侧的"传话游戏"研究目前是纯经验的；但信息论里有一个与之同构、且被原作者明确标为开放的干净问题——噪声接力链上传一个比特的 information velocity：BSC 链的最优值连单比特情形都未知（C6）。

### Cited Findings
**LLM 侧（经验）**
- Perez 等（ICLR 2025，v4 于 2026-01）用文化演化的 transmission chain 设计做传话实验，追踪毒性、积极性、难度、长度，发现偏置与吸引子，开放式指令的吸引效应更强。【摘要】— [arXiv:2407.04503](https://arxiv.org/abs/2407.04503)
- Mohamed 等（2025）用迭代翻译实验发现失真随迭代累积，称"degradation is inevitable"但可通过提示缓解。【摘要】— [arXiv:2502.20258](https://arxiv.org/abs/2502.20258)

**信息论侧：information velocity**
- 问题：一长串由 BSC 连接的中继要可靠传一个比特，求跳数与传输次数之比的最优渐近值；由 Polyanskiy 在 2015 年 Simons 研究所信息论项目上提出并命名，Schulman 当场指出 Rajagopalan–Schulman 基于树码的结果蕴含 v(p) > 0。【全文】— [arXiv:2112.07120](https://arxiv.org/abs/2112.07120)
- Ling、Scarlett（IEEE Trans. IT 2022）给出简单确定性协议达到正速度，并证明 v(p) = 1 − Θ(p)（p → 0）与 v((1−δ)/2) = Θ(δ²)（δ → 0）；低噪声时速度可严格高于信道容量。【全文】— [arXiv:2112.07120](https://arxiv.org/abs/2112.07120)
- 其开放问题原文："attaining near-matching bounds for all p remains an open challenge"；结论节："It would be of significant interest to work towards tight upper and lower bounds on the information velocity"；脚注还说"We are not aware of a formal proof that this limit always exists"。【全文】— [arXiv:2112.07120](https://arxiv.org/abs/2112.07120)
- Chen、Wang（2026-04）："the characterization of the optimal IV remains open even for disseminating a single bit, let alone the general case where the message size may scale with the distance"；对 AWGN 链，"when there is no feedback, the understanding remains largely open"。【全文】— [arXiv:2604.13588](https://arxiv.org/abs/2604.13588)
- 同文摘要："even for a tandem of binary erasure channels without feedback, the optimal IV for disseminating multiple (say m) bits remains unknown"；其贡献是刻画 m = o(k^{1/2}) 时的最优值，在全局状态信息下推进到 m = o(k)。【摘要】— [arXiv:2604.13588](https://arxiv.org/abs/2604.13588)
- Domanovitz、Philosof、Khina（2022）对带 ACK 的包擦除链路确定了 information velocity 与到达失败概率的指数衰减率。【摘要】— [arXiv:2201.04257](https://arxiv.org/abs/2201.04257)
- Domanovitz、Khina、Philosof、Kochman（2023）研究带反馈的级联高斯信道。【仅核对标题作者】— [arXiv:2311.14223](https://arxiv.org/abs/2311.14223)
- 两跳情形：Ling、Scarlett "Optimal Rates of Teaching and Learning Under Uncertainty"证明误差指数为 D(1/2 ‖ max(p,q))，与数据处理不等式的平凡逆界吻合，解决了 Jog–Loh 与 Huleihel–Polyanskiy–Shayevitz 的两个猜想。【摘要】— [arXiv:2104.06565](https://arxiv.org/abs/2104.06565)
- 一般网络：Ling、Scarlett（2023）对有向图上的低速率通信给出基于最大流的误差指数上下界，两条消息且信道满足 pairwise reversibility 时吻合，一般相差至多 4 倍；三条消息时存在最大流指数严格次优的例子。【摘要】— [arXiv:2304.02226](https://arxiv.org/abs/2304.02226)

### Inferences
**候选 C6：一比特接力链的 information velocity**
- (1) 问题陈述：k 个中继串联，链路为独立 BSC(p)，每个时刻每个节点发一个比特，v(p) = sup lim k/t（要求终点错误概率趋于 0）。可证伪目标：(a) 证明极限存在；(b) 对具体 p（如 0.01、0.05、0.1）给出带严格证书的上下界，把 Ling–Scarlett 协议中未优化的常数显式化并改进；(c) 确定 1 − v(p) ~ c·p 中的常数 c，或 v((1−δ)/2) ~ c′δ² 中的 c′；(d) 网络版：消除最大流界的 4 倍缺口，或把三消息反例系统化。
- (4) 拥挤度：直接相关约 10 篇，作者群很小（Ling–Scarlett、Domanovitz–Khina 组、Chen–Wang、Polyanskiy 周边）。
- (5) 可行性：CPU 足够。第一周：实现 Ling–Scarlett 协议的精确误差递推，对小 (k, t) 用 DP 在受限中继类（有限记忆/阈值规则）上求最优错误概率，产出一张带区间证书的 v(p) 上下界表。迁移：区间算术与小规模穷举可用；Lean 可形式化有限块长的界；渗流只在擦除信道版本（最后通过渗流式到达时间，Chen–Wang 引用了流体极限文献）沾边；非齐次核不迁移。
- (6) 风险：这是难题，信息论专家十年未解，一周内大概率只能得到常数改进而非精确值；团队需补信息论背景；与"智能体交接"的对应是类比，真实交接是高维摘要而非一个比特。
- 与智能体的关系：每一跳是一次带噪交接，"速度"就是在给定总步数预算下状态能可靠传过多少代；v(p) 可高于容量这一点说明"单比特决策"的交接比"通用信息"的交接更便宜，是有内容的结论。

其他推断：
- 我没有找到针对"跨代摘要压缩"的率失真式理论（例如逐跳压缩的 successive refinement/级联率失真应用于 LLM 记忆）；LLM 侧只有吸引子的经验描述。把 transmission chain 建成马氏核迭代并问"哪些统计量是吸引的"是现成但尚无人做的形式化，不过它更像建模而非极值问题。

### Gaps
- Rajagopalan–Schulman（1994）与 Huleihel–Polyanskiy–Shayevitz（ISIT 2019）、Jog–Loh 的原文未打开，内容经 Ling–Scarlett 与 Chen–Wang 转引。
- 没有检索到 2026 年关于 BSC 链 v(p) 精确值的新结果；不能排除有未被检索到的会议论文（ISIT 2026）。
- 级联率失真、远程信源编码等经典多跳压缩理论未检索。

## 关键问题五：团队结果的极值渗流/随机图近邻中，哪些有明确的近期（2023–2026）开放猜想？

### Takeaway
三条线有白纸黑字的开放陈述且高度复用团队工具：uniformly most reliable graphs（2022–2026 年连续出现反例、纠错与新猜想，C2）、鲁棒性最优度分布的无穷相变级联（物理论证，无严格证明，C3）、Bizzotto–Ball–Britton 在细致平衡约束下的非 sharp 界（C8）。Majority dynamics 的 BCOTT 猜想则已被强组推进到近乎完结，不宜进入。

### Cited Findings
**C2 相关：uniformly most reliable graphs（全终端可靠性，固定 n、m）**
- 定义与背景：UMRG 是在同顶点数同边数的简单图中对所有失效概率 ρ 都使连通概率最大的图；Boesch（1986）猜想只要存在连通图就存在 UMRG，已被 Kelmans、Myrvold 等、Brown–Cox 的反例否定；corank c = m − n + 1 ≤ 4 时成立且 UMRG 已完全刻画。【摘要】— [arXiv:2303.00813](https://arxiv.org/abs/2303.00813)
- Romero、Safe（2023）给出 corank 5 的无穷族反例，顺带否定 Ath–Sobel 猜想（corank 5–8、n ≥ 2c − 2 时存在 UMRG）。【摘要】— [arXiv:2303.00813](https://arxiv.org/abs/2303.00813)
- Romero（2024-12）证明 corank 5 的 UMRG 只有有限多个，"in strong contrast with classes of graphs whose corank is not greater than 4"。【全文】— [arXiv:2412.20684](https://arxiv.org/abs/2412.20684)
- Landgren、Steif（2024）建立新框架，确定 m − n ∈ {1,2,3} 的全部最优图，并指出 Wang 1994 年对 m − n = 3 的结果在 m ≡ 5 (mod 9)、m ≥ 14 的无穷多情形是错的："This erroneous result ... has been cited extensively, without any mistake being detected"，且原证明"fundamentally flawed"。【摘要】— [arXiv:2407.20217](https://arxiv.org/abs/2407.20217)
- 同文猜想：m − n = 4 时一致最优图只对有限多个 m 存在；"for m−n=5, we conjecture that there are again infinitely many uniformly optimal graphs"。正文 Conjecture 1 (a)–(e) 细化为：每个 p-最优图都是 Wagner 图的弱细分、足够大的 p 时唯一、rung/rail 链各自平衡、平均链长之比趋于 √10 − 2；10.2 节另有关于 Petersen 细分的弱化猜想。【全文】— [arXiv:2407.20217](https://arxiv.org/abs/2407.20217)
- Brand、Cohen、Haber、Barzel（2026-03）刻画 p → 0 附近最可靠的图，部分解决 Bourel 等的猜想（适当条件下最大围长正则图最优），证明固定冗余 r、n 充分大时最可靠图是 2(r−1) 个顶点的最可靠立方图的细分，并对 m − n ≤ 19 确定唯一的立方候选；"The general conjecture remains open"。【摘要】— [arXiv:2603.01256](https://arxiv.org/abs/2603.01256)
- 其开放问题原文："The most significant is whether the cubic graphs identified in our database are indeed uniformly most reliable, or whether counterexamples arise beyond the range considered here"；"it would be interesting to determine whether regular graphs of maximal girth also maximize the number of spanning trees"；局限是"reliance on computational enumeration"且若干结果只是渐近的、没有显式的最小图规模界。【全文】— [arXiv:2603.01256](https://arxiv.org/abs/2603.01256)
- Canale、Rela、Robledo、Romero（2020，2022 修订）用平凡割计数法找 UMRG；文中写"It is still an open problem to determine even if Heawood and Cantor-Möbius are UMRGs"（Ath–Sobel 曾猜想 Wagner、Petersen、Yutsis、Heawood、Cantor–Möbius 的特殊细分是 UMRG）。【全文】— [arXiv:2012.04738](https://arxiv.org/abs/2012.04738)
- Rosenstock、Canale（2022）穷举到 9 个顶点，找到一个 9 顶点 18 边、围长 3 的 UMRG（小于 Boesch 1986 年的猜测），提出新猜想：n = 3k + r、n ≥ 5、e = n(n−3)/2 时 UMRG 是 (k−1)C₃ ∪ C_{3+r} 的补图；并把 Boesch 猜想改述为"若 k-正则 UMRG 存在，则它在 k-正则图中围长最大、且最短圈数最少"。【摘要】— [arXiv:2212.03912](https://arxiv.org/abs/2212.03912)
- 综述：Romero "Uniformly optimally reliable graphs: A survey"，Networks 80(4):466–481（2022），第 6 节汇总开放问题。【检索摘要】— [ANII 存档 PDF](https://redi.anii.org.uy/jspui/bitstream/20.500.12381/699/1/1%20%281%29.pdf)
- 两终端版本也在推进：Romero（2026-10）刻画了所有 1-、2-UMRTTG，并对 d ≥ 4、n ≥ 11 证明一大段 m 上不存在 d-UMRTTG。【摘要】— [arXiv:2610.36120](https://arxiv.org/abs/2610.36120)

**C3 相关：鲁棒性最优的度分布**
- Britton、Trapman（2010）：固定均值 μ 与保留概率 p，使巨分支比例最大的分布——Poisson 型随机图中权重集中在 0 与另一个可显式确定的实数；稀疏化配置模型中度集中在 0 与两个相邻正整数。【摘要】— [arXiv:1010.0524](https://arxiv.org/abs/1010.0524)
- Barth、Gross（2023）：配置模型、每个节点度至少为 1、固定平均度 z，随机移除比例 r 的节点后使巨分支最大。摘要称随 r 增大出现"an infinite sequence of continuous phase transitions between different optimal structures"；若优化巨分支中的边比例，则是不连续相变的无穷序列。【摘要】— [arXiv:2311.03187](https://arxiv.org/abs/2311.03187)
- 方法是"a variational argument reminiscent of linear stability analysis"；对 z = 3："We verified that among all three-point perturbations, 1-3-4 is the one that becomes beneficial at the smallest value of a. So, in a network with z = 3, an initially regular degree distribution is optimal against attacks that remove less than 35% of the nodes"，下一次相变在 r ≈ 44%；小 r 时最优为正则图，大 r 时为类星图。【全文】— [arXiv:2311.03187](https://arxiv.org/abs/2311.03187)
- Valente、Sarkar、Stone（PRL 2004）"Two-Peak and Three-Peak Optimal Complex Networks"：固定平均度下，最优度分布至多需要三个不同的度。【检索摘要】— [arXiv:cond-mat/0403679](https://arxiv.org/abs/cond-mat/0403679)
- Chujyo、Hayashi、Hasegawa（2023）用离散/随机扰动的数值比较得出：在变化的度分布中，随机正则图对高度数定向攻击的鲁棒性最优。【摘要】— [arXiv:2301.06291](https://arxiv.org/abs/2301.06291)

**C8 相关：部分已知的下一代矩阵与疫苗分配核**
- Bizzotto、Ball、Britton（2026-02）：多类型 SIR 中只知下一代矩阵 M 的行和或列和时，对一般 M 得到 R0 与最终规模的 sharp 上下界；但在细致平衡情形，"our obtained bounds for R0 are narrower than the general case but still not sharp, and bounds for the final size are only obtained when there are two types of individual"。【摘要】— [arXiv:2602.23885](https://arxiv.org/abs/2602.23885)
- Delmas、Dronnier、Zitt 的无穷维 SIS 疫苗分配系列：把最优分配写成成本–损失的双目标问题并研究 Pareto 前沿（2021）；constant degree 核（正则图极限的类比）下均匀策略的性质与大量（反）直觉例子（2021）；Hill–Longini 关于有效再生数凸/凹性的猜想一般不成立但对可对角对称化矩阵成立（2022）；2025 年仍有三篇新作。【全文（2112.08756、2211.11862 的相关段落）＋核对其余标题】— [arXiv:2103.10330](https://arxiv.org/abs/2103.10330)；[arXiv:2112.08756](https://arxiv.org/abs/2112.08756)；[arXiv:2211.11862](https://arxiv.org/abs/2211.11862)；[arXiv:2503.15960](https://arxiv.org/abs/2503.15960)
- Bayraktar、Chakraborty、Zhang：稠密图序列按 a_ij/n 稀疏化后 k-core 大小为 n·P(分支过程性质 A) + o_p(n)，并可得到 k-core 出现的阈值。【摘要】— [arXiv:2012.09730](https://arxiv.org/abs/2012.09730)

**建议避开：majority dynamics**
- Goel、Sah（2026-09）在 pN ≥ N^ε（任意固定 ε > 0）时证实 Benjamini–Chan–O'Donnell–Tamuz–Tan 猜想，O(1/ε) 天内达到完全一致；此前 Fountoulakis–Kang–Makai 做到 ε = 1/2，Chakraborti–Kim–Lee–Tran 做到 2/5，Jaffe 做到 1/3。【摘要】— [arXiv:2609.14957](https://arxiv.org/abs/2609.14957)

### Inferences
**候选 C2：uniformly most reliable graphs**
- (1) 问题陈述（均可独立证伪）：(a) Heawood 图是 (14,21) 类中的 UMRG；Möbius–Kantor 图是 (16,24) 类中的 UMRG（后者即文献所称 Cantor–Möbius，这一同一性是我的理解，需核对）。(b) Brand 等数据库中 m − n ≤ 19 的立方候选是否确为 UMRG，或在某个 n 出现反例。(c) Landgren–Steif Conjecture 1 的 (a)–(d) 与 m − n = 5 的"无穷多"猜想。(d) Rosenstock–Canale 的补图猜想。(e) 最大围长正则图是否同时使生成树数最大。
- (4) 拥挤度：四十年累计数十篇；2022–2026 我核到 7 篇新作，作者集中在乌拉圭组（Romero、Canale 等）、Landgren–Steif、Brand 等。稀薄但有活跃专家。Romero 2024 的有限性定理是对简单图的，Landgren–Steif 的框架针对 multigraph，两者的猜想 (e) 是否已被前者完全覆盖我没有核对。
- (5) 可行性：纯 CPU。可靠性多项式系数是连通生成子图计数，比较两图只需判定整系数多项式在 [0,1] 上的符号（Sturm 序列/有理区间算术，可证书化）。第一周：复现 Rosenstock–Canale 的 n ≤ 9 穷举与 9 顶点反例；对 (14,21) 用割计数上界剪枝后验证 Heawood 是否最优，或给出剪枝后剩余候选数。Lean 的独特价值很大：这一领域刚被发现一条被广泛引用三十年的错误定理，对 m − n ≤ 3 的纠正结果或 Petersen 最优性做形式化本身就是贡献。迁移：小图穷举、精确证书、Lean 全部直接可用；它是团队"固定边预算下最优布线"的全终端版本，但分支过程与核方法不迁移。
- (6) 风险：(14,21) 的搜索空间可能仍然过大；专家组可能已有未发表进展；结果偏组合数学，与"智能体"的联系只是动机层面（通信网络在链路独立失效下保持连通的概率）。

**候选 C3：Barth–Gross 级联的严格化**
- (1) 问题陈述：配置模型，度 ≥ 1，平均度 z，随机移除比例 r 的节点，S(p; r) 为极限巨分支比例。(a) 证明 z = 3 时 3-正则分布是全局最优当且仅当 r ≤ r₁，并给出 r₁ 的严格区间包络（原文约 35%）；(b) 证明第二个相变点（原文约 44%）及该区间内最优分布恰为 {1,3,4} 支撑；(c) 证明或证伪"相变点有无穷多个并聚到 r = 1"；(d) 证明任一 r 下最优分布的支撑大小有限并给出上界。
- (2)(3)：原文只做了对三点扰动的线性稳定性检验与数值延拓，属局部最优性论证；我没有检索到任何严格化的后续（推断）。Britton–Trapman 的严格结果约束集不同（允许度 0、键稀疏化），答案是"0 加两个相邻整数"，不含级联。
- (4) 拥挤度：极稀薄，物理文献里零星几篇。
- (5) 可行性与迁移：这正是团队"给定度分布优化、正则树最优窗口、计算机辅助证书"的直接延伸，迁移度最高；第一周可给出 (a) 的带区间证书的证明草稿。
- (6) 风险：与团队已完成的"regular-tree optimality windows"很可能大幅重叠，动手前须逐条对照；无穷性 (c) 可能很难；读者群偏统计物理。

**候选 C8：细致平衡下的 sharp 界**
- (1) 问题陈述：给定类型比例 π 与行和 r，M 满足细致平衡，求 R0 = ρ(M) 的确切上下确界及极值矩阵；对三个及以上类型给出最终规模的界。
- (4)(5)(6)：只有原文一篇，开放性由摘要直接给出；工具完全是团队现有的。主要风险是团队的"prescribed row-sum optimization"可能已经解决了它（背景描述里已列出该文与该主题），以及原作者自己在做。

其他推断：
- Delmas–Dronnier–Zitt 系列与团队的核优化最接近，但我在读到的三篇正文里没有找到明确列出的开放问题清单；它更适合作为方法参照，而不是现成的题目来源。
- k-core 最大化、SIR 最终规模的 graphon 极值问题：除 Bayraktar 等的极限定理外，我没有检索到带明确猜想的极值论文；"在边预算下最大化 k-core"可以直接套用团队的核优化框架，但其开放性只是推断。

### Gaps
- Romero 的综述第 6 节未读到正文，开放问题清单没有摘录；Networks 期刊版本未打开。
- Archer–Graves–Milan（2019）与 Ath–Sobel（2000）的原文未打开；前者的具体参数在检索摘要中显得可疑（出现非整数边数表达式），因此未引用其公式。
- 未核对 Heawood/Möbius–Kantor 的 UMRG 问题在 2022 年之后是否已被解决；Brand 等只称确定了"候选"。
- Barth–Gross 是否已正式发表、是否有引用它的严格化工作，未查（arXiv API 的作者检索未返回结果）。
- Schwartz 等关于双峰分布的结果、Paul–Tanizawa–Havlin–Stanley 的工作未检索到可核实的来源。
- 免疫/疫苗分配的"最优核"是否有 2023–2026 年的明确猜想，未找到。
