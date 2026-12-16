# Problem 13 | The bit complexity of diffusion curves on trees

2026 年 12 月 14 日，组内研究稿。这里是一次连续推导与反例搜索的记录，未进行多模型盲测，未通过独立数学评审，也没有在外部平台投稿或发布。没有添加作者署名。

[英文论文 PDF](paper/Diffusion-Tree-Bounds.pdf) · [LaTeX 源稿](paper/main.tex) · [三页中文导读](notes/Problem-13-Guide.pdf) · [复审清单](notes/Review.md) · [项目页](../../ideas/13/README.md)

**后续复核**　[审计与三个反例](audit/README.md) · [8 页英文补充稿](audit/supplement.pdf) · [精确计算结果](audit/certificate.json)。补充稿将定理 9 的临界容差分析扩展至增长的环秩，并把引理 13 的双差推广到任意列。原稿与复算数据保留不变。

**2026 年 12 月 15 日续稿**　[第二轮中文导读](frontiers/README.md) · [英文稿](frontiers/frontiers.pdf) · [精确检验](frontiers/certificate.json)。续稿处理双向读取、叶片预算的精确首项与统一二阶项、移动容差、第一位披露的变分门槛和正环秩密度。独立运行 `python -B study/diffusion13/frontiers/verify.py` 即可检查新证据。下文所列页码与命令仍对应首稿。

**第三轮**　[中文导读和证据范围](limits/README.md) · [42 页英文稿](limits/limits.pdf) · [精确计算](limits/certificate.json) · [形式化子结论](limits/formal/README.md)。新增树上最大覆盖差的二阶展开、临界点的环秩、正密度覆盖率界，以及梳状树中间精度的算术分界。先看英文稿第 2 页及定理 3、10、16、20、30。

**第四轮**　[中文审阅指南](extrema/README.md) · [网络可靠性与最大分量](extrema/Networks.pdf) · [传播期限与第一位披露](extrema/Thresholds.pdf) · [Lean 证明](extrema/lean/README.md)。第一篇证明正超额边预算下的三个极值相等，排除有限带根最优图及渐近双类型最优方案，将 $M_{1/2}(1)$ 逼近到宽度小于 $1/50000$ 的区间。第二篇给出树上随期限变化的统一公式，将一般图的第一位临界系数收紧至 $3\le C(0)<4.977368023$。两个精确常数仍开放。

## 建议阅读顺序

1. 在浏览器中打开 `notes/Guide-zh.html`。另附的三页中文 PDF 采用同一份正文。
2. 英文稿第 2 至 3 页定义模型、最坏情形和量词。第 10 至 11 页定理 9 给出固定误差的整数系数及分界点。第 13 至 17 页回答叶片预算问题，第 16 页的式 (27) 最值得逐项复核。
3. `notes/Review.md` 记录先行结果、英文文献对照、失败方案和建议核查的问题。`notes/github-queries.csv` 与 `notes/github-hits.csv` 是前一轮筛题时对 13 号的公开 GitHub 关键词检索样本。
4. 英文稿的完整可编辑源文件是 `paper/main.tex`，包括三幅 TikZ 图和文末文献。使用正常的 TeX Live 或 MiKTeX 环境，在 paper 目录连续运行两次 `pdflatex main.tex`，也可用 `latexmk -pdf main.tex`。PDF 页码以本次交付版本为准。

## 一次性复算

从仓库根目录运行 `python study/diffusion13/verify.py`，也可进入本文件所在目录运行以下命令。Python 3.10 及以上，无第三方库和网络依赖。Windows 可使用以下命令。

```powershell
py -3 verify.py
```

其他系统可使用 `python3 verify.py` 或 `python verify.py`。请保留 Python 断言，避免带 -O 的优化模式。验证脚本会复制四个程序到临时目录，重新生成全部七份结果，统一行尾后按字节比较。单独运行 code 下的脚本会重新写入本目录下的对应结果。复算在 CPython 3.12 测试通过。若跨 Python 版本出现抽样差异，先比较 upper.json 的 clipping 项，后述抽样使用了固定随机种子。

| 程序 | 输出 | 检查范围 |
| --- | --- | --- |
| check.py | checks.json、subcubic.csv、fans.csv、fixed_tolerance.csv | 小树全开边枚举对照，路径间隔，梳状树精确编码及反例，末期解码，三度树区块，共用边的高分支树，固定误差单组例子 |
| paired.py | paired.csv | 引理 13 对两版排列的期望新增数作差，使用精确分数逐对比较 |
| upper.py | upper.json | 检查局部修正量在删去无关脊柱种子、截短远距离之后保持不变，以及带一两条额外边的图上的简单路径计数 |
| leading.py | leading.csv | 定理 9 中首项系数临界点的整数运算和多组信号的有限证书 |

## 读数时的约定

- 英文稿的 N 统计完整图的节点。梳状树的 n 只数脊柱节点，N = 2n。下标从 1 开始的反例与 Python 内部从 0 开始的顶点编号不同。
- `checks.json` 中 147/256 与导读的 294/512 是同一个数。分数形式参与判定，浮点近似只用于展示。
- `subcubic.csv` 中 strict_eps_threshold 是该构造保证可区分的充分条件，必须严格小于它。它没有声称求到最优阈值。m = 4 的全部 65,536 个向量按区块逐个组合。完整直方图检查 76 个布局，完整连接树每档概率另抽查 14 个布局。
- `paired.csv` 中 pairs_checked 的单位是给定参数和概率下的一对不同排列数组。各组合会重复使用同一计算结果。min_shifted_difference 是未归一化期望新增数的双差绝对值的最小值。joined_checks 为零的行使用分区间精确求和。为缩小有限算例间距取 5，理论的通用间距条件见英文稿第 9 节。
- `upper.py` 的截短检查对脊柱长度 2 至 6 完全枚举，长度 11、25、57、100 各使用 128 个固定种子抽样布局。cycle_paths 完全枚举 6 个顶点以内、环秩为 1 或 2 的连通标号简单图。它检查组合计数，不模拟有圈图上的独立分支。
- `fixed_tolerance.csv` 和 `leading.csv` 报告由整数不等式保证的隐式树大小。没有在内存中建立巨型树。零位情形不需要下界构造，故相应项留空。前一表的 q 是候选距离数，中文稿和论文用 u，与主定理的环秩 q 无关。
- 本程序不求所有有限图的最优划分，不替代数学证明。对于实数 p 及无界参数，结论依靠英文稿的论证。
