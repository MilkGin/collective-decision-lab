"""对每个整数度 d，二分简单收费证书生效的最小 p（记 p0(d)），并列出 p=1/2 处的结论。"""
import numpy as np
from regular_exact import excess, regpoint
def ok(p, d, n=1501):
    c, fr, (ex, fm, gm) = excess(p, d, n=n)
    return ex <= 1e-11 and c < 1
for d in (3, 4, 5, 6, 7, 8):
    lo = 1/(d-1)+0.02; hi = 0.95
    if ok(lo, d): print(f"d={d}: 证书在 p={lo:.4f}（临界点 1/(d-1)+0.02）已生效"); p0 = lo
    else:
        for _ in range(22):
            mid = (lo+hi)/2
            if ok(mid, d): hi = mid
            else: lo = mid
        p0 = hi; print(f"d={d}: p0(d) ≈ {p0:.5f}  （临界开边率 1/(d-1) = {1/(d-1):.4f}）")
    if p0 <= 0.5:
        z, fr = regpoint(0.5, d); c, fr, (ex, fm, gm) = excess(0.5, d, n=3001)
        print(f"      p=1/2: M_(1/2)({d/2-1}) = 1 - z^{d} = {1-fr:.12f}，证书超出量 {ex:+.1e}，支撑线斜率(每单位 rho) = {2*(c-fr)/d:.9f}")
