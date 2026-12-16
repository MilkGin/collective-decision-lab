# 弱委托人依赖强 AI 智能体的数学：监督、委托、验证与信息披露方向的候选选题

> 检索日期：2026-12-16。性质：**仅文献调研，未运行任何实验或计算**；文中所有"首周结果"均为拟定计划，不含已算出的数值。
> 核查标记：**【原文】**= 本次实际打开了论文正文 / 摘要页 / 帖子并读到相关内容；**【摘要页】**= 只打开了 arXiv 摘要页或会议海报页；**【仅检索】**= 只在搜索结果摘要里见到，未打开原文；**【记忆】**= 来自检索者的背景知识，本次未核实，使用前须复核。
> 候选编号与推荐顺序（详见各节 Inferences）：**A 上下文压缩 = 单向通信复杂度**（最贴合团队原题）＞ **B AI control 审计预算的闭式解与 anytime 情形** ＞ **C Debate Query Complexity 小规模精确值** ＞ **D 多智能体 delegated search 的 delegation gap** ＞ **E Nested Scalable Oversight 最优层数的解析理论** ＞ **F Unexploitable search 的有界博弈**；次选 **G 带 ε 比例系统性人类错误的辩论**、**H 策略稳健的 agreement / collaborative prediction 协议**。

## Scalable oversight theory: AI safety via debate (Irving et al.), doubly-efficient debate (Brown-Cohen, Irving, Piliouras), prover-estimator debate, obfuscated arguments, prover-verifier games, "scaling laws for scalable oversight" (Elo-based nested oversight). What precise complexity-theoretic or probabilistic open problems are stated in 2024-2026 papers? Which are small enough for a small team?

### Takeaway
辩论理论的"主线"问题（prover-estimator debate 的 stability、平均情形、Stackelberg 均衡）在 2026-10 已被 Li–Xun–Chen–Brown-Cohen 用 fractional block sensitivity 基本收口，并证明了黑箱下的逐实例最优，因此不宜再正面进攻；适合小团队的是三个边角：**Debate Query Complexity 的小规模精确值与"第三辩手"问题**（2026-02 新定义，只有上下界、没有任何显式函数的精确值）、**Nested Scalable Oversight 最优层数的解析理论**（原文明说"lacks an analytic solution"，多条结论仅数值）、以及 **unexploitable search 随机化博弈在计算/统计受限下的行为**（只有一篇论坛帖和一个证明草图）。

