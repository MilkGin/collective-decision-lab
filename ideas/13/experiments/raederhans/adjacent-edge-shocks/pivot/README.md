# 原模型的第二次反转，18 点证书与两个显式区间

[中文讨论稿](Pivot-zh.pdf) · [排版源文件](Pivot-zh.tex) · [实验总览](../README.md) · [交点问题](../CROSSINGS.md) · [研究记录](../REPORT.md)

**后续进展。** [打平点的导数证明](../tie/README.md)已给出 $n\ge10^{24}$ 的明确门槛。以下保留本阶段的结论和复算方式。

2026-12-22　探索性研究，待独立复核。每对相邻边各受一次独立冲击，静默概率同为 $p$。$A$ 从完全图去掉两条分开的边，$B$ 去掉两条共端点的边，$R$ 是全端连通概率。本轮仅讨论原模型。

**18 点有且仅有两个简单交点。** 按 $p$ 从小到大，严格更优者依次为 $A,B,A$。两根分别落在 $(0.15328593,0.15328594)$ 和 $(0.83869224,0.83869225)$。合并前作，9 至 18 点已逐阶证明。

**从 19 点起，右半区的全规模唯一性仍未解决。** 第一根之后至少反转一次，所有后续根都在下表给出的开区间内。令 $c=np^{2n-4}$，则 $(1-1/n)c$ 等于完整宿主上的期望幸存度。

| 规模 | 可能的交点范围 | 左端的依据 |
|---|---|---|
| $19\le n\le99$ | $n^{-9/(5n)}<p<(10/n)^{1/(2n-4)}$ | [前作的整数部分和](../uniform/LEFT.md) |
| $100\le n<10^4$ | $n^{-2/n}<p<(10/n)^{1/(2n-4)}$ | [前作的树权比较](../uniform/LEFT.md) |
| $10^4\le n<10^7$ | $0.5<c<10$ | [两点重新分配邻点](SWAP.md)与[例外图](EXCEPTIONS.md) |
| $n\ge10^7$ | $1.1<c<10$ | [广度优先搜索计数](BFS.md) |

从 $p=1/2$ 至相应左端，$B$ 严格占优。右端及以上直至 $p<1$，$A$ 严格占优，沿用[原右界](../uniform/TAIL.md)。新左界使大规模下的剩余区间在 $-n\log p$ 坐标上的长度有固定上界。两档结论都不依赖先前的[渐近论证](../CONNECTIVITY.md)。

## 证明中的三处关键

1. **度数方差从哪里来。** 固定两点以外的图，把只接在其中一点的邻点重新分配。条件于连通时能精确数出被排除的分配。再控制余边全部失效的概率比，得到[式 (5)](SWAP.md)的条件方差下界。它给出相邻缺边的优势。在混合差中，两条缺边若同时影响同一条边，需要按符号另算。
2. **如何越过 $c=1$。** 给每个点预抽首次被广度优先搜索发现的时间，得到连通图权重和的上下界。将树外边与余边失效的影响计入后，提高了连通图平均度的下界。另得[整个剩余区间的条件集中估计](DEGREE.md)，适用于 $n\ge10^7$、$1.1\le c\le10$ 的完整宿主。它控制的是平均度，尚未给出交点导数的符号。
3. **如何核查 18 点。** [整系数证书](ORIENT.md)在 $x=(1-p)/p$ 上的非零系数三段从 8、308、1678 次开始。直接计数八项冲击的断连方案可以对照首个系数。按[关键冲击数](../uniform/SLOPE.md)归一化后的差在 $5/7\le p<1$ 严格递减，这项复核与判根共用同一组系数。

## 复算

在本目录内运行，使用 Python 3.12 标准库，保留断言。无需重建 18 点即可复查判根及解析证明中的有理数不等式。

~~~bash
python -I -B verify.py
python -I -B bounds.py
python -I -B breadth.py
python -I -B audit.py
~~~

- [verify.py](verify.py) 从 [f18.json](f18.json) 提取冲击次数计数，核对每个系数、两个根的夹区间、最少冲击数和归一化导数的变号位置。
- [bounds.py](bounds.py)、[breadth.py](breadth.py) 按公式核对常数、级数和端点。对规模的单调性、概率耦合和交换计数见正文。
- [audit.py](audit.py) 穷举 4 至 6 点的 27,470 张连通标号图，核对两点重分配及搜索计数，另验 4、5 点共 544 个带标记的余图和各层数位容量。小图检查不代替一般证明。

从头计算使用 C++20、OpenMP 和 GMP。下例使用能够编译本机指令的 g++，不定义 NDEBUG。此次四线程重建 17 点约 5 分 26 秒，18 点约 24 分 20 秒，18 点进程观测到约 11 GiB 的常驻内存。速度和内存随机器及并发情况变化。

~~~bash
out=$(mktemp -d)
g++ -std=c++20 -O3 -march=native -mprefer-vector-width=512 -Wall -Wextra -fopenmp fast.cpp -lgmpxx -lgmp -o "$out/fast"
for n in 8 12 17 18; do
    OMP_NUM_THREADS=4 OMP_WAIT_POLICY=passive MALLOC_ARENA_MAX=6 "$out/fast" "$n" > "$out/f$n.json"
    python -I -B verify.py "$n" "$out/f$n.json"
done
cmp f18.json "$out/f18.json"
~~~

非 x86 平台可省去两项机器相关的向量选项。若要与[较早的分拆实现](../reversals/partition.cpp)逐字节比较，在上面的临时目录中另行编译该实现。以下用 4 至 13 点作快速检查。14 至 16 点也可用同一方式，生成先前程序的对照文件需要更长时间。

~~~bash
g++ -std=c++20 -O3 -Wall -Wextra -fopenmp -fsanitize=undefined -fno-sanitize-recover fast.cpp -lgmpxx -lgmp -o "$out/checked"
g++ -std=c++20 -O3 -Wall -Wextra -fopenmp ../reversals/partition.cpp -lgmpxx -lgmp -o "$out/old"
for n in $(seq 4 13); do
    OMP_NUM_THREADS=1 "$out/checked" "$n" > "$out/c$n.json"
    OMP_NUM_THREADS=1 "$out/old" "$n" > "$out/b$n.json"
    cmp "$out/c$n.json" "$out/b$n.json"
done
~~~

中文稿用 XeLaTeX、Noto Serif CJK SC、Noto Sans CJK SC 和 DejaVu Sans Mono 排版。

~~~bash
for pass in 1 2; do
    xelatex -no-shell-escape -interaction=nonstopmode -halt-on-error -output-directory="$out" Pivot-zh.tex
done
~~~
