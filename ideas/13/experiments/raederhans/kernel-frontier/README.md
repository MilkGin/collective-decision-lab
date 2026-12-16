# 第 13 题研究汇总与团队审阅入口

**建议先审一篇主稿，暂缓增加模型和扩大枚举。** 在边数预算相同的条件下，什么时候应把连接均匀分给所有节点？偏离最佳表现一点点，网络还可以有多不一样？我们把这两个问题放在同一篇稿件里，由两份方法稿分别处理不同约束。

[三页中文盘点](Problem13-ReviewMap.pdf) · [下一步与讨论问题](NEXT.md) · [本轮交付与证据](REPORT.md) · [复算指引](REPRODUCE.md) · [文献核查](priority.md)

## 审阅顺序

| 研究稿 | 先读什么 | 哪些问题还没解决 |
|---|---|---|
| [OptimalKernels.pdf](OptimalKernels.pdf) · 20 页 · [源码](papers/OptimalKernels.tex) | 定理 1、3、4 的完整相图和稳定性。定理 5、6 的扰动界及有限图极限可另行核查 | 密度上限生效后的全部最优结构，定量结论的文献优先权 |
| [PrescribedRows.pdf](PrescribedRows.pdf) · 18 页 · [源码](papers/PrescribedRows.tex) | 先辨认固定有限类型与允许同度子类的区别，再看命题 7 和定理 9、10 | 固定类型边界的一般极值，2026 年猜想对支撑面的确切含义 |
| [NetworkDuality.pdf](NetworkDuality.pdf) · 13 页 · [源码](papers/NetworkDuality.tex) | 引理 1、定理 2 补全覆盖树归约，定理 3 与命题 4 讨论局部优化和对偶误差 | 有限网络是否达到上确界，指定正则树精确最优的判定 |

这三份均为探索性证明稿。归档和合并方便团队协作，不代表已经通过人类同行评审。主稿不依赖四正则的计算机辅助证书。

## 研究沿革

- [13A 与 13B 的披露原题](../../../README.md)和[前四轮研究](../../../../../study/diffusion13/README.md)研究决策需要披露多少额外信息。[第四轮网络问题](../../../../../study/diffusion13/extrema/README.md)由 13B 引出。
- [Claude 的复核和方向评估](../pr1-audit/ROUND2.md)第十一节对应 [PR #3 的旧稿](../optimal-wiring/REPORT.md)，时间上早于上述三份稿件的团队交接。它的审查范围不包含这批新增证明。
- [本轮详细研究判断](Problem13-Next.md)保留对旧稿审查的回应。[当前讨论提纲](NEXT.md)进一步对照第十一节的新排序。如有时间安排差异，以当前讨论提纲为准。
- [四正则新版验证器](degree4/dual.py)修复旧版反向测试与中心接触核验的缺口。复核这部分请使用本目录的 [复算入口](degree4/reproduce.py)、[篡改测试](degree4/mutate4.py)和[解析说明](degree4/dual.md)。旧稿与旧程序保留作版本对照。

建议反馈时注明文件、定理或页码、争议假设、最小例子或相关文献，以及受影响的下游结论。
