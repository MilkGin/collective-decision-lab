"""把 PR 的对偶收费代入七类型结构，分解上下界之间 2e-5 的差距落在哪些边/点上。"""
import numpy as np
from tree_value import seven, tau
from upper_float import charge, q, c
w, n = seven
S, deg, z = tau(w, n)
z = {k: float(v) for k, v in z.items()}
f = {i: float(np.prod([z[(k, i)]**cnt for k, cnt in n[i].items()])) for i in n}
d = {i: sum(n[i].values()) for i in n}
W = sum(w.values())
tot_edge = 0; tot_vert = 0
print("type deg  f        vertex_slack(修正项之和)")
for i in n:
    cs = sum(cnt*float(charge(np.array(f[i]), np.array(f[k]), d[i])) for k, cnt in n[i].items())
    sl = cs-(c-f[i]); tot_vert += w[i]*sl
    print(f"  {i}   {d[i]}  {f[i]:.6f}  {sl:+.3e}")
print("edge type  count  slack=q-(J+J')  加权贡献")
seen = set()
for i in n:
    for k, cnt in n[i].items():
        if (k, i) in seen: continue
        seen.add((i, k))
        cntE = w[i]*cnt/(2 if i == k else 1)
        J = float(charge(np.array(f[i]), np.array(f[k]), d[i]))+float(charge(np.array(f[k]), np.array(f[i]), d[k]))
        tot_edge += cntE*(q-J)
        print(f"  {i}-{k}  {cntE:5.0f}  {q-J:+.3e}  {cntE*(q-J)/W:+.3e}")
print("每点平均: 边松弛 %.3e  点松弛 %.3e  合计 %.3e ; 0.855038-S = %.3e" % (tot_edge/W, tot_vert/W, (tot_edge+tot_vert)/W, 0.855038-float(S)))
