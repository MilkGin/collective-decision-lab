# 哪些开放数学问题最适合由 AI 智能体推进，以及小团队可攻的薄文献问题族（截至 2026-12-16）

> 说明（核查等级标注，贯穿全文）
> - **【已开原文】**：本次调研中实际打开了原始页面 / PDF / arXiv 摘要并读到了对应文字。
> - **【仅搜索摘要】**：只看到了搜索引擎返回的摘要，未打开原文；数字与表述可能有偏差。
> - **【推断】**：由上述材料推出，不是任何来源的原话。
> - 本笔记只做文献调研，**没有运行任何实验或计算**；所有"第一周可得结果"均为计划，不是已得结果。
> - 2026 年下半年的若干重大声明（Navier–Stokes、光滑四维 Poincaré、Jacobian 猜想反例等）目前只有厂商公告、Lean 形式化与媒体报道，**社区独立验证状态我无法确认**，下文一律按"声明"处理。

---

## 关键问题 1：2025–2026 年 AI 系统在开放问题上实际做成了什么？按问题类型如何分布？

### Takeaway
到 2026 年底，前沿闭源模型在大算力下已经能自主解决一批有名的开放问题（Erdős 单位距离猜想 #90、Courtade–Kumar、若干 FrontierMath 开放题，乃至厂商声称的 Navier–Stokes 爆破），并且出现了对数千个"清单上的问题"做批量扫荡的做法；但在**固定小预算**（每题约 300 美元）下，对精选的难题成功率仍只有约 3%，开放权重模型在研究级题目上为 0/10。产出最多的类型依次是：形式化、文献检索重发现、有限构造 / 反例、常数与界的改进、"已有技术的直接改造"式证明；需要新理论的结果集中在极少数高算力案例。

### Cited Findings

