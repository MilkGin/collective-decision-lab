"""极限问题的原始侧探测：k 类型核随机图（类比例 a_i，核强度 K_ij），平均度固定为 λ，
生存率 rho_i = 1-exp(-sum_j K_ij a_j rho_j)，最大化 sum a_i rho_i。
与"ER 曲线的上凹包"比较：λ>=λ* 时为 ER(λ)，否则为 (λ/λ*)·ER(λ*)。"""
import numpy as np
from scipy.optimize import minimize
LSTAR = 1.75643120863
def er(lam):
    r = 1.0
    for _ in range(200000):
        rn = 1-np.exp(-lam*r)
        if abs(rn-r) < 1e-15: break
        r = rn
    return r
def hull(lam): return er(lam) if lam >= LSTAR else lam/LSTAR*er(LSTAR)
def giant(a, K):
    rho = np.ones(len(a))
    for _ in range(20000):
        rn = 1-np.exp(-K@(a*rho))
        if np.max(np.abs(rn-rho)) < 1e-14: break
        rho = rn
    return float(a@rho)
def unpack(v, k, lam):
    a = np.exp(v[:k]); a /= a.sum()
    K = np.zeros((k, k)); iu = np.triu_indices(k); K[iu] = np.exp(v[k:]); K = K+K.T-np.diag(np.diag(K))
    dens = a@K@a
    return a, K*lam/dens                      # 归一到平均度恰为 λ
rng = np.random.default_rng(1)
for lam in (1.6, 1.76, 1.78, 1.80, 1.82, 1.84, 1.9, 2.0, 2.5):
    best = -1; arg = None
    for k in (2, 3):
        for trial in range(40):
            v0 = rng.normal(0, 1.5, k+k*(k+1)//2)
            res = minimize(lambda v: -giant(*unpack(v, k, lam)), v0, method="Nelder-Mead", options=dict(maxiter=6000, xatol=1e-9, fatol=1e-13))
            if -res.fun > best: best = -res.fun; arg = unpack(res.x, k, lam)
    print(f"λ={lam}: ER={er(lam):.9f} 凹包={hull(lam):.9f} 最优k<=3核={best:.9f} 超凹包 {best-hull(lam):+.2e}")
    if best-hull(lam) > 1e-7: print("   a=", np.round(arg[0], 4), " K=", np.round(arg[1], 3).tolist())
