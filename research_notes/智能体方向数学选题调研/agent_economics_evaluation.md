# 多智能体的激励、评测与长期动力学：未充分研究的数学问题调研（截至 2026-12-16）

> **性质说明**：本文件是文献调研笔记，**没有运行任何实验或计算**，文中所有"一周内可得结果"均为设想，不是已得结果。
>
> **核实等级图例**（每条文献后标注）：
> - **[全文]**：本次会话打开了 arXiv HTML 全文。注意：抓取工具由小模型代读，且每篇只读了前约 10 万字符（附录常被截断），定理编号与常数为转述，引用前应再核对原文。
> - **[摘要]**：只打开了 arXiv/会议摘要页。
> - **[检索]**：仅见于搜索结果摘要，未打开原文。
> - **[记忆]**：凭既有知识，未在本次会话核实——一律放在"Gaps"里，不当作已核实事实。
>
> **候选题一览**（详见各节 Inferences；优先级为本人推断）：
>
> | 编号 | 题目 | 子领域 | 文献厚度 | 推荐度 |
> |---|---|---|---|---|
> | C1 | peer prediction 评测 LLM 的合谋阈值定理 | (i)(ii) | 薄（约 5 篇直接相关） | 高 |
> | C2 | 仅凭投票选择"多数 vs 单一法官"的 minimax regret 精确值 | (ii) | 很薄（1 篇给出 K=3 下界） | **最高** |
> | C3 | 法官即参赛者、带 self-preference 的 Bradley-Terry 可识别性与最优设计 | (ii) | 中等且 2026 年增速快 | 中低 |
> | C4 | benchmark 聚合（"benchmarks as voting"）的推断与操纵界 | (ii) | 薄到中等 | 中低 |
> | C5 | leaderboard 激励博弈在噪声评测下的混合均衡与排名保真度 | (i)(ii) | 很薄（1–2 篇） | 中 |
> | C6 | 共享 AI 定价（AI monoculture）临界保真度的一般化 | (i) | 子问题薄，母领域饱和 | 中 |
> | C7 | generative social choice 的 query 规模阈值与紧界 | (i) | 很薄（2 篇核心） | **高** |
> | C8 | 递归训练中"衰减的真实数据比例 × 样本增长"的精确相图 | (iii) | 母领域饱和，子问题有互相矛盾的陈述 | 中 |
> | C9 | 证明变便宜后：相关成功概率下的项目选择博弈与 credit 规则 | (iii) | 薄，2026 下半年经济学侧开始变快 | **高**（与本仓库 14 号方向直接衔接） |

---

## 1. Peer prediction / 无 ground truth 的真实性激励用于 LLM 法官与 LLM 同行评审：有哪些定理，什么还开着？

### Takeaway
把 peer prediction 搬到 LLM 评测的理论文献很薄（直接相关约 5 篇，2024–2026），已有定理基本都是"诚实是 (ε-)Bayesian Nash 均衡"，**没有任何关于合谋/联盟的定理**；最强的一篇（ICLR 2026）自己把合谋保证列为未解问题，并只给出"欺骗者≥半数时机制失效"的实验观察。这正好是一个可以用小模型穷举 + 证明 + Lean 的清晰缺口（候选 C1）。

