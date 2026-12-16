"""独立检验 PR 3 定理 5：极限值 = min_c {1-c+λK(c)/2}，K(c)=max J_c。
与我此前（未读该稿时）用 Nelder-Mead 直接优化 ≤3 类型核得到的原始侧最优值逐个比较。"""
import numpy as np
from scipy.optimize import minimize_scalar, minimize
def K(c, n=3001):
    best = -1
    # 粗网格定位后局部精修
    u = np.unique(np.concatenate([np.linspace(1e-9, c-1e-9, n), np.geomspace(1e-12, c, n, endpoint=False)]))
    h = (c-u)/(-np.log(u))
    J = np.outer(1-u, h)+np.outer(h, 1-u)
    i, j = np.unravel_index(np.argmax(J), J.shape)
    f = lambda v: -((1-v[0])*(c-v[1])/(-np.log(v[1]))+(1-v[1])*(c-v[0])/(-np.log(v[0]))) if 0 < v[0] < c and 0 < v[1] < c else 1e9
    r = minimize(f, [u[i], u[j]], method="Nelder-Mead", options=dict(xatol=1e-13, fatol=1e-15))
    return -r.fun, r.x
primal = {1.6: 0.660884376, 1.76: 0.718527672, 1.78: 0.725677360, 1.8: 0.732815442, 1.82: 0.739942139, 1.84: 0.747054051, 2.0: 0.796812130}
for lam, pv in primal.items():
    r = minimize_scalar(lambda c: 1-c+lam*K(c)[0]/2, bounds=(0.3, 0.9999), method="bounded", options=dict(xatol=1e-10))
    k, arg = K(r.x)
    print(f"λ={lam}: 对偶 min = {r.fun:.9f} (c={r.x:.6f}, 最大点 s,t={arg[0]:.4f},{arg[1]:.4f})  原始侧核优化 = {pv:.9f}  差 {r.fun-pv:+.2e}")
