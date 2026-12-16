# 多智能体聚合、投票、辩论与审议的数学：候选选题调研（截至 2026-12-16）

**性质说明**　本文件是文献笔记与选题方案，**没有运行任何实验或程序**。文中出现的数值都来自所引论文，或是明确标注的"手算示意"。检索时间为 2026-12-16，检索结果已覆盖到 2026 年 12 月上旬的 arXiv 预印本（例如 2612.11523）。

**核实等级标签**（每条文献后都标注）

- 【已开全文】本次检索中打开了 arXiv HTML 全文或其大部分（工具对超长页面有截断，截断处另注）。
- 【已开摘要页】只打开了 arXiv 摘要页，定理细节未见。
- 【仅搜索摘要】只看到搜索工具给出的摘要或其他论文的转述，未打开原文。
- 【凭记忆】来自我的背景知识，本次未核实，使用前必须复查。这类条目一律放在 Inferences 或 Gaps，不当作已核实事实。

**七个候选题一览**（详细卡片在对应小节的 Inferences 中）

| 编号 | 候选题 | 所在小节 | 文献薄厚 | 我的优先级 |
|:---:|---|---|---|:---:|
| A | 相关评审团：由 (p, ρ) 到多数票准确率的尖锐区间，以及"有效票数"何时失效 | 问题 1 | LLM 侧测量多、定理少；经典侧可能已解 | 中（撞车风险高） |
| B | DCM 辩论模型：辩论前后多数票准确率的精确差与翻转阈值；一般图上的守恒量 | 问题 2 | 理论论文约 5–8 篇，移动快 | 高 |
| C | 稳健预测聚合的未闭合常数，以及"有界依赖"插值类的 minimax regret 曲线 | 问题 3 | 约 20–30 篇，强理论组活跃 | 中高（竞争强） |
| D | 隐藏出处（未知来源划分）下的 minimax 聚合：n 条报告背后有几份独立证据 | 问题 3 | 很薄，LLM 侧只找到 1 篇实验论文 | 高 |
| E | 顺序审议的锁定概率：非线性反馈瓮模型与"首位发言者"次序惩罚 | 问题 4 | 约 6–10 篇，理论几乎只有一组 | 中 |
| F | 无标签条件下"选评委还是用多数票"的 minimax regret 精确常数；评委换届的同质化吸收态 | 问题 5 | 约 5 篇，最新一篇发布于 2026-12-07 | 高 |
| G | LLM 观点动力学的可识别性：DeGroot / FJ / FJ+bias 在短轨迹下的观测等价类 | 问题 6 | 约 10–15 篇，多为拟合 | 中低 |

与本仓库已有方向的对应：D 对应 08（"一百条意见到底有几份独立证据"），F 对应 06（评审换届），E 对应 04（最先出现的答案），A 对应 03（一起错），G 对应 12（同图线、反预测）。

**横向判断**（属于推断，供汇总者取舍）

- **最推荐先做的三个**　D（隐藏出处 minimax）：文献最薄，问题是有限极值问题，和团队上一个项目的"预算约束下的极值结构 + 计算 + Lean"工作流最接近，并且直接接续 08 号方向。B（DCM 辩论的精确差与翻转阈值）：对象是一篇 NeurIPS Spotlight 的定理，缺口在原文中可以指认，第一周就能出精确表。F（无标签选评委的 minimax 常数）：已有机器检验的下界可供对标，接续 06 号方向的负结果。
- **高回报但竞争强**　C：常数缺口明确，但对手是成熟理论组。
- **撞经典文献风险最高**　A 的同质二阶矩部分，以及 G 的线性可识别部分。
- **共同的前置动作**　动手前先核实各卡片"主要风险"中标为凭记忆的经典文献，尤其是 Zaigraev–Kaniovski（A）、相互作用强化过程（B）、Levy–Razin（C）、copy detection 与未知相关数据融合（D）、广义 Pólya 瓮（E）、2612.11523 正文（F）。
- **本次检索的总体局限**　共执行约 40 次搜索与抓取；长页面多次被截断；没有取得引用数；经典文献基本没有打开原文。所有"未解"判断都是"在这些检索中未见到解决"，不是穷尽性结论。

---

## 问题 1　相关错误下的 Condorcet 型定理：LLM 集成的"有效独立智能体数"有没有尖锐理论？

### Takeaway

2025–2026 年的 LLM 论文几乎都在**测量**错误相关性并套用 Kish 设计效应公式，我没有找到任何一篇证明"有效票数 n_eff 决定多数票准确率"的定理；但同质可交换情形下由 (p, ρ) 给出多数票概率尖锐界的问题，很可能已被经典文献（Kaniovski–Zaigraev 一系，凭记忆）解决，因此真正的空隙在多类别、层级相关和不可识别性这几个 LLM 特有结构上。

### Cited Findings

