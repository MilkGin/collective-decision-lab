# PLAN.md — 卡 A1：无标签选评委的精确 minimax regret（冻结计划）

> 本文件在运行任何求解代码、得到任何数值结果之前写定（见文件修改时间）。
> 以下定义、变体、判据与停止条件冻结；之后不得为迎合结果而修改。

## 0. 任务与硬约束（来自 DOUBAO_TASK.md / AUDIT.md）

- 纯本地 CPU 数学计算，不调用外部模型/API。
- 所有最终结论用精确有理数（`fractions.Fraction` / 整数）；浮点只用于探索，绝不进入结论或证书。
- 每条最终结论配可独立检查的证书：
  - 上界：显式规则（对可观测 $p$ 给出动作分布，形式为有理系数的分片常数判定表）+ 每个分片的有理对偶乘子；验证器只用有理数算术逐项核验。
  - 下界：显式有限对手分布（world + 有理权重）或显式对偶乘子；验证器只用有理数算术逐项核验。
- `verify_cert.py` 只依赖 `fractions.Fraction`，不 import 求解器，不 import `solve.py`。
- 先复现原文 Theorem 2 见证，再攻全局值；算不动就写清卡点，不编数值。
- 严格区分「两世界子博弈值」与「整个 world 类的全局值」；后者必须同时有全局上界与全局下界。
- 不把 query-adaptive / weighted aggregator 混入结论。

## 1. 冻结的定义

### 1.1 基本对象

- $K$ 个二元评委，$Y\in\{0,1\}$，投票 $V=(V_1,\dots,V_K)\in\{0,1\}^K$。
- 投票状态 $v=v_1\cdots v_K$ 按字典序编号 $i=0,\dots,2^K-1$（$i=\sum_{j=1}^K v_j 2^{K-j}$）：
  $K=3$ 时为 `000,001,010,011,100,101,110,111`，第一位是评委 1。记 $N=2^K$。
- 一个 world 是联合分布 $P(Y,V)$，编码为
  $u_v := P(Y=1,V=v)\ge 0$，$w_v := P(Y=0,V=v)\ge 0$，$p_v := u_v+w_v$。
- **可观测信息**：完整联合投票分布 $p=(p_v)_{v}$（$p$ 是 $u+w$，不含 $Y$）。
- 记 $x_v:=u_v$（给定 $p$ 时 $x$ 是 $Y=1$ 的质量）。

### 1.2 动作、准确率、regret

- 动作集合 $\mathcal A_K=\{\mathrm{MAJ},J_1,\dots,J_K\}$，共 $K+1$ 个动作；动作排序固定为
  `MAJ, J_1, ..., J_K`（与审计清单 `(MAJ, A, B, C)` 一致）。
- 记 $s_a(v)\in[0,1]$ 为动作 $a$ 在票型 $v$ 输出 1 的概率：
  - $s_{J_i}(v)=v_i$；
  - $s_{\mathrm{MAJ}}(v)=1$ 若 $\sum_j v_j>K/2$，$=0$ 若 $<$，$=1/2$ 若 $=$（偶数 $K$ 平票公平硬币）。
- 动作准确率：
  $$\mathrm{acc}_a(P)=\sum_v\big[u_v s_a(v)+w_v(1-s_a(v))\big].$$
- regret：$\;R_a(P)=\max_{b\in\mathcal A_K}\mathrm{acc}_b(P)-\mathrm{acc}_a(P)$。
- **确定性无标签规则** $f$：由可观测 $p$ 到单个动作 $f(p)\in\mathcal A_K$。
  最坏 regret $=\sup_{P\in\mathcal W}P$ 上 $R_{f(p(P))}(P)$。
- **随机化无标签规则** $q$：由可观测 $p$ 到动作分布 $q(p)\in\Delta(\mathcal A_K)$。
  最坏 regret $=\sup_{P\in\mathcal W}\sum_a q_a(p(P))R_a(P)$。
- 值：对规则类取下确界（inf）。随机化规则的可行集包含确定性规则，故随机化值 $\le$ 确定性值。

### 1.3 World 类（冻结，不得事后改）

- 平衡先验：$\sum_v u_v = 1/2$（等价 $P(Y=1)=1/2$）。
- 评委 $i$ 的边际准确率：$\mathrm{Acc}_i(P):=\sum_v[u_v v_i+w_v(1-v_i)]=P(V_i=Y)$。
- **主 world 类**（记 $\mathcal W_K$）：
  $$u,w\ge 0,\quad \sum_v(u_v+w_v)=1,\quad \sum_v u_v=\tfrac12,\quad \mathrm{Acc}_i(P)\ge \tfrac35\ \ (\forall i=1,\dots,K).$$
  （1/2 与 3/5 均为精确有理数，3/5=0.6。）
- **无下限变体**（记 $\mathcal W_K^{0}$）：只保留 $u,w\ge0$、$\sum(u+w)=1$、$\sum u=1/2$，去掉 $\mathrm{Acc}_i\ge3/5$。
- **两世界子博弈**（记 $\mathcal T$）：只含原文 Theorem 2 见证的两个 world $W_1,W_2$（共享同一 $p$）。
  它只是 $\mathcal W_3$ 的子集，其值只称「子博弈值」，不得冒充 $\mathcal W_3$ 全局值。