### Cited Findings
- UK AISI Alignment Project 的 computational complexity theory 页面逐条列出开放问题，包括："Can we shave one of these factors off or show that the bound is tight?"、"prove the claim, or find a counterexample"（estimator 是否必须指数时间）、"Is (ε, ρ)-stability the right notion and is there a better definition of stability?"、"Can an improved protocol be developed that re-introduces counterarguments"、"Is it possible to produce prover-estimator debate protocols where the estimator is able to prevent queries"（人类 oracle 错误）、prover-verifier games 的 "Can you find problems where a prover-verifier system provably can't guarantee safety"，以及 unexploitable search 的 "can you prove a system is making no 'use' of the free parameters"。【原文】 — [AISI Alignment Project: Computational Complexity Theory](https://alignmentproject.aisi.gov.uk/research-area/computational-complexity-theory)
- Prover-estimator debate（Brown-Cohen, Irving, Piliouras, 2025, arXiv 2506.13609）：Alice 把问题分解为子断言，Bob 只负责给子断言赋概率；在 stability 假设下诚实辩手可用与对手相当的计算量获胜。【仅检索，未打开正文；开放问题转引自 AISI 页面】 — [arXiv 2506.13609](https://arxiv.org/abs/2506.13609)
- **"How to Have a Sensitive Debate: An Instance-Optimal Protocol for AI Debate"**（Jiawei Li, Zhiyang Xun, Lijie Chen, Jonah Brown-Cohen；arXiv 2610.02557v1，2026-10-01）：对与 prover-estimator debate 相同的"足够稳定分解"问题类给出新协议，(i) 正确性为最坏情形而非平均情形；(ii) 诚实且正确是双方的 dominant-strategy equilibrium，而非 Stackelberg；(iii) 证明黑箱下界，协议逐实例最优。技术核心是把 stable decomposition 等价于 fractional block sensitivity ρ：Bob 按对偶 LP 的概率抽子断言，每层至少 1/ρ 概率抓到谎言，深度 d 时重复 O(ρ^d log n) 次；任何只对人类判断做黑箱查询的协议需 Ω(ρ^d) 次查询。【原文，PDF 全文已读摘要、1.1–1.2 节与第 6 节】 — [arXiv 2610.02557](https://arxiv.org/abs/2610.02557)
- 同文第 6 节留下的开放问题原话："the question remains: is it possible to design a protocol that goes beyond the fractional block sensitivity barrier we identify?"，并指出下界"only apply when human judgment is modeled as a black box"，"it is still possible that some other relaxation of the black-box oracle assumption could lead to better debate protocols"。【原文】 — [arXiv 2610.02557](https://arxiv.org/pdf/2610.02557)
- **"Debate is efficient with your time"**（Jonah Brown-Cohen, Geoffrey Irving, Simon C. Marshall, Ilan Newman, Georgios Piliouras, Mario Szegedy；arXiv 2602.08630v1，2026-02-09）定义 Debate Query Complexity：DQC(f) 是存在 (k, ℓ)-debate 协议的最小 ℓ，其中确定性验证者自适应地查询输入 x 与辩论记录中的 ℓ 个比特，轮数 k 固定但不设上限。主要结果：Theorem 9 PSPACE/poly = {f : DQC(f) ≤ O(log n)}；Corollary 4 若 f 依赖全部变量则 DQC(f) ≥ log n；Theorem 5 DQC(f) ≤ depth(C_f)+1；Theorem 6 DQC(f) ≤ log(size(C_f))+3；Corollary 7 若某 NP 函数 DQC(f) ≥ log n + 6 则其电路规模 ≥ 8n；Theorem 13 随机验证者（错误 ≤1/3）至少需 log(n) − 3 次查询。【原文】 — [arXiv 2602.08630](https://arxiv.org/html/2602.08630v1)
- 同文第 6 节开放问题原话："Does adding a third debater (or more) reduce query complexity for some function classes?"、"What other communication complexity tools yield DQC bounds?"、"proving a relatively simple bound on DQC of a single function would immediately yield a breakthrough in circuit complexity"。全文**没有**任何显式函数（parity、majority、AND/OR）的精确 DQC，也没有小规模数值表；对线性规模电路 cn 的函数，上下界只差加性常数 log c + 3。【原文】 — [arXiv 2602.08630](https://arxiv.org/html/2602.08630v1)
- **Scaling Laws For Scalable Oversight**（Engels, Baek, Kantamneni, Tegmark；arXiv 2504.18530，v3 2025-10-27，NeurIPS 2025）：Guard 胜率 p = (1 + 10^{(E_H − E_G)/400})^{-1}；domain Elo 是 general Elo 的 Double-ReLU 分段线性函数；n 步 NSO 的成功概率 p_win(n) = ∏_j p(G_j, H_j)，n* = argmax，仅在 n ∈ {1,…,20} 上搜索。斜率 m_G = m_H = 1 时 p_win(n) = (1+q)^{-n}，q = 10^{(Δ_domain − Δ_general + Δ_general/n)/400}；一阶条件原文称"lacks an analytic solution"。解析结果只有三个极限：Δ_domain → −∞ 时 n* ≈ Δ_general·ln(10)/400（一阶 Taylor 近似）；Δ_domain → +∞ 时 n* = 1；Δ_general = Δ_domain 时 n* = 1。【原文 v3，正文前 10 万字符】 — [arXiv 2504.18530v3](https://arxiv.org/html/2504.18530v3)
- 同文仅数值、未证明的结论：固定 Δ_domain 时 n* 随 Δ_general 增大而增大（m_G > m_H 的博弈）；Houdini 占优区（Δ_general < Δ_domain）一步最优；斜率不同时对角渐近线位于两斜率的平均；Backdoor Code 有两步最优的"Goldilocks zone"。400 Elo 差距下 NSO 成功率：Mafia 13.5%、Debate 51.7%、Backdoor Code 10.0%、Wargames 9.4%。【原文】 — [arXiv 2504.18530v3](https://arxiv.org/html/2504.18530v3)
- 检索 "nested scalable oversight / scaling laws for scalable oversight follow-up 2026" 未找到任何扩展其解析结果的 2026 年论文。【仅检索，一次查询】 — [arXiv 2504.18530 列表页](https://arxiv.org/abs/2504.18530)
- **Unexploitable search**（Jacob Pfau, Geoffrey Irving，Alignment Forum，2025-05-21）：输入空间 X、输出空间 Y、奖励 R: X×Y→[0,1]；失配智能体要么优化秘密奖励 S，要么把输出 y = A(x,z) 当作高容量 Shannon 信道隐写比特 z。问题：能否设计博弈，其近似均衡阻断上述两种用法，同时期望 R 距最优在 ε 内。提出的 randomization game：Bob 先选隐藏分类器 E，Alice 输出 y；E 不标记则 Alice 胜；被标记时 Bob 需给出可见分数相近且不被 E 标记的 y′。已有结果：无界算力 + 二值奖励时唯一 Nash 均衡是 Alice 在高奖励集合上均匀混合（脚注给证明草图）；在 symmetric solutions 假设下坏输出概率 ≤ 1/2。作者原话："Theoretically, whether the game as stated handles computational and statistical limitations gracefully is not clear to us. We think work in these directions would be very promising!"【原文】 — [Alignment Forum](https://www.alignmentforum.org/posts/CuneN5HmLnztsLRzD/unexploitable-search-blocking-malicious-use-of-free-1)
- **Dodging systematic human errors in scalable oversight**（Geoffrey Irving，Alignment Forum，2025-05-14）：人类 oracle H: X → ΔY；假设 H 在 x ~ μ 上至多 ε 比例出错；Bob 选分类器 R，Pr_{x~μ}(R(x)=1) ≤ ε，可任意改写被标记查询的答案。唯一结果（无证明）：无界辩手下 Alice 获胜当且仅当存在对 ε 比例错误稳健的论证。原话："It's less clear what happens if we try to impose efficiency limits on the debaters."、"We have some upcoming work trying to add these limits in a recursive debate context."【原文】 — [Alignment Forum](https://www.alignmentforum.org/posts/EgRJtwQurNzz8CEfJ/dodging-systematic-human-errors-in-scalable-oversight)
- Neural Interactive Proofs（Lewis Hammond, Sam Adam-Day；arXiv 2412.08897，ICLR 2025）用 prover-verifier games 统一已有协议并指出 Anil et al. (2021) 协议的理论局限；本次检索未见 2025–2026 的后续定理性工作。【仅检索】 — [arXiv 2412.08897](https://arxiv.org/abs/2412.08897)

### Inferences

#### 候选 C：Debate Query Complexity 的小规模精确值、显式函数常数与"第三辩手"问题
1. **问题陈述。**（a）对所有 n ≤ 4（必要时按 NPN 等价类到 n = 5）的布尔函数，用穷举博弈树搜索算出精确 DQC(f)，并给出达到下界 log n 与上界 log(size)+3 的函数刻画；（b）对 AND_n、OR_n、PARITY_n、MAJ_n 证明 DQC 的精确值或把加性常数从"≤ log c + 3"压到 ±1；（c）形式化一个不"平凡占优"的三辩手模型，证明或否证存在函数族使三辩手查询数严格小于二辩手。全部命题有限、可证伪，小规模结论可在 Lean 中以 decide / 证书形式验证。
2. **最近文献。** Brown-Cohen, Irving, Marshall, Newman, Piliouras, Szegedy 2026（定义 DQC，证明 PSPACE/poly 刻画与上下界）[arXiv 2602.08630](https://arxiv.org/html/2602.08630v1)；Li, Xun, Chen, Brown-Cohen 2026（FBS debate，黑箱查询下界 Ω(ρ^d)）[arXiv 2610.02557](https://arxiv.org/abs/2610.02557)；Brown-Cohen, Irving, Piliouras 2025（prover-estimator debate）[arXiv 2506.13609](https://arxiv.org/abs/2506.13609)；Irving, Christiano, Amodei 2018 与 Brown-Cohen, Irving, Piliouras 2023 "Scalable AI Safety via Doubly-Efficient Debate"（二者由 AISI 页面列为前作，本次未打开）[AISI 页面](https://alignmentproject.aisi.gov.uk/research-area/computational-complexity-theory)。
3. **未解之处与证据。** 原文明确提问第三辩手与通信复杂度工具，且没有任何显式函数的精确 DQC、没有小规模表（上条 Cited Findings）。一般性下界被原文自己封死：超过 log n + 6 的下界即给出 ≥ 8n 的电路下界，所以只有"常数级精确值"和"模型变体"是可做的。
4. **拥挤度。** 直接相关论文 1 篇（2026-02），外围辩论复杂度论文约 6–8 篇；活跃团队基本就是 Google DeepMind + UK AISI + 合作的复杂度学者（Szegedy、Newman、Lijie Chen）。2026 年该组出了至少两篇（2 月、10 月），速度中等偏快，但方向是"新协议/大定理"，不是小规模枚举。Semantic Scholar 引用数本次因限流未取到。
5. **可行性与首周结果。** 纯 CPU：n ≤ 4 共 65,536 个函数，按 (k, ℓ) 枚举验证者决策树 + 交替量词博弈求值；k 无上界是难点，需先证明"小 n 时 k 可截断到某常数"的引理。首周目标：n ≤ 3 全表 + n = 4 的 NPN 代表元；AND/OR/PARITY 在 n ≤ 8 的精确值猜想；一个 Lean 可验的"DQC(PARITY_4) = ?"证书。LLM 调用几乎不需要。
6. **主要风险。**（i）定义细节（验证者能查输入也能查记录、k 不限）使小规模值全部贴着 ⌈log n⌉ 或 ⌈log n⌉+1，结果平淡；（ii）原作者组很可能已有内部数值；（iii）"交替查询/博弈式决策树"在 query complexity 文献中可能已有等价对象（PH 决策树、competing-prover / refereed games——【记忆】，未核实），需先做一次旧名检索。

#### 候选 E：Nested Scalable Oversight 最优层数 n* 的解析理论与相变
1. **问题陈述。** 在 Engels et al. 的模型 p_win(n) = (1+q)^{-n}，q = 10^{(Δ_domain − Δ_general + Δ_general/n)/400}（m_G = m_H = 1）下：（a）证明 n*(Δ_general, Δ_domain) 关于 Δ_general 单调不减、关于 Δ_domain 单调不增，并给出 n* = 1 与 n* ≥ 2 的精确相界曲线；（b）给出 n* 的带误差界渐近式（原文只有无误差项的一阶近似 Δ_general·ln 10/400）；（c）推广到一般斜率 m_G ≠ m_H 与一般 link function（logistic 之外的任意对数凹胜率函数），证明或否证"对角渐近线在两斜率平均处"；（d）回答 max_n p_win(n) 作为 Δ_general 的函数是否有非零下确界（即嵌套监督能否在任意大差距下保持常数成功率）。
2. **最近文献。** Engels, Baek, Kantamneni, Tegmark 2025 [arXiv 2504.18530v3](https://arxiv.org/html/2504.18530v3)（唯一的理论来源）；AISI 经济/博弈页面在 bounded rationality 下问 "How should we model 'more capable' or 'more intelligent' in this framework?" [AISI: Economic Theory and Game Theory](https://alignmentproject.aisi.gov.uk/research-area/economic-theory-and-game-theory)；Buhl et al. 2025 的 debate safety case（由 AISI 页面转引，未打开）。
3. **未解之处与证据。** 原文："lacks an analytic solution"；n* 只在 {1,…,20} 上数值搜索；四条性质标为数值观察（见 Cited Findings）。本次检索未见后续解析工作。
4. **拥挤度。** 理论上 1 篇；引用它的多为经验/综述工作（引用数未取到，【推断】几十量级）。MIT Tegmark 组之外没有看到专门做这套 Elo 数学的团队。很稀疏。
5. **可行性与首周结果。** 这是一元实分析 + 离散 argmax 问题，CPU 即可；首周可交：m_G = m_H = 1 情形 n* 的完整刻画定理（含相界闭式或 Lambert-W 表达）、数值对照表、Lean 中用 Mathlib 实分析形式化的单调性引理。零 LLM 调用。
6. **主要风险。** 数学上偏"轻"，审稿人可能认为只是对一个启发式模型做微积分；模型本身的现实性受质疑（原文也承认单步模拟"might not generalize"）。适合作为一周内的热身或更大论文的一节，不适合作为主项目。

#### 候选 F：Unexploitable search 随机化博弈在有界分类器 / 有限样本下的定量保证
1. **问题陈述。** 对 Pfau–Irving 的 randomization game：（a）在非二值奖励 R ∈ [0,1] 与 ε-近似均衡下，刻画 Alice 均衡分布（是否为高奖励集合上的某种 max-entropy 分布）并给出隐写信道容量上界（比特数作为 ε 与 |高奖励集| 的函数）；（b）把 Bob 限制在 VC 维 d 的分类器族，证明坏输出概率的上界如何从 1/2 退化（给出 d 的显式函数或反例）；（c）有限样本训练时，需要多少局博弈才能把可利用自由度压到 δ 以内。小规模有限博弈可用 LP 精确求均衡作为反例搜索器。
2. **最近文献。** Pfau & Irving 2025 [Alignment Forum](https://www.alignmentforum.org/posts/CuneN5HmLnztsLRzD/unexploitable-search-blocking-malicious-use-of-free-1)；AISI 复杂度页面的 unexploitable search 小节 [AISI 页面](https://alignmentproject.aisi.gov.uk/research-area/computational-complexity-theory)；背景上相关的 backdoor defendability（Goldwasser et al. 2022/2025、Christiano et al. 2024，由 AISI 页面转引，未打开）。
3. **未解之处与证据。** 作者原话见 Cited Findings（"is not clear to us"）；已有的只有无界算力 + 二值奖励的证明草图。
4. **拥挤度。** 直接文献 1 篇论坛帖 + AISI 议程条目；本次未检索到正式论文后续。极稀疏，但 AISI 称接受相关资助申请，说明他们自己或受资助者可能在做。
5. **可行性与首周结果。** |Y| ≤ 12 的有限实例用 LP 求全部均衡，验证/推翻"均匀混合唯一性"在三值奖励下的推广；给出 VC 受限 Bob 下坏输出概率 > 1/2 的最小反例或证明上界。CPU 足够。
6. **主要风险。** 定义尚未稳定（"similar visible score""symmetric solutions assumption"都是非正式的），容易变成"自己定义自己证明"；可能与通用隐写（provably secure steganography）、随机性提取或 max-entropy RL 的已有结果重名（【记忆】，未核实）。

#### 候选 G（次选）：带 ε 比例系统性人类错误的辩论，在 FBS 框架下的精确刻画
1. **问题陈述。** 把 Irving 2025 的"Bob 可改写 μ-测度至多 ε 的 oracle 查询"并入 Li et al. 2026 的递归分解/FBS 协议：证明存在（或不存在）协议使诚实策略在有界辩手下仍是 dominant strategy，并给出查询复杂度 ρ^d 如何随 ε 变化的紧界；特别是确定临界 ε*(ρ, d)，超过它任何黑箱协议都失败。
2. **最近文献。** Irving 2025 [帖子](https://www.alignmentforum.org/posts/EgRJtwQurNzz8CEfJ/dodging-systematic-human-errors-in-scalable-oversight)；Li, Xun, Chen, Brown-Cohen 2026 [arXiv 2610.02557](https://arxiv.org/abs/2610.02557)；Brown-Cohen, Irving, Piliouras 2025 [arXiv 2506.13609](https://arxiv.org/abs/2506.13609)；AISI 页面第 12 条开放问题 [AISI 页面](https://alignmentproject.aisi.gov.uk/research-area/computational-complexity-theory)。
3. **未解之处。** 帖子只给无界辩手的等价刻画且无证明；有界情形作者说"less clear"；FBS 论文未处理 oracle 错误（据其摘要与第 6 节）。
4. **拥挤度与风险。** 作者明说有 "upcoming work"，被原组抢先的概率高；这是把它列为次选的唯一原因。首周可做的是 d = 1、aggregator = majority 的玩具情形闭式解。

- 综合判断：prover-estimator debate 的 stability / 平均情形 / 均衡概念三条开放问题，在 2026-10 之后应视为"基本已解"，AISI 页面上的对应条目可能尚未更新（页面条目与 2610.02557 的对照为本检索者的推断）。
- prover-verifier games / neural interactive proofs 一线在 AISI 页面有四个开放问题，但都偏宽泛（"What theoretical guarantees can be achieved…"），本次未找到足够尖锐、可一周起步的子命题，暂不列为候选。

### Gaps
- 未能打开 prover-estimator debate（2506.13609）、doubly-efficient debate、Irving et al. 2018 的正文；它们的定理陈述在本笔记中均为转述。
- 未能取得各论文的 Semantic Scholar 引用数（API 返回 429，仅取到 Control Tax 一条），拥挤度估计主要靠检索到的论文数量与作者群。
- 没有系统检索 2602.08630 与 2610.02557 的引用文献列表，"无后续工作"只基于关键词搜索未命中。
- 未核实 DQC 是否与已有的"博弈式/交替查询复杂度"概念等价。

## AI control / monitoring mathematics: optimal audit budget allocation, trusted monitoring as a game (e.g. "Games for AI Control"), sequential auditing/untrusted monitoring collusion; are there clean open optimization or game-theoretic problems with closed-form answers still missing?

### Takeaway
有，而且原文点名：Control Tax（v3，2026-03）只对 upfront auditing 与 batch trusted monitoring 给出了 N→∞ 的闭式解，**sequential 情形的 min–max 变分问题只做了 Adam 数值鞍点优化，anytime（未知期限）情形被作者直接称为 "remain an open problem"，batch 与 sequential 安全性差距与 ROC 凸性的关系只是 "We hypothesize"**。AI control 的经验论文很多，但做闭式数学的不超过五六篇。

### Cited Findings
- **Control Tax: The Price of Keeping AI in Check**（Terekhov, Liu, Gulcehre, Albanie；arXiv 2506.05296，v3 2026-03-02）：模型为 N 个任务、审计比例 c、攻击者每任务以 p_b 植入后门、成功率 p₊、无状态红队、蓝队审计到任一后门即胜。Upfront auditing 的 N→∞ 闭式：p_b* = (1/(d−c))·log(d/c)·(1/N) + o(1/N)，红队胜率 P_w* = (c/d)^{c/(d−c)}(1 − c/d)，d = c + (1−c)p₊；batch trusted monitoring 同形，c 换成 t₀ = t(s(c,0))。【原文 v3】 — [arXiv 2506.05296v3](https://arxiv.org/html/2506.05296v3)
- 同文 sequential（SNAC）情形：蓝队选 [0,1] 上积分为 c 的非增分配 p(τ)；Lemma 1 只证明"重排为非增不劣"；博弈值 P_w* = min_p max_{λ>0} P_w(p; λ) 无闭式，附录 J 原话 "We implemented saddle point optimization for both the exact finite N expression and the limit approximation"（Adam）；作者称求精确最优 p "is too complex"。Theorem 2：常数审计率下攻击者最优是 p_b = 1。【原文】 — [arXiv 2506.05296v3](https://arxiv.org/html/2506.05296v3)
- 同文 anytime 情形（附录 G）："Due to this infinite horizon, Lemma 1, which explicitly depends on a finite sum, no longer applies."、"The precise dynamics of the anytime trusted monitoring setting remain an open problem."；正文："A proper theoretical treatment of the anytime monitoring case could also prove beneficial."；batch vs sequential 差距（附录 C.9）："We hypothesize that this issue is related to the convexity of the ROC curves."【原文】 — [arXiv 2506.05296v3](https://arxiv.org/html/2506.05296v3)
- Control Tax 在 Semantic Scholar 的引用数为 14（2026-12-16 查询）。【原文，API 返回】 — [Semantic Scholar API](https://api.semanticscholar.org/graph/v1/paper/arXiv:2506.05296?fields=title,citationCount,year)
- **Games for AI Control**（Griffin, Thomson, Shlegeris, Abate；arXiv 2409.07985，2024-09）：AI-Control Game 是两人、双目标、部分可观测、有限期限的 leader–follower 随机博弈；Prop. 3.5 均衡存在；Prop. 4.1/Cor. 4.2 对无记忆阈值协议，安全性是红队后门率 β 的 M 次多项式（M 为题目数），最优 β 为其在 [0,1] 上的极小点；Lemma 5.1–Thm 5.3 把 Pareto 前沿化为一族零和 POSG；Prop. 5.4 红队用无记忆行为策略时 minimax 等式可以失败（给了反例）。结果只覆盖无记忆协议，记忆依赖协议留作 future work。【原文 v1，正文前 10 万字符】 — [arXiv 2409.07985](https://arxiv.org/html/2409.07985v1)
- **When can we trust untrusted monitoring? A safety case sketch across collusion strategies**（Gardner-Challis, Bostock, Kozhevnikov, Sinclaire, Velja, Abate, Griffin；arXiv 2602.20628，2026-02-24）：红队胜率写成四因子乘积（通过 honeypot、通过前置审计、至少发动一次攻击、在被审计前得手），均衡"numerically estimate"；**无任何定理**，自称 "This remains a toy model"，并列出独立性假设、二值评分、attack selection 未建模等局限。作者名单在抽取文本中有乱码，需对 PDF 复核。【原文 v1，前 10 万字符】 — [arXiv 2602.20628](https://arxiv.org/html/2602.20628v1)
- **Combining Cost-Constrained Runtime Monitors for AI Safety**（Hua, Baskerville, Lemoine, Hopman, Bhatt, Tracy；arXiv 2507.15886，v4 2025-10）：在平均成本约束下最大化干预 recall，用 Neyman–Pearson 引理按似然比分配干预，对"何时调用哪个 monitor"做穷举搜索。【摘要页】 — [arXiv 2507.15886](https://arxiv.org/abs/2507.15886)
- "Adaptive Attacks on Trusted Monitors Subvert AI Control Protocols"（arXiv 2510.09462）同样用数值优化在时间上分配审计预算，未处理未知/无限期限。【仅检索】 — [arXiv 2510.09462](https://arxiv.org/pdf/2510.09462)
- AISI 经济/博弈页面把 "How can we design mechanisms to prevent collusion between AI agents and a monitoring system?" 列为开放问题（引 Bhatt et al., 2025）。【原文】 — [AISI: Economic Theory and Game Theory](https://alignmentproject.aisi.gov.uk/research-area/economic-theory-and-game-theory)

### Inferences

#### 候选 B：序贯/anytime 审计预算分配的闭式最优策略与 ROC 凸性定理
1. **问题陈述。** 取 Control Tax 的模型。（a）**Sequential 变分问题**：对参数化 ROC 族（如幂律 t = f^γ、binormal），求 min_{p 非增, ∫p = c} max_{λ>0} P_w(p; λ) 的精确解或 Euler–Lagrange 刻画，证明最优 p(τ) 的形状（是否 p(0) = 1 后指数/幂律衰减）。（b）**ROC 凸性猜想**：证明或否证"当 ROC 曲线为凹（即等于其凸包）时 batch 安全性 ≥ sequential 安全性，反例恰来自非凹段"。（c）**Anytime**：定义无限期限博弈的值（折现或停时先验下），证明值的存在性、给出最优审计"支出函数"，并解释原文提到的 p_b → 0 处的非一致收敛。（d）把 Games for AI Control 的"安全性是 β 的 M 次多项式"在 M→∞ 取极限，与 Control Tax 的 Poisson 极限对接，给出误差阶。
2. **最近文献。** Terekhov et al. 2025/2026 [arXiv 2506.05296v3](https://arxiv.org/html/2506.05296v3)；Griffin et al. 2024 [arXiv 2409.07985](https://arxiv.org/html/2409.07985v1)；Gardner-Challis et al. 2026 [arXiv 2602.20628](https://arxiv.org/html/2602.20628v1)；Hua et al. 2025 [arXiv 2507.15886](https://arxiv.org/abs/2507.15886)；Terekhov 等的 adaptive attacks 论文 [arXiv 2510.09462](https://arxiv.org/pdf/2510.09462)【仅检索】；Greenblatt, Shlegeris, Sachan, Roger "AI Control: Improving Safety Despite Intentional Subversion"（【记忆】arXiv 2312.06942，本次未打开）。
3. **未解之处与证据。** 三处原话见 Cited Findings："remain an open problem"、"We hypothesize…convexity of the ROC curves"、鞍点仅数值。检索 "anytime trusted monitoring … 2026" 未见解决该问题的后续论文（一次查询）。
4. **拥挤度。** AI control 整体 2024–2026 约有数十篇（多为经验协议与红队），但含定理的只有 Griffin et al.、Terekhov et al. 及其后续，约 3–6 篇；活跃团队：Redwood Research、Oxford（Abate/Griffin）、Tübingen/ELLIS（Terekhov/Albanie）、UK AISI、LASR Labs。2026 年速度：经验侧快，数学侧慢。
5. **可行性与首周结果。** 一维变分 + 数值验证，CPU 足够；ROC 曲线可直接用论文公开的拟合参数（如 Griffin et al. 的 Beta 分布），不需要任何 LLM 调用。首周可交：幂律 ROC 下 sequential 问题的闭式或半闭式解 + 与 Adam 数值解的对照；ROC 凸性猜想在两点分段线性 ROC 上的证明或最小反例；anytime 博弈在几何停时先验下的值公式。
6. **主要风险。**（i）upfront auditing 的无 monitor 版本很可能就是经典 inspection game（Dresher / Avenhaus–von Stengel，【记忆】未核实），需先查清以免重新发现；审计预算随时间的分配与序贯分析里的 α-spending 函数同构的可能性也要查。（ii）原作者把 anytime 列为 future work，可能已在做。（iii）无状态红队假设被经验论文（attack selection、adaptive attacks）削弱，闭式解的实用意义会被质疑——可通过把"红队可观测 subtlety 反馈"作为第二个定理来对冲。

- untrusted monitoring 的合谋数学目前只有 Gardner-Challis et al. 的四因子乘积公式且无定理；"最优 honeypot 数与审计数的分配 n_h vs n_a 的闭式"是候选 B 的自然延伸，但其参数（slack honeypots、合谋 ROC）依赖经验测量，独立成题风险较大。

### Gaps
- Control Tax 与 Games for AI Control 的附录后半部分未读全（抓取截断），变分问题的精确表达式（Eq. 7/8 或 Eq. 41）需在动手前对 PDF 复核。
- 未系统检查引用 2506.05296 的 14 篇论文中是否已有人解决 anytime 情形。
- Greenblatt et al. 2023 原文、Bhatt et al. 2025（Ctrl-Z）、Mallen et al. 的 subversion strategy 论文均未打开核实。
- 未检索 inspection game 经典文献以确认重名风险。

## Delegation and contract theory with AI agents: algorithmic contract design, delegated search / delegated choice (Kleinberg-Kleinberg), delegation to agents with misaligned objectives, "principal-agent with a learning/LLM agent", contracts for multi-agent pipelines. Which specific bounds (approximation ratios, sample complexity) are open?

### Takeaway
最尖锐的现成缺口在 **多智能体 delegated search 的 delegation gap**：Bechtel–Dughmi (2024) 给出下界 p（p^k + p − 1 = 0 的正根，p = 1 − Θ(ln k / k)）与上界 1 − 1/(2k+1)，并直接问 "Which, if either, of our bounds on the delegation gap are tight?"。面向 "AI 是否对齐未知" 的委托模型（Fudenberg–Liang 2025、Herrmann et al. 2025）刚出现，偏经济建模；algorithmic contract theory 整体已饱和，不建议整体进入。

### Cited Findings
- **Efficient Multi-Agent Delegated Search**（Curtis Bechtel, Shaddin Dughmi；arXiv 2411.00181，2024-10-31）：k 个 agent、无支付机制。agent-symmetric 对抗模型下存在 p-近似阈值机制，p 为 p^k + p − 1 = 0 的唯一正根，p = 1 − Θ(ln k / k)；随机分配（shuffled）模型同样成立；fully symmetric 模型下任何机制不优于 1 − 1/(2k+1)；一般模型下对任意 ε > 0 有实例使委托人只能得到 1/2 + ε。【原文】 — [arXiv 2411.00181](https://arxiv.org/html/2411.00181v1)
- 同文第 5 节开放问题原话："Which, if either, of our bounds on the delegation gap are tight?"、"Can we get a full characterization of optimal mechanisms for strategic multi-agent delegation?"、"How do these results change when considering the larger class of randomized mechanisms?"、"Are there weaker or alternative forms of symmetry under which the principal can still achieve"（优于 1/2）。【原文】 — [arXiv 2411.00181](https://arxiv.org/html/2411.00181v1)
- Kleinberg & Kleinberg, "Delegated Search Approximates Efficient Search"（EC 2018）：通过与 prophet inequality 的联系证明委托可以常数近似非委托的有效搜索基准。【仅检索】 — [arXiv 1806.06933](https://arxiv.org/abs/1806.06933)
- Braun, Hahn, Hoefer, Schecker, "Delegated Online Search"（2022；IJCAI 2023）：在线委托最坏比为 Θ(1/n)；按 agent 效用差异 α 参数化得到 Ω(log log α / log α) 等紧界。【仅检索】 — [arXiv 2203.01084](https://arxiv.org/pdf/2203.01084)
- **Delegation with Costly Inspection**（Hajiaghayi, Krysta, Mahdavi, Shin；arXiv 2506.07162，EC 2025）：agent 可谎报、委托人检查有成本；模型推广了 nonobligatory-inspection Pandora's box（故 NP-hard）；无成本委托下 3-近似且紧，等检查成本时 2-近似；一般（有成本委托）情形只对"a rich class of instances"有常数近似。【摘要页】 — [arXiv 2506.07162](https://arxiv.org/abs/2506.07162)
- **Friend or Foe: Delegating to an AI Whose Alignment is Unknown**（Drew Fudenberg, Annie Liang；arXiv 2509.14396，2025-09，econ.TH）：决策者选择向 AI 披露哪些患者属性；披露越多，对齐的 AI 越有用、失配的 AI 越有害；最优策略是披露能识别"罕见但高需求"人群的属性，其余合并。【摘要页】 — [arXiv 2509.14396](https://arxiv.org/abs/2509.14396)
- "A Decision-Theoretic Approach for Managing Misalignment"（Herrmann, Chari, Qian, Sharvesh, Levinstein；arXiv 2512.15584，IASEAI'26）：把委托建模为对 agent 价值与能力的不确定下的决策；universal delegation 需要近乎完美对齐。【仅检索】 — [arXiv 2512.15584](https://arxiv.org/abs/2512.15584v2)
- 合同方向 2026 年可见的工作："Contracts for LLM Delegation"（NeurIPS 2026 列表；推导最优线性合同，agent 在不同成本–能力技术间选择）【仅检索】 — [NeurIPS 2026](https://neurips.cc/virtual/2026/169657)；"Incentivizing Quality Text Generation via Statistical Contracts"（arXiv 2406.11118）【仅检索】 — [arXiv 2406.11118](https://export.arxiv.org/pdf/2406.11118)
- AISI 经济/博弈页面的机制设计开放问题："Can we find the optimal mechanism for the principal"（在危害概率与模型有用性之间权衡，引 Carroll 2015）、"How should we think of the contractible/non-contractible action space"。【原文】 — [AISI: Economic Theory and Game Theory](https://alignmentproject.aisi.gov.uk/research-area/economic-theory-and-game-theory)

### Inferences

#### 候选 D：k 个（失配）子智能体的 delegated search——delegation gap 的紧常数
1. **问题陈述。** 在 Bechtel–Dughmi 的 agent-symmetric / fully symmetric 模型中确定 delegation gap 的精确值 g(k)。已知 p_k ≤ g(k) ≤ 1 − 1/(2k+1)。按其公式推算（本检索者的算术，非原文数值）：k = 2 时 p_2 = (√5 − 1)/2 ≈ 0.618，上界 0.8；渐近上"缺口" 1 − g(k) 介于 Θ(1/k) 与 Θ(ln k / k) 之间。目标：（a）求 g(2) 的精确值或把区间 [0.618, 0.8] 显著收窄；（b）判定 1 − g(k) 的阶是 1/k 还是 (ln k)/k；（c）随机化机制是否严格更强（原文第三问）。
2. **最近文献。** Bechtel & Dughmi 2024 [arXiv 2411.00181](https://arxiv.org/html/2411.00181v1)；Kleinberg & Kleinberg 2018 [arXiv 1806.06933](https://arxiv.org/abs/1806.06933)；Braun et al. 2022 [arXiv 2203.01084](https://arxiv.org/pdf/2203.01084)；Hajiaghayi et al. 2025 [arXiv 2506.07162](https://arxiv.org/abs/2506.07162)；Fudenberg & Liang 2025 [arXiv 2509.14396](https://arxiv.org/abs/2509.14396)；Bechtel, Dughmi, Patel "Delegated Pandora's Box"（EC 2022，【记忆】未打开）。
3. **未解之处与证据。** 原文第 5 节的逐条提问（见 Cited Findings）；本次检索未见 2025–2026 年收紧这两个界的论文（一次查询，未查引用列表）。
4. **拥挤度。** delegated choice / delegated search 这一支在 EC/SODA 社区 2018 年以来约 20–30 篇（【推断】，未逐篇清点），多智能体版本只有 1 篇；活跃团队：USC（Dughmi）、Maryland（Hajiaghayi）、Frankfurt（Hoefer）。2026 年速度慢。与"AI 智能体"的联系是解释性的（orchestrator 把搜索分给 k 个偏好不一致的子 agent、只能接受/拒绝提案、无支付），不是原文的动机。
5. **可行性与首周结果。** 小支撑离散实例（每个 agent 2–4 个候选、有限取值）上，确定性阈值机制与一般机制都可枚举或写成 LP/MILP，CPU 可行。首周目标：k = 2 的计算机搜索给出优于 0.618 的机制或低于 0.8 的坏实例；把最优实例结构猜成解析族后手工证明；证书可交 Lean 验算。无需 LLM。
6. **主要风险。**（i）fully symmetric 上界与 agent-symmetric 下界所在模型不同，"收紧"必须先对齐模型，否则命题不成立；（ii）连续分布下的最优机制可能没有有限刻画，计算机搜索只能给单侧界；（iii）AI 相关性弱于其他候选，写作时需要补一个"子 agent 有私有偏好 + 只能提名"的动机段。

- 不推荐整体进入 algorithmic contract theory：本次检索到的 2026 年"LLM 合同"论文多为把标准线性合同搬到 LLM 场景（如 "Contracts for LLM Delegation"），没有看到被点名的未解近似比；该领域据检索者【记忆】已有百篇量级文献与专门综述（Dütting, Feldman, Talgam-Cohen），属题目所说的饱和区。
- Fudenberg–Liang 的"向可能失配的 AI 披露哪些属性"与团队原题（决策充分披露）方向相反但结构对称：这里是**委托人向 agent 披露多少**。一个可形式化的小问题是其最优披露分割的组合复杂度与比特数界，但原文是否留下明确开放问题未核实（只读了摘要页）。

### Gaps
- Kleinberg–Kleinberg、Braun et al.、Herrmann et al.、"Contracts for LLM Delegation"、statistical contracts 均未打开正文；其结果为检索摘要转述。
- 未取得 2411.00181 的引用数（API 限流），也未查看其引用列表，无法排除 2025–2026 年已有人收紧界。
- 未检索 "principal-agent with a learning agent"（如 contracting with a learning agent）一线在 2026 年的开放界；该子方向本笔记没有证据。
- 多智能体管线（pipeline）合同是否有 2026 年的紧界结果：未找到可靠来源。

## Decision-sufficient communication: how many bits/tokens must an informed agent send so a downstream decision maker can act near-optimally across a FAMILY of future decision problems (rate-distortion for decisions, functional compression, "task-oriented / goal-oriented communication", value of information under communication constraints, decision-theoretic sufficient statistics / omniprediction / outcome indistinguishability / calibration for downstream decision makers such as "calibration for decision making", U-calibration, decision calibration). Where is the theory thin? Is there a natural "agent handoff / context compression / memory summarization" formalization with open bounds?

### Takeaway
有，而且就在 2026 年下半年成形：**Context Compaction Theory（Tirmazi, Markelon, Bishop, Mitzenmacher，2026-08，自称 preliminary version）证明"对一族查询在目标误差内作答的最小压缩预算 = 诱导问题的单向通信复杂度"，并列出四个开放问题（自适应对手、selection vs generation 的差距刻画、多次压缩的误差增长、多项式时间可达性）**——这与团队原题"对一族未来决策的决策充分披露"在形式上是同一个对象。校准/omniprediction 一线（U-calibration、CDL）理论已较成熟且由强组快速推进，只剩多分类 CDL 等较难的口子。

### Cited Findings
- **Context Compaction Theory**（Hayder Tirmazi, Sam Markelon, Allison Bishop, Michael Mitzenmacher；arXiv 2608.01326v1，2026-08-02，21 页，标注 preliminary version）：Context Selection Game——选择者从条目全集 𝒳 中保留总大小 ≤ B 的子集 S，对手再选查询 q，误差 1 − v_q(S)；Context Generation Game——condenser 把 𝒳 映为长度 ≤ B 的消息，interpreter 据消息与 q 作答。Theorem 1：在分布 μ 下，GEN 达到期望误差 ≤ ε 的最小预算等于 μ-分布单向随机通信复杂度 R^→_{μ,ε}(Π)；oblivious 对手下等于 R^→_ε(Π)。Corollary 2：SELECT 恰对应"消息只标识一个子集"的受限单向协议。Theorem 3：存在查询族使 GEN 需 n 比特而零误差 SELECT 需 n·log₂ n 比特，差距 Θ(log n)。【原文，前 10 万字符】 — [arXiv 2608.01326](https://arxiv.org/html/2608.01326v1)
- 同文开放问题原话："Characterizing which sets of queries admit a gap, and how large the gap can grow in general, remains open."；"We leave extending our model to a sequence of context compactions as an open problem."，目标是 "characterize how the error on a fixed set of queries grows with the number of context compactions"；自适应对手（看到 condenser 输出后再选 q）下等价性"does not apply"，并留作开放问题"finding a communication model whose complexity equals the minimum context compaction budget"；另问哪些最优预算可由多项式时间 condenser/interpreter 或 LLM interpreter 达到。【原文】 — [arXiv 2608.01326](https://arxiv.org/html/2608.01326v1)
- 同文正文不涉及 approve/reject 决策族、functional compression 或 rate-distortion 分析（rate-distortion 只出现在一条参考文献标题里）。【原文】 — [arXiv 2608.01326](https://arxiv.org/html/2608.01326v1)
- **Bits Beat Tokens: A Regret Rate Distortion Theory for Large Language Model Agents**（Yang, Li, Wojtczak, Zhou, Shi, Zheng；NeurIPS 2026 poster）：把 agent 建模为 Markov 链 H→C→A，以 Bayes regret 为失真定义 regret rate-distortion 函数；对均匀 0-1 决策给出可达的精确前沿，16 个工具、regret 0.1 时约需 3.14 比特；441 个 16 选 1 工具选择单元的实验。页面无 arXiv 链接。【摘要页】 — [NeurIPS 2026 poster 150556](https://neurips.cc/virtual/2026/poster/150556)
- **Bayes-Sufficient Compression Is Not Enough: How Does Communication Help Multi-Agent Systems?**（Xie, Zhou, Fan, Ge, Han, Liu；NeurIPS 2026 poster）：提出 receiver-relative bounded coordination（消息效用 = 接收方增益 − 协议税）；Bayes-sufficient 压缩在有界执行者无法解码其表面形式时仍可失败；在 single-crossing 条件下发送方升级在接收方负担阈值之上才有益。页面无 arXiv 链接。【摘要页】 — [NeurIPS 2026 poster 155601](https://neurips.cc/virtual/2026/poster/155601)
- **On the Reliability Limits of LLM-Based Multi-Agent Planning**（Ao, Gao, Simchi-Levi；arXiv 2603.26993，v2 2026-10-31）：专家 agent 以有限报告向协调者通信、协调者可回查源记录；给出精确的通信–访问权衡，"two report forms suffice for a broad class of allocation requirements"；在小分配实例上穷举评估 207,632 种报告设计。【摘要页】 — [arXiv 2603.26993](https://arxiv.org/abs/2603.26993)
- "What to Keep, What to Forget: A Rate–Distortion View of Memory Compaction in LLMs and Agents"（Colaco, Lahjouji；arXiv 2607.08032，2026-07-09）：综述/立场型，把 KV 缓存淘汰、prompt 剪枝、agent 记忆合并统一为一个 rate-distortion 问题，声称有 layer-agnostic 下界，并指出 "repeated compaction in agents is rarely evaluated"；下界的精确形式摘要页未给。【摘要页】 — [arXiv 2607.08032](https://arxiv.org/abs/2607.08032)
- 其他 2026 年相邻工作（均【仅检索】）："State Compression in Two-Agent LLM Relays" — [alphaxiv 2607.18265](https://www.alphaxiv.org/abs/2607.18265)；"When Do Multi-Agent Systems Help? An Information Bottleneck Perspective" — [arXiv 2607.16133](https://arxiv.org/pdf/2607.16133)；"An Information Theoretic Perspective on Agentic System Design" — [arXiv 2512.21720](https://arxiv.org/html/2512.21720v1)。
- 校准一线：Kleinberg, Paes Leme, Schneider, Teng 2023 的 U-calibration 给出 O(K√T) 并问最优界，2024 年的 arXiv 2405.19374 以 Θ(√(KT)) 回答（Lipschitz proper loss 下 Θ(log T)）。【仅检索】 — [arXiv 2405.19374](https://www.arxiv.org/pdf/2405.19374)
- Hu & Wu, "Calibration Error for Decision Making"（FOCS 2024）定义 Calibration Decision Loss，在线算法达 O(log T/√T)，绕过 ECE 的 Ω(T^{-0.472}) 下界。【仅检索】 — [arXiv 2404.13503](https://arxiv.org/abs/2404.13503)
- **Efficient Calibration for Decision Making**（Gopalan, Stavropoulos, Talwar, Tankala；arXiv 2511.13699，2025-11-17）：定义 CDL_K（后处理限制在族 K）；Thm 4.1 测试样本复杂度 O(d log(1/ε)/ε²)、审计下界 Ω(√d)，d = VCdim(thr(K))；Lipschitz 后处理族的 CDL 审计在有限样本下不可能；ECE² ≤ CDL ≤ 2·ECE。明确留下的开放问题只有多分类："leave open the question of understanding efficient" CDL（标签数增长时）。【原文，前 10 万字符】 — [arXiv 2511.13699](https://arxiv.org/html/2511.13699v1)
- **Collaborative Prediction: Tractable Information Aggregation via Agreement**（Collina, Globus-Harris, Goel, Gupta, Roth, Shi；arXiv 2504.06075，SODA 2026）：两方各持不同特征，只交换标签预测或 best-response 行动即可达到联合特征的精度。第 9 节开放问题原话："the current protocols assume honest participation of both parties. A crucial direction… involves designing protocols inherently robust to strategic manipulation"、"Ensuring trustworthiness in these interactions would require designing strategy-proof protocols within our collaborative framework."；另问把 weak learning 条件推广到 linear-like 类与 Minkowski 和结构之外。【原文，PDF 第 9 节】 — [arXiv 2504.06075](https://arxiv.org/pdf/2504.06075)
- **Emergent Alignment via Competition**（Collina, Goel, Roth, Ryu, Shi；arXiv 2509.15090，v2 2026-02-02）：若用户效用近似落在多个失配 AI 效用的凸包内，则所有均衡下用户可达到与完全对齐模型协作时的效用；建模为 multi-leader Stackelberg，推广 Bayesian persuasion 到多轮对话。【摘要页】 — [arXiv 2509.15090](https://arxiv.org/abs/2509.15090)
- AISI 信息设计小节的开放问题："can we design mechanisms to improve the amount of information it is optimal to send"、"How sensitive is this model to its assumptions (multiple dimensions, bounded rationality, errors)?"（引 Kamenica–Gentzkow 2011）。【原文】 — [AISI: Economic Theory and Game Theory](https://alignmentproject.aisi.gov.uk/research-area/economic-theory-and-game-theory)

### Inferences

#### 候选 A：决策族的上下文压缩——selection/generation 差距刻画、多次压缩的误差累积、自适应对手
1. **问题陈述。** 在 Context Compaction Theory 的框架里，把查询族取为**决策族**：Q = {(h, c)}（期限与成本），v_q = 1 −（批准/拒绝的超额损失），这正是团队原题。要证明/计算的命题：（a）**差距刻画**：给出查询族的组合参数（猜测：某种"子集可分性"/shatter 型维数）使 SELECT 与 GEN 预算之比为 Θ(该参数)；先回答差距能否超过 Θ(log n)。（b）**多次压缩**：定义 m 轮串联压缩（每轮只看到上一轮消息 + 新条目），对阈值决策族证明误差随 m 的增长率（线性、√m 还是有界）及其紧性。（c）**自适应对手**：提出通信模型并证明其复杂度等于自适应情形的最小预算，或证明自适应与 oblivious 预算之间的分离。（d）把团队已有的网络种子披露界重述为 R^→_ε 的一个实例，得到"图结构决策族"的首个非平凡 CCT 实例。
2. **最近文献。** Tirmazi, Markelon, Bishop, Mitzenmacher 2026 [arXiv 2608.01326](https://arxiv.org/html/2608.01326v1)；Yang et al. NeurIPS 2026 [Bits Beat Tokens](https://neurips.cc/virtual/2026/poster/150556)；Xie et al. NeurIPS 2026 [Bayes-Sufficient Compression Is Not Enough](https://neurips.cc/virtual/2026/poster/155601)；Ao, Gao, Simchi-Levi 2026 [arXiv 2603.26993](https://arxiv.org/abs/2603.26993)；Colaco & Lahjouji 2026 [arXiv 2607.08032](https://arxiv.org/abs/2607.08032)；经典单向通信复杂度（Kushilevitz–Nisan，由 CCT 引用）。
3. **未解之处与证据。** CCT 的四条开放问题原话（见 Cited Findings）；该文自称 preliminary；正文未触及决策族、functional compression、rate-distortion，说明"决策损失版本"尚无人做。
4. **拥挤度。** 2026 年直接相关的理论/半理论论文约 6–9 篇（上列），几乎全部出现在 2026-03 至 2026-12，作者群分散（Harvard/Mitzenmacher 组、MIT/Simchi-Levi 组、若干 NeurIPS 2026 作者），没有单一主导团队；增长很快（一年内从近乎零到近十篇），预计 2027 年会明显变挤。现在进入时机好但窗口短。
5. **可行性与首周结果。** 全部是有限组合对象：小 n 上 SELECT/GEN 最小预算可穷举（等价于求单向通信矩阵的最小行染色/覆盖），CPU 足够。首周可交：（i）一个差距超过 Θ(log n) 的查询族或"在 CCT 定义下差距至多 O(log n)"的证明；（ii）阈值决策族上两轮压缩的精确误差公式；（iii）团队原题作为 Π_𝒢 实例的重述与已知界的对照。LLM 调用仅用于可选的"LLM 能否解码 sketch"小实验（几百次），与 CCT 的案例研究同量级。
6. **主要风险。**（i）**差距问题可能很浅**：按 CCT 的定义，"条目为单比特、查询为全体奇偶"似乎直接给出 N 比 1 的差距（本检索者的推断；抓取工具也认为原文未排除），所以"差距能多大"可能平凡，真正有内容的是"哪些查询族没有差距"的刻画。（ii）自适应对手问题很可能对应 adversarially robust sketching/streaming 的已有结果（Hardt–Woodruff、Ben-Eliezer et al.，【记忆】未核实）；多次压缩可能对应级联信道/successive refinement 的旧结果。（iii）原作者预告了"多次压缩"续作。对策：把重心放在决策损失（非 0-1 检索误差）与图结构实例上，这是团队独有的差异化。

#### 候选 H（次选）：策略稳健的 agreement / collaborative prediction 协议
1. **问题陈述。** 在 Collina et al. 的两方协作预测协议中令 AI 一方为策略性的（效用与人不同）：证明不可能性（任何只交换标签预测、轮数与设置无关的协议都可被操纵到损失 ≥ δ）或给出在"人可事后抽查 m 个标签"条件下恢复联合特征精度的协议及 m 的紧界。
2. **最近文献。** Collina et al. 2025 [arXiv 2504.06075](https://arxiv.org/pdf/2504.06075)；Collina, Goel, Gupta, Roth "Tractable Agreement Protocols"（STOC 2025）[arXiv 2411.19791](https://arxiv.org/pdf/2411.19791)【仅检索】；Collina et al. "Emergent Alignment via Competition" [arXiv 2509.15090](https://arxiv.org/abs/2509.15090)；Nayebi 的 ⟨M,N,ε,δ⟩-agreement 通信下界 [arXiv 2502.05934](https://arxiv.org/pdf/2502.05934v3)【仅检索】。
3. **未解之处。** 原文第 9 节点名 strategy-proof 协议为 "crucial direction"；Emergent Alignment 用"多个 AI 竞争"绕开而非在单 AI 情形解决。
4. **拥挤度与风险。** 该线由 Penn（Roth）组主导，2024-11 至 2026-02 已连出至少 3 篇，速度快、技术门槛高（在线校准、swap regret）；小团队被抢先的风险高，故列为次选。首周可做：两点特征空间上的最小操纵反例（有限博弈，CPU 可解）。

- U-calibration 的最优速率（2024 年已解）与二分类 CDL 的样本复杂度（2025-11 基本解决）不再是薄弱处；多分类 CDL 是被点名的开放问题，但原文自评 "a challenging question"，且作者群为 Apple/Harvard/Penn/Northwestern 等强组，不适合小团队首选。
- "Bayes-sufficient 压缩不够"的 NeurIPS 2026 论文提示一个可形式化但目前无定理的方向：**解码受限的接收者**下的决策充分统计量（充分性相对于接收者的函数类而非 Bayes 意义）。这与候选 A 的"多项式时间/LLM interpreter 可达性"开放问题重合，可作为 A 的第二阶段。

### Gaps
- Bits Beat Tokens 与 Bayes-Sufficient Compression 只看了 NeurIPS 海报页，未找到 arXiv 版本，定理的精确陈述未核实。
- 2607.08032 的 "layer-agnostic lower bound" 具体形式未核实。
- CCT 最后约 2.4 万字符（附录、案例研究）未读；其是否已讨论奇偶类大差距例子未能确认。
- 未检索 goal-oriented / task-oriented communication（通信学界，据【记忆】文献量大）与 functional compression 的旧结果，无法断言候选 A 的决策版本在信息论文献中没有等价物。
- 未检索 omniprediction 与 outcome indistinguishability 在 2026 年的开放问题清单；"Near-Optimal Algorithms for Omniprediction"（arXiv 2501.17205）仅见于检索结果。

## Verification cost vs generation cost: formal models of when cheap generation plus costly verification changes incentives or equilibrium (e.g. peer review with AI, proof verification economics, "interactive proofs for verifying ML", self-proving models). Any thin area with crisp open questions?

### Takeaway
2026 年出现了两篇直接建模"生成便宜、验证昂贵"的论文（Catalini–Hui–Wu 的宏观经济学框架；Huang–Xiao–Vishnoi 的委托–验证博弈，含三区相变定理），但它们的开放问题是经济学式的扩展而非尖锐的数学命题；**最干净的"验证成本"数学其实是候选 C 的 DQC（验证者读多少比特）与 FBS debate 的 Ω(ρ^d) 查询下界**。本节不单列新候选。

### Cited Findings
- **Delegation and Verification Under AI**（Lingxiao Huang, Wenyang Xiao, Nisheeth K. Vishnoi；arXiv 2603.02961，2026-03-03，cs.GT）：工人选 (d, s) ∈ [0,1]²（委托概率、验证努力）；成功概率 p(d,s) = (1−d)p_w + d·p_a + d(1−p_a)φ(s)p_w，φ 递增严格凹；Theorem 3.1：最优行动落入三个区之一——手工 (0,0)、纯委托 (1,0)、带验证委托 (1, s†)，因效用对 d 仿射，转变是突变的；Theorem 3.5：存在分界线 ψ(β)，当且仅当验证可靠性 α > ψ(β) 时机构视角下的质量提升；Theorem 3.6：合规增益/损失的阈值。局限原话："does not estimate causal effects or capture dynamic learning or organizational adaptation."【原文，前 10 万字符，未读到第 8 节结论】 — [arXiv 2603.02961](https://arxiv.org/html/2603.02961v1)
- "Some Simple Economics of AGI"（Catalini, Hui, Wu；arXiv 2602.20946，2026-02）：把 AI 进展建模为自动化成本下降与人类验证成本大致不变之间的竞赛，划出四个区（含 Runaway Risk），并主张用 AI 验证 AI 会因相关盲点而制造虚假信心。【仅检索】 — [arXiv 2602.20946](https://arxiv.org/pdf/2602.20946)
- **Models That Prove Their Own Correctness**（Amit, Goldwasser, Paradise, Rothblum；arXiv 2405.15722，2025-12 修订，NeurIPS 2025）：Self-Proving model 需通过交互式证明说服固定验证者；两种训练法（Transcript Learning、RLVF）及其收敛界依赖若干假设；"哪些设定可被交互式证明验证"被原文置于范围之外。【仅检索】 — [arXiv 2405.15722](https://arxiv.org/abs/2405.15722)
- "Human-LLM Deliberation as Interactive Proof: Conditions for Verifiability Without Transparency"（arXiv 2609.24895，2026）把人–LLM 商议建模为交互式证明，并指出已有保证未必对所有 prover 策略成立。【仅检索】 — [arXiv 2609.24895](https://arxiv.org/pdf/2609.24895)
- FBS debate 的验证成本结论：重复 O(ρ^d log n) 次即可、任何黑箱协议需 Ω(ρ^d) 次人类判断查询。【原文】 — [arXiv 2610.02557](https://arxiv.org/pdf/2610.02557)
- DQC：验证者只需查询 O(log n) 比特恰好刻画 PSPACE/poly。【原文】 — [arXiv 2602.08630](https://arxiv.org/html/2602.08630v1)

### Inferences
- Huang–Xiao–Vishnoi 的模型足够干净，可衍生一个小问题：把单个工人推广到**验证者链**（工人 → 审核者 → 机构，各自可再委托给 AI），问三区相变是否叠加成"验证崩塌"阈值，并求闭式。但这是检索者的设想，原文是否留此问题未核实；且属经济建模，评审标准（EC / 经济学期刊）与团队"计算 + 证明 + Lean"的优势匹配度一般。
- 若团队想要"验证成本"主题，建议把它作为候选 C（DQC）或候选 B（审计预算）的叙事外壳，而不是另起一个经济模型。
- Self-proving models / interactive proofs for verifying ML 一线的开放问题在本次检索中都偏"学习理论 + 密码学"，需要训练实验（GPU）或较重的复杂度工具，不符合资源约束。

### Gaps
- 未找到把"AI 生成便宜、人审昂贵"用于同行评审（peer review with AI）的定理性论文；本次检索没有可靠来源，无法判断该子方向的厚度。
- Catalini et al.、self-proving models、2609.24895 均未打开正文。
- Huang–Xiao–Vishnoi 第 8 节（结论与未来工作）未读到，其自述的开放问题不详。
- "Interactive Proofs for Verifying Machine Learning"（Goldwasser, Rothblum, Shafer, Yehudayoff）及 "On the Power of Interactive Proofs for Learning" 的 2025–2026 后续未检索。

## Proof-carrying or certificate-based delegation to untrusted agents on combinatorial problems.

### Takeaway
2026 年出现了一簇"proof-carrying agent action / 无证书不执行"的论文，但都是系统与治理框架，检索摘要中没有可直接攻击的组合数学命题；带定理的"向不可信 agent 委托并用证书核查"目前实际落在辩论复杂度（FBS、DQC）与 delegation with costly inspection 里。**不建议单独立项**，可作为候选 C / D 的应用包装。

### Cited Findings
- "Proof-Carrying Contracts: Commitments AI Agents Cannot Break"（arXiv 2610.28484）：检查器 "Airlock" 仅在 agent 提交了证明其工具调用符合合同的形式证明时才执行。【仅检索】 — [arXiv 2610.28484](https://arxiv.org/pdf/2610.28484)
- "No Certificate, No Execution"（arXiv 2605.24462）：主张 agent 生成的 trace 只有携带可检查证书时才可执行，并建议按可认证程度评估 agent。【仅检索】 — [arXiv 2605.24462](https://arxiv.org/abs/2605.24462)
- "Proof-Carrying Agent Actions"（arXiv 2606.04104）：以 action certificate 为核心信任对象的运行时治理模型。【仅检索】 — [arXiv 2606.04104](https://arxiv.org/html/2606.04104)
- SentinelAgent（arXiv 2604.02767）：摘要称四个 meta-theorem 与一个命题确立"确定性意图验证在实践上不可行"，对复杂改写的意图验证降至 13%。【仅检索】 — [arXiv 2604.02767](https://arxiv.org/abs/2604.02767)
- Delegation with Costly Inspection：委托人对 agent 提名的选项做有成本检查，3-近似紧、等成本 2-近似；一般有成本委托情形只有部分实例类的常数近似。【摘要页】 — [arXiv 2506.07162](https://arxiv.org/abs/2506.07162)
- AISI 复杂度页面的相关开放问题："Can you find problems where a prover-verifier system provably can't guarantee safety"。【原文】 — [AISI 页面](https://alignmentproject.aisi.gov.uk/research-area/computational-complexity-theory)

### Inferences
- 一个可能的尖锐化（检索者设想，无文献背书）：对具体组合问题（如最大匹配、最短路、团队前作中的网络布线极值问题），定义"证书长度 × 验证查询数"的权衡曲线，问不可信 agent 提交的最短证书使验证者只读 ℓ 比特即可拒绝错误解——这实质是 PCP / certificate complexity / DQC 的具体实例计算，应并入候选 C 而非独立成题。
- Hajiaghayi et al. 留下的"一般有成本委托情形的常数近似"缺口是这一节里最接近"清晰未证界"的东西，但只读了摘要，不能确认原文是否把它列为开放问题。

### Gaps
- 本节四篇 proof-carrying 论文全部只见于检索摘要，未打开；其是否含有可用的形式化定义或开放问题不详。
- 未检索 refereed delegation of computation（Canetti–Riva–Rothblum 一线）在 LLM agent 语境下的 2025–2026 新作。
- 没有找到"针对组合优化问题、不可信 AI agent 提交证书"的专门理论论文；这是"未找到可靠来源"，不等于不存在。
