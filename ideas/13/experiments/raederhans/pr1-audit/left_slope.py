"""猜想：p 高于门槛时，d-正则点处预算曲线的左导数（按平均度计）恰为孤立 (d-1) 度缺陷的斜率
   L* = z^{d-1}(1-z)(1+(d-1)w)，w = q/(1-(d-1)q)，q = p z^{d-2}；右导数为 U = z^d(1-z)(1+(d+1)w)（PR 3 已证）。
检验（浮点穷举，非证明）：窗口 [d-1/2, d) 内所有 ≤3 类型结构到正则点的弦斜率都不低于 L*。
先编译：gcc -O2 -o enum_types enum_types.c -lm"""
import subprocess, sys
from regular_exact import regpoint
from defect import slope
def closed(p, d, e):                     # e=-1 给 L*，e=+1 给 U
    z, F = regpoint(p, d); q = p*z**(d-2); w = q/(1-(d-1)*q)
    return z**(d-1)*(1-z)*(1+(d-1)*w) if e < 0 else F*(1-z)*(1+(d+1)*w)
if __name__ == "__main__":
    for p, d, dmax in ((0.5, 5, 8), (0.5, 6, 8), (0.6, 4, 7), (0.8, 3, 6)):
        z, F = regpoint(p, d); L = closed(p, d, -1); U = closed(p, d, 1)
        assert abs(L-slope(p, d, -1)) < 1e-13 and abs(U-slope(p, d, 1)) < 1e-13      # 闭式与缺陷求和一致
        env = dict(LINES=f"{1-F-L*d!r},{L!r}", DLO=str(d-0.5), DHI=str(d-1e-4), DMINV="1")
        out = []
        for k in (2, 3):
            r = subprocess.run(["./enum_types", str(k), str(dmax), "0", "-1", str(p)], env=env, capture_output=True, text=True)
            rows = [l.split() for l in r.stdout.splitlines()]
            best = min(((1-F-float(t[1][2:]))/(d-float(t[2][4:])), float(t[2][4:])) for t in rows)
            out.append(f"k={k} 最小弦斜率 {best[0]:.8f}（均度 {best[1]:.4f}）")
        print(f"p={p} d={d}: U={U:.8f}  L*={L:.8f} | " + "；".join(out))