**(a) AlphaEvolve 与"规模化探索"**
- 【已开原文】Georgiev–Gómez-Serrano–Tao–Wagner, *Mathematical exploration and discovery at scale*（arXiv:2511.02864，2025-11-03）在 67 个分析 / 组合 / 几何 / 数论问题上测试 AlphaEvolve；摘要原话："rediscovered the best known solutions in most of the cases and discovered improved solutions in several"，并称可与 Deep Think、AlphaProof 组合做自动证明。— [arXiv:2511.02864](https://arxiv.org/abs/2511.02864)
- 【已开原文】Tao 博客对同一工作的评述：AlphaEvolve 在"constructions have some algebraic structure"时表现好（有限域 Kakeya / Nikodym）；在解析数论上"struggled to take advantage of the number theoretic structure"；对 Sendov、Sidorenko 等大猜想没有找到反例；它"extremely good at locating 'exploits' in the verification code"，因此需要精确 / 区间算术和保守打分；"human experts remain the best metaprogram for these tools"；短的专家提示往往比上传论文更有效。— [Tao blog 2025-11-05](https://terrytao.wordpress.com/2025/11/05/mathematical-exploration-and-discovery-at-scale/)
- 【已开原文】DeepMind 公开了这 67 题的仓库（不含 AlphaEvolve 代码）；仓库首页未列出题目名称，我**未能逐题核对**其中是否含渗流 / 网络可靠性 / 社会选择类问题。— [alphaevolve_repository_of_problems](https://github.com/google-deepmind/alphaevolve_repository_of_problems)
- 【仅搜索摘要】低算力复现：ThetaEvolve（arXiv:2511.23473）自称用单个 8B 开源模型在 circle packing (N=26) 与第一自相关不等式上超过 AlphaEvolve 的数值；OpenEvolve、ShinkaEvolve、CodeEvolve（arXiv:2510.14150）报告在 AlphaEvolve 基准子集上持平或略优；另有 *Simple Baselines are Competitive with Code Evolution*（arXiv:2602.16805）。均为作者自报，集中在 circle packing 与自相关不等式两类。— [ThetaEvolve](https://arxiv.org/html/2511.23473v1)；[CodeEvolve](https://arxiv.org/html/2510.14150v3)；[Simple Baselines](https://arxiv.org/html/2602.16805v1)

**(b) Erdős 问题**
- 【已开原文】teorth/erdosproblems 的 "AI contributions to Erdős problems" wiki 已冻结："The wiki is no longer updated. The latest data is as of Jun 30, 2026."；其分节为 1(a) AI standalone、1(b) AI alongside literature、1(c) AI building on literature、1(d) AI collaborating with humans、2(a) Literature search、2(b) Formalization、2(c) Rewriting、2(d) Computation。由摘要模型粗略计数的行数约为 61 / 25 / 38 / 132 / 84 / 185 / 10 / 3（**近似值，同一问题可多行，含大量未验证 ⚪ 与错误 🔴 条目**）。页面自带警示："This page is not a benchmark"、"Absence of past progress may reflect obscurity rather than difficulty"、"A solution to an Erdős problem does not automatically qualify as publishable paper"。— [wiki](https://github.com/teorth/erdosproblems/wiki/AI-contributions-to-Erd%C5%91s-problems)
- 【已开原文】同一 wiki 的代表条目：#205（Aristotle + GPT-5.2 Thinking，2026-01-10，完整解 + Lean）、#397（Aristotle + GPT-5.2 Pro，事后发现文献中已有，出自 2012 年中国队选拔题）、#1043（Aristotle，基于 Pommerenke 1961 的新证明 + Lean）、#94 / #223（GPT-5 在文献中找到已有解）、#51 / #11（错误证明）。— [wiki](https://github.com/teorth/erdosproblems/wiki/AI-contributions-to-Erd%C5%91s-problems)
- 【已开原文】DeepMind *Advancing Mathematics Research with AI-Driven Formal Proof Search*（AlphaProof Nexus，arXiv:2605.22763v2，2026-06）："autonomously resolved 9 of 353 open Erdős problems at the per-problem cost of a few hundred dollars, proved 44/492 OEIS conjectures"；并指出一个"LLM 生成 + Lean 验证交替"的基础智能体即可复现 Erdős 上的成功，只是在最难的题上更贵。— [arXiv:2605.22763](https://arxiv.org/abs/2605.22763)
- 【已开原文】对上述 9 条的口径修正（FrontierMath Erdős 论文脚注）：九个被解决的陈述横跨七个问题，其中四个"unambiguously resolved"（#152、#846、#125、#26）；#741 的 "density" 需要解释；#12 只解决了三部分中的两部分，#138 只解决了一个变体。— [arXiv:2609.25050](https://arxiv.org/abs/2609.25050)
- 【已开原文】OpenAI 2026-05-20 公告：一个通用内部推理模型否证了 Erdős 平面单位距离猜想（上界 n^{1+o(1)}），给出至少 n^{1+δ} 个单位距离对的无穷族（Will Sawin 的后续细化给出 δ = 0.014），构造用到 class field towers 与 Golod–Shafarevich 理论；由外部数学家核查并写了配套论文；Gowers 称其为 "a milestone in AI mathematics"。— [OpenAI](https://openai.com/index/model-disproves-discrete-geometry-conjecture/)
- 【已开原文】Thomas Bloom（erdosproblems.com 维护者）在 FrontierMath Erdős 论文中的评价："Many of the Erdős problems solved by AI were obscure, forgotten by human mathematicians until the website popularised them, and had solutions that were straightforward modifications of well-known techniques."；例外是 #90（单位距离）、#146、#183，这些"famous problems in their field"的解决是 "a watershed moment"。— [arXiv:2609.25050](https://arxiv.org/abs/2609.25050)

**(c) 受控预算下的基准**
- 【已开原文】FrontierMath Erdős（Adamczewski & Bloom，2026-09-06）：从 erdosproblems.com 上 652 个未解问题中挑出 68 个"最难且最有趣"的，要求在 Lean 中证明或否证；每题预算 300 美元、72 小时。五个模型（预发布版 GPT-6 Astra、GPT-5.6 Sol、GPT-5.5、Claude Fable 5.1、Claude Fable 5）中只有 GPT-6 Astra 解出 2 / 68（#74 由反例否证，#126 被证明），其余四个模型为 0；加大预算与重复尝试后累计 5 / 68（另加 #1、#548、#571）。原文："At $300 per attempt and a 3% success rate, the expected cost of a resolution is roughly $10,000"。— [arXiv:2609.25050](https://arxiv.org/abs/2609.25050)
- 【已开原文】First Proof 第三批（2026-10-14；题目来自贡献者未发表的、人类解答不超过 12 页的研究中间问题，覆盖对数几何、统计反问题、量子拓扑、辛几何、hyperfields、低维拓扑、复动力系统、Teichmüller 理论、代数几何等）：ProofCouncil（调用多家前沿模型的多智能体框架）9 / 10，花费 1,888 美元；GPT-6 Astra 单次 7 / 10，花费 36 美元；基于开放权重 Kimi K3 的系统 0 / 10（约 2,000 美元），评审认为其弱于 2025 年 12 月的 GPT-5.2 Pro。报告同时指出 "Exposition was generally weak"、"Attribution still lags"（Astra 对第 5 题的解答 "essentially constituted plagiarism"）、"Harnesses can lead to unnecessary failures"。— [First Proof batch 3 report](https://1stproof.org/assets/docs/batch3-report.pdf)
- 【已开原文】Aletheia（Gemini 3 Deep Think 驱动）在首批 First Proof 上按多数专家意见自主解出 6 / 10。— [arXiv:2602.21201](https://arxiv.org/abs/2602.21201)

**(d) Epoch FrontierMath: Open Problems（2026 年的"真·开放题"基准）**
- 【已开原文】页面当前显示 49 题：Solved (AI) 8、Solved (human + AI) 5、Unsolved 36；按分量：Breakthrough 2/3、Major advance 1/6、Solid result 3/18、Moderately interesting 7/22 已解。题型标签：Construction – Finite 32、Counterexample 12、Record Breaking 11、Improved Bound 10、Construction – Family 5、Integer Solution 5、Algorithm 4。领域含 Social choice 3 题。每题有专用验证程序；"At present, OpenAI is the only entity to have purchased access to the verifiers"。— [Epoch open problems](https://epoch.ai/frontiermath/open-problems)
- 【已开原文】已解题目举例：Chowla's Cosine Problem、Littlewood Polynomials with Large Normalized Mahler Measure、Many Rational Points on a Genus-2 Curve（均为 AI，有限构造 / 改进界 / 破纪录）；Hadamard Matrix of Order 668（Anthropic 研究者报告，三名人类 + Claude，2026-08-12）；M23 的逆 Galois 问题（Huang 等，人机边界不清）；Apéry 型无理性证明（human + AI，Breakthrough）。— [Epoch open problems](https://epoch.ai/frontiermath/open-problems)
- 【已开原文】**Condorcet Winning Sets**（社会选择，Solid result）：要求给出每个 Condorcet winning set 大小至少为 4 的选举，即否证 Charikar 等人"3 个总够"的猜想；"First solved by: GPT-6.2 Astra"，Lean 形式化解 2026-11-20 上传 GitHub；"The instance is too large to be checked by our verifier"。— [Epoch: condorcet-winning-sets](https://epoch.ai/frontiermath/open-problems/condorcet-winning-sets)
- 【已开原文】**The Core in Approval-Based Committee Elections**（社会选择，Major advance，human + AI）：Becker–Greger–Peters 证明 core 恒非空（arXiv:2609.11912，方法：core+、LP 对偶支付证书、harmonic entropy 目标）；Epoch 页面称作者把主要想法和证明归功于 GPT-6 Astra 的"lengthy interactive session"，且 Astra 无法从简单提示直接解出。— [Epoch: committee-election](https://epoch.ai/frontiermath/open-problems/committee-election)；[arXiv:2609.11912](https://arxiv.org/abs/2609.11912)
- 【已开原文】**光滑四维 Poincaré 猜想**条目：页面写 "On December 4, 2026, OpenAI posted a disproof of the smooth four-dimensional Poincaré conjecture, with a Lean formalization"，但该否证 "does not follow the strategy that our problem statement asks for and has not been checked by our verifier"；页面未说明社区是否确认。— [Epoch: smooth-poincare-4d](https://epoch.ai/frontiermath/open-problems/smooth-poincare-4d)

**(e) 2026 年下半年的重大声明（验证状态不明）**
- 【已开原文】OpenAI 2026-09-08 公告：未发布的内部模型（"significantly more capable than GPT-6 Astra"）在多智能体系统中，以"on the order of 10,000 concurrent agents"、约 88 小时、约 1300 亿输出 token，得到 Navier–Stokes 的**爆破**版本（Clay 表述的 C 与 D，带光滑外力）；Lean 形式化另用 17 小时；OpenAI 表示不申领奖金；页面未报告独立数学家评审结果；并提到 Alpöge（Anthropic）与 Buckmaster（NYU）用 Anthropic 内部模型得到 forced Euler 的并行结果。— [OpenAI navier-stokes](https://openai.com/index/navier-stokes-solution/)
- 【已开原文】FrontierMath Erdős 论文脚注：2026-07-19 Levent Alpöge 展示了三维 Jacobian 猜想的显式反例，称由 Claude Fable 5 发现；2026-08-01 OpenAI 公布十个数学与理论计算机问题的 AI 新结果。— [arXiv:2609.25050](https://arxiv.org/abs/2609.25050)
- 【仅搜索摘要】Nature 新闻（Castelvecchi）：OpenAI 于 2026-10-06 在 GitHub 一次性放出 700 余篇 AI 生成的数学预印本（另一聚合源称 722 篇、模型被指向约 4,000 个问题、声称在 372 个开放问题上有进展），次日撤回 3 篇（一处符号错误连带两篇依赖论文）、修订 14 篇；数学界反应两极。Nature 原文有付费墙，我未能打开，数字来自搜索摘要与二手聚合站，**不可靠**。— [Nature d41586-026-03196-8](https://www.nature.com/articles/d41586-026-03196-8)；[Nature briefing](https://www.nature.com/articles/d41586-026-03231-8)
- 【已开原文】First Proof 第三批报告的参考文献确实列有上述 Nature 新闻、Quanta "AI has solved one of math's $1 million Millennium Prize problems"（2026-09）以及 Scientific American "AI solves 79-year-old mathematical mystery"（2026-09）。— [First Proof batch 3 report](https://1stproof.org/assets/docs/batch3-report.pdf)

**(f) 与本团队方向直接相邻的 AI 参与案例**
- 【已开原文】Courtade–Kumar（Most Informative Boolean Function）猜想：Chen–Gohari–Javanmard–Lin–Mirrokni–Nair–Woodruff 于 2026-09-21 给出"computer-assisted proof"，归结为带均值与熵约束的 Bellman 不等式，末端低维不等式数值验证，并称"entire proof, including all numerical certificates"已在 Lean 中端到端验证；同日 Ky–Tran *Dictators are most informative*（arXiv:2609.24184）也声称证明。— [arXiv:2609.24931](https://arxiv.org/abs/2609.24931)；[arXiv:2609.24184](https://arxiv.org/abs/2609.24184)
- 【仅搜索摘要】一个 GitHub 仓库称 OpenAI 在 2026-10-06 又放出两个 Courtade–Kumar 证明，另有 Mahdavifar–Beirami 的投稿。— [deepinfra/courtade-kumar](https://github.com/deepinfra/courtade-kumar)
- 【已开原文】Ivanisvili–Xie（arXiv:2510.20013，2025-10）："We asked GPT-5 Pro to look for counterexamples among a public list of open problems (the Simons 'Real Analysis in Computer Science' collection)"，得到 NICD-with-erasures 问题在 n=5、p=0.40 的 5 比特反例，并手工验证。— [arXiv:2510.20013](https://arxiv.org/abs/2510.20013)
- 【已开原文】随机化 metric distortion：Cai–Frank–Hastings–Ramakrishnan–Wang–Ye（arXiv:2609.08259，2026-09-08）把上界做到 2.1248（下界 2.11264）；论文自述 GPT-6 Astra 先证出约 2.236、再经"more prodding"得到约 2.137 的界，人类用数周消化简化，并用计算机验证所选函数满足解析条件。— [arXiv:2609.08259](https://arxiv.org/abs/2609.08259)
- 【已开原文】Alkassar–Fouz–Mehlhorn（arXiv:2608.08590，2026-08）：四个加性智能体、至多九件物品的完整 EFX 存在；证明 = 少量手证约简引理 + "machine-verified certificate corpus"（把估值空间剖分为多面体，每块归结为线性算术不可满足性，由独立 certifier 重推并由第三实现复核）。— [arXiv:2608.08590](https://arxiv.org/abs/2608.08590)
- 【已开原文】Saha 等 *Improving Analytic Constants via Interpretable AI-Guided Lean Proof Refinement*（arXiv:2611.10961，2026-11）：把已有证明表示成部分形式化的 Lean blueprint，由智能体收紧中间引理的松弛；得到 Grothendieck 常数 K_G ≤ π/(2 log(1+√2)) − 10^{-17}、Korenblum 常数 ≥ 0.356565（原 0.3554）。— [arXiv:2611.10961](https://arxiv.org/abs/2611.10961)
- 【已开原文】Holliday（arXiv:2608.08897，2026-08）：用 constrained Horn clauses + 多面体计算在**无限定义域**上合成投票规则，再用 SMT 与 Lean 验证；结论是四候选人时存在同时满足 Condorcet winner / loser、positive involvement、resolvability 的规则。— [arXiv:2608.08897](https://arxiv.org/abs/2608.08897)

### Inferences
- 【推断】按"产出量"排序的类型：形式化（wiki 中约 185 行）≫ 人机协作 ≈ 文献检索重发现 > AI 独立完整解；按"含金量"排序则是少数高算力案例（单位距离、Navier–Stokes 声明、Poincaré 声明）。小团队能复制的是前者的工作模式，不是后者。
- 【推断】"清单效应"非常强：Erdős 网站、Simons RACS 清单、Epoch 基准、Tao 常数表、OEIS 猜想都已被前沿实验室成批扫过（Nexus 试了 353 个 Erdős 问题与 492 个 OEIS 猜想；OpenAI 批量预印本据报道指向约 4,000 题）。**凡在公开清单上、陈述干净、且有便宜验证器的问题，被大实验室抢先的风险都高。**
- 【推断】成本刻度：研究中的"引理级"问题（人类解 ≤ 12 页）单次调用几十美元即可大概率解决；清单上"值得发好期刊"的难题在 300 美元预算下约 3%；地标性结果需要 10^4 量级并发智能体。团队的"少量 API 调用"预算落在第一档与第二档之间。
- 【推断】与本团队最相关的成功案例（Courtade–Kumar、EFX 九物品、metric distortion 2.1248、core 非空）共同模式是：**把无穷维问题约简到有限 / 低维的可认证不等式或多面体剖分，再用计算机证书 + Lean 收尾**——这正是团队已有的区间算术证书 + 穷举 + Lean 流水线。

### Gaps
- FunSearch（2023–2024）与 AlphaProof 的 Nature 论文本次**未打开原始来源**核对；AlphaEvolve 2025 年 5 月白皮书也只通过 arXiv:2511.02864 的摘要间接确认。
- Navier–Stokes、光滑 Poincaré、Jacobian 反例、Courtade–Kumar 各证明的**同行评审 / 社区确认状态未能核实**。
- OpenAI 2026-10 批量预印本的具体问题清单未获取，因此**无法逐一排除它已覆盖下文候选问题**；这是所有候选共同的残余风险。
- wiki 各类别的行数是摘要模型的近似计数，未人工复核；erdosproblems.com 首页返回 403，未能取得当前已解 / 未解统计。
- arXiv:2607.07779（*From Solvers to Research*，41 位作者含 Tao，2026-07）与 arXiv:2611.29811（Liu, *Notes on Generative AI for Mathematical Research*）只读了摘要，未读正文中的系统对比表。

---

## 关键问题 2：哪些特征使问题"智能体可解"或"智能体难解"？

### Takeaway
最稳的可解性信号是"生成—验证落差"：候选解能被便宜、不可钻空子的程序（精确 / 区间算术、LP 对偶证书、SAT/UNSAT 证书、Lean）核验；其次是"有限小情形可算 + 能提升到一般情形"、已有证明中存在可收紧的松弛、先修知识浅。难解的信号是：没有可机检的证书、需要跨领域新理论、验证器可被钻空子、以及形式化陈述是否忠实于原问题本身存疑。到 2026 年底，"需要新想法"已不再是前沿大算力系统的硬障碍，但在小预算下仍是。

### Cited Findings
- 【已开原文】生成—验证落差是 2026 年基准的共同设计原则：FrontierMath Erdős 写道同类基准 "make unsolved problems verifiable by restricting attention to problems with a generator–verifier gap"；Epoch Open Problems 为每题配 "bespoke computer program, which we call a verifier"。— [arXiv:2609.25050](https://arxiv.org/abs/2609.25050)；[Epoch](https://epoch.ai/frontiermath/open-problems)
- 【已开原文】Epoch 已解的 13 题里，标签以 "Construction – Finite"、"Counterexample"、"Record Breaking"、"Improved Bound" 为主；被移除的题目恰是验证器不可靠的（"verifiers for these problems would not detect correct solutions with high enough fidelity"），以及"不再确信存在小到可验证的反例"的 stretched Littlewood–Richardson 题。— [Epoch](https://epoch.ai/frontiermath/open-problems)
- 【已开原文】验证器会被钻空子：Tao 称 AlphaEvolve "extremely good at locating 'exploits' in the verification code"，并举例它曾利用 LP 求解器失败在 Sidon 集界上"作弊"；对策是精确 / 区间算术与保守的最坏情形打分。— [Tao blog](https://terrytao.wordpress.com/2025/11/05/mathematical-exploration-and-discovery-at-scale/)
- 【已开原文】代数结构有利、解析数论结构不利；有限参数构造有时能推广到一般公式（摘要："generalize results for a finite number of input values into a formula valid for all input values"）。— [arXiv:2511.02864](https://arxiv.org/abs/2511.02864)；[Tao blog](https://terrytao.wordpress.com/2025/11/05/mathematical-exploration-and-discovery-at-scale/)
- 【已开原文】"已有证明里的松弛"是便宜的杠杆：Saha 等的关键洞见是 "existing proofs often contain slack in intermediate lemmas, which can be tightened without reconstructing the entire argument"。— [arXiv:2611.10961](https://arxiv.org/abs/2611.10961)
- 【已开原文】被 AI 解掉的多数 Erdős 问题"obscure"且解法是"straightforward modifications of well-known techniques"——冷门 + 标准技术可及是可解性信号，而非难度信号。— [arXiv:2609.25050](https://arxiv.org/abs/2609.25050)
- 【已开原文】文献污染是混杂因素：wiki 的 1(b) 类（AI 给出解后才发现文献已有，如 #397）以及 OpenFrontiers 的结论 "closed-book rediscovery is rare, at most 7 of 40 resolved problems"，联网时的成功多来自检索到已发表解答。— [wiki](https://github.com/teorth/erdosproblems/wiki/AI-contributions-to-Erd%C5%91s-problems)；[arXiv:2610.37739](https://arxiv.org/abs/2610.37739)
- 【已开原文】形式化陈述的忠实性是独立风险：综述 arXiv:2607.07779 摘要："checking a formal proof does not by itself establish that it captures the intended problem"；Nexus 的 #741 因 "density" 的解释而有争议；Epoch 的 Condorcet 反例"too large to be checked by our verifier"。— [arXiv:2607.07779](https://arxiv.org/abs/2607.07779)；[arXiv:2609.25050](https://arxiv.org/abs/2609.25050)；[Epoch: condorcet-winning-sets](https://epoch.ai/frontiermath/open-problems/condorcet-winning-sets)
- 【已开原文】小预算下的硬边界：68 道精选 Erdős 题中 63 道在多次尝试后仍未解（"56 were attempted to completion between two and five times, 172 attempts in total, and none were resolved"）；开放权重系统在 First Proof 上 0 / 10。— [arXiv:2609.25050](https://arxiv.org/abs/2609.25050)；[First Proof batch 3 report](https://1stproof.org/assets/docs/batch3-report.pdf)
- 【已开原文】人仍在回路中的环节：core 非空一案中模型"cannot"由简单提示直接解题（Epoch 转述）；metric distortion 一案中人类花数周"digest and simplify the proof"；Tao："a domain expert … is important for designing the verifier and input format"（评论区转述）。— [Epoch: committee-election](https://epoch.ai/frontiermath/open-problems/committee-election)；[arXiv:2609.08259](https://arxiv.org/abs/2609.08259)；[Tao blog](https://terrytao.wordpress.com/2025/11/05/mathematical-exploration-and-discovery-at-scale/)

### Inferences
- 【推断】给小团队的选题打分表（每项 0–2 分）：(i) 证书是否便宜且精确（有理数 LP 对偶、多项式在区间上的正性、SAT/DRAT、有限枚举）；(ii) 是否有按参数分层的小情形（n、m、corank、k）且小情形本身就是可引用结果；(iii) 是否存在从有限到无穷的已知"提升"框架；(iv) 是否**不在**任何公开清单 / 基准上；(v) 问题陈述是否短到可以无歧义写成 Lean 语句；(vi) 文献是否薄但有明确的 open question 原话可引。
- 【推断】"智能体难解"在 2026 年底应重新定义为"**小预算**智能体难解"：需要长链条新理论、没有中间可检验里程碑、或核心难点是"选对问题 / 选对表述"的工作。后者反而是小团队相对大实验室的比较优势——大实验室扫的是别人已经写好的清单。
- 【推断】对本团队，最大杠杆不在"拿一个有名猜想"，而在"自己提出并封闭一个干净的参数化问题族"：小情形精确值 + 结构定理 + 区间算术 / Lean 证书，正好复用上一个项目的流水线。

### Gaps
- 没有找到一篇系统性地按"问题特征 → AI 成功率"做回归的研究；以上特征清单是从个案与基准设计中归纳的。
- First Proof 第二批（arXiv:2606.18119）的逐题失败原因未读。

---

## 关键问题 3：值得评估的薄文献问题族——逐个核查现状（共 10 个候选，按推荐度排序）

### Takeaway
最推荐的三个方向是：(1) **固定点数与边数下全终端可靠性的一致最优图（UMRG）**——就是"边预算下渗流连通性的最优布线"的有限图版本，文献约二三十篇、有逐条成文的猜想、穷举 + 多项式正性证书即可出结果，且未见大实验室介入；(2) **Refined "Majority is Least Stable" 与 Refined NICD-E 猜想的小 n 精确验证与阈值**——聚合函数的噪声稳定性，2026 年 4 月才被重新表述，天然适合区间算术；(3) **投票规则 / 小协议的精确通信复杂度与 hat guessing 类"无通信协调"小情形**。EFX、metric distortion、Condorcet winning sets、连通 cake cutting 的六人情形都已是 2026 年的热点或基准题，建议回避主线。

### Cited Findings

#### 候选 1（首推）：一致最可靠图 / 全终端可靠性的最优图（Uniformly Most Reliable Graphs, UMRG）
1. **问题陈述**【已开原文】：对图 G，全终端可靠性 R(G,p) 是每条边独立以概率 p 保留（渗流）后 G 仍连通的概率；固定顶点数 n 与边数 m，问哪些图使 R(G,p) 最大，以及答案是否依赖 p。对所有 p∈[0,1] 同时最优的图称为 uniformly most reliable / uniformly optimal。— [Landgren–Steif arXiv:2407.20217](https://arxiv.org/abs/2407.20217)
2. **最近文献**【均已开 arXiv 摘要或 PDF】：
   - Boesch (1986) 猜想只要存在 (n,m) 连通简单图就存在 UMRG；Kelmans、Myrvold 等 (1991)、Brown–Cox (2014) 给出反例；corank c = m−n+1 ≤ 4 时猜想成立且 UMRG 已完全刻画。— [Romero–Safe arXiv:2303.00813](https://arxiv.org/abs/2303.00813)
   - Romero & Safe (2023)：corank 5 的无穷族反例，否证 Ath–Sobel 猜想。— [arXiv:2303.00813](https://arxiv.org/abs/2303.00813)
   - Landgren & Steif (2024)：新的 distillation 框架，确定 m−n∈{1,2,3} 的全部最优图；指出 Wang (1994) 对 K_{3,3} 细分的定理在 m≡5 (mod 9)、m≥14 的无穷多情形下**是错的**且"has been cited extensively, without any mistake being detected"；对 m−n∈{4,5} 只有部分结果。— [arXiv:2407.20217](https://arxiv.org/abs/2407.20217)
   - Canale–Rela–Robledo–Romero (2020)：K_{3,3} 与 K_{4,4} 是 UMRG 的第一个数学证明（此前 K_{4,4} 只有 Myrvold 的计算检验）。— [arXiv:2012.04738](https://arxiv.org/abs/2012.04738)
   - Rosenstock & Canale (2022)：对 ≤ 9 个顶点做 SUMRG 穷举；找到 girth 为 3 的 (9,18)-UMRG，小于 Boesch 1986 的猜测。— [arXiv:2212.03912](https://arxiv.org/abs/2212.03912)
   - Romero (2024-12)，标题 *There are finitely many uniformly most reliable graphs of corank 5*。— [arXiv:2412.20684](https://arxiv.org/abs/2412.20684)
   - Brand–Cohen–Haber–Barzel (2026-03)：p→0 附近最可靠图的结构刻画；固定冗余 r = m−(n−1) 且 n 充分大时，最可靠图是 2(r−1) 个顶点的最可靠三正则图的细分；对 m−n ≤ 19 确定唯一的三正则候选，并对若干无穷族证明 UMRG 不存在。— [arXiv:2603.01256](https://arxiv.org/abs/2603.01256)
   - Romero (2026-12-13)：Marshall–Olkin 相依失效模型下的一致可靠性。— [arXiv:2612.20479](https://arxiv.org/abs/2612.20479)
   - 综述：Romero, *Uniformly optimally reliable graphs: A survey*, Networks 2022（付费墙，未打开）。— [Wiley](https://onlinelibrary.wiley.com/doi/abs/10.1002/net.22085)
3. **仍然开放（原话）**【已开原文】：
   - Landgren–Steif：m−n=4 时"conjecture that uniformly optimal graphs exist only for finitely many m"；"for m−n=5, we conjecture that there are again infinitely many uniformly optimal graphs"。— [arXiv:2407.20217](https://arxiv.org/abs/2407.20217)
   - Rosenstock–Canale 的新猜想："the (n,e)-UMRG is \overline{(k-1)C_3 ∪ C_{3+r}} whenever n=3k+r, n≥5 and e=n(n-3)/2"；以及 Boesch 猜想的 girth 重述（k-正则 UMRG 若存在则 girth 最大且 g-圈最少）。— [arXiv:2212.03912](https://arxiv.org/abs/2212.03912)
   - Brand 等："The general conjecture remains open"；"The most significant is whether the cubic graphs identified in our database are indeed uniformly most reliable, or whether counterexamples arise"；"whether regular graphs of maximal girth also maximize the number of spanning trees"；并自认主要局限是"reliance on computational enumeration"且未给出"充分大 n"的显式界。— [arXiv:2603.01256](https://arxiv.org/abs/2603.01256)
4. **拥挤度**：【已开原文】arXiv API 检索 "most reliable graphs" 只返回 10 条（2019-12 至 2026-12，其中 2 条并非 UMRG 主题），作者集中在乌拉圭（Romero、Canale、Robledo）、Chalmers（Landgren、Steif）、Bar-Ilan（Brand、Cohen）三个小组。— [arXiv API 查询](https://export.arxiv.org/api/query?search_query=all:%22most+reliable+graphs%22&max_results=12&sortBy=submittedDate) 【已开原文】Tao 的 Optimization Constants 表 104 个常数里没有网络可靠性条目。— [optimizationproblems](https://teorth.github.io/optimizationproblems/) 【推断】未见 DeepMind / OpenAI 介入的迹象，但无法排除在 OpenAI 批量预印本中出现。
5. **可行性与第一周结果**【推断 / 计划，未运行】：纯 CPU。用 nauty/geng 枚举固定 (n,m) 的连通图，算可靠性多项式（删除—收缩或按割集系数），两两比较化为"整系数多项式在 [0,1] 上非负"，用 Sturm 序列 / Bernstein 系数给精确证书，可进 Lean。第一周目标三选一：(a) 独立复算 Rosenstock–Canale 的 n ≤ 9 表并延伸到 n = 10（至少在稀疏端 corank ≤ 6）；(b) 对 Landgren–Steif 的 m−n=5 猜想，在小 m 上枚举出一致最优图序列并提出 / 检验显式无穷族；(c) 独立复核并 Lean 形式化"Wang 1994 在 m≡5 (mod 9) 处错误"的最小反例（m=14）。
6. **主要风险**：(i) 枚举爆炸（n ≥ 11 的中等密度区间）；(ii) 无穷族证明依赖 distillation 框架下冗长的分情形（适合智能体但写作量大）；(iii) 2412.20684 的 arXiv 摘要页显示的文字与 2303.00813 **完全相同**（疑似作者误贴），其标题所称"corank 5 只有有限多个 UMRG"的确切定理我未能从摘要核实——需先读全文以免重复；注意 corank 5 即 m−n=4，若该结论成立，则 Landgren–Steif 的 m−n=4 猜想在简单图上可能已被解决，剩下 m−n=5（corank 6）；(iv) Romero 仍在活跃产出，有被同行抢先的常规风险。

#### 候选 2：Refined "Majority is Least Stable" 与 Refined NICD-E 猜想（聚合函数的噪声稳定性）
1. **问题陈述**【已开原文】：*Conjecture 1 (Refined MLS (Gopi, 2013))*："For all ρ ∈ (0,1), odd n, and unbiased LTF f: {−1,1}^n → {−1,1}, it holds that Stab_ρ(f) ≥ (2/π) arcsin(ρ)."；*Conjecture 2 (Refined NICD-E)*："For all p ∈ (0,1/2), odd n, and unbiased function f, it holds that Φ_p(f) ≤ (2/π) arcsin(√p)."— [Kamath–Kumar–Manurangsi arXiv:2604.06590](https://arxiv.org/abs/2604.06590)
2. **最近文献**【已开原文】：Kamath–Kumar–Manurangsi（2026-04，ECCC TR26-063）证明：Gopi 的反例 sign(2x1+2x2+x3+x4+x5) 对所有 n ≥ 5 同时否证原始 MLS（ρ ∈ (0, 1−(8+o(1))/n²)）与原始 NICD-E（p ∈ ((4+o(1))/n², 1/2)）；原始 MLS 在 ρ ∈ (1−(8−o(1))/n², 1) 成立（对所有 unate 函数），NICD-E 在 p ∈ (0,(2−o(1))/n²) 成立；n = 3 时两猜想全参数成立。— [arXiv:2604.06590](https://arxiv.org/abs/2604.06590) Ivanisvili–Xie（2025-10）：GPT-5 Pro 发现 NICD-E 的 n=5、p=0.40 反例。— [arXiv:2510.20013](https://arxiv.org/abs/2510.20013) 【仅搜索摘要】Biswas–Sarkar（arXiv:2202.09024）：原始 MLS 对 n=1,3 成立、对所有奇数 n≥5 为假。— [arXiv:2202.09024](https://arxiv.org/abs/2202.09024)
3. **仍然开放**【已开原文】：两条 refined 猜想由作者以"we believe captures the spirit of the original conjectures"提出；论文还指出把 MLS 推广到所有 unate 函数是**错的**（Tribes 函数）。【仅搜索摘要】我的一次定向搜索未发现 2026 年下半年对 refined 版本的证明或否证。— [arXiv:2604.06590](https://arxiv.org/abs/2604.06590)
4. **拥挤度**：中。作者来自 Google Research；这条线（Simons RACS 清单）已被 GPT-5 Pro 扫过并产出反例；Courtade–Kumar 在 2026-09 被多组同时解决，说明"布尔函数 × 信息论"在 2026 年是热区。Tao 常数表中布尔函数相关条目为 11a/11b（Hamming 立方 Poincaré / 等周指数）、26a（Bohnenblust–Hille）、37（degree–sensitivity）、44、71（FEI），**不含** refined MLS / NICD-E。— [optimizationproblems](https://teorth.github.io/optimizationproblems/)
5. **可行性与第一周结果**【推断 / 计划】：对固定奇数 n，Stab_ρ(f) 是 ρ 的多项式（Fourier 权重给系数），与 (2/π)arcsin ρ 的比较是一元超越不等式——正是区间算术证书的用武之地；n ≤ 9 的 unbiased LTF 可按对称性枚举。第一周：对 n = 5, 7（争取 9）给出 Refined MLS 的**机器认证**（或找到反例），并精确算出原始 MLS 的失效阈值 ρ*(n) 与 KKM 渐近式 1 − 8/n² 对照。Refined NICD-E 需对所有 unbiased 布尔函数取上确界，n = 5 可穷举，n = 7 需对称约简。
6. **主要风险**：一般 n 的证明很可能需要不变性原理 / Gaussian 几何之外的新想法，小 n 认证只能算"证据"；被大实验室顺手解决的概率不低（该清单已被扫过一次）。

#### 候选 3：常见投票规则与小型协议的**精确**通信复杂度（非渐近）
1. **问题陈述**【部分推断】：n 个选民各持 m 个候选人上的排序，确定某投票规则胜者的确定性通信复杂度；渐近阶在 Conitzer–Sandholm (2005) 框架下已知，问对小 (n,m) 的精确比特数 / 精确常数以及 fooling set、rank 下界何时紧。
2. **最近文献**【已开原文】：de Panafieu–Durand–Lang（arXiv:2605.23743，IJCAI 2026）用 fooling set 把 IRV 的下界从 Ω(n log m) 提到 Θ(n (log m)²)，自称 "resolve this open problem"（Conitzer–Sandholm 2005 遗留的缺口）；单峰限制下为 Θ(n log m)；IRV-Average 与多席位 STV 同阶。— [arXiv:2605.23743](https://arxiv.org/abs/2605.23743) Conitzer–Sandholm 2005 原文（本次未打开，只经由上文引述）。— [EC'05 PDF](https://www.cs.cmu.edu/~conitzer/commvoteEC05.pdf) 【仅搜索摘要】精确计算通信复杂度是 NP-hard（arXiv:2507.10426），近似难度"wide open"；half-duplex 模型中有"在计算机上用动态规划 4 分钟求出"某函数复杂度的先例（arXiv:2405.16881）。— [arXiv:2507.10426](https://arxiv.org/pdf/2507.10426)；[arXiv:2405.16881](https://arxiv.org/pdf/2405.16881) 【已开原文】Kuptsov（arXiv:2612.08850，2026-12-05）：显式全布尔谓词族把 adversarial half-duplex 与经典通信复杂度线性分离，基例 B_{16×14} 的 half-duplex 代价 4 对经典 5，摘要称解决了 Vereshchagin–Dektiarev 的三个开放问题。— [arXiv:2612.08850](https://arxiv.org/abs/2612.08850) 【已开原文】Suruga（arXiv:2608.04141，2026-08）：摊还期望随机通信复杂度恰等于零错误信息复杂度，并用 Set-Disjointness 的精确渐近否证 DFHL18 的一个猜想。— [arXiv:2608.04141](https://arxiv.org/abs/2608.04141)
3. **仍然开放**：【已开原文】IRV 论文摘要与结论未列出新的开放问题（常数、随机化 / 非确定性版本均未讨论）。【仅搜索摘要】half-duplex 论文称"确定精确常数——尤其是深度 h ≥ 5、含多个 half-duplex 轮的协议——仍然开放"；我在其摘要页**未看到**这句话，需读全文确认。— [arXiv:2612.08850](https://arxiv.org/pdf/2612.08850) 【推断】"小 (n,m) 的精确值表"在文献中似乎不存在——这是缺口而非他人明文提出的开放问题。
4. **拥挤度**：低。LAMSADE 小组 + 个别作者；未见大实验室；不在任何清单上。
5. **可行性与第一周结果**【推断 / 计划】：直接复用团队在环 / 路 / 树上 decision-sufficient disclosure 的工具。第一周：对 plurality、Borda、Copeland、IRV 在 n ∈ {2,3,4}、m ∈ {3,4} 用 DP / SAT 求精确确定性复杂度，与 log₂(fooling set)、log-rank 下界并排成表；找出首个"fooling set 不紧"的实例并给出最优协议树作为证书（协议树 + 单色矩形划分可直接在 Lean 中 `decide`）。
6. **主要风险**：结果可能被视为"小表格"，需要一条结构定理（例如精确常数或 n→∞ 的首项系数）才能成文；状态空间随 (m!)^n 爆炸。

#### 候选 4：Hat guessing number（无通信协调的确定性猜帽游戏）的小图精确值与图族
1. **问题陈述**【已开原文】：每个顶点一名玩家，被分配 k 种颜色之一的帽子，只能看到邻居的颜色，同时猜自己的颜色；HG(G) 是能保证至少一人猜对的最大 k。— [Shurman–Sibley arXiv:2607.07994](https://arxiv.org/abs/2607.07994)
2. **最近文献**【已开原文】：McInnis 的 111 页综述 / 学位论文 *Slavic Techniques for Hat Guessing Algorithms*（arXiv:2507.21487，2025，参考文献约 85 条，按我对文本的粗略计数）；Latyshev–Kokhas：存在平面图 HG ≥ 22（arXiv:2301.10305）；Shurman–Sibley（2026-07）：首个在 Δ ≥ n/e 时依赖 n 与 Δ 的非平凡上界，G_{n,1/2} 的 HG 渐近至多 cn，c ≈ 0.809；Adriaensen 等（2026-03）提出 proper-coloring 变体：K_n 为 2n−1，n ≥ 3 的树恒为 4，并"using … an ILP formulation … determine the exact hat guessing number for all graphs on at most 4 vertices, give bounds on graphs on 5 vertices, and suggest some open problems"。— [arXiv:2507.21487](https://arxiv.org/abs/2507.21487)；[arXiv:2301.10305](https://arxiv.org/abs/2301.10305)；[arXiv:2607.07994](https://arxiv.org/abs/2607.07994)；[arXiv:2603.04909](https://arxiv.org/abs/2603.04909)
3. **仍然开放（综述原话）**【已开原文】："Question 7.2.1 … What is µ(Planar)? Is it ∞?"；"Question 7.2.8. Is µ(Wheels) > 4? Is µ(Cactuses) > 4? Is µ(KayakPaddles) > 4?"；"Question 7.2.10 ([GIP20, HIP22]). Is it true that for n ≥ 3, µ(K_{n,n}) ≤ n?"；"Question 7.2.13 … Is µ(G) ≥ χ(G) − 1 for all G?"；"Question 7.3.1. Roughly circumscribe the family of games that can be practically checked by brute force."；另有 Noga Alon 提的 G(n,p) 上界问题（Question 7.6.7）。— [arXiv:2507.21487](https://arxiv.org/pdf/2507.21487)
4. **拥挤度**：低—中。圣彼得堡（Kokhas、Latyshev）、Bradshaw、He–Ido–Przybocki、Alon 等，体量几十篇；不在 Tao 常数表中（表中 99 号 "Levine's hat game" 是另一个概率型帽子问题）。— [optimizationproblems](https://teorth.github.io/optimizationproblems/)
5. **可行性与第一周结果**【推断 / 计划】：策略存在性是有限 SAT / ILP 问题，UNSAT 证书可独立复核。第一周：(a) 补全 proper-coloring 变体在全部 5 顶点图上的精确值（Adriaensen 等只给了界）；(b) 对小轮图 W_n、小仙人掌图用 SAT 判定 5 色是否可赢，回答 Question 7.2.8 的一个子情形；(c) 对 K_{3,3}、K_{4,4} 的 "h(v) 非均匀"版本核对 Question 7.2.10 的 n=3,4。
6. **主要风险**：策略空间双指数（综述举例 (K_4, 2, 8) 的朴素搜索是 2^{12,288} 种策略），SAT 实例很快不可解；小情形结果的影响力有限，需要抽出"constructor"型一般定理才有分量。

#### 候选 5：Guessing number / 图熵与秘密共享信息率——非 Shannon 不等式 LP 证书的小情形
1. **问题陈述**【已开原文】：(a) Riis 的 guessing game：玩家要**全体**同时猜对，最优成功概率由视图图决定，其对数标度即 guessing number，等于图的熵；(b) 完美秘密共享的 information ratio（最大份额长度与秘密长度之比）对给定接入结构的最优值。— [Gürpınar arXiv:2310.09232](https://arxiv.org/abs/2310.09232)
2. **最近文献**：【已开原文】Gürpınar（2023）用"不显式写出的非 Shannon 不等式 + LP + 对称性约简"改进了秘密共享的下界，并改进了"one of the ten vertex graphs related to an open question by Riis"的上界。— [arXiv:2310.09232](https://arxiv.org/abs/2310.09232) 【仅搜索摘要】Baber–Christofides–Dang–Riis–Vaughan（arXiv:1410.8349）否证了 Christofides–Markström 猜想、证明无向图的 guessing number 不能仅由 Shannon 不等式确定，并提出 "Superman conjecture"；Riis（arXiv:0711.4175）；Cameron–Dang–Riis（arXiv:1410.2405）。— [arXiv:1410.8349](https://arxiv.org/pdf/1410.8349)；[arXiv:0711.4175](https://arxiv.org/pdf/0711.4175.pdf) 【仅搜索摘要】秘密共享：≤ 5 顶点的 30 个连通图中 26 个的最优信息率已知，6 顶点图有后续工作；树已完全解决；Harsányi–Ligeti (2018) 称确定给定结构的精确 ratio 是该领域"最具挑战性的问题之一"。— [Springer BF00204801](https://link.springer.com/article/10.1007/BF00204801)；[de Gruyter jmc-2018-0024](https://www.degruyterbrill.com/document/doi/10.1515/jmc-2018-0024/html) 【已开原文】Gyarmati–Ligeti（arXiv:1906.11598）：图的 ratio 至多 (δ+1)/2，并在 c·2^δ 个顶点上达到。— [arXiv:1906.11598](https://arxiv.org/abs/1906.11598)
3. **仍然开放**：Riis 的十顶点图问题（由 Gürpınar 摘要间接确认仍只有改进的上界）；Superman 猜想；小接入结构的精确 ratio。**我没有找到 2024–2026 年的新结果，也没有逐个核对哪些小图仍未定**——薄文献信号强，但现状核查不完整。
4. **拥挤度**：很低（信息论 × 组合的小圈子）；未见 AI 实验室介入的迹象。
5. **可行性与第一周结果**【推断 / 计划】：上界 = 有理数 LP 对偶证书（可 Lean 验证），下界 = 显式线性码 / 策略。第一周：复现 Gürpınar 对那一个十顶点图的上界并尝试用更多 copy-lemma 层或 AlphaEvolve 式搜索改进下界；或列出 6 顶点图接入结构中上下界不吻合的清单并闭合其中一例。
6. **主要风险**：非 Shannon LP 的规模随 copy 步数爆炸；受众小；与"集体决策"的联系是间接的（信息 / 网络编码）。

#### 候选 6：渗流鲁棒性的极值度分布 / 核——把物理文献的启发式结论做成严格定理（团队上一个项目的直接延伸）
1. **问题陈述**【仅搜索摘要】：固定平均度（及度的上下界），哪种度分布（configuration model）使随机失效 / 按度定向攻击下的渗流阈值最大；Valente–Sarkar–Stone (PRL 2004) 用生成函数论证最优分布至多有两个（随机失效）或三个（含攻击）不同的度。— [arXiv:cond-mat/0403679](https://arxiv.org/abs/cond-mat/0403679)
2. **最近文献**【仅搜索摘要】：另一项优化研究（cond-mat/0404331）在不同约束下得到"几乎所有节点同度 + 一个 N^{2/3} 量级大度节点"的最优结构；Mizutaka–Tanizawa (2016) 分析相关双峰网络（arXiv:1607.03562）；Bollobás–Janson–Riordan 的非齐次随机图框架给出"巨分支存在 ⇔ 核算子范数 > 1"。— [cond-mat/0404331](https://arxiv.org/abs/cond-mat/0404331)；[arXiv:1607.03562](https://arxiv.org/abs/1607.03562v1)；[BJR, arXiv:math/0504589](https://arxiv.org/pdf/math/0504589)
3. **仍然开放**：【仅搜索摘要】一次定向搜索**没有找到** 2025–2026 年关于"固定边密度下最大化巨分支的极值 graphon / 核"的论文；物理文献的结论是解析—构造性的而非定理—证明式的。这是"没有找到"，不是"确认不存在"。
4. **拥挤度**：很低（数学侧几乎空白，物理侧旧文献）。
5. **可行性与第一周结果**【推断 / 计划】：与团队已有的相图、稳定性指数、区间算术证书完全同构。第一周：把 Valente 等的两峰 / 三峰结论在 configuration model 的严格极限下写成定理并给出证明或反例（例如度上界不整除时的边界效应），并与候选 1 的有限图 UMRG 结论做"有限 n ↔ 稀疏极限"对照。
6. **主要风险**：可能与团队刚完成的项目高度重叠（需由团队自己判断增量）；"把物理结论严格化"的发表价值取决于是否出现与启发式不同的新现象。

#### 候选 7（谨慎）：固定小候选人数 m 的随机化 metric distortion 精确值
1. **问题陈述**【已开原文】：选民与候选人处于未知度量空间，规则只看序数排名并输出彩票；distortion 是期望社会成本与最优候选人成本之比的最坏情形。确定性最优值为 3（Gkatzelis–Halpern–Shah 2020）。— [Frank arXiv:2608.17863](https://arxiv.org/abs/2608.17863)
2. **最近文献**【已开原文】：Charikar–Ramakrishnan (2022)：下界 m=3 为 2.0261、m=4 为 2.0496、m→∞ 为 2.1126，并**证明 m=3 时该值最优**；Charikar et al. (2024)：上界 2.75271（据 Frank 论文引述，原文未打开）；Frank（2026-08）：Mixed Integrated Veto 达到 5/2；Cai–Frank–Hastings–Ramakrishnan–Wang–Ye（2026-09）：上界 2.1248，"within 0.013 of the lower bound of 2.11264"，stable 2-lotteries 恰为 7/3；Cai–Gao–Ramakrishnan–Wang（2026-02）：有界随机性下 3−ε；Seddighin–Seddighin（2026-11-29）：两候选人（非均匀）彩票即可破 3，回应 Cai 等（EC'26）的猜想。— [arXiv:2111.03694](https://arxiv.org/abs/2111.03694)；[arXiv:2608.17863](https://arxiv.org/abs/2608.17863)；[arXiv:2609.08259](https://arxiv.org/abs/2609.08259)；[arXiv:2602.08871](https://arxiv.org/abs/2602.08871)；[arXiv:2611.39974](https://arxiv.org/abs/2611.39974)
3. **仍然开放（原话）**【已开原文】：Charikar–Ramakrishnan："the problem of improving upper bounds for arbitrary metric spaces when m ≥ 4 remains open. We conjecture that our lower bounds are optimal. Conjecture 1. For each m ≥ 4, there is a randomized election mechanism that guarantees distortion 2 + γ_m where γ_4 ≤ 0.04957, γ_5 ≤ 0.06323, up to lim γ_m ≤ 0.11264."；2026-09 论文："closing it remains an enticing open problem"。我未核实 2609.08259 是否顺带解决了 m=4。— [arXiv:2111.03694](https://arxiv.org/pdf/2111.03694)；[arXiv:2609.08259](https://arxiv.org/pdf/2609.08259)
4. **拥挤度**：**高**。2026 年内至少五篇、同一核心作者群、已在用 GPT-6 Astra 找证明并做计算机验证；一般 m 的缺口只剩约 0.012。
5. **可行性与第一周结果**【推断 / 计划】：只有 m=4 这个有限情形值得作为副线：把 C–R 的 m=3 "biased metrics → generalized (0,1,2,3)-metrics" 约简尝试推广到 m=4，数值求解对应零和博弈看最优值是否等于 2.0496。
6. **主要风险**：被该作者群（及其使用的前沿模型）抢先的概率很高；m=4 的约简在原文中明确说 m=3 之外不成立。

#### 候选 8（建议回避主线）：Condorcet winning sets / θ-winning sets 的精确界
1. **问题陈述**【已开原文】：n 个选民对 m 个候选人排序，选 k 人委员会；若偏好某个落选者胜过委员会全体的选民不足一半，则为 Condorcet winning set。已知存在实例使任何 k 人委员会都有至少 2/(k+1)−ε 比例的选民偏好某个外部候选人；该下界是否紧未知。— [Zilberstein–Martins–Berker arXiv:2604.19851](https://arxiv.org/abs/2604.19851)
2. **最近文献**：【已开原文】*MILP the Gap*（2026-04）：对固定 (m,k) 用 MILP 求精确界（把选民建模为排序上的分布以消去 n），并证明 k ≥ 8m/9 时猜想的 2/(k+1) 上界成立；Charikar–Ramakrishnan–Wang *Approximately Dominating Sets in Elections*（arXiv:2504.20372）；Lassota–Vetta–von Stengel：二维 Manhattan / 无穷范数下 Condorcet dimension ≤ 4（arXiv:2410.09201）。— [arXiv:2604.19851](https://arxiv.org/abs/2604.19851)；[arXiv:2504.20372](https://arxiv.org/abs/2504.20372)；[arXiv:2410.09201](https://arxiv.org/abs/2410.09201) 【仅搜索摘要】Charikar–Lassota–Ramakrishnan–Vetta–Wang 证明 6 个总够（arXiv:2411.03390），Song–Nguyen–Lin (2026) 降到 5。— [arXiv:2411.03390](https://arxiv.org/abs/2411.03390v4)
3. **仍然开放**【已开原文 + 推断】：2026-11 GPT-6.2 Astra 给出"3 个不够"的反例（Lean 形式化）后，最小普适规模落在 4 与 5 之间；2/(k+1) 是否紧仍未知。— [Epoch: condorcet-winning-sets](https://epoch.ai/frontiermath/open-problems/condorcet-winning-sets)
4. **拥挤度**：**很高**——Epoch 基准题，OpenAI 持有验证器访问权并已解出；Stanford / Duke 作者群活跃。
5. **可行性**：技术上很适合（MILP 精确界 + 有限证书），但正因如此已被占。可借鉴其"按分布建模消去 n"的技巧到其他聚合问题。
6. **主要风险**：抢先风险压倒一切。

#### 候选 9（建议回避主线）：EFX 存在性
1. **问题陈述**【已开原文】：加性估值下不可分物品的分配，若任一智能体在对方包裹去掉任意一件后都不再嫉妒，则为 EFX；四个及以上智能体是否恒存在未知。— [Afshinmehr 等 arXiv:2611.41829](https://arxiv.org/abs/2611.41829)
2. **最近文献**【已开原文】：四人至多九件物品存在（Alkassar–Fouz–Mehlhorn，2026-08，机器验证证书库；此前已知范围为 n+3 = 7 件）；任意人数 1/√2-EFX 存在（2026-11-30，原最好为 (√5−1)/2 ≈ 0.618）；EF2X 对四人存在（Ashuri–Gkatzelis–Sgouritsa）；**chores 情形被否定**：He–Tao（SODA'27）证明对每个 n ≥ 4 存在 tri-valued 加性 chores 实例无 EFX（三种 chore 类型、两种智能体类型，二者皆紧），并证明 n = 4 的 bi-valued 情形存在。— [arXiv:2608.08590](https://arxiv.org/abs/2608.08590)；[arXiv:2611.41829](https://arxiv.org/abs/2611.41829)；[arXiv:2412.00254](https://arxiv.org/html/2412.00254)；[arXiv:2606.08872](https://arxiv.org/abs/2606.08872)
3. **仍然开放（原话）**【已开原文】：2026-11 论文："Whether EFX allocations always exist for four agents with additive valuations" 仍开放，"for additive valuations the question remains open for four or more agents"。Mehlhorn 等指出难点在近同质估值（4^9 个分配中只有约 0.14% 是 EFX）。— [arXiv:2611.41829](https://arxiv.org/pdf/2611.41829)；[arXiv:2608.08590](https://arxiv.org/abs/2608.08590)
4. **拥挤度**：高。至少四个活跃小组在 2026 年内出结果，且 Mehlhorn 组已有完整的"多面体剖分 + LP 不可满足证书"流水线，下一步（m = 10）显然由他们继续。【仅搜索摘要】还有一个 GitHub 项目（mfflanag1/four-agent-efx）声称用 198,297 个 witness 解决四人 personalized bi-valued chores。— [GitHub](https://github.com/mfflanag1/four-agent-efx)
5. **可行性**：方法与团队能力匹配，但证书规模随 m 急剧增长（4^m 个分配）。可能的缝隙【推断，未核实是否有人明文提出】：bi-valued chores 的 n = 5。
6. **主要风险**：与成熟流水线正面竞争；一般情形可能为假（chores 已为假），若反例很大则穷举无望。

#### 候选 10（建议回避）：连通 ε-envy-free cake cutting 的六人情形
1. **问题陈述**【已开原文】：单调估值、Robertson–Webb 查询模型下，求每人得到连通块的 ε-EF 分割所需的查询数。— [Mackenzie–Suzuki arXiv:2611.20890](https://arxiv.org/abs/2611.20890)
2. **最近文献**【已开原文】：Hollender–Rubinstein（JACM 2025）：四人 poly(log(1/ε))；2026-11 两组几乎同时解决五人：Mackenzie–Suzuki（11-16；并证明 ≥ 7 人需要 (1/ε)^{Ω(1)}，即便估值可加；n ≥ 7 时 UEOPL-hard、n ≥ 13 时 PPAD-complete）与 Filos-Ratsikas–Hollender–Latifian–Tyrovolas（11-24；O(log³(1/ε))，且只用介值定理）。— [arXiv:2611.20890](https://arxiv.org/abs/2611.20890)；[arXiv:2611.33149](https://arxiv.org/abs/2611.33149)
3. **仍然开放（原话）**【已开原文】："determine whether polylogarithmic query complexity is possible for every number of agents except six"。— [arXiv:2611.20890](https://arxiv.org/abs/2611.20890)
4. **拥挤度**：高（两组在一周内撞题，剩下唯一一个情形）。
5. **可行性**：低——查询下界 / 拓扑型存在性证明没有便宜的有限证书，计算杠杆小。
6. **主要风险**：数周内被原作者解决。

**其他被要求核查的条目的现状**
- 【已开原文】Courtade–Kumar 猜想：2026-09 起有多份声称的完整证明（其一附 Lean 端到端验证），**不再适合作为选题**。— [arXiv:2609.24931](https://arxiv.org/abs/2609.24931)
- 【已开原文】确定性 metric distortion = 3 已于 2020 年解决；随机化下界 2.11264、上界 2.1248。— [arXiv:2609.08259](https://arxiv.org/abs/2609.08259)
- 【仅搜索摘要】Plurality is Stablest：三候选人情形只在相关系数 −1/43 到 1/10 之间得证（Heilman 2023，arXiv:2306.03312）；非等测度版本为假（Heilman–Mossel–Neeman 2014）。未发现 2026 年的解决。需要 Gaussian 几何，计算杠杆小。— [arXiv:2306.03312](https://arxiv.org/pdf/2306.03312)
- 【已开原文】Majority dynamics（Benjamini–Chan–O'Donnell–Tamuz–Tan 猜想：pN→∞ 时 G(N,p) 上随机初始意见收敛到 99% 共识）：Goel–Sah（2026-09）证明到 pN ≥ N^ε（此前 ε = 1/2、2/5、1/3）；最稀疏区间仍开放，但证明依赖 McKay–Wormald 型精细枚举，非计算型。— [arXiv:2609.14957](https://arxiv.org/abs/2609.14957)
- 【已开原文】approval-based committee 的 core 非空：2026-09 已解决（human + AI）。— [arXiv:2609.11912](https://arxiv.org/abs/2609.11912)
- 【已开原文】IRV / STV 通信复杂度缺口：2026-05 已解决。— [arXiv:2605.23743](https://arxiv.org/abs/2605.23743)

### Inferences
- 【推断】综合排序（适配度 × 不拥挤 × 第一周可出结果）：候选 1 > 候选 2 ≈ 候选 3 > 候选 4 > 候选 5 ≈ 候选 6 ≫ 候选 7 > 候选 9 > 候选 8 ≈ 候选 10。
- 【推断】候选 1 是唯一同时满足"与上个项目同一数学对象（边预算下的渗流连通性）""文献薄且猜想成文""已知文献里出过被广泛引用的错误定理（Wang 1994）——说明机器验证本身就有价值""主要瓶颈被原作者明说是计算枚举"四个条件的方向。
- 【推断】社会选择 / 公平分配里"陈述最干净的有限问题"（Condorcet winning sets、core、EFX 小情形、metric distortion）恰恰是 2026 年被前沿模型和头部小组集中攻击的；与集体决策相关而又不拥挤的落点是**聚合的噪声稳定性小 n 问题**（候选 2）与**投票的精确通信代价**（候选 3）。
- 【推断】候选 1 与候选 6 可合成一个项目："有限图的一致最优可靠性 ↔ 稀疏随机图极限下的极值度分布"，前者给可认证的小情形，后者给渐近提升——符合"有限搜索 + 渐近提升"的可解性模式。

### Gaps
- **定量 Arrow / Gibbard–Satterthwaite 常数、Condorcet-loser 悖论概率**：本次没有检索到足以判断现状的来源，未纳入候选；需单独调研（起点：Geist–Peters 2017 的计算机辅助社会选择综述，未打开）。
- **特定函数的信息复杂度小情形精确值**：只找到 Suruga 2026 的一般性定理，没有找到"小函数精确信息复杂度表"类的开放问题陈述。
- **Bollobás–Riordan 渗流开放问题、Simons / AIM 问题清单、COLT 2023–2026 open problems track**：未能取得完整清单。COLT 2026 只从搜索摘要看到两条（1-bit 均值估计是否需要交互；张量分解 ALS 的过参数化），均不属于"有限可验证计算"型。— [Paper Digest COLT 2026](https://www.paperdigest.org/2026/06/colt-2026-papers-highlights/)
- AlphaEvolve 67 题的逐题名称未核对，"候选不在其中"只对 Tao 常数表做了核实。
- 候选 1：Romero 2412.20684 的确切定理、Romero 2022 综述中的猜想清单未读全文；候选 5：6 顶点图接入结构中仍未定的具体实例未核对；候选 6：全部来自搜索摘要。
- 候选 3 中"小 (n,m) 精确值表不存在"是基于没有搜到，不是基于系统综述。

---

## 关键问题 4：2026 年有哪些专门面向"适合 AI 的开放问题"的清单或基准？内容是什么？

### Takeaway
2026 年已形成一批这类资源：Epoch 的 FrontierMath: Open Problems（49 题，带验证器）与 FrontierMath Erdős（68 题，Lean）、First Proof 各批（每批 10 道未发表的研究中间问题）、OpenFrontiers（12,151 个开放问题语料 + 200 题 Lean 基准）、Tao 等人的 Optimization Constants 表（104 个常数）以及 DeepMind 的 AlphaEvolve 67 题仓库。它们对本团队的首要用途是**排除表**：上面的问题正被大算力系统持续攻击。

### Cited Findings
- 【已开原文】**FrontierMath: Open Problems**（Epoch AI，Schmidt Sciences 资助）："A collection of unsolved mathematics problems that have resisted serious attempts by professional mathematicians"；2026-07-31 扩到 50 题，现 49 题；2026-09-16 起新增 "human + AI" 状态；领域分布：Number theory 10、Diophantine 7、Combinatorics 6、Graph theory 6、Social choice 3、Analysis 3 等。— [Epoch](https://epoch.ai/frontiermath/open-problems)
- 【已开原文】**FrontierMath Erdős**（68 题，Lean，每题 300 美元 / 72 小时的公开 harness）。— [arXiv:2609.25050](https://arxiv.org/abs/2609.25050)
- 【已开原文】**First Proof**：首批（2026-02，arXiv:2602.05192，11 位作者含 Hairer、Spielman）；第二批（2026-03 至 06，arXiv:2606.18119）；第三批（2026-10-14）；第四批计划 2026-10 至 2027-01、1 月上半月公布结果，并表示希望"test more open-ended mathematical questions"。— [arXiv:2602.05192](https://arxiv.org/abs/2602.05192)；[arXiv:2606.18119](https://arxiv.org/abs/2606.18119)；[batch 3 report](https://1stproof.org/assets/docs/batch3-report.pdf)
- 【已开原文】**OpenFrontiers**（Yao–Wang–Zhang，2026-10-27）：跨学科开放问题语料 12,151 条；基准含 200 道数学题（110 道 2026 年内已解、90 道仍开放），均带 Lean 4 陈述，HQ-50 为高质量子集；数据在 Hugging Face。— [arXiv:2610.37739](https://arxiv.org/abs/2610.37739)；[HF collection](https://huggingface.co/collections/FlippyDora/openfrontiers)
- 【已开原文】**Optimization Constants in Mathematics**（维护者 Damek Davis、Paata Ivanisvili、Terence Tao）：145 行、104 个编号常数，众包更新上下界；与本团队相关的条目包括 9（C7 的 Shannon 容量）、17a/17b（Ramsey）、32（one-shot channel simulation）、52（随机 3-SAT 阈值）、75（TSP subtour LP 整性间隙）、80（Ising perceptron 容量）、91、96（Caccetta–Häggkvist）、99（Levine 帽子游戏）；**没有**投票 / 社会选择条目，没有显式的渗流条目（最近的是 38 号正方格 SAW 连通常数）。— [optimizationproblems](https://teorth.github.io/optimizationproblems/)
- 【仅搜索摘要】该常数表的若干 fork 记录了 2026-10 至 12 月由个人借助 ChatGPT、Doubao、DeepSeek 等提交的（多为未验证的）改进，例如 1c 下界 0.410378195。— [teorth/optimizationproblems README](https://github.com/teorth/optimizationproblems/blob/main/README.md)
- 【已开原文】**AlphaEvolve repository of problems**（67 题）。— [GitHub](https://github.com/google-deepmind/alphaevolve_repository_of_problems)
- 【已开原文】**Erdős problems AI 贡献 wiki**（数据截至 2026-06-30，已停更）。— [wiki](https://github.com/teorth/erdosproblems/wiki/AI-contributions-to-Erd%C5%91s-problems)
- 【已开原文】**Randomstrasse101: Open Problems of 2025**（Bandeira 等，ETH，2026-03-31，共 16 个问题）：条目为 Tensor Concentration Inequalities、随机循环图的 Lovász 数、Phase Retrieval 的单射性与稳定性、MUB / ETF / Zauner 猜想、Paley 图团数、KLS 猜想、Sharp Bounds for Graph Matrices；其中 "Open Problem 23. Is there a Sum-of-Squares degree 4 proof that there are no 7 Mutually Unbiased Bases …" 属于有限可验证计算型。— [arXiv:2603.29571](https://arxiv.org/abs/2603.29571)
- 【已开原文】**Simons "Real analysis in computer science: A collection of open problems" (2014)**：仍被 2025–2026 年的工作当作 AI 反例搜索的题源（Ivanisvili–Xie；Kamath 等的参考文献）。— [Simons PDF](https://simons.berkeley.edu/sites/default/files/openprobsmerged.pdf)；[arXiv:2510.20013](https://arxiv.org/abs/2510.20013)
- 【仅搜索摘要】其他：SqueezeBench（arXiv:2610.13461）、LeanMarathon（arXiv:2606.05400）、*Open Problems in Differentiable Social Choice*（arXiv:2602.03003，18 或 36 个问题，偏学习型机制而非 SAT 型不可能性）。— [arXiv:2610.13461](https://arxiv.org/pdf/2610.13461)；[arXiv:2606.05400](https://arxiv.org/pdf/2606.05400)；[arXiv:2602.03003](https://arxiv.org/abs/2602.03003)

### Inferences
- 【推断】这些清单的入选标准（可机检、陈述短、构造 / 反例 / 界）与本团队的筛选标准几乎重合，因此"在清单上"应视为**负面**信号；最好的问题是符合同样标准但尚未被任何清单收录的（候选 1、3、4、5、6 均属此类；候选 2 的原始版本在 Simons 清单上，refined 版本是 2026-04 新表述）。
- 【推断】开工前的最低限度查重流程：在 OpenFrontiers 语料、Epoch 49 题、Tao 常数表、erdosproblems、以及（一旦可获取）OpenAI 2026-10 批量预印本的目录中检索候选问题的关键词。
- 【推断】Epoch 的经验（移除验证器保真度不足的题、移除"不确定是否存在足够小反例"的题）可直接当作团队自检清单：先确认证书格式与规模上限，再投入搜索。

### Gaps
- OpenFrontiers 的 12,151 条语料未下载检索，无法确认候选问题是否已在其中。
- Epoch 49 题只看到页面首屏的 10 题与部分 slug（含 klt-del-pezzo-surface、explicit-deformations、small-diophantine 等），第三道社会选择题是什么未能确认。
- 未找到 AIM / Simons 2026 年专门面向 AI 的问题清单；Equational Theories Project 之后的同类众包 + AI 项目（除 Optimization Constants 表外）本次未检索到一手来源。