### 1.4 有限维约化（将给出证明/核验）

记 $S_{a}=s_a\in\mathbb R^N$，$\alpha_a=\mathbf 1-S_a$，$\gamma_a=2S_a-\mathbf 1$。则
$\mathrm{acc}_a(p,x)=\alpha_a\cdot p+\gamma_a\cdot x$，且 $\alpha_{J_i,v}=1-v_i,\ \gamma_{J_i,v}=2v_i-1$；
$\alpha_{\mathrm{MAJ},v}=1-s_{\mathrm{MAJ}}(v),\ \gamma_{\mathrm{MAJ},v}=2s_{\mathrm{MAJ}}(v)-1$。

固定 $p$，可行条件集
$X_K(p)=\{x\in\mathbb R^N: 0\le x_v\le p_v,\ \sum_v x_v=1/2,\ \mathrm{acc}_i(p,x)\ge3/5\ \forall i\}$
（对 $\mathcal W_K^0$ 去掉最后 $K$ 条）。记 $\mathcal P_K=\{p: X_K(p)\neq\emptyset\}$。

- 逐点随机化值：$V_K(p)=\min_{q\in\Delta(\mathcal A_K)}\max_{x\in X_K(p)}\max_{b}(\mathrm{acc}_b-q\cdot\mathrm{acc})$。
  全局随机化值 $V^{\mathrm{rand}}_K=\sup_{p\in\mathcal P_K}V_K(p)$（规则可在每个 $p$ 独立选 $q$）。
- 逐点确定性值：$D_K(p)=\min_{a\in\mathcal A_K}\max_{x\in X_K(p)}\max_b(\mathrm{acc}_b-\mathrm{acc}_a)$。
  全局确定性值 $V^{\mathrm{det}}_K=\sup_{p\in\mathcal P_K}D_K(p)$。
- 对手分布等价形式（用于下界证书）：对 $\mathcal W_K$ 上有限支撑分布 $\nu$，
  $$L(\nu)=\mathbb E_\nu[\max_b \mathrm{acc}_b]-\mathbb E_\nu\big[\max_a\mathbb E_\nu[\mathrm{acc}_a\mid p]\big]\le V^{\mathrm{rand}}_K,$$
  且 $\sup_\nu L(\nu)=V^{\mathrm{rand}}_K$（有限博弈 minimax；$p$ 条件于规则可观测信息）。
- 对偶等价形式：对固定 $p$ 的 LP 取对偶，$V_K(p)$ 等于其 LP 最优值（用于上界分片证书）。

### 1.5 要回答的问题（按优先级）

1. **Theorem 2 sanity check**：用精确有理数复现见证：$p=(21,11,3,10,4,5,3,3)/60$，
   $W_1$ 的 $u=(5,4,0,10,1,4,3,3)/60$，$W_2$ 的 $u=(1,10,3,4,3,3,3,3)/60$；
   核对先验、边际准确率下限、准确率向量、regret 向量、两世界子博弈随机化值 $1/20$（$q=(1/2,0,0,1/2)$）与确定性值 $1/10$。
2. **K=3 全局值**（$\mathcal W_3$）：确定性最坏 regret 精确值；随机化最坏 regret 精确值；各配证书。
3. **无下限变体** $\mathcal W_3^0$：同 2。
4. **一般 K**：$K=2,3,4,5$ 求同样精确值或严格上下界；总结一般 $K$ 的公式/猜想（猜想必须标注为猜想）。
5. **加 $m$ 个审计标签**（第二优先，可标「未做」）：先写清模型再算，做不完明确写未做。

### 1.6 审计标签模型（任务 3；先冻结再决定做不做）

若执行，采用下列最简模型，并在 REPORT 中注明「探索性/未完成」直到有完整证书：
- 规则在精确观测 $p$ 之外，另见 $m$ 个 i.i.d. 样本 $(Y^t,V^t)\overset{\text{iid}}{\sim}P$（全部 $K$ 个评委投票与真值都可见，不做评委选择/自适应查询）。
- 规则是 $(p,\text{样本})\mapsto\Delta(\mathcal A_K)$ 的可测函数；
- 风险取 $\inf_{\text{rule}}\sup_{P\in\mathcal W_K}\mathbb E[\text{regret}]$（期望对样本抽样与规则内部随机化）。
- 变体（只作探索、不得混入主结论）：允许按样本自适应选评委查询。

## 2. 证书与判据

### 2.1 文件与格式

