# [13] 最优网络的相变、稳定性与两类约束下的对偶

[中文导读](README.md) · [团队讨论与下一步](NEXT.md) · [详细推导说明](Problem13-Next.md) · [复算步骤](REPRODUCE.md)

| 记录项 | 内容 |
|---|---|
| 方向与路径 | 13 / raederhans / kernel-frontier |
| 任务 | 按委托汇总第 13 题本轮成果，供团队选择下一步。探索性理论推导、反例及计算复核，未预注册，尚待独立外审 |
| 实验起点 | 主线 `10a4febae71ed4ba36f1929ba018a2268f3c3512`。三项前作合并后的集成基线为 `d4d54d2d1e5cb684b1c7c35730f629b7b47f6fce` |
| builds_on | [PR #1](https://github.com/raederhans/collective-decision-lab/pull/1) 的披露问题与覆盖树比较，[PR #2](https://github.com/raederhans/collective-decision-lab/pull/2) 的对数分摊及审查意见，[PR #3](https://github.com/raederhans/collective-decision-lab/pull/3) 的平均强度阈值和有限度证书 |
| 工具与分工 | Codex 主会话整合，多代理进行证明阅读、反例尝试和隔离复算。Python 3.12、SymPy 1.14、SciPy 1.17、C++17、XeLaTeX。Claude 的审查对应 a854f88，未覆盖三份新稿 |

## 假设、结果与可能的反证

**平均强度固定。** 在单位区间上的非负对称可积核中最大化均匀起点的泊松分枝过程生存率，预算只限制核积分。主稿相对 #3 的增量包括阈值以下全部最优结构、临界点的四阶损失、切范数扰动界及确定性简单图的联合极限。若存在第二个无序全局最优参数对，或无界行和下不能从损失恢复结构，相关分类或稳定性结论需要修订。切范数定理和联合极限可以分开审查。见 [主稿](OptimalKernels.pdf)。

**行和固定。** [行和稿](PrescribedRows.pdf)分别讨论预设有限类型与允许同度节点采用不同连接分布的情形。后者有极值逼近和最大化对偶。三个原始类型的拆分见证严格提高生存率约 3.47801e-15，依据是有理区间与原三类最优性证明。这个数值不代表典型增益。命题 7 依赖对支撑面的解读，没有宣称完整解决原作者的猜想。

**保留率固定。** [网络稿](NetworkDuality.pdf)补全了旧引理 2 的网络与覆盖树比较，给出带根边预算的局部优化、无间隙对偶和有限离散界。局部概率律达到最优，不保证某张有限网络达到上确界。四正则 [0.5087, 0.5115] 是充分区间，精确门槛仍未知。

## 可复算的证据与限制

在本目录执行下列命令。原研究包先在隔离副本重跑前五条命令，前三条各自的输出和后两条的合并输出与四份存档逐字节一致。第六条仅复算讨论提纲引用的受限结构。各命令的依赖及输出说明见 [REPRODUCE.md](REPRODUCE.md)。

```sh
python -B checks/crossing_check.py
python -B checks/refine_check.py
python -B checks/row_grid.py
python -B degree4/reproduce.py --all
python -B degree4/mutate4.py
python -B checks/block_check.py
```

- [符号恒等式与网格](checks/crossing-results.txt)支持穿越证明中的代数和若干测试点。数值网格不能代替解析全局证明。
- [拆分见证](checks/refine-results.txt)用有理区间判定差值正负。[有限线性规划](checks/grid-results.txt)只对有理数复核的外界作保证。128 档的近临界例子给出上界 0.128907，弱于手算的 0.02。
- [回归与篡改测试](checks/full-regression.txt)包含旧证书的 Python、SymPy、C++17 复算和四种源码篡改。旧版有一项反向测试没有调用真实验证器，修正细节见 [dual.md](degree4/dual.md)。证明从导数界到整片区域的步骤仍须人工核读。
- [单均匀块复算](checks/block-results.txt)只验证浮点驻点，未复现 Claude 的完整扫描。详见 [NEXT.md](NEXT.md)。
- 三份论文已编译并核对页数及交叉引用。计算证据未形式化验证整篇证明。此次没有重跑全部历史 Lean 构建、外部数据分析或重做文献优先权审查。

## 版本与交接

历史实验目录不改写。三份论文及其源文件、修正后的四正则程序与本轮证据均在本目录。原研究包中的 README 转为 [复算说明](REPRODUCE.md)，三页导读改用仓库链接。文献记录见 [priority.md](priority.md)，本目录文件摘要见 [SHA256SUMS](SHA256SUMS)。当前建议先审主稿、再决定是否试验跨模型推广，等团队讨论后确定负责人。
