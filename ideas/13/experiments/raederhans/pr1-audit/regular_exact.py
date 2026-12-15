"""正则最优猜想的精细数值检验（浮点，非证明）。
对给定 (p, d)：z = 1-p+p z^{d-1}，f_r = z^d。收费 J=(c-f)_+ a/F，其中 c 由对角线驻点条件精确确定：
  c = f_r + phi(f_r)/phi'(f_r),  phi(f) = ln z(f)/ln f,  z(f) = 对称边上的消息（f = z(z-r)/p, r=1-p）。
然后检查 E(f,g) = J(f,g)+J(g,f) - (c-f_r)/d 在整个可行域上是否 <= 0（全局粗网格 + 对称点邻域细网格 + 边界带）。"""
import numpy as np, sys

def zsym(f, p):                       # 对称边：f = z(z-r)/p
    r = 1-p; return (r+np.sqrt(r*r+4*p*f))/2
def xy(f, g, p):
    r = 1-p; dl = p*(f-g)/r
    x = ((r-dl)+np.sqrt((r-dl)**2+4*p*f))/2
    return x, x+dl
def regpoint(p, d):
    z = 1-p
    for _ in range(2000000):
        zn = 1-p+p*z**(d-1)
        if abs(zn-z) < 1e-17: break
        z = zn
    return z, z**d
def cstar(p, d):
    z, fr = regpoint(p, d)
    phi = lambda f: np.log(zsym(f, p))/np.log(f)
    h = 1e-6*fr
    dphi = (phi(fr+h)-phi(fr-h))/(2*h)
    return fr+phi(fr)/dphi, fr
def excess(p, d, n=3001):
    c, fr = cstar(p, d); r = 1-p; target = 2*(c-fr)/d
    def S(fs, gs):
        f, g = np.meshgrid(fs, gs, indexing="ij"); x, y = xy(f, g, p)
        ok = (x >= r-1e-13) & (x <= 1+1e-13) & (y >= r-1e-13) & (y <= 1+1e-13)
        with np.errstate(all="ignore"):
            v = np.maximum(c-f, 0)*np.log(x)/np.log(f)+np.maximum(c-g, 0)*np.log(y)/np.log(g)
        v = np.where(ok & np.isfinite(v), v, -np.inf)
        k = np.unravel_index(np.argmax(v), v.shape); return v[k]-target, f[k], g[k]
    best = max(S(np.linspace(1e-7, 1-1e-7, n), np.linspace(1e-7, 1-1e-7, n)),
               S(np.geomspace(1e-9, 1, n, endpoint=False), np.geomspace(1e-9, 1, n, endpoint=False)),
               S(np.linspace(fr*0.5, min(fr*1.5, 1-1e-9), n), np.linspace(fr*0.5, min(fr*1.5, 1-1e-9), n)))
    return c, fr, best
if __name__ == "__main__":
    for d in (3, 4, 5, 6):
        print(f"d={d} (rho={d/2-1}):  p      c*        f_reg       max超出量      最大点(f,g)")
        for p in [float(a) for a in sys.argv[1:]] or (0.505, 0.51, 0.515, 0.52, 0.53, 0.55, 0.6, 0.7, 0.8, 0.9, 0.95, 0.99):
            if p*(d-1) <= 1.02: continue
            c, fr, (ex, fm, gm) = excess(p, d)
            print(f"            {p:<6} {c:.6f}  {fr:.3e}  {ex:+.3e}   ({fm:.3e},{gm:.3e})  {'正则最优✓' if ex <= 1e-12 else '简单收费失败'}")
