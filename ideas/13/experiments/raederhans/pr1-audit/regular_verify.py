"""对"正则最优"证书做两种相互独立的复核（均为浮点探索，非证明）：
 A. 直接在消息坐标 (x,y)∈[1-p,1]^2 上取密网格（恰为可行域，含根边边界 x=1-p），检查边不等式；
 B. 穷举 ≤3 类型等分结构（度 1..10），检查全部满足 S - s*(deg-d) <= 1-f_reg，s=(c-f_reg)/d。"""
import numpy as np, subprocess, re
# 先编译：gcc -O2 -o enum_types enum_types.c -lm
from regular_exact import cstar
def checkA(p, d, n=4001):
    c, fr = cstar(p, d); r = 1-p; target = 2*(c-fr)/d
    worst = -np.inf
    for xs in (np.linspace(r, 1, n), r+(1-r)*np.linspace(0, 1, n)**3, 1-(1-r)*np.linspace(0, 1, n)**3):
        x, y = np.meshgrid(xs, xs, indexing="ij")
        f = x*(y-r)/p; g = y*(x-r)/p
        with np.errstate(all="ignore"):
            J1 = np.where((f > 0) & (f < c), (c-f)*np.log(x)/np.log(f), 0.0)
            J2 = np.where((g > 0) & (g < c), (c-g)*np.log(y)/np.log(g), 0.0)
        worst = max(worst, np.nanmax(J1+J2)-target)
    return c, fr, worst
def checkB(p, d):
    c, fr = cstar(p, d); s = (c-fr)/d
    bound = (1-fr)-s*(d-4)                # enum 的目标是 S - s*(deg-4)
    hits = []
    for k in (1, 2, 3):
        out = subprocess.run(["./enum_types", str(k), "10", "%.15g" % s, "%.15g" % (bound-1e-7), "%.15g" % p], capture_output=True, text=True).stdout
        hits += [ln for ln in out.splitlines()]
    top = max(float(h.split()[0]) for h in hits) if hits else float("nan")
    degs = sorted({h.split()[2] for h in hits})
    return bound, top, len(hits), degs
for p, d in ((0.5, 5), (0.5, 6), (0.52, 4), (0.55, 4), (0.6, 4), (0.7, 3), (0.8, 3), (0.45, 5)):
    c, fr, w = checkA(p, d); b, top, nh, degs = checkB(p, d)
    print(f"p={p} d={d}: A 最大超出 {w:+.2e} | B 界={b:.10f} 枚举最大={top:.10f} 超界 {top-b:+.1e}，达界结构 {nh} 个，其平均度 {degs}")
