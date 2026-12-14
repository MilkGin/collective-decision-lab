# 随包摘录的证据边界

## 12　已发表图线与替代规则

原始模型见 [Giardini & Vilone (2021)](https://www.jasss.org/24/1/4.html)。本包使用独立实现的历史模拟表，非原作者代码或人类实验。replication.csv 中 paper_intercept、paper_slope 是文章报告值，intercept、slope 为模拟拟合。第 12 题只使用 Fig5 与 Fig6 六行各两个系数，reply 为听者是否也可在当次交谈中回复。不回话是根据拟合筛出的候选，未由原作者确认。原始精度下最大误差 0.0064；以往摘要常四舍五入到 0.006。

email_alignment.csv 保留按节点抽样、邮件网络、机构广播 0.2 的汇总。aligned 指警觉型偏向连接多的节点，anti 相反。两者均值之差是干预对比。与同类聚集实验不同，不能混用。两表来自 JASSS/results/replication.csv 和 JASSS/results/alignment.csv。没有逐次表就不能据此计算配对显著性，整个候选搜索也不能再称为盲测。

## 13　相同类型连边数能否支持同一个决定

两张独立的环，每人左右各两位邻居。每对布局人数相同、各类型间边数相同、同配系数 0.5，广播 0.8，60 步。低敏感型 L、中性型 N、警觉型 H。D 是中性型减低敏感型的组间差相对普通随机放置的变化。比较的是同一规模内的布局。

- ring27.csv 来自 JASSS/matched_ring_pilot/results/estimates.csv 的 confirm 阶段 D 行。脚本使用 probe_11 与 probe_01。每类 9 人，同类各 12 条边，不同类每对 6 条。32 批各 512 次。可用 A、B 作为未出现明确分歧的对照。ring27_layouts.csv 另列候选标签。
- ring999.json 来自 JASSS/cd_matched_ring/candidate_212_recheck.json。使用 placement_effects 与 ci95_placement_effects，前高后低，数值在脚本中舍入到八位小数。每类 333 人，内部各 444 条边，异类每对 222 条。种子 82489401，8 批各 128 对。score 是搜索评分，另有扣减项，不作为 D。

这些布局都是筛出的例子，边际区间只描述各给定布局的模拟误差。四个 D 都为正。第 13 题的行动、代价和布局权重是本轮设计的效用演示，不能从存档反推真实政策收益。
