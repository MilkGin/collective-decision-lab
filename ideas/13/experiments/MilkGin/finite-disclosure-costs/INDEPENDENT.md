# [13] 独立实现复核：不依赖 verify.py 的精确重算

本文件是在 `REPORT.md` 与 `EXTENSION.md` 结果之后追加的**独立复核**（追加计划）。目的：把前一阶段"复用 `study/theory13/verify.py` 的复跑一致"升级为不共享实现代码的独立复算。

## 复核范围（预先固定）

- 主网格中 **n≤8 的全部参数行**：n=5..8，r=1..3 且 `2r+1<n`，p∈{3/10,1/2,4/5}，ε∈{0,1/100,3/100,1/10}，三族 path/cycle/comb，共 288 行。
- 大尺寸抽查 2 行：`path n=14 r=1 p=4/5 ε=0` 与 `ε=3/100`（对应 `AGENTS.md` 举例）。
- 合计 290 行；逐行与 `costs.csv` 比对 `summaries`、`curves`、`worst_messages`、`worst_bits`。

## 独立实现约定

`independent.py` **不 import `study/theory13` 任何模块**，全部从定义重写：

1. **摘要**：path/cycle 用带边界/循环的长度 `2r+1` 窗口词（与反向词取字典序小者）的频数直方图；comb 用真实树上的半径 r 诱导根邻域同构类（递归编码，对全部 2n 个节点取直方图）。两者都输出 `tuple(sorted(codes))`。
2. **覆盖向量**：path/comb 用树上消息传递递推（精确 `Fraction`）；cycle 用 2^n 个开边状态枚举（n≤8），按概率精确加权。
3. **不相容图与色数**：同一摘要类内，两曲线 `max_t |F_t−F'_t| > 2ε` 连边；用自写的 DSATUR 回溯求精确色数；`worst_messages` 为各类色数最大值，`worst_bits = ceil(log2 worst_messages)`。

## 成功判据

290 行的 `summaries`、`curves`、`worst_messages`、`worst_bits` 全部与 `costs.csv` 一致，0 不符；输出 `independent_check.csv` 记录逐行结果与 `match` 列。

## 停手

任何一行不一致：停止，先报告差异，不继续。若大尺寸抽查（n=14）运行超过 10 分钟：只保留 n≤8 的 288 行并记录。
