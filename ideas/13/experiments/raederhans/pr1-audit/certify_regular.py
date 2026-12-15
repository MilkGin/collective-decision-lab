#!/usr/bin/env python3
"""命题 P(p,d) 的计算机辅助证明（Arb 球算术 + 精确有理数端点；不含浮点抽样）。

记 r=1-p，z 为 z=r+p z^(d-1) 在 (r,1) 内的最小根，f_r=z^d。对 (x,y)∈[r,1]^2：
  f=x(y-r)/p, g=y(x-r)/p；J(c;x,f)=(c-f)·ln x/ln f（0<f<c 时，否则 0）；G_c(x,y)=J(c;x,f)+J(c;y,g)。
  c*=f_r+φ(f_r)/φ'(f_r)，φ(f)=ln ζ(f)/ln f，ζ(f)=(r+sqrt(r^2+4pf))/2；T=2(c*-f_r)/d。
P(p,d)：对所有 (x,y)∈[r,1]^2 有 G_{c*}(x,y) <= T。

证明结构（每步对应下面一个函数）：
 1. constants：z 用精确有理数二分包住（h(t)=r+p t^(d-1)-t 在 [0,1] 上凸，h(r)>0、h(b)<0 ⇒ [r,b] 内恰一个根，
    即最小根）；f_r、c*、T 为球。φ(f_r)=1/d、ζ(f_r)=z、ζ'(f)=p/(2ζ-r) 给出
    c*-f_r = ln z / D，D = p/(z(2z-r)) - 1/(d z^d)，要求 D 的球不含 0、f_r<c*<1。
 2. tangent_box：方块 B=[zq-η,zq+η]^2 ∋ (z,z)。B 上 0<f,g<c（无折点，G 为 C^2）且区间 Hessian 负定 ⇒ G_c 在凸集 B 上凹。
    梯度为零是解析恒等式而非数值结论：沿对角线 G_c(ζ,ζ)=2(c-f)φ(f)，故 (∂x+∂y)G_c(ζ,ζ)=2f'(ζ)[(c-f)φ'(f)-φ(f)]，
    它对 c 仿射、斜率 2f'φ'≠0，唯一零点正是 c*；又 G(x,y)=G(y,x) ⇒ ∂xG(z,z)=∂yG(z,z)，于是两者皆为 0。
    脚本用自动微分独立核对：梯度球含 0 且半径极小；由 c 与 c+1 两处的 AD 值反解的仿射零点与公式 c* 的球相交。
    凹 + 驻点 ⇒ B 上 G_{c*} <= G_{c*}(z,z) = 2(c*-f_r)·(ln z/ln z^d) = T（恒等式）。
 3. cover：[r,1]^2\\B 切成 8 个闭矩形后自适应二分；每个叶子上对 c 的整个球证明 G_c < T 的下界。到深度上限仍未证出即报错。
    叶子面积与 B 面积用精确分数累加，须恰为 (1-r)^2。
任何一步不成立都抛 Reject 并以非零状态退出；不存在默认通过的分支。拒绝信息以"否证"开头表示严格证伪
（给出了使 G>T 的确定依据），以"未证"开头表示只是没能证出。

用法：python3 certify_regular.py 1/2 5 [--c-shift=1e-6] [--t-shift=-1e-9] [--max-depth 100] [--prec 160]
（两个 shift 只用于负对照：c 偏移后 T 仍按公式 2(c-f_r)/d 取；t-shift 直接改目标值。）
"""
import sys, time, argparse
from fractions import Fraction as Fr
from flint import arb, fmpq, ctx

if not __debug__:
    sys.exit("拒绝在 python -O 下运行：本脚本的断言必须保留")

class Reject(Exception):
    pass

def need(cond, msg):                       # 所有证明义务都走这里；arb 的比较只在"确定成立"时返回 True
    if not cond:
        raise Reject(msg)

def A(q):                                  # 精确分数 -> 含它的球
    return arb(fmpq(q.numerator, q.denominator))
def hull(a, b):                            # 闭区间 [a,b] -> 含它的球
    return A(a).union(A(b))
ZERO = arb(0)