### Cited Findings
- Qiu, Carroll, Allen, "Truthfulness Despite Weak Supervision: Evaluating and Training LLMs Using Peer Prediction"（arXiv:2601.20299，2026-01-28，ICLR 2026）**[全文]**。Theorem 1：所有参与者与 expert 共享先验时，诚实作答 + 如实报告先验/后验是 Bayesian Nash 均衡，且在所有均衡中事前收益最大；作者把该结果归于 Schoenebeck and Yu (2023)。Theorem 2：先验独立抽自同一分布、在点互信息界 I₀ 与对数概率比界 L₀ 的假设下，当 m, n ≥ 16(I₀+L₀)/ε · log((I₀+L₀)/ε + |A|/δ) 时，诚实是事前 ε-BNE（概率 1−δ）；该定理针对的是交换了"平均"与"log scoring"次序的 Algorithm 2，而非主算法。— [arXiv:2601.20299](https://arxiv.org/html/2601.20299v1)
- 同文对合谋的原话：机制 "does not consider collusion among participants, which is a challenging problem that requires further research"；附录 B 只有实验、没有定理：1 个欺骗者时诚实被奖励；欺骗者占一半及以上时分数 "are in favor of deception over honesty"；但把 expert 换成能力差距很大的极小模型（SmolLM-360M）时，多数欺骗者仍被识别。作者写道 "trying to obtain theoretical and practical guarantees against collusion is a challenging problem"，并称类似 "Byzantine error tolerance" 的结果是 "a promising direction for future research"。— [arXiv:2601.20299 附录 B](https://arxiv.org/html/2601.20299v1)
- 同文称共享先验是 "the unrealistic assumption of the shared prior"，是实际应用的最大障碍；并报告"逆向规模性质"：LLM-as-a-Judge 面对比自己大 5–20 倍的欺骗模型时差于随机猜测，而 peer prediction 在能力差距大时反而更稳。— [arXiv:2601.20299](https://arxiv.org/abs/2601.20299v1)
- Robertson, Koyejo, "Let's Measure Information Step-by-Step: AI-Based Evaluation Beyond Vibes"（arXiv:2508.05469，v1 2025-08-07，v5 2026-12-07，TMLR 2026）**[摘要]**。把监督者当作策略性参与者，用 f-mutual information 刻画激励相容的打分；摘要称某些 f-divergence（尤其 total variation）在攻击下保持多项式保证，而最坏情形下估计 MI 有指数级障碍；对抗攻击下 TVD 方法 AUC 约 0.70–0.77。v5 的备注说 Theorem 3.3 的证明被更正、陈述不变。— [arXiv:2508.05469](https://arxiv.org/abs/2508.05469)
- Lu, Xu, Zhang, Kong, Schoenebeck, "Eliciting Informative Text Evaluations with Large Language Models"（arXiv:2405.15077，EC'24）**[检索]**：提出 GPPM / GSPPM，把 LLM 当作预测器把 peer prediction 扩展到自由文本；理论为"LLM 预测足够准确时，高努力 + 如实报告是近似 BNE"。— [arXiv:2405.15077](https://arxiv.org/abs/2405.15077)
- Zhang, Pang, Zhu, Liu, "Evaluating LLM-Contaminated Crowdsourcing Data Without Ground Truth"（arXiv:2506.06991，2025）**[检索]**：免训练打分机制，在"考虑 LLM 合谋的众包模型"下有理论保证。— [arXiv:2506.06991](https://www.arxiv.org/abs/2506.06991)
- "Peer Elicitation Games"（arXiv:2505.13636，2025）**[检索]**：免训练的博弈框架，各 discriminator 如实作答构成 Nash 均衡，并声称抑制合谋或无信息共识。— [arXiv:2505.13636](https://arxiv.org/pdf/2505.13636)
- Motwani 等, "Secret Collusion among AI Agents: Multi-Agent Deception via Steganography"（arXiv:2402.07510）**[检索]**：形式化 secret collusion；指出借助共同已知的 one-time pad 可做到统计上不可检测的隐写，paraphrasing 不足以防御。2025 年综述 "Open Challenges in Multi-Agent Security"（arXiv:2505.02077）有 secret collusion 案例研究 **[检索]**。— [arXiv:2402.07510](https://arxiv.org/html/2402.07510v5)；[arXiv:2505.02077](https://arxiv.org/pdf/2505.02077)

### Inferences

#### 候选 C1：peer prediction 评测 LLM 的合谋阈值（"拜占庭容错"型定理）
1. **问题陈述**：在 Qiu–Carroll–Allen 的 mutual-predictability 打分（log scoring 版本）下，取最小的对称模型：n 个参与者、二元（或 |A| 元）信号、共享先验；其中比例 α 的参与者组成联盟，按同一确定性欺骗映射 σ 作答；expert 的预测或者（a）对真实先验校准，或者（b）对"实际报告总体"校准。求阈值 α\*（作为信息结构与 expert 类型的函数），使得 α<α\* 时诚实者期望得分严格高于联盟成员、α>α\* 时反转。可证伪猜想：情形（b）下对称二元信号的 α\* 恰为 1/2；情形（a）下 α\* 可以严格大于 1/2（对应原文 Figure 14 的"小 expert 反而稳"）。进一步：给出任何"无 ground truth、只用报告互预测"的机制所能容忍的联盟比例上界（不可能性定理）。
2. **最近文献**：上面 Cited Findings 的 2601.20299、2508.05469、2405.15077、2506.06991、2505.13636。
3. **为何是开的**：2601.20299 原文明说合谋保证没有定理、是未来工作（见上引文）；本次检索"collusion-resistant peer prediction LLM / coalition / Byzantine"未找到 2026 年给出联盟阈值定理的论文。
4. **拥挤度**：直接相关约 5 篇，活跃组 3–4 个（Schoenebeck 组、Koyejo 组、Qiu/Carroll/Allen、Yang Liu 组）；2026 年约每季度 1 篇新作，属于"薄但有人在走"。
5. **可行性与一周成果**：纯 CPU。第一周：对 n≤8、二元/三元信号用精确有理数穷举所有联盟映射，得到 α\* 的表格与闭式猜想；对称二元情形的证明 + Lean 形式化。LLM 调用可选（几百次，用于复现"半数失效"现象的小规模对照）。
6. **主要风险**：（i）经典 peer prediction 文献中可能已有等价的联盟结果只是没被 LLM 论文引用（见 Gaps）；（ii）2506.06991 的"考虑合谋的理论保证"可能已覆盖部分情形——需先读全文；（iii）结论对 expert 建模方式敏感，容易变成"取决于假设"。

### Gaps
- 未打开 Lu 等 (2405.15077)、Zhang 等 (2506.06991)、Peer Elicitation Games (2505.13636) 的全文，它们各自对"合谋"的精确定理陈述未核实。
- **[记忆，未核实]** 经典文献中与联盟/无信息均衡有关的结果（如 Kong–Schoenebeck 的信息论框架、Shnayder 等的 informed truthfulness、Gao–Wright–Leyton-Brown 关于"有限 ground truth"的工作、Schoenebeck–Yu 的 strongly truthful 机制）本次没有打开核对；开题前必须做一次经典文献排查，确认 α\* 型阈值未被证明过。
- "Multi-agent risks from advanced AI"（Cooperative AI Foundation 2025）与 "Open problems in cooperative AI" 两份议程文件本次未打开，不能引用其中的开放问题原话。

---

## 2. LLM-as-judge 与 agent 评测的统计学：哪里有薄而锋利的理论缺口？

### Takeaway
2026 年 LLM 法官统计方向增长很快（法官偏差校正、judge-aware Bradley-Terry、相关错误面板等全年至少十几篇），整体已不算薄；但其中有三个真正锋利且几乎没人做理论的小口子：**（a）仅凭无标签投票在"多数表决 vs 单一法官"之间做选择的 minimax regret**（目前只有 K=3 的一个两世界下界 1/20，作者明说未求全局值）；**（b）leaderboard 激励博弈在噪声下的均衡**（现有定理是"通常不存在纯策略均衡"）；**（c）benchmark 聚合的推断保证与策略行为**（被原作者列为未来工作）。带 self-preference 的排名可识别性也有缺口，但最拥挤。

### Cited Findings

**相关错误与法官面板**
- Wang, He, Hui, Liu, Luo, "When Majority Vote Hurts: LLM-Judge Panels Can Trail a Single Judge under Frozen Evaluation Protocols"（arXiv:2612.11523，2026-12-07，AAAI-27 主会）**[全文]**。Theorem 1：无结构假设（如条件独立）时，观测到的投票分布的任何统计量都不能识别"一致时的正确率"——同一张投票表可对应共同投票正确率 0.6 与 0.9 两个潜在世界。Theorem 2（K=3）：任何随机化的、无标签的、选择单一全局动作（多数，或法官 A/B/C）的规则，最坏情形准确率 regret ≥ 1/20；确定性规则 ≥ 1/10；见证实例是两个观测等价的世界（一个里多数 0.817 对最佳单法官 0.717，另一个里法官 C 0.683 对多数 0.583）。相关的 Theorem S1 对仅凭投票的"配对选择"给出 ≥ 1/23。— [arXiv:2612.11523](https://arxiv.org/html/2612.11523)
- 同文的范围限制（原话）：1/20 是这个两世界子博弈的精确 minimax 值，"we do not claim that value over all worlds"；"The theorem does not bound query-adaptive or weighted aggregators."；带审计标签的结果 "bounds scalar estimation only and gives no regret bound for the deployed selection"；"a cluster-valid finite-sample version remains open"。所谓 machine-checked 指一个 exact-rational 的 Python 断言检查脚本，文中未提及 Lean 等证明助手。只覆盖 K=3，没有一般 K 的结果或匹配上界。— [arXiv:2612.11523](https://arxiv.org/html/2612.11523)
- Kohli, "Nine Judges, Two Effective Votes: Correlated Errors Undermine LLM Evaluation Panels"（arXiv:2605.29800，2026-05-28，列于 NeurIPS 2026）**[摘要]**：7 个家族 9 个前沿 LLM 在 3 个 NLI 数据集上，9 个法官只相当于约 2 张独立票；面板准确率比独立投票假设低 8–22 个百分点；最佳单法官在所有条件下不逊于整个面板；已有聚合方法即使给了正确答案也最多补回 11% 的差距。纯实证（Kish 有效样本量 + Condorcet 零模型），摘要中没有定理。— [arXiv:2605.29800](https://arxiv.org/abs/2605.29800)
- Li, Hai, "State-dependent error correlations shape voting thresholds in committees of AI agents"（arXiv:2607.23931，2026-07-27）**[摘要]**：把 Sah–Stiglitz 筛选与"好/坏案例下不同的错误相关"结合；在可交换 Gaussian-copula 模型里，共享错误给多数表决带来正的渐近错误下限，并移动最优通过阈值；28 个模型 174,384 票的拟合中，考虑相关后的成本敏感阈值比多数表决损失低 15.73%。— [arXiv:2607.23931](https://arxiv.org/abs/2607.23931)
- Kim, Garg, Peng, Garg, "Correlated Errors in Large Language Models"（arXiv:2506.07962，ICML 2025）**[检索]**：350+ 个 LLM；某 leaderboard 数据上两个模型都错时有 60% 的时候错成同一个答案；越新、同公司的模型越相关。— [arXiv:2506.07962](https://arxiv.org/abs/2506.07962v1)
- 2026 年同主题还出现了多篇（均 **[检索]**，未打开）："When the Judge Changes, So Does the Measurement"（arXiv:2607.08535）、"A Closed-Form Estimator and Diagnostic Battery for Anchor-Judge Error Correlation, Under a Single-Common-Factor Model"（arXiv:2609.08826）、"Partially Correlated Verifier Cascades in LLM Harnesses"（arXiv:2607.13918）、"No-Knowledge Alarms for Misaligned LLMs-as-Judges"（arXiv:2509.08593）。— [arXiv:2607.08535](https://arxiv.org/pdf/2607.08535)；[arXiv:2609.08826](https://arxiv.org/pdf/2609.08826)；[arXiv:2607.13918](https://arxiv.org/pdf/2607.13918)；[arXiv:2509.08593](https://arxiv.org/pdf/2509.08593)

**排名可识别性、法官偏差、Bradley-Terry**
- Xu, Tan, Wu, Zhou, "A Judge-Aware Ranking Framework"（arXiv:2601.21817，2026-01-29，NUS）**[全文]**：模型 P(Y=1)=σ(γ_k(s_i−s_j))，γ_k>0 是法官的 discrimination。Theorem 3.2：两组参数给出相同比较概率当且仅当 s̃=a·s+b·1、γ̃=γ/a；Corollary 3.3：在 Σs_i=0、Σlog γ_k=0 下唯一；Theorem 3.4：MLE 一致且渐近正态。**模型不含 self-preference 或对特定模型的偏差**；图连通性没有写成可识别性条件。未来工作只提到任务相关的可靠度与多维质量。— [arXiv:2601.21817](https://arxiv.org/html/2601.21817v1)
- Vossler, Xia, Mai, Subbaswamy, Feng, "Judging LLMs on a Simplex"（arXiv:2505.21972，v2 2025-12-05）**[全文]**：J 个法官、K 个候选、M 级评分的单纯形几何。Theorem 1（M=2）：在 constancy 与 non-adversarial 假设下，单个足够好的法官，或 ≥4 个候选 + ≥2 个法官，排名可识别。Theorem 2（M≥3）：存在排名无法由法官评分识别的候选。作者称之为 "a surprising phase transition"。理论中的 self-judging 被简化为"同一 LLM 评自己"；附录承认 "judge scores are likely correlated in practice"。— [arXiv:2505.21972](https://arxiv.org/html/2505.21972v2)
- Xu, Zeng, Paisley, Zhao, "When Can You Debias an LLM Judge? Identifiability Limits, a Test, and Designs for Top-k Ranking"（arXiv:2607.02104，2026-07-02）**[摘要]**：质量与偏差的拆分 "not identified by pairwise comparisons"；48 个真实法官池上偏差系数的 profile likelihood 是平的，比较量放大 26 倍也无济于事；"去偏"分数实际由先验决定；只有当 corr(θ,x) 低于某个交叉点（0.22–0.60，因配置而异）时校正才有益；提出 trusted-anchor gate 与 paired rendering 设计。— [arXiv:2607.02104](https://arxiv.org/abs/2607.02104)
- 检索还显示（均 **[检索]**）：带位置偏差参数的 bias-aware Bradley-Terry（arXiv:2604.22891）；"Beyond the Surface: Measuring Self-Preference in LLM Judgments"（arXiv:2506.02592）；"Self-Preference Bias in LLM-as-a-Judge"（arXiv:2410.21819）；2026 年 5 月一篇称偏差校正估计量随法官质量下降急剧恶化（arXiv:2605.06939）；2026 年 1 月一篇用半参数效率理论统一 PPI 与其他估计量（arXiv:2601.05420）。— [arXiv:2604.22891](https://arxiv.org/html/2604.22891)；[arXiv:2506.02592](https://arxiv.org/pdf/2506.02592)；[arXiv:2410.21819](https://arxiv.org/pdf/2410.21819)；[arXiv:2605.06939](https://arxiv.org/html/2605.06939)；[arXiv:2601.05420](https://www.arxiv.org/pdf/2601.05420)

**benchmark 聚合作为社会选择**
- Zhang, Hardt, "Inherent Trade-Offs between Diversity and Stability in Multi-Task Benchmarks"（arXiv:2405.01719，ICML 2024）**[检索]**：模型是候选人、任务是选民；Arrow 定理适用于序数型 benchmark，失效的性质是 IIA；实证显示 benchmark 越多样，对无关改动越敏感。— [arXiv:2405.01719](https://arxiv.org/html/2405.01719v2)
- Gordienko, Jansen, Rodemann, Schollmeyer, "Beyond Arrow: From Impossibility to Possibilities"（arXiv:2602.07593，2026-02-07）**[全文]**：给出使成对多数聚合可传递的域限制——Theorem 5.2（single-peaked）、Theorem 5.4（group-separable，指标数为奇数且 ≥3）、Theorem 5.6（任两指标至多在一对比较上不同）。局限原话："Our study is descriptive."；未来方向："add inferential guarantees for our results."、"Another direction is to extend the social choice lens to strategic behavior."— [arXiv:2602.07593](https://arxiv.org/html/2602.07593v1)
- 同文引用的相邻工作：Rofin 等 (2023) VOTE'N'RANK、Colombo 等 (2022) Kemeny 聚合、Himmi 等 (2024) 处理缺失分数的 Borda、Lanctot 等 (2025) 用社会选择与博弈论评测通用 agent。— [arXiv:2602.07593](https://arxiv.org/html/2602.07593v1)
- "Metritocracy: Representative Metrics for Lite Benchmarks"（arXiv:2506.09813）**[检索]**，仅知标题。— [arXiv:2506.09813](https://arxiv.org/pdf/2506.09813)

**leaderboard 的策略性过拟合**
- Chen, Zhang, Hardt, "Leaderboard Incentives: Model Rankings under Strategic Post-Training"（arXiv:2603.08371，2026-03-09，ICML 2026 / PMLR 306）**[全文]**：Stackelberg 博弈——设计者先定 tune-before-test 基线 Δ^tbt，n 个开发者同时选额外努力 e_i；得分 v(θ_i, e_i+Δ^tbt)，效用为名次奖励减努力成本。Prop. 4.3：若纯策略 Nash 均衡存在则保持能力序；Prop. 4.5：全零努力是 PNE 当且仅当对每个相邻名次 c(e_r^req) ≥ R_{r−1}−R_r；**Thm. 4.6：若某个 r 处该不等式不成立，则（确定性平局规则下）不存在 PNE**；Cor. 5.5/Prop. 5.6：Δ^tbt 超过阈值后全零努力是 PNE。— [arXiv:2603.08371](https://arxiv.org/html/2603.08371v1)
- 同文局限原话："These insights, however, rest on several simplifying assumptions."；下一步是理解 "noisy evaluations, uncertainty about competitors, and more flexible budget or cost structures" 的交互；脚注承认随机平局规则下"每个 PNE 都是全零"的结论未必成立。最近的理论前作是 Liu, Garg, Borgs (2022) "Strategic ranking"（连续统 agent）与竞赛/锦标赛理论。— [arXiv:2603.08371](https://arxiv.org/html/2603.08371v1)
- Truong 等 (2026)，Stanford AIMS Lab，据称 NeurIPS 2026 **[检索]**：评测方通过随机化评测机制（等价于私有 benchmark）保留信息，可诱导开发者追求广覆盖，但私有 benchmark 的方差对 leaderboard 一致性不利。— [Stanford AIMS PDF](https://aimslab.stanford.edu/papers/Truong2026StrategicEvaluation.pdf)

**区分 agent 所需的题目数**
- "The Evaluation Blind Spot: A Stereological Theory of Benchmark Coverage for Large Language Models"（Jason Z Wang，arXiv:2606.05169）**[摘要]**：有效维度 d_eff 的 benchmark 套件下，两个拟合同样分数的凸能力轮廓的可见 Hausdorff 距离 ≤ ε + C·R·m^(−1/(d_eff−1))，并声称有匹配的 Lipschitz 下界；三个 leaderboard 的 d_eff 在 2.86–4.80；还声称解决了 Gardner (1995) Problem 1.5（C² 支撑函数）。单作者、未见同行评审，摘要页显示的提交日期（2026-04-15）与 arXiv 编号不一致。— [arXiv:2606.05169](https://arxiv.org/abs/2606.05169)
- 配对比较的功效分析工具（arXiv:2605.30315，含 12,032 题的例子）、人类偏好评测的样本复杂度讨论（arXiv:2601.09084）、利用历史数据把有效样本量提高至 5 倍（arXiv:2601.20251）——均 **[检索]**。— [arXiv:2605.30315](https://arxiv.org/html/2605.30315)；[arXiv:2601.09084](https://arxiv.org/pdf/2601.09084)；[arXiv:2601.20251](https://arxiv.org/abs/2601.20251)

### Inferences

#### 候选 C2（最推荐）：仅凭投票在"多数表决 vs 单一法官"之间选择的精确 minimax regret
1. **问题陈述**：K 个二元法官、平衡先验、每个法官边际准确率 ≥ 某下限 a>1/2；决策者只看到无标签投票的总体分布，须在 {多数, 法官 1,…,K} 中选一个全局动作。定义 R\*(K,a) 为对所有与观测一致的潜在世界取最坏情形的准确率 regret 的 minimax 值。问：（i）R\*(3,a) 在**所有**世界上的精确值（现只知 ≥1/20，来自一个两世界子博弈）；（ii）R\*(K,a) 随 K 的增长方式与极限；（iii）加入 m 个审计标签后 regret 的最优衰减率与常数；（iv）允许加权/按题自适应聚合时下界是否仍为正。
2. **最近文献**：2612.11523（K=3 下界）、2605.29800、2607.23931、2506.07962、2609.08826（以上见 Cited Findings）。
3. **为何是开的**：原文明写 "we do not claim that value over all worlds"、"does not bound query-adaptive or weighted aggregators"、"we derive no selection-regret bound"、"a cluster-valid finite-sample version remains open"，且只做了 K=3。论文 2026-12-07 才挂出，距今 9 天。
4. **拥挤度**："相关法官面板"的实证论文 2026 年至少 6–8 篇、增速快；但 minimax/可识别性的**理论**只见到这 1 篇（外加 2607.23931 的 copula 渐近下限）。窗口期可能只有几个月。
5. **可行性与一周成果**：这是有限维问题——投票分布在 2^K 单纯形上，潜在世界是与之一致的联合分布多面体，minimax 是一个可用精确有理数 LP 求解的零和博弈。第一周：K=3 全局精确值（或证明 1/20 即全局值/给出更大下界）+ 极值世界的显式构造 + Lean 验证；K=4,5 的数值表与闭式猜想。零 LLM 调用。与本团队"计算 + 证明 + Lean"流程完全同构，且原文的"machine-checked"只是 Python 断言脚本，Lean 化本身就是增量。
6. **主要风险**：（i）结果可能被视为对单篇论文的小改进；需要靠"一般 K 的闭式 + 标签数的最优率"撑起独立贡献；（ii）原作者或他人可能很快自己补全；（iii）结论依赖对"世界类"的限定（准确率下限、平衡先验），需事先冻结定义。

#### 候选 C3：法官即参赛者、带 self-preference 的 Bradley-Terry 可识别性与最优设计
1. **问题陈述**：模型 P(i 胜 j | 法官 k)=σ(γ_k(s_i−s_j)+β_k(1[i=k]−1[j=k]))，可扩展为"同厂商家族偏好"。问：（i）给定"哪个法官评哪些对"的设计超图，(s,γ,β) 在归一化意义下可识别的充要条件；（ii）家族结构未知时的不可识别类；（iii）在固定比较预算下，使 top-k 排名渐近方差最小的最优设计；（iv）不可识别时所需的最少人工 anchor 数。
2. **最近文献**：2601.21817（无 self-preference）、2505.21972（M=2 与 M≥3 的相变）、2607.02104（协变量偏差不可识别）、2604.22891、2506.02592。
3. **为何是开的**：2601.21817 全文确认模型里没有 self-preference 项；本次针对 "self-preference + identifiability + 法官即参赛者" 的检索没有找到证明该设定可识别性的论文。
4. **拥挤度**：**偏高且快**——仅 2026 年就见到至少 5 篇 judge-aware/bias-aware 排名论文，多个统计组在做。
5. **可行性与一周成果**：纯 CPU + 符号计算。第一周：可识别性的图论判据（Jacobian 秩）+ 小规模最优设计表。
6. **主要风险**：最简单的 self-preference 情形很可能在 K≥3 时"一般位置下可识别"，变成练习题；有难度的版本（偏差与质量相关）已被 2607.02104 占位。新颖性风险最高。

#### 候选 C4：benchmark 聚合的推断保证与操纵界
1. **问题陈述**：（a）推断版：每个指标只有 m 道题的有限样本时，给出"成对多数关系可传递/域为 single-peaked"的检验及其功效下界；（b）策略版：在 mean-win-rate（Borda 型）聚合下，插入 c 个"无关/克隆模型"最多能让目标模型上升多少名（关于 n、任务数 T、c 的精确极值）。
2. **最近文献**：2405.01719、2602.07593、VOTE'N'RANK、Colombo 等、Lanctot 等（见上）。
3. **为何是开的**：2602.07593 自己把 "add inferential guarantees" 与 "strategic behavior" 列为未来方向。
4. **拥挤度**：薄到中等（直接相关约 10 篇，Hardt 组与 LMU 的 Jansen/Rodemann 组活跃）。
5. **可行性与一周成果**：纯组合 + 枚举。第一周：小 n、T 下克隆操纵的精确极值表与一般上界猜想。
6. **主要风险**：策略版很可能是经典社会选择（克隆独立性、Borda 操纵）的直接推论——见 Gaps；"AI 相关性"主要在包装上。

#### 候选 C5：leaderboard 激励博弈在噪声评测下的均衡与排名保真度
1. **问题陈述**：在 Chen–Zhang–Hardt 模型里加入评测噪声（或允许混合策略）：刻画均衡的存在唯一性、均衡努力分布，以及"leaderboard 排名 = 潜在能力排名"的概率作为 Δ^tbt、噪声方差、奖励梯度的函数；求使该概率达到给定水平的最小 TbT 成本。
2. **最近文献**：2603.08371、Truong 等 2026、Liu–Garg–Borgs 2022（经由 2603.08371 的引用得知）。
3. **为何是开的**：原文定理是"不存在 PNE"，并把噪声评测、对竞争者的不确定性列为未解的简化假设。
4. **拥挤度**：很薄（直接 1–2 篇），但 Hardt 组自己很可能继续做。
5. **可行性与一周成果**：两个开发者 + 线性成本的混合均衡闭式解；n≤4 的数值均衡；零 LLM 调用。
6. **主要风险**：可能直接归约到已知的 all-pay contest with head starts（见 Gaps），则新意主要在"排名保真度"这一设计者目标上。

### Gaps
- Prediction-powered inference 与 LLM 法官的理论（如 arXiv:2601.05420、2605.06939）只看到检索摘要，没有核实其中是否留有明确的开放问题；本次未在 PPI 方向找到比 C2/C5 更锋利的缺口。
- 没有找到一篇专门给出"恢复完整排名所需题目数"的信息论下界的论文；2606.05169 的 minimax 声明来自单作者预印本，且日期字段异常，未核实证明。
- Kohli 论文相关工作中提到的 "Turkmen et al. (2026) 信息论错误下限"、以及 "Chen (2026) arXiv:2606.27288 的 co-failure ceiling" 都只是二手提及，原文未找到。
- **[记忆，未核实]** C4 的克隆操纵可能已被 Tideman 的 independence of clones 与 Borda 克隆操纵文献覆盖；C5 可能归约到 Siegel 的带 head start 的不对称竞赛理论。两者都需在开题前查证。
- Semantic Scholar API 返回 429，**未能取得任何引用数**；所有拥挤度估计都基于本次检索看到的论文数量，是推断而非计量。

---

## 3. LLM agent 之间的算法合谋与合作、agentic 市场与谈判：哪些均衡/学习动力学问题是开的且小？

### Takeaway
LLM 定价合谋与 agent 谈判在 2026 年以实验/benchmark 论文为主，母领域（算法合谋）已饱和；可做的小数学题主要有两处：Cao–Hu 的"共享同一个 AI 导致的超竞争定价"相变模型（只有 1 篇理论），以及 "Poisoned Apple" 现象（只有模拟、没有定理）。

### Cited Findings
- Cao, Hu, "Supracompetitive Pricing Under AI Monoculture"（arXiv:2601.01279，v1 2026-01-03，v3 2026-06-06，46 页，econ.TH）**[摘要]**：两个卖家接受同一个 AI 的定价建议；AI 有 propensity（倾向高价）与 output-fidelity 两个参数，propensity 通过周期性再训练更新。低于临界 output fidelity 时竞争定价是唯一稳定结果；高于它时双稳态；完美 fidelity 下从任意内点初值都走向完全协调；批量为 b 时不确定区域以 O(1/√b) 收缩；干预手段包括分散 AI 供应商、加噪声、降低对建议的遵从度。摘要页不含阈值公式。— [arXiv:2601.01279](https://arxiv.org/abs/2601.01279)
- Fish, Gonczarowski, Shorrer, "Algorithmic Collusion by Large Language Models"（arXiv:2404.00806，v5 2026-03）**[检索]**：LLM 定价 agent 在寡头实验中达到超竞争价格，提示词措辞的小改动会改变涨价幅度。— [arXiv:2404.00806](https://arxiv.org/html/2404.00806v5)
- 2026 年的实验性后续（均 **[检索]**）：异质性（耐心、数据访问）削弱合谋、更多 LLM 或混入 Q-learning 会瓦解合谋、但模型规模差距可稳定合谋（arXiv:2603.20281）；一篇 meta-game 研究称在不对称与有限期下合谋是否为理性稳定结果仍是开的（arXiv:2602.17203）；"Mitigating Emergent Collusion in LLM Pricing Agents"（arXiv:2609.13037）。— [arXiv:2603.20281](https://arxiv.org/abs/2603.20281)；[arXiv:2602.17203](https://arxiv.org/html/2602.17203v2)；[arXiv:2609.13037](https://arxiv.org/pdf/2609.13037)
- Shapira, Tennenholtz, Reichart, "The Poisoned Apple Effect: Strategic Manipulation of Mediated Markets via Technology Expansion of AI Agents"（arXiv:2601.11496，2026-01-16）**[全文]**：**没有任何定理**，全部基于 GLEE 数据集的线性回归收益估计与数值 Nash 均衡（Lemke–Howson）。meta-game：两位委托人从一组 LLM 中选代理人，监管者先选市场以最大化公平或效率。结果：在 5 万多个模拟 meta-game 中，新增一个模型常使双方收益反向移动，约三分之一的移动发生在新技术**在均衡中未被使用**时；若监管者不重新优化市场，约 40% 的情形监管指标恶化。— [arXiv:2601.11496](https://arxiv.org/html/2601.11496v1)
- Bergemann, Ghili, Hu, Li, Yang, "Training Language Models for Bilateral Trade with Private Information"（arXiv:2604.16472，2026-04）**[检索]**：以 Rubinstein 交替出价框架为基准训练开放权重的谈判 agent。— [arXiv:2604.16472](https://arxiv.org/html/2604.16472)
- 其他 2026 年谈判/市场工作（均 **[检索]**）："Anchored at Fifty-Fifty"（ICIS 2026，agent 即使均衡明显不对称也锚定在对半分）；AgenticPay benchmark（arXiv:2602.06008）；"Choose Your Agent"（arXiv:2602.12089）。— [ICIS 2026](https://aisel.aisnet.org/icis2026/econ/econ/18/)；[arXiv:2602.06008](https://www.arxiv.org/pdf/2602.06008)；[arXiv:2602.12089](https://arxiv.org/html/2602.12089v1)

### Inferences

#### 候选 C6：共享 AI 定价的临界保真度——推广到 N 个卖家、M 个供应商
1. **问题陈述**：把 Cao–Hu 的再训练动力系统从"2 卖家 + 1 个共享模型"推广到 N 个卖家、M 个 AI 供应商（市场份额向量 w）、遵从率 ρ。求临界 output fidelity φ\*(N, w, ρ) 的闭式；证明或反驳"φ\* 关于供应商集中度（如 HHI）单调"；给出使超竞争吸引域消失所需的最小供应商数；把 O(1/√b) 不确定区域的常数算出来。
2. **最近文献**：2601.01279（唯一的理论模型）、2404.00806、2603.20281、2602.17203。
3. **为何是开的**：只读到摘要，摘要仅陈述两卖家单模型情形，并把"分散供应商"作为定性干预提出，未给出定量阈值——**这一点需要读 46 页全文确认**。
4. **拥挤度**：算法合谋母领域是数百篇的饱和领域；但"共享基础模型 + 再训练反馈"这个机制目前只见到这 1 篇理论，属于饱和领域里的薄子问题。
5. **可行性与一周成果**：低维动力系统的不动点/分岔分析，CPU 即可。第一周：复现 2 卖家阈值；N 卖家对称情形的 φ\*(N) 闭式与数值分岔图。
6. **主要风险**：（i）全文可能已包含 N 卖家或多供应商扩展；（ii）作者仍在修订（v3 于 2026-06），容易撞车；（iii）结果是"某个具体模型的参数阈值"，一般性有限。

**附带的小题（未列为独立候选）**：给 Poisoned Apple 现象一个定理。本人的推断：对纯粹的 Nash 均衡而言，若新增策略在新均衡中未被使用，则新均衡本来就是旧博弈的均衡，所以"未使用却改变结果"只能通过（a）监管者重选市场，或（b）均衡选择发生；因此可以把它精确化为"设计者先动 + 场外选项"的刻画定理，并在随机 m×m 双矩阵博弈上精确计算发生概率。文献只有 2601.11496 一篇（纯模拟），可行性高；风险是它可能只是经典"策略性委托/承诺"文献的改写。

### Gaps
- Cao–Hu 全文未读，无法确认其模型方程、阈值公式与已做扩展。
- 没有找到证明"Q-learning 或 LLM 定价 agent 不会合谋"的 2026 年结果，也没有系统核查 Q-learning 合谋的收敛性理论（该方向文献量大，本次未展开）。
- 隐写合谋（2402.07510）的开放问题偏密码学/信息论，本次判断与团队工具链匹配度较低，未深入；这是判断而非文献结论。
- agent 谈判方向 2026 年的论文几乎都是实验或 benchmark；没有找到带明确开放猜想的"LLM 代理人议价均衡"理论论文。

---

## 4. 以 LLM agent 为参与者或机制本身的机制设计（token auction、generative social choice、AI 调解的审议）：哪些有薄文献与开放界？

### Takeaway
generative social choice 是本次调研中"文献最薄 + 定理最干净 + 缺口最明显"的方向之一：核心只有两篇（2023 与 2025），已有一批上下界但中间留着清楚的洞（Gen 查询规模在 n/8 与 n 之间的多项式/指数分界、VC 维版本的 k⁴ 是否紧、带成本版本上下界不匹配）。token auction 方向本次没有检索到 2025–2026 年的后续理论。

### Cited Findings
- Fish, Gölz, Parkes, Procaccia, Rusak, Shapira, Wüthrich, "Generative Social Choice"（arXiv:2309.01291，v1 2023-09-03，v3 2025-03-05）**[全文]**。公理 balanced justified representation (BJR)。查询模型：Disc(i,α) 返回 agent i 对陈述 α 的效用；t-Gen(S,r) 对 |S|≤t 返回使 S 中第 r 高效用最大的陈述。**Theorem 2**：用 n-Gen 与 Disc 查询，多项式时间满足 BJR。**Proposition 3**：只用 (n/k)(1−1/k)-Gen 与 Disc 查询，无论多少次都不能保证 BJR。**Proposition 4**：⌈n/k⌉-Gen 与 Disc 查询可满足 BJR，但需指数多次查询。**Theorem 5**：任意多次 Disc 查询加上少于 (2/k)·e^{n/(12k)} 次 (n/8)-Gen 查询不能保证 BJR（对 approval 效用与较弱的 JR 也成立）。**Theorem 6**：陈述空间 VC 维为 d 时，用 t ∈ O(k⁴(d+log(k/δ))) 的 t-Gen 查询，多项式时间以概率 ≥1−δ 满足 BJR。— [arXiv:2309.01291](https://arxiv.org/html/2309.01291v3)
- 同文没有列出理论开放问题清单；关于稳健性只说流程 "must yet be hardened against malicious participant input"；没有分析策略性参与者。— [arXiv:2309.01291](https://arxiv.org/html/2309.01291v3)
- Boehmer, Fish, Procaccia, "Generative Social Choice: The Next Generation"（arXiv:2505.22939，2025-05-28，ICML 2025）**[全文]**：陈述带成本、总预算 B、查询有误差（Disc 加性误差 β；Gen 有支持者误差 γ、效用误差 δ、成本误差 μ）。Theorem 3.2：满足 (2β+δ, 1/(γμ))-cBJR。Theorem 3.3（下界）：即使单位成本，也无法保证 (2β+δ−ε, 1)-cBJR。Theorem 3.4（下界）：无法保证 (p, (1/μ)·|W|/(|W|γ+1))-cBJR。Proposition 3.5：单位成本且 μ、γ 已知时达到 (2β+δ, B/(Bγ+1)−ε)，与下界匹配。— [arXiv:2505.22939](https://arxiv.org/html/2505.22939v1)
- 同文原话：Theorem 3.2 的保证 "does not precisely match the lower bound"；"In the special case where all statements have unit costs, we can close this gap"；未来方向包括 "how our approach extends from the cardinal preference setting considered here to the ordinal preference setting"、"additional, strong proportionality guarantees such as EJR+ up to any project"、"an intricate tradeoff between the strength of guarantees and the complexity of queries used"。文中**没有形式化的 query complexity 界**，也没有分析策略行为或 core。— [arXiv:2505.22939](https://arxiv.org/html/2505.22939v1)
- Dütting, Mirrokni, Paes Leme, Xu, Zuo, "Mechanism Design for Large Language Models"（arXiv:2310.10826，WWW 2024 最佳论文）**[检索]**：逐 token 拍卖；两条激励性质等价于分布聚合的单调性条件，从而可设计二价规则；对 KL 型估值给出具体聚合规则。— [arXiv:2310.10826](https://arxiv.org/abs/2310.10826v3)；[Google Research](https://research.google/blog/mechanism-design-for-large-language-models/)

### Inferences

#### 候选 C7（高推荐）：generative social choice 的 Gen 查询规模阈值与紧界
1. **问题陈述**：（i）**多项式/指数分界**：对一般效用，求最小的 t(n,k) 使得"多项式次 t-Gen + Disc 查询"能保证 BJR（或 JR）。已知：t<(n/k)(1−1/k) 不可能；t=⌈n/k⌉ 可行但需指数次；t=n/8 仍需 ≥(2/k)e^{n/(12k)} 次；t=n 多项式可行。于是 t=cn 时 c∈(1/8,1) 的分界常数 c\* 是多少？是否存在尖锐阈值？（ii）**结构化情形**：VC 维 d 下 t=O(k⁴(d+log(k/δ))) 对 k 的依赖是否紧，给出匹配的下界或改进到更低次幂。（iii）**带成本情形**：非单位成本下弥合 (2β+δ, 1/(γμ)) 与 Theorem 3.3/3.4 下界之间的缺口。
2. **最近文献**：2309.01291、2505.22939；相邻的 committee voting 公理（JR/EJR/EJR+）文献。
3. **为何是开的**：（i）（ii）是把原文各定理并排后直接可见的未闭合区间（原文未声称紧性）；（iii）原文明说上下界不精确匹配、只在单位成本下闭合。本次检索没有找到 2026 年的后续理论论文。
4. **拥挤度**：很薄——核心 2 篇，基本是 Procaccia 组一家在做；2025–2026 年约每年 1 篇。"LLM 审议/共识陈述"的应用论文较多，但带证明的少。
5. **可行性与一周成果**：纯组合与概率论证，零 LLM 调用。第一周：对小 n、k 用穷举/SAT 确定最少 Gen 查询数的精确值表，由此猜 c\*；把 Theorem 5 的对手论证推广到 t=cn 得到 c 依赖的下界；尝试把 k⁴ 降一次幂或给出 Ω(k·d) 型下界。证明规模适合 Lean。
6. **主要风险**：（i）本次所读是工具转述的定理陈述且全文后半被截断，需先对照原文确认各界的精确条件；（ii）原作者可能已有未公开的改进；（iii）"AI 相关性"依赖于接受 LLM-as-oracle 这一抽象。

### Gaps
- 没有找到 token auction（2310.10826）在 2025–2026 年的后续理论工作；只做了一次检索，**不能据此断言不存在**。
- 没有找到为 Habermas Machine 式共识陈述给出比例代表性保证的论文；同样只是一次检索的阴性结果。
- 2309.01291 与 2505.22939 的后半部分（附录、与其他 JR 公理的关系）未读到。
- "Theorem 2 用 k 次 Gen、至多 nk 次 Disc"是抓取工具根据算法结构的推断，不是原文陈述。

---

## 5. 递归训练 / model collapse / knowledge collapse / 同质化动力学：2026 年是否还有未解决的精确速率或阈值问题？

### Takeaway
model collapse 理论整体已经拥挤（仅本次检索就见到 2024–2026 年十余篇理论论文），"混入固定比例真实数据可避免坍缩"已是共识；但**"真实数据比例随代数衰减时到底行不行"在 2026 年的论文之间陈述相互矛盾**，这指向一个可以做成精确相图的子问题。经济学侧的 knowledge collapse（Acemoglu–Kong–Ozdaglar 2026）有阈值结论但属于建模型论文，开放处更多是"换假设"而非尖锐猜想。

### Cited Findings
- Wang, Niu, Li, "Can Generative Artificial Intelligence Survive Data Contamination? Theoretical Guarantees under Contaminated Recursive Training"（arXiv:2602.16065，v1 2026-02-17，v2 2026-06-26）**[摘要]**：在温和的、与模型无关的条件下模型收敛到真实分布；收敛速率是"模型自身速率"与"每轮真实数据比例"二者中较小的一个，形成数据受限与模型受限两种区间之间的转变。— [arXiv:2602.16065](https://arxiv.org/abs/2602.16065)
- Bhat, "How Recursive Training Collapses and What Can Be Done About It"（ICML 2026 workshop poster，Foundations of Deep Generative Models）**[摘要]**：均值漂移与方差收缩对信息损失贡献相等；方差需估计时退化速度约为已知方差情形的两倍；每代是最优有损压缩、任何估计量都不能更好；**逐渐衰减的真实数据混合比例长期必然失败**；在 Gaussian 模型且总真实数据暴露量相同的条件下，常数混合总是优于衰减方案。页面未给出正式定理陈述。— [ICML 2026](https://icml.cc/virtual/2026/70333)
- Bakshi, Chakraborty, "From Collapse to Improvement: Statistical Perspectives on the Evolutionary Dynamics of Iterative Training on Contaminated Sources"（arXiv:2602.10531，2026-02-11）**[摘要]**：next-token 语言模型；真实分布的混合权重与样本量的相互作用决定长期表现；**非平凡的真实分布权重——即使随时间衰减——是关键**；配合适当样本量可避免坍缩并在一定条件下恢复真实分布。— [arXiv:2602.10531](https://arxiv.org/abs/2602.10531)
- 检索摘要显示的其他结果（均 **[检索]**）：Fu 等 (ICLR 2025, arXiv:2502.18865) 称常数比例真实数据即可保证收敛；Xu 等 (arXiv:2505.13947) 称在温和条件下每步样本量递增是防止坍缩的必要条件；Gao 等 (arXiv:2404.05090) 给出混合时合成数据的最大可容忍量。— [arXiv:2502.18865](https://arxiv.org/abs/2502.18865v1)；[arXiv:2505.13947](https://arxiv.org/abs/2505.13947v2)；[arXiv:2404.05090](https://arxiv.org/pdf/2404.05090.pdf)
- Dey, Donoho, "Universality of the π²/6 Pathway in Avoiding Model Collapse"（arXiv:2410.22812，2024-10-30）**[检索]**：在数据累积（augment）情形，Gerstgrasser 等对线性回归得到的"超额风险至多为初始模型的 π²/6 倍"的界对一大类典型统计模型普适成立。Dohmatob 等（arXiv:2410.16713）研究累积与"固定算力"的中间情形 **[检索]**。本次检索没有找到比 π²/6 更精细的常数。— [arXiv:2410.22812](https://arxiv.org/pdf/2410.22812)；[arXiv:2410.16713](https://arxiv.org/html/2410.16713v4)
- 多模型生态（均 **[检索]**）：Vu, Reeves, Wenger, "What happens when generative AI models train recursively on each others' outputs?"（arXiv:2505.21677，ICLR 2026）理论推导互相训练的长期演化；Hodel, West, "Epistemic diversity across language models mitigates knowledge collapse"（arXiv:2512.15011）发现多样性缓解坍缩但只到某个最优水平；另有把互动 LLM 网络类比为互动 Gaussian mixture 的收敛保证（arXiv:2506.15690）。— [arXiv:2505.21677](https://arxiv.org/html/2505.21677v3)；[arXiv:2512.15011](https://arxiv.org/abs/2512.15011v2)；[arXiv:2506.15690](https://arxiv.org/pdf/2506.15690)
- Acemoglu, Kong, Ozdaglar, "AI, Human Cognition and Knowledge Collapse"（2026-02-20，NBER WP 34910）**[摘要：读了工作论文 PDF 的摘要与引言前两页]**：决策需要"社区层面的一般知识"与"个体情境知识"互补；人的努力同时产生私人信号与累积到公共知识存量的"薄"公共信号；agentic AI 的情境化建议替代人的努力。当人的努力足够有弹性且 agentic 建议超过一个准确度阈值时，经济可倾覆到一般知识最终消失的 knowledge-collapse 稳态；福利关于 agentic 准确度一般非单调；更强的一般知识聚合能力无歧义地提高福利与韧性。— [MIT Shaping Work PDF](https://shapingwork.mit.edu/wp-content/uploads/2026/03/Acemoglu-et-al-February-2026.pdf)；[NBER w34910](https://nber.org/papers/w34910)
- Peterson, "AI and the Problem of Knowledge Collapse"（arXiv:2404.03502）**[检索]**：默认设定下 AI 内容 20% 的折扣使公众信念偏离真相的程度是无折扣时的 2.3 倍（模拟结果）。— [arXiv:2404.03502](https://arxiv.org/abs/2404.03502v2)
- 对 Acemoglu 等模型的批评预印本 "Cognitive Commons in the Age of Generative Intelligence"（arXiv:2607.13272）**[检索]**：质疑固定知识分类、AI 不能生产一般知识、关键参数（努力弹性）未被测量等五点。— [arXiv:2607.13272](https://arxiv.org/pdf/2607.13272)

### Inferences

#### 候选 C8：衰减混合比例 × 样本增长的精确相图
1. **问题陈述**：第 t 代模型在 n_t 个样本上拟合，其中比例 α_t 来自真实分布、1−α_t 来自第 t−1 代模型（replace 设定）。在 Gaussian 均值-方差模型与有限字母表离散模型中，求关于 (α_t, n_t) 的**充要条件**使得（a）风险有界、（b）估计量一致；特别地对 α_t≍t^{−a}、n_t≍t^{b} 画出 (a,b) 平面上的相图并给出边界上的精确常数；并判定 Bhat 的"衰减必败"与 Bakshi–Chakraborty 的"衰减也可行"各自成立的区域。扩展：M 个互相喂数据的模型（混合矩阵 W）下的同类条件与"最优多样性"的闭式。
2. **最近文献**：2602.16065、Bhat (ICML 2026 workshop)、2602.10531、2502.18865、2505.13947、2410.22812、2505.21677、2512.15011。
3. **为何是开的**：两篇 2026 年论文的摘要对"衰减的真实数据比例"给出方向相反的表述（"eventually fails" 对 "even one that decays over time … is key"），至少说明条件尚未被统一成一张相图；本次未找到给出 (a,b) 精确边界的论文。**这是基于摘要的推断**——两文的全文条件可能已互相兼容。
4. **拥挤度**：**高**。model collapse 自 2023 年起是热点，理论论文 2025–2026 年仍在以每月数篇的速度出现（这是本次检索的印象，未做计量）。只有"精确相图/常数"这一子问题可能还薄。
5. **可行性与一周成果**：Gaussian 情形的方差递推是线性的，可解析；离散情形可精确模拟。第一周：Gaussian 模型下 (a,b) 相图的证明 + 数值验证；与两篇论文的条件逐条对照。零 LLM 调用。
6. **主要风险**：最大的风险是"已被做掉"——Bakshi–Chakraborty 或 Xu 等的全文里可能已有等价的充要条件；其次是 Gaussian 玩具模型的结论被认为增量。

**关于 knowledge collapse（未列为独立候选）**：Acemoglu–Kong–Ozdaglar 的阈值结论依赖于具体函数形式；可做的是"多主题/异质社区下倾覆阈值的比较静态"，但这更像经济学建模而非尖锐的定理缺口，且该文作者群体与批评者已在跟进。

### Gaps
- Bhat、Wang–Niu–Li、Bakshi–Chakraborty 三篇都只读了摘要；它们的精确假设（replace 还是 accumulate、样本量是否增长）未核实，C8 的"矛盾"判断因此是暂定的。
- Bhat 的论文只有 ICML workshop 页面与 OpenReview 链接，未找到 arXiv 版本。
- NBER 页面返回 403；Acemoglu 等的命题编号、阈值表达式和结论部分的开放问题未读到（只读了 PDF 前 4 页）。
- arXiv:2607.13272 的检索摘要把它描述为"2026 年 12 月的预印本"，与编号（2026 年 7 月）不符，日期未核实。
- 没有找到 π²/6 常数的后续改进或针对它的明确开放问题陈述（一次检索的阴性结果）。

---

## 6. 证明变便宜之后的 science of science：credit 分配、优先权竞赛、复用/引用激励、验证瓶颈——有没有薄而问题清晰的区域？

### Takeaway
"生成便宜、验证昂贵"的经济学模型在 **2026 年下半年**突然出现了一小批（至少 4–5 篇，多为单作者 econ 预印本），但它们都把"多少作者采用同一个 AI 的观点"或"credit 规则"当作外生；而经典的 Kleinberg–Oren 项目选择博弈假设各研究者成功相互独立。**把"相关的成功概率（同质 AI agent）"放进项目选择博弈、并比较 first-solve / 平分 / 复用加权等 credit 规则**，本次没有找到任何论文——这与本仓库 14 号方向直接衔接。

### Cited Findings
- Kuhle, "AI-Augmented Research: Free to Write, Costly to Read"（arXiv:2610.32355，2026-10-23，econ.GN）**[全文]**。模型：作者声誉 ρ∈[0,1]（论文正确的概率），写 n 篇成本 c_w·n²/2；读者对每篇选择忽略 / 信任 / 验证（成本 c_v=λκ，总注意力 A）。Proposition 1：c_v < VD/(V+D) 时，忽略 ρ<c_v/V，验证中间带，信任 ρ≥1−c_v/D。Proposition 2：均衡唯一；c_w→0 时两个阈值收敛到 ρ̄=D/(V+D)，论文数按 1/c_w 增长，被验证的论文数保持 A/κ，**被验证份额趋于零**。Proposition 4（captured consensus）：令 s̄=1−1/(2q)，AI 写作份额 s<s̄ 时多数摘要以概率 1 正确，s>s̄ 时只以 AI 的准确率 p 正确。Proposition 5：AI 审稿以概率 r 接受异见论文时阈值变为 s̄(r)=1−1/(q(1+r))。— [arXiv:2610.32355](https://arxiv.org/html/2610.32355)
- 同文的局限原话："The share of authors who adopt the AI's views is exogenous in our model."；"Independent work would thus need a reward that adopting the AI's views does not earn."；"We assume that the errors of careful papers are independent of each other and of the AI's error."— [arXiv:2610.32355](https://arxiv.org/html/2610.32355)
- Achim, "The Verification Bottleneck"（arXiv:2611.02265，2026-11-01，econ.TH）**[摘要]**：同行评审的一般均衡模型；产出昂贵时可以筛选研究质量，生产变便宜后弱研究者更易模仿；超过某个技术进步水平后，即使编辑最优决策，审稿能力与被验证的知识量也弱下降，筛选约束影子价格为正时严格下降；若质量可直接观测则同样的技术进步弱增加二者。— [arXiv:2611.02265](https://arxiv.org/abs/2611.02265)
- Fourie, "Messy Research, Certification and the Monetization of Science"（arXiv:2607.13844，2026-07-15，econ.GN，16 页）**[检索]**：稀缺性下移到认证环节；对可信认证的支付意愿上升；价格上升是暂时还是永久取决于验证能力相对投稿量的增长速度。RePEc 上同一编号显示另一标题 "The Value of Peer Review and the Reward to Reputation"，现行标题未确认。— [arXiv:2607.13844](https://arxiv.org/abs/2607.13844)；[IDEAS](https://ideas.repec.org/p/arx/papers/2607.13844.html)
- You, Cao, Gurevych, "Preventing the Collapse of Peer Review Requires Verification-First AI"（arXiv:2601.16909）**[检索]**：提出 "truth-coupling"（会议评分与底层真值的耦合程度）作为审稿工具的目标；立场论文。Ma（arXiv:2605.10425，2026-05）论证生成成本下降而验证成本未同步下降 **[检索]**。— [arXiv:2601.16909](https://arxiv.org/pdf/2601.16909)；[arXiv:2605.10425](https://arxiv.org/html/2605.10425v1)
- Kleinberg, Oren, "Mechanisms for (Mis)allocating Scientific Credit"（STOC 2011；Algorithmica 84, 2022）**[检索]**：研究者在重要性与难度不同的项目间选择并与同项目者竞争 credit；按重要性比例分配的自然规则下自利选择一般非社会最优，而适当的"错配"credit 能引导到最优。检索摘要称该博弈的 price of anarchy 至多为 2，且有后续工作称"抢先惩罚"变体把最坏情形 PoA 从 2 降到 1.5 以下。— [Kleinberg–Oren 条目](https://cris.iucc.ac.il/en/publications/mechanisms-for-misallocating-scientific-credit/)
- Gross, Bergstrom, "How competition propels scientific risk-taking"（arXiv:2509.06718，2025-09-08）**[全文]**：N 个研究者争 K<N 个等值奖项，各自选成功概率 p 的项目（越安全价值越低）。强制参与下不存在纯策略 Nash 均衡；存在无原子的对称混合均衡，支撑为区间 (a,1)；N、K 同比增大时收敛到 p=K/N。作者写道多人多奖下能力异质的结论 "formal mathematical confirmation awaits future work"。— [arXiv:2509.06718](https://arxiv.org/html/2509.06718v1)
- Fantl, "AI research agents crowd onto the same projects, and how to spread them out"（LessWrong 链接帖，2026-11-24）**[全文]**：随机两名 AI 研究 agent 选到同一项目的概率约 1/60，而 AI safety hackathon 上的人类约 1/530；同一实验室的 agent 更常撞题；共享的已有项目登记表把"有效项目数"提到约 3,700（100 个 agent 的群体），随机抽样法约 890。没有形式模型，未引用 Kleinberg–Oren；重复判定用的是 LLM 法官；未测量干预对项目质量的影响。— [LessWrong](https://lesswrong.com/posts/4TpjkdL5Fed3vBioC/ai-research-agents-crowd-onto-the-same-projects-and-how-to)
- 优先权溢价的实证（Journal of Political Economy 133(3)，结构生物学中的抢发竞赛）**[检索]**。— [JPE](https://www.journals.uchicago.edu/doi/10.1086/733398)

### Inferences

#### 候选 C9（高推荐）：相关成功概率下的项目选择博弈与 credit 规则
1. **问题陈述**：在 Kleinberg–Oren 项目博弈中，把"同一项目上各研究者独立成功"换成成功事件两两相关系数为 ρ（极端 ρ=1：共用同一个模型的 AI agent 要么都成、要么都不成）。对三种 credit 规则——first-solve（赢者通吃）、成功者平分、按后续复用加权——分别求：（i）纯策略均衡的存在性与 price of anarchy 作为 ρ 的函数（已知的参照点：检索摘要称独立情形 ρ=0 下 PoA 至多为 2；待检验的猜想是 PoA 随 ρ 单调变化，ρ→1 时的极限值待定）；（ii）使均衡达到社会最优所需的最小"credit 错配"量如何随 ρ 变化；（iii）加入容量为 A 的验证环节（借用 Kuhle 的 A/κ 约束）后，哪种规则最大化"被验证的正确结果数"。并与 Kuhle 的 captured-consensus 阈值 s̄=1−1/(2q) 对接：把 AI 采用份额 s 内生化，求使 s<s̄ 的最小独立工作奖励。
2. **最近文献**：Kleinberg–Oren 2011/2022；Gross–Bergstrom 2025；Kuhle 2026；Achim 2026；Fantl 2026；Fourie 2026。
3. **为何是开的**：Kuhle 明说 AI 采用份额在其模型中外生，并指出独立工作需要一种"采用 AI 观点得不到的奖励"但未设计；Fantl 的实证没有形式模型也未引用 credit 分配理论；本次用 "project selection game + correlated success + AI scientists + price of anarchy" 检索没有找到对应论文。
4. **拥挤度**：经典 credit 分配文献不大（十余篇量级）；"AI 生成研究的验证经济学"在 2026 年 7–11 月间出现至少 4 篇预印本，说明经济学界开始涌入，但都没碰"相关成功 + credit 规则比较"。窗口期估计 6–12 个月。
5. **可行性与一周成果**：小规模实例（≤6 个研究者、≤4 个项目）可精确枚举全部均衡。第一周：ρ=1 情形三种规则的 PoA 精确值与最坏实例 + 证明 + Lean；一般 ρ 的数值曲线与单调性猜想。可选的少量 LLM 调用（数百次）用于估计真实 agent 选题的相关性，为 ρ 定标——非必需。
6. **主要风险**：（i）ρ=1 的情形可能退化成平凡结论（全部分散即最优）；需要在"相关成功 + 难度异质"下才有内容；（ii）Kleinberg–Oren 的后续文献未系统排查，可能已有相关成功的变体；（iii）经济学侧进展快，可能被抢先。

### Gaps
- Kleinberg–Oren 原文与"抢先惩罚把 PoA 降到 1.5 以下"的后续论文本次都没有打开，PoA 数值来自检索摘要，作者与出处未核实。
- Achim (2611.02265) 只读了摘要；检索摘要称其提交日期为 2026-10-31，而摘要页显示 2026-11-01，差异未解。
- 没有找到 Bergemann–Bonatti 风格的"AI 生成研究的信息/数据市场"模型，也没有找到专门建模"引用 vs 复用奖励在证明成本下降后的比较"的 2025–2026 年论文——这既是 C9 的机会，也可能只是检索不充分。
- "Managing Verification Debt"（arXiv:2611.29434）与 "AI Agent Swarms as Researchers"（arXiv:2609.35719）只见于检索摘要，看起来是框架/综述性质，未核实是否含数学模型。 — 参见 [arXiv:2611.29434](https://arxiv.org/pdf/2611.29434)；[arXiv:2609.35719](https://arxiv.org/pdf/2609.35719)

---

## 7. 策略性实验选择 / 信息价值 / 不对称损失下的主动测试；可识别性（拟合同样曲线却预测相反干预）作为形式化问题

### Takeaway
这是七个问题里检索结果最稀的一个：没有找到把"拟合同样曲线、预测相反干预"作为针对 AI agent 的形式化定理来研究的论文；最接近的是 2026 年的"评测可识别性"类工作（投票不可识别、对齐的行为不可验证）与一个识别驱动的实验 agent。本节**不提出独立候选**，相关的可做内容已并入 C2（无标签不可识别 → 需要多少审计标签）。

### Cited Findings
- "LLM-IDEA: Identifiability-Driven Experimental Agent for Autonomous Discovery of Mechanistic World Models"（arXiv:2610.11253，2026-10-08）**[检索]**：agent 对当前模型做 sensitivity-rank 检查并指出被混淆的参数方向，给出三分判定（继续搜索 / 在同类实验中换一个 / 换实验类别）；ODEBench 上 62 个含自由常数的系统中有 60 个在第 0 轮即可识别。检索摘要称作者把自己的方法与"按信息价值选下一个实验"的贝叶斯路线对比，强调区别在于**证明某一类实验中没有任何实验能帮上忙**。— [arXiv:2610.11253](https://arxiv.org/pdf/2610.11253)
- "Alignment Verifiability in Large Language Models: Normative Indistinguishability under Behavioral Evaluation"（arXiv:2602.05656，2026-02）**[检索]**：论证在有限评测下，观察到的行为合规不能唯一识别潜在的对齐属性。— [arXiv:2602.05656](https://arxiv.org/abs/2602.05656v2)
- "Beyond Local Accuracy: A Protocol-Level Identifiability Audit for Controlled LLM Reasoning Evaluation"（arXiv:2608.13326）**[检索]**，仅知标题。— [arXiv:2608.13326](https://arxiv.org/pdf/2608.13326)
- 评测中的观测等价已有一个带定理的实例：2612.11523 的 Theorem 1（同一投票表对应共同正确率 0.6 与 0.9 两个世界）。— [arXiv:2612.11523](https://arxiv.org/html/2612.11523)
- 2607.02104 报告偏差系数的 profile likelihood 平坦、数据量放大 26 倍无改善，并提出 paired rendering 设计来补足缺失的信息——这是"用设计打破不可识别"的一个具体实例。— [arXiv:2607.02104](https://arxiv.org/abs/2607.02104)

### Inferences
- 目前"可识别性"在 AI 评测文献里主要以**个案的不可识别构造**出现（投票表、偏差系数、对齐属性），缺少统一的"给定实验类，最少多少次/哪种实验可分离两个观测等价模型"的定量理论。这是一个真实的空白，但空白过大、没有现成的锚点论文，按团队"已有一些文献但偏薄"的筛选标准，它不如 C2 合适。
- 若团队想保留本仓库"一次性实验选择"与"模型不可辨识"两个种子方向，最自然的落点是 C2 的第（iii）问：把"无标签时 regret ≥ 常数"与"m 个审计标签后的最优 regret 率"连成一条曲线，这本身就是一个不对称损失下的主动测试/信息价值问题。
- 综合七个问题，本人的排序建议（推断）：**C2 ≈ C7 > C9 > C1 > C5 > C6 ≈ C8 > C3 ≈ C4**。排序依据：前四个都满足"有明确的原文开放陈述或可见的未闭合界 + 直接文献 ≤ 约 10 篇 + 第一周可用精确计算拿到可证伪的数值 + 证明规模适合 Lean"；C6、C8 的主要不确定性是"是否已被全文覆盖"；C3、C4 的主要问题是拥挤或与经典结果重合。

### Gaps
- 只做了一次针对性检索；"训练曲线相同但干预预测相反"的精确表述没有找到对应论文，**不能据此断言该方向无人研究**。
- LLM-IDEA 等三篇只见于检索摘要，未打开原文，无法确认其中是否有形式化的不可分离性定理。
- 没有检索 Bayesian 实验设计、策略性信息获取（经济学 information acquisition）与 AI agent 交叉的 econ.TH 文献；该交叉点的拥挤度未知。
- 全文通用的两条限制：（1）所有 [全文] 条目都经由小模型代读且被截断，定理编号、常数与引文在正式引用前须对照原文；（2）引用数未能获取，拥挤度均为基于检索的估计。
