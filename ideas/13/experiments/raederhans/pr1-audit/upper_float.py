"""按 density.tex 的文字定义独立实现两端收费之和，浮点密网格求最大值（非证明，用于找错）。
只从 PR 取系数表 ROWS（数据），不复用其任何计算函数。"""
import os, sys, numpy as np
# PR_EXTREMA 指向 PR 检出中的 study/diffusion13/extrema 目录（见 REPORT.md 的复算命令）
sys.path.insert(0, os.environ["PR_EXTREMA"])
from density_check import ROWS
R = np.array(ROWS, dtype=float)
KN = R[:, 0]/1e6; AV = R[:, 1:6]/1e9; BV = R[:, 6]/1e9
c = 0.8152; q = 0.335119
U = np.array([0.543, 0.554, 0.565, 0.576])

def x_of(f, g):
    D = 1+4*(f+g)+4*(f-g)**2
    return (1-2*(f-g)+np.sqrt(D))/4

def charge(f, g, d):
    """点 f 一侧的收费；d=np.inf 表示 1/d→0 极限。"""
    x = x_of(f, g); a = -np.log(x)
    with np.errstate(divide="ignore", invalid="ignore"):
        F = -np.log(f)
        out = np.where((f > 0) & (f < 1), np.maximum(c-f, 0)*a/F, 0.0)
        inside = (f > 0.04) & (f < 0.25)
        col = min(int(d), 7)-3 if np.isfinite(d) else 4
        A = np.interp(f, KN, AV[:, col]); inv = 0.0 if not np.isfinite(d) else 1.0/d
        J = (c-f)*inv + A*(a-F*inv)
        if d == 3:
            B = np.interp(f, KN, BV); mu = np.where(g <= 0.095, 0.576, 0.543)
            Z = np.min(np.abs(F[..., None]/3-U), axis=-1)
            J = J + B*(np.abs(a-mu)-Z)
    return np.where(inside, J, out)

def scan(fs, gs):
    f, g = np.meshgrid(fs, gs, indexing="ij")
    x = x_of(f, g); y = x+f-g
    ok = (x >= 0.5-1e-15) & (x <= 1+1e-15) & (y >= 0.5-1e-15) & (y <= 1+1e-15)
    best = (-1, None)
    for d in (3, 4, 5, 6, 7, np.inf):
        Jf = charge(f, g, d)
        for e in (3, 4, 5, 6, 7, np.inf):
            Jg = charge(g, f, e)
            tot = np.where(ok, Jf+Jg, -np.inf)
            k = np.unravel_index(np.argmax(tot), tot.shape)
            if tot[k] > best[0]: best = (tot[k], (f[k], g[k], d, e, x[k], y[k]))
    return best

if __name__ == "__main__":
    n = 3001
    grid = np.unique(np.concatenate([np.linspace(1e-9, 1-1e-9, n), KN, KN-1e-12, KN+1e-12,
                                     [0.095, 0.095+1e-12, 0.04-1e-12, 0.25+1e-12]]))
    m, where = scan(grid, grid)
    print("全域粗网格 max = %.9f  slack = %.3e  at" % (m, q-m), where)
    # 关键区域加密
    fine = np.unique(np.concatenate([np.linspace(0.03, 0.27, 6001), KN, [0.095, 0.095+1e-12]]))
    m, where = scan(fine, fine)
    print("中心区加密 max = %.9f  slack = %.3e  at" % (m, q-m), where)
    # 根边：g=0, x=1/2
    fs = np.linspace(1e-9, 0.5, 2000001); best = -1
    for d in (3, 4, 5, 6, 7, np.inf):
        v = charge(fs, np.zeros_like(fs), d); v = np.where(np.isfinite(v), v, -1)
        best = max(best, v.max())
    print("根边 max = %.9f  (声称 ≤ 0.317066)" % best)