`certificates.json`（全部有理数写成 `"a/b"` 字符串或整数，禁止浮点）包含：
- `witness`：Theorem 2 见证向量与逐项核对结果（由 verifier 重算，不信任存的值）。
- 每个 (K, 变体 floor∈{on,off}, 规则类型 det/rand, 全局) 条目：
  - `lower`：若为对手分布证书，给出 `worlds` 列表（每个 world 的 $u,w$ 有理向量）与 `weights`（有理权重），以及声称值 `value`；
    若为确定性下界，给出共享同一 $p$ 的 world 列表（权重不必相同；验证器检查对每个动作 $a$ 存在某 world 使 $R_a\ge$ 声称值）。
  - `upper`：决策表（decision list）形式的分片常数规则：
    `branches = [{"conditions": [[c_1..c_N, d], ...], "action_probs": [q_0..q_K]}, ...]`；
    分支按顺序判定：先满足者生效；最后一条 `conditions=[]` 兜底。每个条件 $(c\cdot p\le d)$ 的 $c,d$ 为有理数。
    每个分支附 `dual`：对该分支区域（world 变量 $z=(u,w)$ 上的多面体）与每个 $b\in\mathcal A_K$ 的有理乘子证书，证明
    $\max_{z\in\mathcal W_K\cap\text{分支}}[\mathrm{acc}_b(z)-\sum_a q_a\mathrm{acc}_a(z)]\le$ 声称上界。
  - `value`, `global`(bool), `exact`(bool), `status`。
- 约束（线性）统一以 world 变量 $z=(u_0,\dots,u_{N-1},w_0,\dots,w_{N-1})$ 表述：
  - $u_v\ge0$：记为 $-u_v\le0$；$w_v\ge0$：$-w_v\le0$；
  - $\sum u_v\le1/2$ 与 $-\sum u_v\le-1/2$（等式拆两不等式）；$\sum w_v\le1/2$ 与 $-\sum w_v\le-1/2$；
  - 下限（若 floor=on）：$\mathrm{Acc}_i(z)\ge3/5\iff -\mathrm{Acc}_i(z)\le-3/5$；
  - 分支条件：$c\cdot p\le d$，$p_v=u_v+w_v$。

### 2.2 上界证书（LP 对偶，弱对偶即可核验）

对一个分支区域，令约束为 $G_j z\le g_j$（$j=1,\dots,J$，$G_j\in\mathbb Q^{2N}$，$g_j\in\mathbb Q$），目标为
$\max_z (h\cdot z + h_0)$（其中 $h\cdot z+h_0=\mathrm{acc}_b-\sum_a q_a\mathrm{acc}_a$）。
证书为乘子 $\mu_j\ge0$。验证器检查：
1. 对每个坐标 $k$：$h_k=\sum_j \mu_j G_{j,k}$（或按 $h-\sum\mu_j G_j=0$ 的符号约定）；
2. $\sum_j \mu_j g_j+h_0\le U$。
则对任意可行 $z$：$h\cdot z+h_0\le \sum\mu_j(G_j z)+h_0=\sum\mu_j G_j z+h_0\le\sum\mu_j g_j+h_0\le U$。全为有理数算术。

### 2.3 下界证书

- 随机化：有限列表 $(z^{(j)},\lambda_j)$，验证：
  (a) 每个 $z^{(j)}\in\mathcal W_K$（非负、和为 1、先验 1/2、floor）；$\lambda_j\ge0$，$\sum\lambda_j=1$；
  (b) 按 $p^{(j)}=u^{(j)}+w^{(j)}$ 分组，$L=\sum_j\lambda_j\max_b\mathrm{acc}_b(z^{(j)})-\sum_{p}\Lambda_p\max_a\sum_{j:p^{(j)}=p}\lambda_j\mathrm{acc}_a(z^{(j)})/\Lambda_p$（$\Lambda_p=\sum_{j:p^{(j)}=p}\lambda_j$）；
  (c) $L$ 等于声称值（精确有理数），且 $L\le U$。
- 确定性：有限列表 $\{z^{(j)}\}$（同一 $p$ 或任意）与声称值 $L$，验证每个 $z^{(j)}\in\mathcal W_K$ 且 $\forall a\in\mathcal A_K,\ \exists j: R_a(z^{(j)})\ge L$。

### 2.4 完成判据

- 一个条目称「精确」当且仅当存在通过验证的下界证书 $L$ 与上界证书 $U$ 且 $L=U$。
- 只有下界或只有上界：报告为严格界 $[L,U]$，标注未闭合。
- 所有结论必须由 `verify_cert.py` 在只读 `certificates.json` 下 PASS；`solve.py` 能从零复算生成同一 `certificates.json`（或其规范化内容）。
- `results.csv` 至少含列：`K,variant,floor,rule_type,scope,lower,upper,exact,status,note`。

## 3. 停止条件

- 按优先级推进：Theorem 2 见证 → K=3 主类 → K=3 无下限变体 → K=2/4/5 → 一般 K 猜想 → 审计标签。
- 对每个目标：先尝试求精确值（L=U 且有双侧证书）；若在合理努力内闭合不了，则交付带证书的严格上下界 $[L,U]$ 并明确写「未闭合」，不编造、不把猜想写成定理。
- 若某子任务无法完成（如审计标签），明确标「未做」，不写半成品数字进结论。
- 发现定义歧义或与原文冲突：停下并在 REPORT 记录卡点。

## 4. 变更记录

- （无；本计划冻结。）
> （注：部分内容由豆包 AI 生成）