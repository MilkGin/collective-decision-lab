"""独立复算：类型矩阵的覆盖树存活率（与 PR 代码无共享逻辑）。"""
from mpmath import mp, mpf
mp.dps = 40

def tau(w, n, p=mpf(1)/2, iters=4000):
    """w: {type: weight}; n: {type: {nbr_type: count}}。返回 (S, mean_degree)。
    消息 z[(i,j)] = 从 i 类点发往 j 类邻居的失败消息；最小不动点自 1-p 迭代。"""
    for i in n:
        for j, c in n[i].items():
            assert w[i]*c == w[j]*n[j].get(i, 0), (i, j)
    z = {(i, j): 1-p for i in n for j in n[i] if n[i][j] > 0}
    for _ in range(iters):
        new = {}
        for (i, j) in z:
            prod = mpf(1)
            for k, c in n[i].items():
                e = c - (1 if k == j else 0)
                if e > 0: prod *= z[(k, i)]**e
            new[(i, j)] = 1-p + p*prod
        if max(abs(new[k]-z[k]) for k in z) < mpf(10)**(-35): z = new; break
        z = new
    W = sum(w.values()); fail = 0; deg = 0
    for i in n:
        prod = mpf(1)
        for k, c in n[i].items(): prod *= z[(k, i)]**c
        fail += w[i]*prod; deg += w[i]*sum(n[i].values())
    return 1-fail/W, mpf(deg)/W, z

seven = (dict(A=40,B=12,C=4,D=4,E=24,F=1,G=4),
         dict(A=dict(E=3), B=dict(D=1,E=2), C=dict(D=1,F=1,G=2), D=dict(B=3,C=1,G=1),
              E=dict(A=5,B=1), F=dict(C=4), G=dict(C=2,D=1,G=1)))
# 五类型穷举（enum_types 5 6）找到的最优结构：把七类型里的 C、F、G 并成一个自邻接的度 4 类型 Q。
# 权重化整后是 22 点 44 边的商图。
five = (dict(L=3, A=10, Q=2, D=1, E=6),
        dict(L=dict(D=1, E=2), A=dict(E=3), Q=dict(Q=3, D=1), D=dict(L=3, Q=2), E=dict(L=1, A=5)))
k36 = (dict(a=2,b=1), dict(a=dict(b=3), b=dict(a=6)))
reg4 = (dict(a=1), dict(a=dict(a=4)))
if __name__ == "__main__":
    for name, (w, n) in dict(seven=seven, five=five, k36=k36, reg4=reg4).items():
        S, d, z = tau(w, n)
        print(name, mp.nstr(S, 20), "mean deg", d)
    print("reg4 closed form", mp.nstr(1-((mp.sqrt(5)-1)/2)**4, 20))
    S, d, z = tau(*seven)
    for k in sorted(z): print(k, mp.nstr(z[k], 12))
