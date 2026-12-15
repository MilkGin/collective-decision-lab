# 13　论文披露多少信息，才足够做相同的决策？

[方向索引](../../README.md) · [初始设计](design.md) · [复算说明](../../docs/reproduction.md)

**状态**　优先起草理论论文。已给出候选证明、小图穷举和跨图检验，尚待外部审查证明与新颖性。

## 研究问题

拓扑已知，只有数据持有者知道种子位置。双方已有带种子标记、隐去节点身份的局部邻域频数。持有者先发一条定长消息，决策者随后才知道传播期限和成本。为了让批准或拒绝方案的收益损失始终不超过 $\varepsilon$，还需发送多少位？若唯一的期限与成本事先已知，直接发送一位最佳行动即可。

## 已有证据

**理论模型**　各边以相同的固定概率 $0<p<1$ 独立开通一次，激活每步前进一跳。批准收益为预期覆盖率减成本，拒绝收益为零。若两个共用同一摘要的布局在某一期限的覆盖率相差超过 $2\varepsilon$，取两者中点为成本，任何确定性规则共用一条消息都会在一端超限。

在环、路径和每个脊柱节点挂一片无种子叶的梳状树上，固定观察半径与开边率。以 $n$ 表示环长或脊柱长，最坏摘要下的最少附加位数在零损失时为 $\Theta(\sqrt n)$，允许固定正损失时有与规模无关的上界。容差为 $n^{-\beta}$ 且 $\beta>0$ 固定时为 $\Theta((\log n)^2)$。936 组小规模参数支持计算核验。

| 扩展检验 | 发现与适用范围 |
|---|---|
| 60 张随机树，243,600 个三种子布局 | 追加对照中，开边率固定为 0.5，只问第 2 步时两族均无超限类。改问第 4 步，超限类中的布局占比在均匀树和偏好连接树上平均为 62.23% 和 20.89%。这里的超限指一跳摘要无法保证损失至多 1 个覆盖百分点。 |
| 四张公开图，84,549 个三种子布局 | 开边率 0.5、第 2 步，按种子标记、节点度数及相邻种子数分层的摘要在三图上存在反例，四图的超限布局占比均不足 5%。仅使用公开拓扑，未观测实地传播。 |
| 初始意见模型 O.R.E. | 冻结三个邻居计数及其系数，在 48 张新图中有 44 张的排序增益为正。按绝对成本决定是否行动时收益不稳定。此处测量终局意见差的变化，与传播覆盖率含义不同。 |

## 13A 与 13B 的扩展草稿

[树上的披露位数](../../study/diffusion13/README.md) · [英文稿](../../study/diffusion13/paper/Diffusion-Tree-Bounds.pdf) · [中文导读](../../study/diffusion13/notes/Problem-13-Guide.pdf)

13A 允许至多 $k$ 片叶成为种子。13B 在最大度受限的树和环秩有界的图上研究所需附加位数。新稿给出候选匹配界与固定误差下的首项，属于探索性推导，尚待独立复审。上方既有结果仍采用原来的播种限制。

[反例与复核记录](../../study/diffusion13/audit/README.md) · [临界容差与任意列恢复补充稿](../../study/diffusion13/audit/supplement.pdf)。补充稿考察环秩随规模增长时的临界通信量，并逐项检查梳状树的双版本读数。三组反例针对放宽假设或简化读数的做法。

[第二轮研究与复算](../../study/diffusion13/frontiers/README.md) · [20 页英文稿](../../study/diffusion13/frontiers/frontiers.pdf)。13A 给出极高精度下各叶片预算的首项与较低精度下统一的二阶展开。13B 研究容差与环秩共同变化，给出第一位披露所需环秩的极限系数刻画。最优常数尚未求出。详见稿件定理 1、3、4、7、9 和第 19 页的证据范围。

[第三轮研究与复算](../../study/diffusion13/limits/README.md) · [42 页英文稿](../../study/diffusion13/limits/limits.pdf) · [机器检查范围](../../study/diffusion13/limits/formal/README.md)。13B 在 $p=1/2,r=1$ 下得到树上最大同摘要覆盖差的两项展开，首项临界点迫使通信需要双对数阶环秩。固定密度为一的最优根覆盖率区间宽度小于 0.0002。13A 给出中间精度的匹配式，并研究概率的算术性质何时改变通信成本。仍待人工复核。

**第四轮**　[中文审阅指南](../../study/diffusion13/extrema/README.md) · [网络可靠性与最大分量](../../study/diffusion13/extrema/Networks.pdf) · [传播期限与第一位披露](../../study/diffusion13/extrema/Thresholds.pdf) · [Lean 证明](../../study/diffusion13/extrema/lean/README.md)。第一篇证明正超额边预算下的三个极值相等，排除有限带根最优图及渐近双类型最优方案，将 $M_{1/2}(1)$ 逼近到宽度小于 $1/50000$ 的区间。第二篇给出树上随期限变化的统一公式，将一般图的第一位临界系数收紧至 $3\le C(0)<4.977368023$。两个精确常数仍开放。

## 网络极值与团队复核

[研究汇总](experiments/raederhans/kernel-frontier/README.md) · [三页中文盘点](experiments/raederhans/kernel-frontier/Problem13-ReviewMap.pdf) · [下一步与讨论问题](experiments/raederhans/kernel-frontier/NEXT.md) · [复算入口](experiments/raederhans/kernel-frontier/REPRODUCE.md)

从 13B 的固定边预算问题继续研究最优连接方式。建议先读[泊松核相图与稳定性主稿](experiments/raederhans/kernel-frontier/OptimalKernels.pdf)，再分别复核[给定行和的优化](experiments/raederhans/kernel-frontier/PrescribedRows.pdf)与[带根网络对偶](experiments/raederhans/kernel-frontier/NetworkDuality.pdf)。三篇均为待复核证明稿。

[正则窗口与四正则旧稿](experiments/raederhans/optimal-wiring/REPORT.md)和[第二轮审查](experiments/raederhans/pr1-audit/ROUND2.md)保留原版本。复算四正则证书时使用[修订版核验说明](experiments/raederhans/kernel-frontier/degree4/dual.md)。旧审查未覆盖上述三篇新增稿件。

## 下一项检验

理论同事优先检查相同局部摘要下的整数布局构造与二阶项，并与已有度量熵结果逐项对照。计算同事补充有限规模的精确位数，分别计算摘要已知和从头发送的成本。四张公开图上，仅发送分层摘要所需的位数已等于从头支持所有概率、期限和成本查询的最少位数，因此现阶段不主张整体节省通信。

## 代码与材料

在仓库根目录运行 `python lab.py run 13` 只复算最初 27 人与 999 人案例的成本扫描。完整研究按下列入口复核。

- [研究总览与复现命令](../../study/README.md) · [主证明与验证](../../study/theory13/README.md) · [文献边界](../../study/review13/README.md) · [二阶候选结果](../../study/review13/second_order.md)
- [随机树穷举](../../study/decision13/README.md) · [公开网络](../../study/field13/README.md) · [意见模型外推](../../study/ore13/README.md) · [早期选题与对照](../../screening/report.md)