- Kohli, "Nine Judges, Two Effective Votes: Correlated Errors Undermine LLM Evaluation Panels"（2026-05-28）。定义 n_eff = k / (1 + (k−1)·φ̄)，φ̄ 为二值错误向量的平均成对 phi 系数；9 个评委只相当于 2.18 张有效票，k→∞ 时公式趋于 1/φ̄ ≈ 2.6。**全文没有把 n_eff 与多数票准确率联系起来的定理**：Kish 公式和 Condorcet 定理都是引用，"Condorcet gap"是在条件独立假设下的 Monte Carlo 反事实。作者原话的开放问题："Whether architecturally diverse models, specialist fine-tuning, or hybrid human-LLM panels can achieve this remains an open question." 【已开全文】— [arXiv 2605.29800](https://arxiv.org/html/2605.29800v1)
- Kim, Garg, Peng, Garg, "Correlated Errors in Large Language Models"（ICML 2025，PMLR 267:30038–30066）。350 多个 LLM、三个数据集；在一个排行榜数据集上，两个模型都答错时有 60% 的情况选了同一个错误答案；更准确的模型即使架构和提供商不同，错误也高度相关。属于测量论文，下游分析与 algorithmic monoculture 理论对照。【仅搜索摘要】— [arXiv 2506.07962](https://arxiv.org/abs/2506.07962v1)；[PMLR](https://proceedings.mlr.press/v267/kim25e.html)
- Sasahara, Naito, Fujie, "A latent dimension of Condorcet's jury theorem for multiple AI advisers"（2026-09-13，v2 2026-09-28）。二项模型：评审团变大时多数更可靠，但"可见分歧"也趋于必然；两条趋近速率在个体准确率 0.8 处交叉。摘要页没有列出定理和开放问题。【已开摘要页】— [arXiv 2609.14438](https://arxiv.org/abs/2609.14438)
- Karge, "Bridging Dependence: From Opinion Leader Influence to Standard Correlation Measures"（2026-07-29）。把 CJT 中的"意见领袖"依赖模型翻译成协方差与相关系数，自称是统一各种依赖模型的"first steps"。【已开摘要页】— [arXiv 2609.00010](https://arxiv.org/abs/2609.00010)
- Wang, He, Hui, Liu, Luo, "When Majority Vote Hurts: LLM-Judge Panels Can Trail a Single Judge under Frozen Evaluation Protocols"（2026-12-07，AAAI-27 主会接收）。五家厂商前沿模型的多数票在 AgentDojo 轨迹评测上比交叉拟合选出的单一评委低 0.084 balanced accuracy。理论部分：仅凭无标签投票无法识别评委准确率与错误依赖；在"多数票与单一评委之间二选一"的问题上，K=3 时最坏情形 regret 至少 1/20，并称该结论经过机器检验。【已开摘要页】— [arXiv 2612.11523](https://arxiv.org/abs/2612.11523)
- Douven, "Wisdom of LLM Crowds: Aggregation and Contamination in Language Model Ensembles"（2026-05-26，v2 2026-07-22）。15 个 LLM、254 道二元预测市场题；学习型聚合器（logistic 回归与 MLP 相当）胜过所有单模型和经典聚合；训练截止污染是主要混杂。摘要页未见定理。【已开摘要页】— [arXiv 2607.18269](https://arxiv.org/abs/2607.18269)
- Schoenegger 等, "Wisdom of the Silicon Crowd: LLM Ensemble Prediction Capabilities Rival Human Crowd Accuracy"（Science Advances）。12 个 LLM 的集成在 31 道二元题上与人类预测群体统计上不可区分；所谓"界"是等价性检验，不是理论误差界。【仅搜索摘要】— [arXiv 2402.19379](https://arxiv.org/pdf/2402.19379v6)；[PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11800985/)
- 其他只做测量的近期预印本（均【仅搜索摘要】）："Unanimously Bullish"报告三个模型 ρ=0.96 时只相当于 1.03 张有效票，用的是 n_eff = 3/(1+2ρ) — [arXiv 2611.38503](https://arxiv.org/html/2611.38503)；"The Oracle's Fingerprint"报告三大 LLM 预测错误高度相关 — [arXiv 2605.00844](https://arxiv.org/pdf/2605.00844)；"Minority Sentinel"报告在有分歧的案例中约四分之一是少数派答对 — [arXiv 2606.29270](https://arxiv.org/pdf/2606.29270)；"Second Opinions or Echoes?" — [arXiv 2612.05742](https://arxiv.org/pdf/2612.05742)；"Who Judges Matters" — [arXiv 2609.17857](https://arxiv.org/pdf/2609.17857)。
- Anchan, Sen, "Attention Tax, Handoff Tax: A Stylised Model of When Multi-Agent LLM Systems Help"（2026-10-05）。摘要给出"并行采样的共享失效下限低于单智能体延长思考的错误下限时，并行采样胜出"的交叉条件。搜索摘要称其 Theorem 5 把可交换失效下的多数票失败概率写成对潜在失效率的积分，但我打开的摘要页没有显示这条定理。【已开摘要页；Theorem 5 仅搜索摘要】— [arXiv 2610.06069](https://arxiv.org/abs/2610.06069)
- Sakai, Song, Larson, "When Does Delegation Beat Majority? A Delegation-Based Aggregator for Multi-Sample LLM Inference"（2026-06-06）。在二选项模型中给出委托聚合推翻多数的闭式"Two-Option Flip Condition"和一条 do-no-harm 推论；MMLU-Pro 上比多数票高 1.5 个百分点。【已开摘要页】— [arXiv 2606.08098](https://arxiv.org/abs/2606.08098)

### Inferences

- **证明了什么、只测了什么**　上面十余篇里，带形式结论的只有：2612.11523（不可识别性与 1/20 下界）、2609.14438（二项模型的 0.8 交叉点）、2606.08098（二选项翻转条件）、2610.06069（可交换积分表示，未核实）。其余全部是测量。"有效票数"在这些论文里是诊断指标，不是定理。
- **0.8 交叉点的手算复核**（示意，未经程序核对）　独立同分布、准确率 p 时，多数票出错概率的指数速率是 D(1/2‖p) = −ln 2 − ½ ln(p(1−p))，全体一致的概率约为 p^n，速率 −ln p。令二者相等得 p/(1−p) = 4，即 p = 0.8，与 2609.14438 的摘要一致。这说明该结果是初等的，相关情形下的推广是低垂果实。
- **Kish 公式不是充分统计量**（推断）　可交换二值投票由 de Finetti 表示为潜在准确率 Θ 的混合，k→∞ 时多数票准确率趋于 P(Θ > 1/2)。固定均值 p 和方差 ρ·p(1−p) 后，P(Θ > 1/2) 仍可在一个区间内变动，所以同一个 n_eff 可以对应很不同的多数票准确率。Cantelli 型不等式能给出下界，但在 [0,1] 有界支撑上未必取到，需要有界支撑的矩问题修正。

#### 候选题 A　相关评审团：由 (p, ρ) 到多数票准确率的尖锐区间，以及"有效票数"何时失效

1. **问题陈述**　(a) k 个可交换二值评委，个体准确率 p、成对错误相关 ρ。求多数票准确率在所有相容联合分布上的精确上下确界 [L_k(p,ρ), U_k(p,ρ)]，以及 k→∞ 的极限区间。这是在 {0,…,k} 上带三个等式约束的线性规划，极值分布至多三个原子。(b) 定义"准确率等价独立票数" n_acc（使独立多数票达到同一准确率的票数），证明或否证：存在 (p, ρ) 使 n_acc 的可行区间包含 Kish 值之外任意远的点。(c) LLM 特有的三个扩展：K>2 个选项且存在一个"共同错误吸引子"时的 plurality 版本；同模型内相关 ρ_w 大于跨模型相关 ρ_b 的层级结构下，预算 B = m×n（m 个模型、每个 n 次采样）的最优分配；相关情形下 2609.14438 的"可靠性与可见分歧"交叉点如何移动。
2. **最近文献**　Kohli 2605.29800；Kim 等 2506.07962；Sasahara 等 2609.14438；Karge 2609.00010；Wang 等 2612.11523；经典侧见下方"凭记忆"条目。
3. **未解之处与证据**　2605.29800 明确没有 n_eff 到准确率的定理（已核实）；"n_eff/k < 0.5 应谨慎"只是经验建议。2609.00010 自称只是统一依赖模型的第一步。K>2 的吸引子版本和层级预算分配我没有搜到定理。
4. **拥挤度**　测量论文在 2026 年下半年大约每月都有新预印本（本次检索见到约 12 篇），作者分散（Apple、Cornell、东京方面等），没有形成固定理论小组。带定理的不到 5 篇。
5. **可行性与一周成果**　纯 CPU：对 k ≤ 51 精确解 LP，给出闭式猜想并用 Lean 检验 k=3,5 的极值分布；用公开的评委投票数据（如 2605.29800 使用的 ChaosNLI 等）或几百次 API 调用估计 (p, ρ)，展示实际面板落在区间何处。一周内可交付：L_k、U_k 的表与图，以及"Kish 值相同、准确率差 X 个百分点"的两个显式构造。
6. **主要风险**　(a) 部分**很可能已被经典文献解决**。凭记忆：Zaigraev 与 Kaniovski 曾给出"n 个相关二值试验中至少 k 次成功概率"在给定 p、ρ 下的尖锐界；Kaniovski–Zaigraev 研究过相关投票的最优评审团设计；Ladha (1992)、Boland–Proschan–Tong (1989)、Berg (1993)、Peleg–Zamir (2012)、Dietrich–List (2004)、Dietrich–Spiekermann (2013)、Pivato (2017) 构成依赖 CJT 的主干。这些本次都未核实，必须先查。若 (a) 已解，新意只剩 (c)，而 (c) 中层级预算分配与整群抽样设计效应相近。

### Gaps

- 没有打开 Kim 等 (ICML 2025) 原文，无法确认其中是否有形式结果。
- 经典依赖 CJT 文献（上列"凭记忆"条目）本次全部未核实；尤其要确认 Zaigraev–Kaniovski 的尖锐界是否覆盖候选题 A(a)。
- Chen、Davis、Hanin、Bailis、Stoica、Zaharia、Zou 的 "Are More LLM Calls All You Need? Towards Scaling Laws of Compound Inference Systems"（凭记忆，arXiv 2403.02419）证明过投票准确率随调用次数可以先升后降，原因是题目难度异质。本次未核实，与候选题 A(c) 相关。
- Estornell 与 Liu 的 "Tyranny of the Majority" 分析只在 2606.29270 的转述中出现（据我记忆出自 NeurIPS 2024 的 "Multi-LLM Debate: Framework, Principals, and Interventions"），原文未找到。
- Self-consistency 理论（搜索摘要提到 Cordero-Encinar 与 Duncan 的有限样本集中界、"Optimal Self-Consistency"的众数估计框架、Nowak 的 m, n ∝ √B 预算分配）都没有打开原文。Self-consistency 整体已经饱和，我没有把它单列为候选题。
- 没有取得 Semantic Scholar / Google Scholar 的引用数，拥挤度估计只基于本次搜索命中的篇数。

---

## 问题 2　多智能体辩论的数学理论：鞅分析、"多数票解释了大部分收益"，还有哪些未证明的缺口？

### Takeaway

Choi–Zhu–Li（NeurIPS 2025 Spotlight）的"辩论是鞅"定理只对**期望信念**成立，且证明依赖"邻居平均信念等于自身信念"这一同质条件；异质智能体、稀疏图和相关初始信念都没有定理，辩论后多数票准确率相对第 0 轮多数票的精确变化也没有被刻画。

### Cited Findings

- Choi, Zhu, Li, "Debate or Vote: Which Yields Better Decisions in Multi-Agent Large Language Models?"（NeurIPS 2025 Spotlight；v1 2025-08-24）。【已开全文，附录 E 之后被截断，Limitations 一节未读到】— [arXiv 2508.17536](https://arxiv.org/html/2508.17536v1)
  - Theorem 1：设 θ̄ 为 Dirichlet(α) 的均值，Δ = θ̄₁ − θ̄₂，若 N > K/Δ² 则 P(y_mv = 1) ≥ 1 − exp(−N(Δ/√K − 1/√N)²)。假设同质初始信念、正确答案信念最大、智能体独立抽样。
  - Theorem 2：p_t 为某智能体对正确答案的信念均值，则 E[p_t | p_{t−1},…,p₀] = p_{t−1}。更新规则是 Dirichlet–multinomial 共轭计数 α_{i,t} = α_{i,t−1} + c_{i,t}。
  - 证明中的条件，原文："This condition holds if the average belief of the neighbors equals the agent's current belief, which is satisfied when agents start with homogeneous beliefs and the debate process preserves consistency."
  - 相关智能体：没有分析。异质智能体：只有经验结果，原文："Even in these heterogeneous settings, Majority Voting mostly paralleled MAD variants." 稀疏图：形式化允许一般无向图，但没有拓扑定理，Sparse MAD 只出现在实验中。
- Zhu, Zhang, Chi, Stafford, Collier, Vlachos, "Demystifying Multi-Agent Debate: The Role of Confidence and Diversity"（arXiv v3 2026-06-03，Cambridge / Sheffield）。【已开全文，末尾约 1.7 万字符被截断】— [arXiv 2601.19921](https://arxiv.org/html/2601.19921v3)
  - Theorem 1（置信加权辩论）：同质、全连接，且"置信加权准确率 ρ_{j,t−1} 不低于准确率 p_{j,t−1}，在正概率集合上严格"时，信念过程是下鞅。
  - Proposition 1 / Theorem 2（多样化初始化）：若成功概率对"初始池中不同有信息假设的个数 S"单调不减，且多样化初始化下 S 一阶随机占优，则成功概率不降。更新动态不变，初始状态给定后鞅性质仍成立。
  - 局限原话："the DCM model reduces belief updates to simple counting"；"We do not claim this strategy to be optimal"；"confidence miscalibration remains a known challenge for LLMs"。
- Okawa, "Emergence of Biased Consensus in Multi-Agent LLM Debates"（ICML 2026 接收，arXiv 2026-08-03）。用"physics-inspired"的社会动力学模型预测：从众强度超过一个依赖初始偏差和噪声的临界值时，出现向集体偏差的相变；实验看到与之相容的有限规模 crossover；异质性会抹平相变。摘要页没有给出模型方程和临界值，也看不出是否有严格定理。【已开摘要页】— [arXiv 2608.02827](https://arxiv.org/abs/2608.02827)
- Minegishi 等, "Who Is the Influencer? Consensus Dynamics in Multi-Agent Systems"（2026-10-22）。七个模型族的混合系统里，共识被参数量更大的模型吸收；用"单纯形上带权粒子与能量地形"解释，摘要页未见定理。【已开摘要页】— [arXiv 2610.31105](https://arxiv.org/abs/2610.31105)
- 同期经验论文与综述（均【仅搜索摘要】）："Minority Sentinel"指出 MAD 加多数票依赖 CJT 的独立性假设 — [arXiv 2606.29270](https://arxiv.org/pdf/2606.29270)；"Heterogeneous LLM Debate Under Adversarial Peers" — [arXiv 2606.19826](https://arxiv.org/pdf/2606.19826)；"Borrowed Strength, Imported Risk" — [arXiv 2611.20649](https://arxiv.org/pdf/2611.20649)；综述 "Multi-Agent Debate Strategies: Survey, Taxonomy, and Challenges" — [arXiv 2607.26212](https://arxiv.org/html/2607.26212v1)。

### Inferences

- **鞅不等于"辩论对多数票无害"**（推断，需读完 Choi 等附录确认未被涵盖）　同质全连接情形下，共同信念 p_t 是鞅，所以它的分布随 t 在凸序意义下越来越分散。第 t 轮多数票准确率是 E[g_N(p_t)]，其中 g_N(p) = P(Bin(N,p) > N/2) 是 S 形函数：在 1/2 以下凸、以上凹。于是当初始信念明显高于 1/2 时辩论应当**降低**多数票准确率，低于 1/2 时反而**提高**，中间存在一个依赖 (N, α₀, T) 的翻转点。Choi 等的定理只说期望信念不变，"多数票与 MAD 相当或更好"在论文中是经验结论。
- **图上的守恒量可能已有现成理论**（凭记忆）　DCM 计数更新本质上是相互作用的 Pólya 瓮。Aletti–Crimaldi–Ghiglietti 关于"网络相互作用的强化随机过程同步"的工作，以及 Benaïm–Benjamini–Chen–Lima 的图上广义 Pólya 瓮，可能已经给出"以左特征向量加权的平均是鞅、几乎必然同步"的结论。本次未核实。
- **置信加权定理的假设接近结论本身**　Zhu 等的 Assumption 1 直接假设置信加权准确率不低于准确率。有价值的问题是：在显式的置信生成模型下（例如相关错误的智能体同时过度自信），这个假设何时成立，临界校准水平是多少。

#### 候选题 B　DCM 辩论：辩论前后多数票准确率的精确差与翻转阈值；一般图与异质初值下的守恒量

1. **问题陈述**　在 Choi–Zhu–Li 的 Dirichlet-compound-multinomial 辩论模型中：(a) 对全连接、同质初值，精确计算 Δ_T(N, K, α₀) = P(第 T 轮多数票正确) − P(第 0 轮多数票正确)，证明存在唯一翻转阈值 p*(N, α₀)，初始信念高于它时 Δ_T < 0、低于它时 Δ_T > 0，并求 T→∞ 的极限值。(b) 对一般连通图和异质初值 α_{i,0}，找出确切的鞅（猜想是某个按图结构加权的平均信念），并给出单个智能体信念漂移的符号与大小，从而说明 Theorem 2 的同质条件是否必要。(c) 在"置信度是自身信念的含噪函数、错误智能体共享过度自信"的显式模型下，求 Zhu 等下鞅结论成立的临界校准阈值，低于阈值时过程变为上鞅。
2. **最近文献**　Choi 等 2508.17536；Zhu 等 2601.19921；Okawa 2608.02827；Minegishi 等 2610.31105；Minority Sentinel 2606.29270；经典侧为相互作用瓮模型（凭记忆）。
3. **未解之处与证据**　Theorem 2 的证明条件是作者自己写明的同质条件（上引原文）；异质与稀疏图只有实验；Zhu 等承认 DCM 把更新简化为计数、置信校准是已知难题。我没有搜到任何论文计算 Δ_T 或翻转阈值。
4. **拥挤度**　MAD 整体是热门方向（经验论文上百篇，2026-07 已有综述），但带定理的只有约 5–8 篇，主要来自 Wisconsin（Choi、Zhu、Li）、Cambridge（Vlachos 组）和 Okawa。NeurIPS Spotlight 之后跟进速度快，被抢先的风险中等偏高。
5. **可行性与一周成果**　全部是有限状态马尔可夫链的精确计算：N ≤ 9、K ∈ {2,3}、T ≤ 10 可以用有理数动态规划算出 Δ_T。一周内可交付：Δ_T 的精确表、翻转阈值的数值曲线、K=2 时符号定理的证明草稿，以及一个三节点路径图上"单个智能体信念不是鞅"的显式反例（若存在）。可选用几百次 API 调用对照真实 LLM 的第 0 轮与第 T 轮多数票。
6. **主要风险**　(b) 可能已被相互作用强化过程文献覆盖；(a) 可能被审稿人视为 Jensen 不等式的直接推论，需要靠精确常数和有限 N 的阈值公式体现分量；DCM 是否描述真实 LLM 本身有争议（Zhu 等原话："it does not fully capture the complexity of real LLM behavior"）。

### Gaps

- Choi 等的附录 H "Limitations and Future Works" 因页面截断未读到，无法引用作者自己列的开放问题。
- Okawa (ICML 2026) 的模型方程、临界值表达式、是否严格证明，摘要页都看不出；若其模型是带外场的 Curie–Weiss 型，严格化工作可能只是经典统计力学的改写。
- AI 安全方向的复杂性理论式辩论（凭记忆：Irving–Christiano–Amodei 的 debate，Brown-Cohen–Irving–Piliouras 的 doubly-efficient debate）是另一条文献线，本次没有检索，也没有纳入候选。
- Bayesian persuasion 视角下的 LLM 辩论分析，本次搜索没有命中专门论文，不能断言不存在。

---

## 问题 3　证据重复计数与来源间的未知依赖：稳健预测聚合还有哪些紧界未闭合，尤其是 LLM 相关结构？

### Takeaway

稳健预测聚合的几个基准常数在 2026 年仍未完全闭合（已知状态空间下条件独立两专家的 regret 在 0.022542 与约 0.022599 之间，未知状态空间下在 0.023379 与 0.025512 之间），而介于"条件独立"与"任意相关"之间、对应 LLM 共享来源或回声的信息结构类几乎没有理论；LLM 侧唯一找到的专门论文是实验设计而非定理。

### Cited Findings

- Arieli, Babichenko, Smorodinsky, "Robust Forecast Aggregation"（PNAS 2018）。搜索摘要称：原文把"专家信号可能相关时相对最佳专家基准的最小 regret"列为有趣的开放问题，并猜想某一特例中 (5√5−11)/8 附近约 0.0225 的 regret 界是紧的、average prior 方案最优。【仅搜索摘要】— [arXiv 1710.02838](https://arxiv.org/pdf/1710.02838)；[PNAS](https://www.pnas.org/doi/pdf/10.1073/pnas.1813934115)
- Guo, Hartline, Huang, Kong, Shah, Yu, "Algorithmic Robust Forecast Aggregation"（arXiv 2024-01-31，后有 ACM 版本）。算法框架可达 regret 0.0226；原文摘录的旧基准：简单平均 0.0625，Arieli 等的 average prior 0.0260，其此前最优 0.0250。0.0226 这个数只通过引用它的论文确认。【仅搜索摘要】— [arXiv 2401.17743](https://arxiv.org/pdf/2401.17743)
- Chen, Peng, Tang, "Prior-Agnostic Robust Forecast Aggregation"（2026-04-27，CUHK）。【已开全文，后约 3.6 万字符被截断】— [arXiv 2604.24517](https://arxiv.org/html/2604.24517v1)
  - 设定：二元状态空间本身未知，聚合器只看到两位专家的报告。聚合器是 logit 空间的线性合并 f_α。
  - 条件独立、未知状态空间：上界约 0.025512（α = 0.585），任意聚合器下界 31/1326 ≈ 0.023379，**不紧**，缺口约 0.0021。
  - 条件独立、已知状态空间 {0,1}：f_α（α = 0.5168）达到约 0.022599，下界 (5√5−11)/8 ≈ 0.022542，缺口约 6×10⁻⁵。
  - Blackwell 有序结构：minimax regret 恰为 (5√5−11)/8。一般结构：恰为 1/4，由恒报 1/2 达到。
- de Oliveira, Ishii, Lin, "Robust Aggregation of Correlated Information"（arXiv v1 2021-05-31，v3 2026-10-04）。信息源之间相关性完全模糊时最大化最坏情形收益：两状态两行动时稳健最优策略是只用最好的那个信息源；更多行动时分解为成对比较，更多状态时用 concavification 分解，每个分量交给最擅长的信息源。【已开摘要页】— [arXiv 2106.00088](https://arxiv.org/abs/2106.00088)
- Tang, Zhang, "Algorithmic Expert Aggregation"（2026-07-09）。随机化输出专家的搜索问题多项式时间可解，正则 proper loss 下有加性 FPTAS；确定性校准细化的存在性判定 NP-hard（两位专家、均匀先验时即成立）。全文未提 LLM 或 AI 智能体。【已开全文前半，后约 12 万字符被截断】— [arXiv 2607.08744](https://arxiv.org/html/2607.08744v1)
- Shao, Rezaei, Kamali, "Double counting in LLM evidence fusion: exact posteriors separate rule compliance from posterior gain"（2026-11-20，57 页）。生成器：二元世界，单条报告可靠度 0.65，四档依赖水平 δ，子报告是"共享来源加独立翻转"；依赖结构在提示中**已披露**，因此每个世界有精确后验。2,976 个世界、四种模型配置。发现"遵守只算一次规则"与"后验改善"是两回事且双向背离：δ=0 时两个模型在 744/744 个世界里遵守规则，但指令使后验失配上升 0.044。摘要页未见形式定理。【已开摘要页】— [arXiv 2611.27138](https://arxiv.org/abs/2611.27138)
- 同一领域 2024–2026 年的其他论文（均【仅搜索摘要】，只确认标题与存在）："The Surprising Benefits of Base Rate Neglect in Robust Aggregation" — [arXiv 2406.13490](https://arxiv.org/pdf/2406.13490)；"Robust Aggregation with Adversarial Experts" — [arXiv 2403.08222](https://arxiv.org/pdf/2403.08222)；"Robust forecast aggregation via additional queries" — [arXiv 2512.05271](https://arxiv.org/pdf/2512.05271)；"Robust Aggregation of Calibrated Forecasts" — [arXiv 2606.31020](https://arxiv.org/pdf/2606.31020)；Lin 与 Chen 的 "Sample Complexity of Forecast Aggregation"（NeurIPS 2023），搜索摘要称其留下了样本复杂度对 ε 依赖的猜想 — [NeurIPS 补充材料](https://proceedings.neurips.cc/paper_files/paper/2023/file/70de9e3948645a1be2de657f14d85c6d-Supplemental-Conference.pdf)。

### Inferences

- **两端已知、中间空白**　条件独立端约为 0.0225，任意相关端恰为 1/4，全模糊下的决策问题退化为"只用最好的单一来源"。LLM 场景（共享训练数据、同一检索文档被多次转述、智能体记忆回声）正好落在中间：依赖存在但有界，或依赖结构是"若干独立来源被复制"。我没有找到针对这类中间结构的 regret 定理。
- **LLM 侧只有带披露依赖的实验基准**　2611.27138 的精确后验以"依赖水平已告知接收者"为前提，没有处理依赖未知时的最坏情形规则。

#### 候选题 C　稳健预测聚合：未闭合常数，以及"有界依赖"插值类的 minimax regret 曲线

1. **问题陈述**　(a) 闭合 Chen–Peng–Tang 未知状态空间、条件独立两专家设定中 [31/1326, 0.025512] 的缺口：要么构造更强的下界实例，要么给出优于 f_α 的聚合器。(b) 定义依赖参数 δ ∈ [0,1] 的信息结构类 𝓘_δ（例如"两位专家的信号以概率 δ 来自同一共享来源、否则条件独立"），求 minimax regret R(δ)。已知端点 R(0) ≈ 0.0225 与任意相关的 1/4；要回答 R(δ) 是否连续、是否存在使最优聚合器从 log-odds 合并切换为"忽略一方"的临界 δ*。
2. **最近文献**　Arieli 等 2018；Guo 等 2401.17743；Chen–Peng–Tang 2604.24517；de Oliveira–Ishii–Lin 2106.00088；Tang–Zhang 2607.08744；Shao 等 2611.27138。
3. **未解之处与证据**　缺口数值是 2604.24517 自己报告的（已核实）；其摘要自称"(nearly-)tight"。Arieli 等把相关信号情形列为开放问题（搜索摘要转述，未见原文）。我没有搜到 R(δ) 型的插值结果。
4. **拥挤度**　约 20–30 篇直接相关论文（2018 年起）。活跃组：Arieli–Babichenko–Smorodinsky（以色列）、Kong 组（北大，含 Guo、Huang）、Hartline（Northwestern）、Tang（CUHK，2026 年两篇）、Neyman–Roughgarden、Lin–Chen（Harvard）、de Oliveira–Ishii–Lin、Levy–Razin。2025-12 到 2026-07 至少有 4 篇新 arXiv。都是强理论组，(a) 这类常数被抢先的概率不低。
5. **可行性与一周成果**　Guo 等的算法框架说明这类 minimax 可以离散化后用 LP 或在线学习求解，CPU 足够。一周内可交付：复现已知状态空间的 0.0226 与下界 0.022542；对 δ ∈ {0, 0.1, …, 1} 数值计算 R(δ) 并给出最坏情形信息结构；若出现折点，定位 δ* 到三位小数。不需要 API 调用。
6. **主要风险**　(b) 可能已在经济学文献中以别的名字出现：凭记忆，Levy 与 Razin 的 "Combining forecasts in the presence of ambiguity over correlation structures"（JET）用有界逐点互信息参数化相关性模糊，目标函数不同但结构接近，必须先核对。(a) 的缺口很小，改进可能只是数值优化而缺少结构性洞见。该领域没有论文自己提 LLM，"与智能体相关"需要我们自己论证。

#### 候选题 D　隐藏出处下的 minimax 聚合：n 条报告背后有几份独立证据

1. **问题陈述**　状态 ω ∈ {0,1}，先验 1/2。有 m 个独立来源，各自信号以概率 q 正确。聚合器收到 n 条二值报告，每条报告是某个来源信号的拷贝并以概率 ε 独立翻转；**报告到来源的划分 π 未知**（这正是 2611.27138 生成器去掉"披露"之后的版本）。求 minimax regret
   R(n, q, ε) = min_f max_π E[(f(x) − ω)² − (f*_π(x) − ω)²]，
   其中 f*_π 是知道划分的全知聚合器。具体要回答：最优 f 的闭式；ε = 0 时"出现分歧即至少两个来源"这一约束如何改变最坏划分；R 随 n 的极限；只知道来源个数 m 时 regret 降多少；"每个立场只算一次"规则与 minimax 最优规则的精确差距。
2. **最近文献**　Shao 等 2611.27138（披露依赖下的精确后验基准）；de Oliveira–Ishii–Lin 2106.00088（全模糊下只用最优单一来源）；Arieli 等 2018 与 Chen–Peng–Tang 2604.24517（一般结构 regret 为 1/4）；Kohli 2605.29800（有效票数只是诊断量）。
3. **未解之处与证据**　证据只有"没搜到"：本次针对 correlation-robust aggregation、double counting、unknown dependence 的检索，没有命中以划分模糊为不确定集的 minimax 定理。这是弱证据，需要补查下面风险项里的两条文献线。
4. **拥挤度**　LLM 侧专门论文只找到 1 篇（2026-11-20），外加问题 1 中的测量论文；理论侧相邻的是候选题 C 的社区，但他们没有做复制或划分结构。非常薄。
5. **可行性与一周成果**　对称性使 f 只依赖计数，最坏划分的搜索空间是集合划分（n = 10 时 Bell 数为 115,975），整个问题是有限 LP。一周内可交付：n ≤ 10、若干 (q, ε) 网格上的精确 R 与最坏划分；闭式猜想；n = 3 的 Lean 验证；用几百次 API 调用对照 LLM 在未披露依赖时的实际聚合规则离 minimax 规则多远。与本仓库 08 号方向直接衔接。
6. **主要风险**　两条可能撞车的经典线，均凭记忆、未核实：数据库领域的"truth discovery with copy detection"（Dong、Berti-Equille、Srivastava 2009 一系，研究来源之间的拷贝依赖）；工程领域未知相关下的数据融合（covariance intersection；搜索摘要里出现了 Taylor 与 Bishop 的 "Homogeneous functionals and Bayesian data fusion with unknown correlation" — [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S1566253517302890)，未打开）。另外模型是我们自己选的，审稿人可能质疑不确定集过大导致结论平凡（例如最优规则退化为恒报 1/2 附近），需要在第一周就检查非平凡性。

### Gaps

- Arieli 等 (2018) 的开放问题和猜想没有读到原文措辞，现有表述是搜索工具的转述，不能当作逐字引用。
- Guo 等 (2401.17743) 的 0.0226 未在其原文中核实。
- Chen–Peng–Tang 与 Tang–Zhang 的结尾部分被截断，不知道作者是否列了开放问题。
- Levy–Razin 关于相关性模糊的两篇论文、Neyman–Roughgarden 的 "Are You Smarter Than a Random Expert? The Robust Aggregation of Substitutable Signals" 都没有打开；后者只在搜索结果中见到标题（[ResearchGate](https://www.researchgate.net/publication/355988756_Are_You_Smarter_Than_a_Random_Expert_The_Robust_Aggregation_of_Substitutable_Signals)）。
- de Oliveira–Ishii–Lin 的 PDF 抓取到的是二进制流，定理的精确陈述只来自摘要页。
- 搜索结果中出现一篇 MDPI 论文 "Beyond Consensus: Dependency-Aware Verification for Multi-Agent Decisions Under Correlated Reports"（[链接](https://www.mdpi.com/2079-9292/15/23/5588/pdf)），未打开，可能与候选题 D 相关。

---

## 问题 4　顺序审议中的次序效应与锚定（信息级联、LLM 智能体的羊群行为）：有没有薄但真实的理论文献？

### Takeaway

有，而且很薄：理论基本只来自 Krishnamurthy 组（把 LLM 智能体建模为贝叶斯社会学习者并证明有限时间内出现级联），其余 2025–2026 年的论文（首位发言者偏差、失控级联）全是没有形式模型的实验，因此"用哪个随机过程解释 LLM 级联不自我纠正"是一个可形式化的空位。

### Cited Findings

- Jain, Krishnamurthy, "Interacting Large Language Model Agents. Bayesian Social Learning Based Interpretable Models"（IEEE Access 2025，DOI 10.1109/ACCESS.2025.3538599）。Theorem 2：做顺序贝叶斯估计的一列 LLM 智能体在有限时间内形成信息级联并在行动上羊群化，不共享私有观测或只共享有限条时都成立。Theorems 3–4：集中控制与自主激励两种情形下，部分可观测马尔可夫决策过程的最优停止策略具有阈值结构。原文称该设定"can be extended to more general graph structures"。【已开全文前三分之一，定理的假设与 future work 一节未读到】— [arXiv 2411.01271](https://arxiv.org/html/2411.01271)
- "Steering the Herd: A Framework for LLM-based Control of Social Learning"。把 LLM 当作控制顺序智能体信息结构的集中规划者，羊群定义为经典意义上的吸收态；搜索摘要称 LLM 智能体需要更强的公共信念才进入级联。【仅搜索摘要】— [arXiv 2504.02648](https://arxiv.org/html/2504.02648v4)
- Hashemi, Ji, Chen, Macy, "LLM Multi-Agent Systems Are Vulnerable to Herding and Runaway Cascades"（2026-10-22，Cornell / Stanford）。智能体依次选条目并看到此前的流行度计数；13 个模型。**没有形式模型或定理**（没有 Pólya 瓮，也没有级联阈值证明）。弱影响下平均 KL 散度约为人类基准的 9 倍，强影响下约 4 倍；非推理模型的散度是推理模型的 2.4 倍（弱）和 3.2 倍（强）；强影响下所有 13 个模型里先行者比内在吸引力更能预测后来的流行度。人类的流行度与吸引力相关从 0.633 升到 0.773，LLM 在强影响下的变化平均接近零。局限原话："However, the results do not establish that correction could never occur over longer sequences." 【已开全文，末尾约 3.3 万字符被截断】— [arXiv 2610.30769](https://arxiv.org/html/2610.30769)
- Xu, Hooi, Qiao, "When Order Matters: First-Speaker Bias and Mitigation through Personality in Sequential Multi-Agent Debate"（2026-09-30）。顺序 MAD 存在明显的首位发言者偏差；把强模型排在弱模型之后会抵消其推理优势；给强智能体设定低宜人性可恢复其影响力。摘要页未见形式模型。【已开摘要页】— [arXiv 2609.38964](https://arxiv.org/abs/2609.38964)
- "Anchoring as a Structural Bias of Deliberation"（Erkenntnis）。针对**人类**审议的形式模型：偏好更新是顺序累积的，因此产生锚定；搜索摘要称首位发言者同时是权重最高者时，锚定效应从 −20.9 个百分点加倍到 −41.1 个百分点。【仅搜索摘要】— [Springer](https://link.springer.com/article/10.1007/s10670-024-00814-7)
- 其他只见标题的相邻论文（【仅搜索摘要】）："From Spark to Fire: Modeling and Mitigating Error Cascades in LLM-Based Multi-Agent Collaboration" — [arXiv 2603.04474](https://arxiv.org/pdf/2603.04474)；CalBench 提到首位发言者常常锚定协商 — [arXiv 2605.09823](https://arxiv.org/pdf/2605.09823)。

### Inferences

- **实验现象与一个经典三分法吻合**（推断）　"人类级联自我纠正、LLM 级联不纠正"对应带反馈函数的广义 Pólya 瓮的已知行为：选择概率正比于（内在吸引力 × 计数^γ）时，γ < 1 份额收敛到由吸引力决定的确定极限，γ = 1 极限随机，γ > 1 几乎必然出现垄断。凭记忆，这是 Davis (1990)、Khanin–Khanin (2001) 以及"balls-in-bins with feedback"文献的结论，本次未核实。2610.30769 没有做这种拟合。
- **次序问题在人类社会学习文献里早有形式化**（凭记忆）　Ottaviani 与 Sørensen 的 "Information aggregation in debate: who should speak first?" 讨论过发言次序；Bikhchandani–Hirshleifer–Welch (1992)、Banerjee (1992)、Smith–Sørensen (2000) 是级联的经典来源。LLM 的特殊之处是更新规则不是贝叶斯的，需要实测。

#### 候选题 E　顺序审议的锁定概率：非线性反馈瓮模型与"首位发言者"次序惩罚

1. **问题陈述**　(a) 在"第 t 个智能体以正比于 a_j·(c_j + 1)^γ 的概率选择选项 j"的模型中（a_j 是内在吸引力或正确性信号强度，c_j 是此前计数），求 N 个智能体之后错误选项领先的精确概率 W(N, a, γ)，以及先行者优势曲线；证明 γ 跨过 1 时 N→∞ 的错误锁定概率从 0 跳到严格正值的相变陈述及其有限 N 修正。(b) 一强多弱（准确率 q > p）的顺序审议中，强者排第 s 位时最终准确率的闭式 Acc(s)，证明次序惩罚 Acc(1) − Acc(N) 的符号与大小如何依赖 γ。(c) 用几百到一千次 API 调用估计若干模型的 γ，检验模型能否样本外预测 2610.30769 报告的散度排序。
2. **最近文献**　Jain–Krishnamurthy 2411.01271；Steering the Herd 2504.02648；Hashemi 等 2610.30769；Xu 等 2609.38964；Erkenntnis 的人类审议锚定模型。
3. **未解之处与证据**　2610.30769 确认没有形式模型（已核实），并明确说不能断定更长序列上不会纠正；2609.38964 的摘要只有实验。Krishnamurthy 组的定理假设智能体是贝叶斯的，而 2504.02648 的发现（LLM 需要更强公共信念才进入级联）说明真实更新规则偏离贝叶斯。
4. **拥挤度**　约 6–10 篇（2024-11 至 2026-10）。理论只有 Cornell 的 Krishnamurthy 组；实验来自 Macy 组（Cornell 社会学）、NUS（Hooi）等。增长中但不快，2026 年大约每季度一两篇。
5. **可行性与一周成果**　精确递推加蒙特卡洛，CPU 足够。一周内可交付：W(N, a, γ) 的精确表（N ≤ 50）、γ = 1 两侧的有限规模行为图、(b) 在 N = 3 时的闭式与符号证明、一个小规模（约 300 次调用）的 γ 估计试点。与本仓库 04 号方向衔接，可以沿用"分开真实到达时间与文字位置"的设计。
6. **主要风险**　数学核心是经典的（广义 Pólya 瓮、BHW 级联），新意在映射与参数估计，可能被认为"理论不新、实验太小"。(c) 部分是经验性的，受提示词措辞影响大。若 LLM 的反馈函数不是幂律形式，模型需要改。

### Gaps

- Jain–Krishnamurthy 的定理假设（B1–B3 的内容）和 future work 没有读到。
- "Herd behavior: Investigating peer influence in LLM-based multi-agent systems"（arXiv 2505.21588）只在别的论文引用中出现，未检索到内容。
- 上面列为"凭记忆"的瓮模型与社会学习经典文献都未核实。
- 没有找到专门研究 LLM 顺序审议中"发言次序最优设计"的定理性论文；不能排除经济学期刊中有 2025–2026 年的新工作。

---

## 问题 5　由评审者选评审者（评审换届、同行选择、LLM 评委团评下一届评委）：有什么理论？

### Takeaway

没有找到任何直接研究"LLM 评委选下一届评委"动态的定理性论文；最接近的是 2026 年关于无真值条件下给评委排序或在多数票与单一评委之间选择的少量工作，其中最新一篇给出了一个机器检验的 1/20 minimax 下界，它是否紧、如何随评委数和标签预算变化都没有答案。

### Cited Findings

- Wang 等, "When Majority Vote Hurts"（2026-12-07，AAAI-27）。评委准确率与错误依赖无法从无标签投票中识别；仅凭投票在"多数票"与"某一评委"之间做承诺，K=3 时最坏 regret 至少 1/20（机器检验）；小规模审计集提高平均准确率，但在极小标签预算下仍会损害一部分部署；一个旨在约束这种损害的 gate 在严格复分析下未通过预设判据。开源权重面板在同一语料上差距只有 0.007，作者认为排序取决于面板构成。【已开摘要页】— [arXiv 2612.11523](https://arxiv.org/abs/2612.11523)
- "A Judge-Aware Ranking Framework for Evaluating Large Language Models without Ground Truth"。搜索摘要称：从成对比较中联合估计模型质量与评委可靠度，通过似然自动降低不可靠评委的权重，并建立了估计量的可识别性与渐近理论；搜索结果标为 ICML 2026。【仅搜索摘要】— [arXiv 2601.21817](https://arxiv.org/html/2601.21817v3)
- "Truthfulness Despite Weak Supervision: Evaluating and Training LLMs Using Peer Prediction"。用 peer prediction 机制评分，搜索结果标为 ICLR 2026；主张能在能力差距扩大时抵抗欺骗。【仅搜索摘要】— [alphaXiv 2601.20299](https://www.alphaxiv.org/abs/2601.20299)
- 搜索摘要称一篇 ICLR 2025 论文证明：评委不比被评模型更准时，任何去偏方法最多把所需真值标签减少一半。标题与作者未在摘要中给出。【仅搜索摘要】— [ICLR 2025 论文 PDF](https://proceedings.iclr.cc/paper_files/paper/2025/file/4264ee4376776907c0b87ed70b959585-Paper-Conference.pdf)
- "Scoring, Reasoning, and Selecting the Best! Ensembling Large Language Models via a Peer-Review Process"：每个模型作为审稿人给其他模型的候选回答打分再选优，属于方法论文。【仅搜索摘要】— [arXiv 2512.23213](https://arxiv.org/html/2512.23213)
- 只见标题的相邻论文（【仅搜索摘要】）："Mediocrity is the key for LLM as a Judge Anchor Selection" — [arXiv 2603.16848](https://arxiv.org/pdf/2603.16848)；"Screening LLM Judges Without Ground Truth" — [arXiv 2610.24335](https://arxiv.org/pdf/2610.24335)；"The Judge is Part of the Experiment: Auditing Peer Context Sensitivity in LLM-Based Evaluation" — [arXiv 2608.04463](https://arxiv.org/html/2608.04463)。
- Kim 等 (ICML 2025) 在 LLM-as-judge 场景下考察了相关错误的下游影响。【仅搜索摘要】— [arXiv 2506.07962](https://arxiv.org/abs/2506.07962v1)
- 本仓库 06 号方向的现状：三个任务的交叉评分与第四任务的自评检验都没有支持"积累历史评分能削弱当选评委相对优势"的预期效应，保留为负结果。— [仓库 README](https://github.com/lania02/collective-decision-lab)

### Inferences

- **LLM-as-judge 整体饱和，但"无标签选评委"的理论子问题很薄**　综述和偏差审计论文数以百计，带可识别性或 minimax 结论的只找到约 3–5 篇，且都出现在 2026 年。
- **经典相邻理论**（均凭记忆、未核实）　不偏选择（Alon–Fischer–Procaccia–Tennenholtz 的 "Sum of us: strategyproof selection from the selectors"，Holzman–Moulin 的 "Impartial nominations for a prize"）处理的是策略性而非认识论准确率；"Voting for voters"（Barberà–Maschler–Shalev）与俱乐部或宪制动态（Acemoglu–Egorov–Sonin）处理自我延续的委员会，但没有真值与错误相关结构。Dawid–Skene 类模型在条件独立下保证"与多数一致率"对准确率单调，一旦存在共享错误簇就不再成立。

#### 候选题 F　无标签条件下"选评委还是用多数票"的精确 minimax 常数；评委换届的同质化吸收态

1. **问题陈述**　(a) 静态：K 个二值评委，联合错误分布属于给定类（至少包含各评委准确率 ≥ 1/2 的全部分布）。决策者只看到 n 道无标签题上的投票，再加 m 个带标签审计样本，需在"多数票"与"指定某一评委"之间选择。求 minimax regret R(K, m) 的精确值：2612.11523 的 1/20（K=3, m=0）是否紧；R(K, 0) 随 K 如何变化；使 R 降到 ε 以下所需的最小 m。(b) 动态（换届）：每个智能体有准确率 a 和错误簇标签 c，同簇智能体以概率 λ 犯同一个错。第 t 届面板用"与本届多数一致率"给候选打分，取前 k 名组成下一届。求阈值 λ*(k, 准确率差)，超过它时较差的同簇候选在期望上胜过较好的异簇候选；刻画吸收态，证明面板准确率在 λ < λ* 时是下鞅、λ > λ* 时可以是上鞅。
2. **最近文献**　Wang 等 2612.11523；Judge-Aware Ranking 2601.21817；peer prediction 2601.20299；Kim 等 2506.07962；Kohli 2605.29800；经典侧为不偏选择与 Dawid–Skene（凭记忆）。
3. **未解之处与证据**　2612.11523 的摘要只给出下界"at least 1/20"且限定 K=3，没有声称紧；审计集在小预算下仍有害、gate 未通过预设判据，这些都是作者自己报告的未解决点。换届动态我没有搜到任何 LLM 论文；本仓库 06 的负结果本身也需要一个解释模型。
4. **拥挤度**　静态问题约 5 篇，最新一篇距今 9 天，作者群分散。动态换届问题在 LLM 文献中为零命中。短期内被抢先的主要可能来自 2612.11523 的作者自己做后续。
5. **可行性与一周成果**　(a) K=3 时联合分布是 8 维单纯形上的点，minimax 是有限维的鞍点问题，可离散化后用 LP 求解并尝试给出匹配上界；结论适合 Lean 检验（原文已有机器检验先例）。(b) k=3 时"期望一致率"有闭式，一周内可以给出 λ* 的显式公式和吸收态模拟。可以用本仓库 06 已有的答卷回放程序做对照，不需要新增 API 调用，或只需几百次。
6. **主要风险**　我只读到 2612.11523 的摘要，其 Theorem 的精确设定（"K=3"是评委数还是别的量、分布类如何限定）未核实，候选题 (a) 的表述可能要调整，1/20 也可能已在正文中被证明是紧的。(b) 是自建玩具模型，容易被批评为结论由假设直接决定；众包文献中"基于一致率的声誉与合谋"可能已有相近结果（未检索）。

### Gaps

- 没有找到关于"评委团评选下一届评委"（jury succession）的 LLM 专门理论论文。检索词包括 peer selection、judges selecting judges、ranking judges without ground truth；这只能说明未命中，不能证明不存在。
- 2612.11523、2601.21817、2601.20299 的定理陈述都没有在原文中核实。
- ICLR 2025 那篇"标签节省至多一半"论文的标题和作者未确认。
- 不偏选择、cooptation 动态、Dawid–Skene 相关的经典文献本次都没有检索。

---

## 问题 6　拟合 LLM 智能体群体的观点动力学模型：有没有可识别的开放数学问题？

### Takeaway

2026 年出现了一批把 DeGroot、Friedkin–Johnsen 及其变体拟合到 LLM 对话轨迹的论文，结论彼此矛盾（有的说加入对初始观点的锚定没有改善拟合，有的说 LLM 基本符合 FJ，有的引入隐藏锚并自认弱可识别），这指向一个可以形式化的问题：短轨迹下这些模型的观测等价类是什么；但纯线性模型的收敛性质多半是线性代数的直接结果，数学分量有限。

### Cited Findings

- Probine, Bayiz, Fotiadis, Li, Yang, Topcu, "Characterizing Opinion Evolution of Networked LLMs"（v2 2026-10-10，UT Austin）。拟合八个模型（DeGroot、FJ、加同质偏好、FJ+Bias、仅 Bias 等），三个开源模型族、三个议题、30 个智能体的合成网络。主要发现：加入统一偏置项带来最大预测增益，积分平均误差最多降 88%，固执与同质偏好贡献很小。数学结果是 Lemma 1：FJ+Bias 的非凸双线性拟合等价于一个凸最小二乘重构。局限原话："we evaluate fits on a held-out test set of only eight initial-condition configurations"；"the recovered contributions of bias and social influence may depend on this design choice"。【已开全文，后约 3.9 万字符被截断】— [arXiv 2606.18276](https://arxiv.org/html/2606.18276)
- Pokharel, Dantu, "Hidden Anchors in Multi-Agent LLM Deliberation"（2026-06-17，UNT）。模型 x_i(k+1) = x_i(k) − α Σ_j A_ij (x_i(k) − x_j(k)) − β_i (x_i(k) − b_i)，b_i 是隐藏锚；β_i = 0 退化为 DeGroot，b_i = x_i(0) 退化为 FJ。**收敛与稳态没有证明**，原文说是"find empirically"。局限原话："The anchor is weakly identified."；"The positive result rests on one model."；每次运行只有 K=5 次转移时，逐智能体锚的置信区间在 46–87% 的运行中包含零。【已开全文】— [arXiv 2606.19494](https://arxiv.org/html/2606.19494v1)
- 搜索摘要中关于拟合优劣的矛盾：一条研究线报告 LLM 智能体不收敛到 DeGroot 预测的共识；一篇多轮对话论文称 LLM 观点形成"largely consistent with Friedkin–Johnsen"；2606.18276 报告 FJ 在所有误差指标上几乎与 DeGroot 重合；一篇对话模拟论文报告某模型上 DeGroot 残差低于 FJ（0.0087 对 0.1146）。【仅搜索摘要】— [alphaXiv 2602.12583](https://www.alphaxiv.org/de/abs/2602.12583)；[EMNLP 2026 Findings 论文 PDF](https://aclanthology.org/2026.findings-emnlp.2162.pdf)
- "Bayesian Belief Layer for Controllable Opinion Dynamics in LLM Agents"：用单个先验强度参数 κ 编码固执。【仅搜索摘要】— [arXiv 2609.21997](https://arxiv.org/html/2609.21997v2)
- "Digital Twins for Opinion Dynamics: A Generative LLM Framework for Social Networks"：报告其 LLM 模型的误差低于 FJ（0.250）和 Hegselmann–Krause（0.323）。【仅搜索摘要】— [arXiv 2609.19913](https://arxiv.org/html/2609.19913)
- Okawa (ICML 2026) 的偏差共识相变与 Minegishi 等的"大模型吸收共识"见问题 2。— [arXiv 2608.02827](https://arxiv.org/abs/2608.02827)；[arXiv 2610.31105](https://arxiv.org/abs/2610.31105)

### Inferences

- **矛盾的拟合结论暗示可识别性问题**　不同论文在不同轨迹长度、初始条件和网络上得到相反的模型排序，一种自然解释是这些模型在短时域内近似观测等价。这与本仓库 12 号方向（拟合相同图线的模型能否给出相反预测）是同一类问题。
- **Hidden Anchors 的"未证明"部分很可能是平凡的**（推断，未演算核对）　该模型对 x 是仿射线性的，稳态满足 (αL + B)x* = Bb，在步长稳定条件下 x* 是各锚的凸组合，"收敛到锚的凸包"应是直接推论。补上这个证明价值不大。

#### 候选题 G　LLM 观点动力学的可识别性：DeGroot / FJ / FJ+bias / 隐藏锚模型在短轨迹下的观测等价类

1. **问题陈述**　给定图 G、轨迹长度 T、初始条件集合 𝒳₀。(a) 刻画模型族 {DeGroot, FJ, FJ+Bias, Hidden-Anchor} 中参数的可识别集：给出隐藏锚 (β_i, b_i) 可识别所需的最小 T 和对初始条件的秩条件，并证明接近共识时 Fisher 信息矩阵的最小特征值按什么速率趋于零。(b) 构造在给定 (T, 𝒳₀) 上拟合误差不超过 ε、但对某一干预（例如固定一个智能体的观点）给出相反长期预测的两组模型，并求这种"相反预测"可能出现的最大 T。(c) 求使锚可识别性最大的 D-optimal 初始观点配置。
2. **最近文献**　Probine 等 2606.18276；Pokharel–Dantu 2606.19494；Okawa 2608.02827；Minegishi 等 2610.31105；2609.21997；2602.12583。
3. **未解之处与证据**　2606.19494 自己写明锚弱可识别、置信区间大面积包含零；2606.18276 承认只有八个留出初始条件、结论可能依赖设计选择；各论文的模型排序互相冲突。没有搜到针对 LLM 轨迹的可识别性定理。
4. **拥挤度**　本次检索见到约 10–15 篇（2026 年为主），来自控制与网络科学背景的小组（UT Austin 的 Topcu 组、UNT、东京大学松尾组、Okawa）。增长快，但几乎都是拟合与模拟。
5. **可行性与一周成果**　线性系统辨识加小规模数值实验，CPU 足够；LLM 轨迹可用几百次调用生成，也可以先用已发表论文的设定做合成数据。一周内可交付：四个模型的可识别条件表、一个"拟合相同但干预预测相反"的显式构造、最小 T 的下界证明。
6. **主要风险**　网络系统辨识是成熟领域，凭记忆有 Wai–Scaglione–Leshem 的 "Active sensing of social networks" 和 Ravazzi 等关于学习社会网络隐藏影响的工作，线性情形的可识别条件很可能已有标准结论。这样一来贡献只剩下"应用到 LLM"，数学新意低。真实 LLM 的更新是否线性也存疑（2606.18276 的结果是偏置项主导而非社会影响主导）。在七个候选里我把它排在最后。

### Gaps

- Okawa (ICML 2026) 的模型细节未见，无法判断"把相变结论严格化"是否构成独立的候选题。
- EMNLP 2026 Findings 那篇论文和 2602.12583 都只见搜索摘要，矛盾结论的具体实验条件未核对。
- 系统辨识方向的经典文献未检索，候选题 G 的新颖性没有保证。
- 没有找到把 Hegselmann–Krause 型有界置信模型的严格结果（例如收敛时间界）与 LLM 轨迹联系起来的论文。
