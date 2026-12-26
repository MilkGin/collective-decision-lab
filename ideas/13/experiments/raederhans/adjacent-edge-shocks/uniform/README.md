# 原模型的第二次反转，17 点与任意规模的两端

> 后续的[十八点证书和常数区间](../pivot/README.md)把逐阶结论推进到 18 点，并改进了一万点起的左端界。以下保留本阶段的结论和复算范围。

[中文证明稿（17 页）](Uniform-zh.pdf) · [XeLaTeX 源文件](Uniform-zh.tex) · [返回实验总览](../README.md) · [交点问题](../CROSSINGS.md) · [工作记录](../REPORT.md)

2026-12-22　探索性研究，待外部复核。本轮只考虑每对相邻边各自独立、静默概率同为 $p$ 的原模型。$A$ 为完全图缺两条分开的边，$B$ 为完全图缺两条共端点的边。$R$ 是全部顶点仍连通的概率，$0<p<1$。

**17 点已经解决。** 右半区恰好反转一次。第二个交点是简单根，在 $(0.82714362,0.82714363)$。和[前一批证书](../reversals/BLOCKS.md)合并，9 至 17 点均恰有两个简单交点。

**18 点起还缺唯一性证明。** 对每个 $n\ge18$，第一根之后的所有交点均在
$$
 L_n<p<U_n,\qquad
 L_n=\begin{cases}
 n^{-9/(5n)},&18\le n\le99,\\
 n^{-2/n},&n\ge100,
 \end{cases}
 \qquad U_n=(10/n)^{1/(2n-4)}.
$$
在 $[1/2,L_n]$ 有 $R_B>R_A$，在 $[U_n,1)$ 有 $R_A>R_B$。故中间有奇数次反转，至少一次，仍可能有额外成对的反转或偶重根。原有的[充分大规模论证](../CROSSINGS.md)没有可衔接的显式门槛，本轮两个界均不需要那个结论。两端界对 17 点也成立。

| 内容 | 已证范围与方法 |
|---|---|
| [17 点根数](MARK.md) | 整数分拆递推，同时标记缺边。变换后的差多项式非零系数依次为正、负、正 |
| [左端界](LEFT.md) | 17 至 99 点验正加权部分和。100 点起按最大树度分组，在给定度数下平均缺边位置 |
| [缺边混合差](MIXED.md) | 把所有阶的影响吸收到真正的随机图期望中。对连通性，只留下两个或三个分量的事件 |
| [右端有限部分](CUTS.md) | 对 $10\le np^{2n-4}\le4\log n$，17 至 3500 点核对指定端点空割和孤点差 |
| [右端解析部分](TAIL.md) | 同一段从 3500 点起保留其余点连通的概率。更右侧衔接[上轮证明](../reversals/DENSE.md) |
| [打平点的斜率](SLOPE.md) | 求简单唯一根只需比较打平时两图的关键冲击数。另证小图的一种单峰性不能照搬到大规模全区间 |

## 复核清单

命令在本目录内执行。使用 Python 3.12 标准库、C++20、GMP、OpenMP 和编译器的 128 位整数扩展。保留断言，勿加 Python 的优化选项或 C++ 的 NDEBUG。先复算证书，不需要重建 17 点。

~~~bash
python -I -B roots.py
python -I -B slope.py
python -I -B audit.py
python -I -B sparse.py
python -I -B constants.py
out=$(mktemp -d)
g++ -std=c++20 -O3 -Wall -Wextra -fopenmp -fsanitize=undefined -fno-sanitize-recover compact.cpp -o "$out/compact"
OMP_NUM_THREADS=4 "$out/compact"
g++ -std=c++20 -O3 -Wall -Wextra -fopenmp -fsanitize=undefined -fno-sanitize-recover words.cpp -lgmpxx -lgmp -o "$out/words"
OMP_NUM_THREADS=4 "$out/words"
~~~

- [roots.py](roots.py) 直接重算两图的精确触发数系数，给出三段起点和两根的有理夹区间。[slope.py](slope.py) 复算 9 至 17 点的归一化差导数。
- [audit.py](audit.py) 枚举 4 至 35 点的标记选择，核对计数表。对 4 至 6 点的所有边单项式与两种标记位置，在 $p=1/2$ 共核对 67,712 次混合差。在同一规模直接枚举分量及 11,589 个带宿主的连通子图，核对关键冲击数。小图核对仅为自检。
- [sparse.py](sparse.py) 核对方差界和 100 至 499 点的大度数树上界，以及 500 点起的常数。[constants.py](constants.py) 核对大规模右端各式的数值界。两个程序不代替文中的概率与单调性论证。
- [compact.cpp](compact.cpp) 的最终输出应为 17 至 3500 点共 1,214,607 段。[words.cpp](words.cpp) 每个点数输出一行，末行为 99 点的 4,849 个正部分和。

如要从头生成 17 点，续用上面的临时目录。四线程首次生成用时约半小时，需数 GB 内存。用参数 9 至 12 可先作快速复核。13 至 16 点也可以从头生成后用同一判根脚本与存档比较，本轮未另跑这些规模的完整生成。

~~~bash
g++ -std=c++20 -O3 -Wall -Wextra -fopenmp marked.cpp -lgmpxx -lgmp -o "$out/marked"
for n in 9 10 11 12 17; do
    OMP_NUM_THREADS=4 MALLOC_ARENA_MAX=2 OMP_WAIT_POLICY=PASSIVE "$out/marked" "$n" > "$out/m$n.json"
done
python -I -B roots.py --dir "$out" 9 10 11 12 17
cmp m17.json "$out/m17.json"
~~~

[交点区间记录](MARK.md)列出首次运行和归档代码之间唯一可能影响索引的改动及核对结果。建议下一位复核者先按式 (2) 重建 17 点系数，然后复查左界的式 (3) 至 (7)、右界大规模的式 (3)、(8) 及混合差计数表。后续研究的首要目标是区间内打平点的斜率。


## 重排中文讨论稿

使用 XeLaTeX、Noto Serif CJK SC、Noto Sans CJK SC 与 DejaVu Sans Mono。源文件含完整正文。下列命令在临时目录写入 PDF，第二次排版生成页内链接。

~~~bash
out=$(mktemp -d)
for pass in 1 2
do
    xelatex -no-shell-escape -interaction=nonstopmode -halt-on-error -output-directory="$out" Uniform-zh.tex
done
~~~
