# Lean 4 证明范围

[英文稿](../Thresholds.pdf) · [证明中的图论步骤](../tree.tex) · [有理数证书与变量说明](../kernel/README.md)

固定 Lean 4.8.0 和 mathlib v4.8.0。安装 elan 和 Git 后，从仓库根目录运行以下命令。首次下载项目依赖和 mathlib 缓存需要网络。Windows 可将最后一行的 `python` 换成 `py -3`。

~~~sh
cd study/diffusion13/extrema/lean
lake update
lake exe cache get
lake env python -B verify.py
~~~

[verify.py](verify.py) 在临时目录中从头编译六个模块，再用 `#print axioms` 审核下表中 12 个结论的传递依赖。拒绝编译警告、错误、占位证明和标准集合以外的公理。本轮实跑直接使用已配置好相同版本 mathlib 缓存的 Lean 环境，未把外部依赖或编译产物收入仓库。正常结果中每个定理只依赖 `propext`、`Classical.choice` 和 `Quot.sound`。离线 Python 测试不隐式安装或调用 Lean。

| 文件 | 复核定理 | 作用 |
|---|---|---|
| [Corners.lean](Corners.lean) | corner, margin | 任意自然数度数的零一顶点和非退化时的 $1/8$ 余量 |
| [Interpolation.lean](Interpolation.lean) | transfer | 对任意长度的实数列表归纳，推广到每项都在 $[0,1]$ 的子树消息 |
| [Parent.lean](Parent.lean) | seedReserve, penalty_attained, rootMargin | 种子预留额、旧权重上确界与第一层对数不等式 |
| [PathCorner.lean](PathCorner.lean) | newPenalty, pathCorner | 新增 $1/4$ 修正对惩罚上界的影响，以及路径非种子处的全部零一顶点 |
| [Deficit.lean](Deficit.lean) | compression, secondTerm | 从明确的有限不等式消去根的失效指数、剩余量和终端计数 |
| [Deadline.lean](Deadline.lean) | distanceCost, uniformBound | 把距离项和期限截断加入末端解析估计，得到显式的单侧有界误差 |

**读证明时应从最后一个定理的前提出发。** 论文里的 $D$ 在这里取总缺口 $\mathcal D$，$q$ 是加性误差，$a,c$ 是固定正数。假设 $L\ge\ln N/2$、$X,R\ge0$，并需先给出

$$
L\le(\ln 2)(3R/4+335S),\qquad
X+R/(8192\exp(2X\ln 2))\le S,
$$

$$
KL+S+aN e^{-L}+d/2+cN2^{-d}\mathbf1_{d<t}\le D+q.
$$

满足这些输入后才得到含 $\min(t,\log_2 N)/2$ 的下界。整棵树的分解、消息与真实概率的对应、直方图配对、沿路径的求和、上界构造和一般图的环秩部分均没有端到端形式化。路径顶点与一般局部插值分开验证，二者在带指定子边时的组合仍由论文解释。

**负对照**　在一份临时副本中，仅把 `Corners.lean` 的 `margin` 结论从 $1/8$ 修改为 $1/7$。原证明被 Lean 拒绝。实际取 $c=2,a=0,b=1,z=0$ 就能得到恰为 $1/8$ 的余量。仓库保留正确版本。
