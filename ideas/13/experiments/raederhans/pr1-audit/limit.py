"""d→∞、p=λ/d 的极限：简单收费的边不等式化为
  Phi(f,g) = h(f)(1-g) + h(g)(1-f) <= 2(c-f_r)/λ,  h(f) = (c-f)_+/(-ln f),
其中 f_r = exp(-λ(1-f_r))（即 Erdős–Rényi 巨分量方程），c 由对角线驻点确定。
求证书生效的最小 λ（记 λ0），并与"从原点向巨分量曲线作切线"的切点 λ* 比较：2λ* exp(1/2-λ*) = 1。"""
import numpy as np
from mpmath import mp, mpf, findroot, exp, log
mp.dps = 30
def fr_of(lam):
    f = 0.0
    for _ in range(100000):
        fn = np.exp(-lam*(1-f))
        if abs(fn-f) < 1e-16: break
        f = fn
    return f
def cstar(lam):
    fr = fr_of(lam)
    psi = lambda f: (1-f)/(-np.log(f))
    h = 1e-6*fr
    return fr+psi(fr)/((psi(fr+h)-psi(fr-h))/(2*h)), fr
def excess(lam, n=4001):
    c, fr = cstar(lam); T = 2*(c-fr)/lam
    best = (-np.inf, 0, 0)
    for fs in (np.linspace(1e-9, 1-1e-9, n), np.geomspace(1e-12, 1, n, endpoint=False), np.linspace(fr*0.5, min(1-1e-9, fr*1.5), n)):
        with np.errstate(all="ignore"):
            h = np.where(fs < c, (c-fs)/(-np.log(fs)), 0.0)
        Phi = np.outer(h, 1-fs)+np.outer(1-fs, h)
        k = np.unravel_index(np.argmax(Phi), Phi.shape)
        if Phi[k]-T > best[0]: best = (Phi[k]-T, fs[k[0]], fs[k[1]])
    return c, fr, best
lam_star = findroot(lambda l: 2*l*exp(mpf(1)/2-l)-1, 1.75)
print("切点 λ* =", mp.nstr(lam_star, 12))
for lam in (1.5, 1.7, 1.7564, 1.8, 1.85, 1.9, 2.0, 2.5, 3.0):
    c, fr, (ex, fm, gm) = excess(lam)
    print(f"λ={lam}: c={c:.6f} f_r={fr:.6f} 超出 {ex:+.3e} at ({fm:.4g},{gm:.4g})")
lo, hi = 1.5, 2.5
for _ in range(40):
    mid = (lo+hi)/2
    c, fr, (ex, fm, gm) = excess(mid, n=2001)
    if ex <= 1e-12 and c < 1: hi = mid
    else: lo = mid
print("极限证书阈值 λ0 ≈ %.6f" % hi)
c, fr, (ex, fm, gm) = excess(lo-1e-3)
print("略低于 λ0 时的竞争点:", fm, gm, "c=", c, "f_r=", fr)
