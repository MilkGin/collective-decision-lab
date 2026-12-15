"""沿开边率 p 比较平均度 4 的两类结构：4-正则树 与 (3,6) 交替树；找出交叉点。"""
from mpmath import mp, mpf, findroot
from tree_value import tau, k36, reg4
mp.dps = 30
def diff(p):
    p = mpf(p)
    return tau(*k36, p=p, iters=200000)[0]-tau(*reg4, p=p, iters=200000)[0]
print(" p     S_reg4        S_36         差(36-正则)")
for p in ["0.34","0.36","0.40","0.45","0.50","0.55","0.60","0.65","0.70","0.80","0.90"]:
    a = tau(*reg4, p=mpf(p), iters=200000)[0]; b = tau(*k36, p=mpf(p), iters=200000)[0]
    print(p, mp.nstr(a, 10), mp.nstr(b, 10), mp.nstr(b-a, 4))
# 二分找交叉点
lo, hi = mpf("0.50"), mpf("0.55")
if diff(lo)*diff(hi) < 0:
    for _ in range(40):
        mid = (lo+hi)/2
        if diff(lo)*diff(mid) <= 0: hi = mid
        else: lo = mid
    print("交叉点 p* ≈", mp.nstr(lo, 10))