# ---------- 二元二阶 jet：(v, v_x, v_y, v_xx, v_xy, v_yy)，分量为球 ----------
def jmul(a, b):
    return (a[0]*b[0], a[1]*b[0]+a[0]*b[1], a[2]*b[0]+a[0]*b[2],
            a[3]*b[0]+2*a[1]*b[1]+a[0]*b[3], a[4]*b[0]+a[1]*b[2]+a[2]*b[1]+a[0]*b[4],
            a[5]*b[0]+2*a[2]*b[2]+a[0]*b[5])
def jchain(a, F0, F1, F2):                 # F∘a，F0,F1,F2 = F,F',F'' 在 a[0] 处的球
    return (F0, F1*a[1], F1*a[2], F1*a[3]+F2*a[1]*a[1], F1*a[4]+F2*a[1]*a[2], F1*a[5]+F2*a[2]*a[2])
def jadd(a, b):
    return tuple(s+t for s, t in zip(a, b))

class Cert:
    def __init__(self, p, d, c_shift=Fr(0), t_shift=Fr(0)):
        need(0 < p < 1 and d >= 3, "参数须满足 0<p<1、d>=3")
        need(p*(d-1) > 1, "亚临界：p(d-1)<=1，(r,1) 内无根")
        self.pq, self.rq, self.d = p, 1-p, d
        self.p, self.r = A(p), A(1-p)
        self.constants(c_shift, t_shift)

    # ---------- 1. 常数 ----------
    def constants(self, c_shift, t_shift):
        p, r, d = self.pq, self.rq, self.d
        h = lambda t: r + p*t**(d-1) - t                    # 精确有理数求值
        b = Fr(1, 2)
        while not (b > r and h(b) < 0):                     # p(d-1)>1 ⇒ h 在 1 左侧为负，循环必终止
            b = (b+1)/2
        a = r; need(h(a) > 0, "h(r)>0 不成立")
        while b-a > Fr(1, 2**(ctx.prec-20)):
            m = (a+b)/2; m = Fr(round(m*2**ctx.prec), 2**ctx.prec)   # 取二进有理中点，保持分母有界
            if h(m) > 0: a = m
            elif h(m) < 0: b = m
            else: a = b = m
        self.zlo, self.zhi = a, b
        Z = self.Z = hull(a, b); P, R = self.p, self.r
        self.fr = Z**d
        D = P/(Z*(2*Z-R)) - 1/(d*self.fr)                   # = d·ln z·φ'(f_r)
        need(D < 0 or D > 0, "φ'(f_r) 的球含 0，c* 无定义")
        self.Cstar = self.fr + Z.log()/D
        self.C = self.Cstar + A(c_shift)                    # 证明中使用的 c 的球
        self.T0 = 2*(self.C-self.fr)/d                      # = G_c(z,z)，恒等式
        self.T = self.T0 + A(t_shift)                       # 目标值
        need(self.fr < self.C and self.C < 1, "需要 f_r < c < 1")
        if t_shift != 0:                                    # 目标被改动时恒等式不再适用，必须严格比较
            need(not self.T0 > self.T, "否证：G_c(z,z)=2(c-f_r)/d 严格大于目标值 T")
            need(self.T0 <= self.T, "未证：无法判定 G_c(z,z) <= T")
        self.Clo, self.Chi, self.Tlo = self.C.lower(), self.C.upper(), self.T.lower()

    # ---------- G 的 jet 与逐项上界 ----------
    def term(self, X, Y, C):               # J(c;x,f)，f=x(y-r)/p 的 jet；要求 0<f<c
        P, R = self.p, self.r
        f = (X*(Y-R)/P, (Y-R)/P, X/P, ZERO, 1/P, ZERO)
        lx = (X.log(), 1/X, ZERO, -1/(X*X), ZERO, ZERO)
        lf = jchain(f, f[0].log(), 1/f[0], -1/(f[0]*f[0]))
        inv = jchain(lf, 1/lf[0], -1/(lf[0]*lf[0]), 2/(lf[0]*lf[0]*lf[0]))
        cf = (C-f[0], -f[1], -f[2], ZERO, -f[4], ZERO)
        return jmul(jmul(cf, lx), inv)
    def gjet(self, X, Y, C, use1=True, use2=True):
        out = (ZERO,)*6
        if use1: out = jadd(out, self.term(X, Y, C))
        if use2:
            t = self.term(Y, X, C); out = jadd(out, (t[0], t[2], t[1], t[5], t[4], t[3]))   # 交换 x,y
        return out
    def status(self, f):                   # 0: 恒为零(f>=c)；1: 光滑(0<f<c)；2: 其他（含折点或 f=0）
        if f >= self.C: return 0
        if f > 0 and f < self.C: return 1
        return 2
    def nat(self, X, f):
        """J(c;x,f) 在矩形上的自然上界。若某点 0<f<c，则 0<c-f<=c_hi-f_lo、0<=-ln x<=-ln x_lo、
        -ln f>=-ln min(f_hi,c_hi)>0（因 f<c<=c_hi<1），故 J<=(c_hi-f_lo)(-ln x_lo)/(-ln min(f_hi,c_hi))；
        其余点（含 f=0 与 f>=c）J=0，而该界非负。f_lo 因舍入略小于真值只会放宽上界。"""
        a = (self.Chi - f.lower()).upper()
        if a <= 0: return ZERO
        fm = f.upper() if f.upper() < self.Chi else self.Chi          # 两者都是 f 在活动点上的上界
        return (a * (-(X.lower().log())) / (-(fm.log()))).upper()

    # ---------- 2. 相切方块 ----------
    def tangent_box(self, grid=4):
        Z, C, d = self.Z, self.C, self.d
        j = self.gjet(Z, Z, C)
        tiny = arb(2)**(-(ctx.prec//2))
        need(j[1].contains(0) and j[2].contains(0),         # 梯度确定非零 ⇒ 邻域内有点使 G_c > G_c(z,z) = T
             f"否证：对称点梯度不为零 ∇G=({j[1]}, {j[2]})，c 不是驻点值")
        need(j[1].rad() < tiny and j[2].rad() < tiny, "对称点梯度球过宽，检查无意义")
        need(j[0].overlaps(self.T0), "AD 的 G(z,z) 与 2(c-f_r)/d 不一致")
        s0 = self.gjet(Z, Z, ZERO); s1 = self.gjet(Z, Z, arb(1))      # 梯度对 c 仿射：s(c)=s0+(s1-s0)c
        slope = (s1[1]+s1[2]) - (s0[1]+s0[2])
        need(slope < 0 or slope > 0, "梯度对 c 的斜率球含 0")
        need((-(s0[1]+s0[2])/slope).overlaps(C), "AD 反解的仿射零点与 c 的球不相交")
        det = j[3]*j[5]-j[4]*j[4]                           # 驻点处 Hessian 确定不是半负定 ⇒ 邻域内有点使 G > T
        need(not (j[3] > 0 or det < 0), f"否证：(z,z) 是驻点但非局部极大，Hessian (xx,xy,yy)=({j[3].mid().str(12, radius=False)}, "
                                        f"{j[4].mid().str(12, radius=False)}, {j[5].mid().str(12, radius=False)})，det<0 或 H_xx>0")
        need(j[3] < 0 and det > 0, "未证：对称点 Hessian 退化，无法判定")
        K = ctx.prec//2
        zq = Fr(round((self.zlo+self.zhi)/2*2**K), 2**K)
        for k in range(3, K-20):
            eta = Fr(1, 2**k); a, b = zq-eta, zq+eta
            if not (self.rq < a and b < 1): continue
            Bx = hull(a, b); f = Bx*(Bx-self.r)/self.p
            if not (f > 0 and f < C): continue
            ok = True; hmax = None; dmin = None
            for i in range(grid):
                for jj in range(grid):
                    X = hull(a+(b-a)*i/grid, a+(b-a)*(i+1)/grid); Y = hull(a+(b-a)*jj/grid, a+(b-a)*(jj+1)/grid)
                    h = self.gjet(X, Y, C); det = h[3]*h[5]-h[4]*h[4]
                    if not (h[3] < 0 and det > 0): ok = False; break
                    hmax = h[3].upper() if hmax is None or h[3].upper() > hmax else hmax
                    dmin = det.lower() if dmin is None or det.lower() < dmin else dmin
                if not ok: break
            if ok:
                need(A(a) < Z and Z < A(b), "z 不在 B 内部")
                self.Ba, self.Bb, self.eta = a, b, eta
                self.hess = (float(j[3].mid()), float(j[4].mid()), float(j[5].mid()), float(hmax), float(dmin))
                return
        raise Reject("未证：找不到 Hessian 区间负定的相切方块")

    # ---------- 3. 其余区域 ----------
    def upper(self, x1, x2, y1, y2):
        """闭矩形上 G_c 的上界（对 c 的整个球），返回 (上界, 方法)。"""
        X, Y = hull(x1, x2), hull(y1, y2); P, R, C = self.p, self.r, self.C
        f, g = X*(Y-R)/P, Y*(X-R)/P                         # f,g 关于 x,y 单调，各变量只出现一次
        sf, sg = self.status(f), self.status(g)
        n1 = self.nat(X, f) if sf else ZERO; n2 = self.nat(Y, g) if sg else ZERO
        U = (n1+n2).upper()
        if U < self.Tlo or (sf != 1 and sg != 1): return U, "N"
        # 二阶 Taylor 形式（只对光滑项；矩形内 0<f<c 故该项在矩形的邻域内 C^2）：
        # G(m+h)=G(m)+∇G(m)·h+½hᵀH(ξ)h，ξ 在矩形内；若区间 Hessian 负定则二次项<=0。
        mx, my = A((x1+x2)/2), A((y1+y2)/2); hx, hy = A((x2-x1)/2), A((y2-y1)/2)
        jm = self.gjet(mx, my, C, sf == 1, sg == 1); ji = self.gjet(X, Y, C, sf == 1, sg == 1)
        if ji[3] < 0 and ji[3]*ji[5]-ji[4]*ji[4] > 0: quad = ZERO
        else:
            pos = lambda t: t.upper() if t.upper() > 0 else ZERO
            quad = (pos(ji[3])*hx*hx + 2*ji[4].abs_upper()*hx*hy + pos(ji[5])*hy*hy)/2
        V = jm[0] + jm[1].abs_upper()*hx + jm[2].abs_upper()*hy + quad
        V = (V + (n1 if sf == 2 else ZERO) + (n2 if sg == 2 else ZERO)).upper()
        return (V, "T") if V < U else (U, "N")
    def lower_at(self, x, y):              # G_c 在一点的下界（J>=0，状态不确定的项记 0）
        X, Y = A(x), A(y); f, g = X*(Y-self.r)/self.p, Y*(X-self.r)/self.p
        return self.gjet(X, Y, self.C, self.status(f) == 1, self.status(g) == 1)[0]

    def cover(self, max_depth=100, max_rects=20_000_000):
        r, a, b, one = self.rq, self.Ba, self.Bb, Fr(1)
        cuts = [r, a, b, one]
        stack = [(cuts[i], cuts[i+1], cuts[j], cuts[j+1], 0) for i in range(3) for j in range(3) if (i, j) != (1, 1)]
        area = (b-a)**2; st = dict(n=0, N=0, T=0, depth=0, margin=None, where=None, splits=0)
        while stack:
            x1, x2, y1, y2, dep = stack.pop()
            U, how = self.upper(x1, x2, y1, y2)
            if U < self.Tlo:
                st["n"] += 1; st[how] += 1; area += (x2-x1)*(y2-y1); st["depth"] = max(st["depth"], dep)
                m = float((self.Tlo-U).lower())
                if st["margin"] is None or m < st["margin"]: st["margin"], st["where"] = m, (x1, x2, y1, y2)
                continue
            mx, my = (x1+x2)/2, (y1+y2)/2
            lo = self.lower_at(mx, my)
            need(not lo > self.T, f"否证：反例点 G({mx},{my}) >= {lo.lower().str(15, radius=False)} > T={self.T.upper().str(15, radius=False)}")
            need(dep < max_depth, f"未证：到深度上限 {max_depth} 仍未证出，矩形 x∈[{float(x1)},{float(x2)}] y∈[{float(y1)},{float(y2)}]，"
                                  f"上界-T <= {float((U-self.Tlo).upper()):.3e}")
            st["splits"] += 1; need(st["splits"] < max_rects, "矩形数超过上限")
            if x2-x1 >= y2-y1: stack += [(x1, mx, y1, y2, dep+1), (mx, x2, y1, y2, dep+1)]
            else: stack += [(x1, x2, y1, my, dep+1), (x1, x2, my, y2, dep+1)]
        need(area == (one-r)**2, "面积核对失败：叶子与 B 未恰好铺满 [r,1]^2")
        return st

def selftest(cert):
    """AD 抽查（在 B 内取点，B 已验证为光滑区）：jet 的一、二阶分量 对比 同一 jet 的值分量做的高精度中心差分；
    值分量 对比 独立写出的直式。这是防笔误的一致性检查，不是证明义务；步长与容差按 B 的半宽 η 和 Hessian 量级缩放。"""
    P, R, C = cert.p, cert.r, cert.C; eta = A(cert.eta)
    e = eta*arb(2)**(-(ctx.prec//5)); rel = arb(2)**(-(ctx.prec//8))
    a, b = cert.Ba, cert.Bb; q = lambda t: A(a+(b-a)*Fr(t))
    V = lambda x, y: cert.gjet(x, y, C)[0]
    for x, y in [(cert.Z.mid(), cert.Z.mid()), (q("1/7"), q("5/6")), (q("8/9"), q("2/5")), (q("3/4"), q("9/10"))]:
        j = cert.gjet(x, y, C); f, g = x*(y-R)/P, y*(x-R)/P
        direct = (C-f)*x.log()/f.log() + (C-g)*y.log()/g.log()
        fd = (None, (V(x+e, y)-V(x-e, y))/(2*e), (V(x, y+e)-V(x, y-e))/(2*e),
              (V(x+e, y)-2*V(x, y)+V(x-e, y))/(e*e),
              (V(x+e, y+e)-V(x+e, y-e)-V(x-e, y+e)+V(x-e, y-e))/(4*e*e),
              (V(x, y+e)-2*V(x, y)+V(x, y-e))/(e*e))
        hs = j[3].abs_upper()+j[4].abs_upper()+j[5].abs_upper()        # Hessian 量级
        need(abs(j[0]-direct) < rel*rel*cert.T0, "AD 值与直式不一致")
        for k in range(1, 6):
            need(abs(j[k]-fd[k]) < rel*hs*(eta if k < 3 else 1), f"AD 第 {k} 分量与中心差分不一致：{j[k]} vs {fd[k]}")

def main():
    ap = argparse.ArgumentParser(description="P(p,d) 的球算术证书")
    ap.add_argument("p"); ap.add_argument("d", type=int)
    ap.add_argument("--c-shift", default="0"); ap.add_argument("--t-shift", default="0")
    ap.add_argument("--max-depth", type=int, default=100); ap.add_argument("--prec", type=int, default=160)
    a = ap.parse_args(); ctx.prec = a.prec; t0 = time.time()
    if a.prec < 96: sys.exit("--prec 至少 96（精度只影响能否证出，不影响严格性；过低时自检与 B 的搜索会失败）")
    tag = f"P({a.p},{a.d})" + (f" [c-shift={a.c_shift}]" if a.c_shift != "0" else "") + (f" [t-shift={a.t_shift}]" if a.t_shift != "0" else "")
    try:
        cert = Cert(Fr(a.p), a.d, Fr(a.c_shift), Fr(a.t_shift))
        cert.tangent_box(); selftest(cert); st = cert.cover(a.max_depth)
    except Reject as e:
        print(f"拒绝 {tag}：{e}  [{time.time()-t0:.1f}s]"); sys.exit(1)
    w = st["where"]
    print(f"通过 {tag}：G_c<=T 在 [r,1]^2 上成立 | z={cert.Z.mid().str(18, radius=False)} f_r={cert.fr.mid().str(18, radius=False)} "
          f"c={cert.C.mid().str(18, radius=False)} T={cert.T.mid().str(18, radius=False)} (c 半径 {float(cert.C.rad()):.1e}) | "
          f"B 半宽 η={cert.eta}，中心 Hessian (xx,xy,yy)=({cert.hess[0]:.4f},{cert.hess[1]:.4f},{cert.hess[2]:.4f})，"
          f"B 上 H_xx<={cert.hess[3]:.4f}、det>={cert.hess[4]:.4f} | 叶子矩形 {st['n']}（自然界 {st['N']}，Taylor {st['T']}），"
          f"最大深度 {st['depth']}，最小余量 {st['margin']:.3e} 于 x∈[{float(w[0]):.6f},{float(w[1]):.6f}] y∈[{float(w[2]):.6f},{float(w[3]):.6f}] | "
          f"面积精确核对通过 | prec={ctx.prec} | {time.time()-t0:.1f}s")

if __name__ == "__main__":
    main()
