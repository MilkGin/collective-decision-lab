#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_cert.py — 独立验证 certificates.json。
只使用 Python 标准库 fractions.Fraction 与 json；不 import solve.py，不 import 任何求解器。
支持证书类型：
  下界: det_worlds, adversary_rand, qsqrt10_adversary
  上界: const_rule (LP 弱对偶乘子), finite_rule_upper, universal_regret_upper
"""
import json, sys, os
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))

def P(x):
    if isinstance(x, F): return x
    if isinstance(x, int): return F(x)
    return F(str(x))

# ---------- Q(sqrt(10)) arithmetic on pairs (a,b) = a + b*sqrt(10) ----------
def q_add(x, y): return (x[0] + y[0], x[1] + y[1])
def q_sub(x, y): return (x[0] - y[0], x[1] - y[1])
def q_neg(x): return (-x[0], -x[1])
def q_mul(x, y): return (x[0] * y[0] + 10 * x[1] * y[1], x[0] * y[1] + x[1] * y[0])
def q_sign(x):
    a, b = x
    if a == 0 and b == 0: return 0
    if a >= 0 and b >= 0: return 1
    if a <= 0 and b <= 0: return -1
    if a > 0:  # b<0
        return 1 if a * a > 10 * b * b else (-1 if a * a < 10 * b * b else 0)
    else:      # a<0,b>0
        return 1 if 10 * b * b > a * a else (-1 if 10 * b * b < a * a else 0)
def q_pos(x): return q_sign(x) > 0
def q_ge0(x): return q_sign(x) >= 0
def q_eq(x, y): return x == y
def Q(pair): return (P(pair[0]), P(pair[1]))

# ---------- exact action data & base constraints ----------
def states(K):
    return [tuple((i >> (K - 1 - j)) & 1 for j in range(K)) for i in range(1 << K)]

def action_data(K):
    st = states(K); N = len(st)
    S = [[F(0)] * N for _ in range(K + 1)]
    for i, v in enumerate(st):
        o = sum(v)
        S[0][i] = F(1) if 2 * o > K else (F(0) if 2 * o < K else F(1, 2))
        for j in range(K):
            S[1 + j][i] = F(v[j])
    alpha = [[F(1) - s for s in row] for row in S]
    gamma = [[2 * s - F(1) for s in row] for row in S]
    return S, alpha, gamma

def base_constraints(K, floor):
    N = 1 << K
    G = []; g = []
    for i in range(2 * N):
        row = [F(0)] * (2 * N); row[i] = F(-1); G.append(row); g.append(F(0))
    r = [F(0)] * (2 * N)
    for i in range(N): r[i] = F(1)
    G.append(r[:]); g.append(F(1, 2))
    G.append([-x for x in r]); g.append(F(-1, 2))
    r2 = [F(0)] * (2 * N)
    for i in range(N): r2[N + i] = F(1)
    G.append(r2[:]); g.append(F(1, 2))
    G.append([-x for x in r2]); g.append(F(-1, 2))
    if floor is not None:
        S, alpha, gamma = action_data(K)
        for i in range(K):
            row = [F(0)] * (2 * N)
            for v in range(N):
                row[v] = -S[1 + i][v]
                row[N + v] = -(F(1) - S[1 + i][v])
            G.append(row); g.append(-P(floor))
    return G, g

def action_coef(K):
    S, alpha, gamma = action_data(K)
    N = 1 << K; A = K + 1
    return [[S[a][v] for v in range(N)] + [F(1) - S[a][v] for v in range(N)] for a in range(A)]

def parse_world(w, K):
    N = 1 << K
    u = [P(x) for x in w["u"]]; ww = [P(x) for x in w["w"]]
    assert len(u) == N and len(ww) == N
    return u, ww

def check_world(u, w, K, floor):
    N = 1 << K
    assert all(x >= 0 for x in u + w), "negative probability"
    assert sum(u) == F(1, 2), "prior P(Y=1)!=1/2"
    assert sum(u) + sum(w) == 1, "total mass !=1"
    S, alpha, gamma = action_data(K)
    accs = []
    for a in range(K + 1):
        acc = sum(u[i] * S[a][i] + w[i] * (F(1) - S[a][i]) for i in range(N))
        accs.append(acc)
    if floor is not None:
        for j in range(K):
            assert accs[1 + j] >= P(floor), f"judge {j} accuracy below floor: {accs[1+j]}"
    return accs

def regrets_from_accs(accs):
    m = max(accs)
    return [m - x for x in accs]

def p_of(u, w):
    return [u[i] + w[i] for i in range(len(u))]

# ---------- certificate checks ----------
def verify_det_worlds(lower, K, floor):
    worlds = lower["worlds"]
    ps = []
    parsed = []
    for w in worlds:
        u, ww = parse_world(w, K)
        check_world(u, ww, K, floor)
        ps.append(tuple(p_of(u, ww)))
        parsed.append(regrets_from_accs(check_world(u, ww, K, floor)))
    assert len(set(ps)) == 1, "deterministic lower worlds must share the same p"
    A = K + 1
    maxreg = [max(r[a] for r in parsed) for a in range(A)]
    L = min(maxreg)
    assert L == P(lower["value"]), f"det_worlds value mismatch: computed {L}"
    return L, None

def verify_adversary_rand(lower, K, floor):
    worlds = lower["worlds"]; weights = [P(x) for x in lower["weights"]]
    assert len(worlds) == len(weights) and len(weights) > 0
    assert all(x >= 0 for x in weights) and sum(weights) == 1
    A = K + 1
    groups = {}
    EM = F(0)
    for wt, w in zip(weights, worlds):
        u, ww = parse_world(w, K)
        accs = check_world(u, ww, K, floor)
        pkey = tuple(p_of(u, ww))
        EM += wt * max(accs)
        if pkey not in groups: groups[pkey] = [F(0)] * A
        for a in range(A): groups[pkey][a] += wt * accs[a]
    maxE = sum(max(v) for v in groups.values())
    L = EM - maxE
    assert L == P(lower["value"]), f"adversary_rand value mismatch: computed {L}"
    return L, None

def verify_qsqrt10_adversary(lower, K, floor):
    N = 1 << K; A = K + 1
    S, alpha, gamma = action_data(K)
    p = [Q(x) for x in lower["p"]]
    weights = [Q(x) for x in lower["weights"]]
    assert len(weights) == len(lower["worlds"])
    assert all(q_ge0(x) for x in weights)
    sw = (F(0), F(0))
    for x in weights: sw = q_add(sw, x)
    assert sw == (F(1), F(0)), "weights must sum to 1"
    # check p equals u+w for each world
    EM = (F(0), F(0))
    groups = {}
    for wt, w in zip(weights, lower["worlds"]):
        u = [Q(x) for x in w["u"]]; ww = [Q(x) for x in w["w"]]
        assert all(q_ge0(x) for x in u + ww), "qsqrt10 world has negative mass"
        su = (F(0), F(0)); st = (F(0), F(0))
        for x in u: su = q_add(su, x)
        for x in u + ww: st = q_add(st, x)
        assert su == (F(1, 2), F(0)), "qsqrt10 prior != 1/2"
        assert st == (F(1), F(0)), "qsqrt10 total mass != 1"
        for i in range(N):
            assert q_eq(q_add(u[i], ww[i]), p[i]), "qsqrt10 world p mismatch"
        accs = []
        for a in range(A):
            acc = (F(0), F(0))
            for i in range(N):
                acc = q_add(acc, q_add(q_mul(u[i], (S[a][i], F(0))), q_mul(ww[i], (F(1) - S[a][i], F(0)))))
            accs.append(acc)
        if floor is not None:
            for j in range(K):
                assert q_sign(q_sub(accs[1 + j], (P(floor), F(0)))) >= 0, "qsqrt10 floor violated"
        M = accs[0]
        for acc in accs[1:]:
            if q_sign(q_sub(acc, M)) > 0: M = acc
        EM = q_add(EM, q_mul(wt, M))
        pkey = tuple(p[i] for i in range(N))
        if pkey not in groups: groups[pkey] = [(F(0), F(0))] * A
        for a in range(A):
            groups[pkey][a] = q_add(groups[pkey][a], q_mul(wt, accs[a]))
    maxE = (F(0), F(0))
    for v in groups.values():
        m = v[0]
        for x in v[1:]:
            if q_sign(q_sub(x, m)) > 0: m = x
        maxE = q_add(maxE, m)
    L = q_sub(EM, maxE)
    claimed = Q(lower["value"])
    assert q_eq(L, claimed), f"qsqrt10 lower mismatch: computed {L}"
    assert q_pos(L), "lower bound should be positive"
    return L, claimed

def verify_const_rule_upper(upper, K, floor):
    S, alpha, gamma = action_data(K)
    N = 1 << K; A = K + 1
    G, g = base_constraints(K, floor)
    coef = action_coef(K)
    q = [P(x) for x in upper["q"]]
    assert len(q) == A and all(x >= 0 for x in q) and sum(q) == 1
    bound_max = None
    for bb in upper["b_bounds"]:
        b = bb["b"]
        lam = [F(0)] * len(G)
        for j, num, den in bb["lam"]:
            lam[j] = F(int(num), int(den))
        assert all(x >= 0 for x in lam), "dual multiplier negative"
        c = [coef[b][k] - sum(q[a] * coef[a][k] for a in range(A)) for k in range(2 * N)]
        # G^T lam = c  (2N equations)
        for k in range(2 * N):
            lhs = sum(lam[j] * G[j][k] for j in range(len(G)))
            assert lhs == c[k], f"dual equality failed at b={b}, k={k}"
        val = sum(lam[j] * g[j] for j in range(len(G)))
        assert val == P(bb["bound"]), f"dual bound mismatch b={b}: {val}"
        if bound_max is None or val > bound_max: bound_max = val
    assert bound_max is not None
    assert P(upper["value"]) == bound_max, "upper value != max over b"
    return bound_max

def verify_finite_rule_upper(upper, K, floor):
    S, alpha, gamma = action_data(K)
    A = K + 1
    q = [P(x) for x in upper["q"]]
    assert len(q) == A and all(x >= 0 for x in q) and sum(q) == 1
    worst = None
    for w in upper["worlds"]:
        u, ww = parse_world(w, K)
        accs = check_world(u, ww, K, floor)
        reg = max(accs) - sum(q[a] * accs[a] for a in range(A))
        if worst is None or reg > worst: worst = reg
    assert worst == P(upper["value"]), f"finite rule upper mismatch: computed {worst}"
    return worst

def verify_cert(path):
    cert = json.load(open(path, encoding="utf-8"))
    # ---- witness ----
    wit = cert["witness"]
    p = [P(x) for x in wit["p"]]
    ws = []
    for w in wit["worlds"]:
        u, ww = parse_world(w, 3)
        accs = check_world(u, ww, 3, "3/5")
        assert [u[i] + ww[i] for i in range(8)] == p, "witness worlds do not share p"
        ws.append(accs)
    assert [[str(x) for x in a] for a in ws] == wit["acc"], "witness acc mismatch"
    regs = [regrets_from_accs(a) for a in ws]
    assert [[str(x) for x in r] for r in regs] == wit["regret"], "witness regret mismatch"
    det_val = min(max(regs[0][a], regs[1][a]) for a in range(4))
    assert str(det_val) == wit["subgame_det_value"]
    avg = [(regs[0][a] + regs[1][a]) / 2 for a in range(4)]
    rand_lb = min(avg)
    assert str(rand_lb) == wit["subgame_rand_value"]
    q = [P(x) for x in wit["subgame_rand_rule"]]
    assert all(sum(q[a] * r[a] for a in range(4)) <= F(1, 20) for r in regs)
    print(f"[PASS] witness Theorem 2: acc={[[str(x) for x in a] for a in ws]} det={det_val} rand={rand_lb}")

    # ---- items ----
    npass = 0
    for it in cert["items"]:
        K = it["K"]; floor = it["floor"]; A = K + 1
        low = it["lower"]; up = it["upper"]
        # lower
        if low["type"] == "det_worlds":
            Lv, _ = verify_det_worlds(low, K, floor)
        elif low["type"] == "adversary_rand":
            Lv, _ = verify_adversary_rand(low, K, floor)
        elif low["type"] == "qsqrt10_adversary":
            Lv, _ = verify_qsqrt10_adversary(low, K, floor)
        else:
            raise AssertionError("unknown lower type " + low["type"])
        if "aux_rational_lower" in it:
            aux = it["aux_rational_lower"]
            assert aux["type"] == "adversary_rand"
            Laux, _ = verify_adversary_rand(aux, K, floor)
            if isinstance(Lv, tuple):
                # Lv is Q10 value; compare Laux <= Lv by sign of Lv - (Laux,0)
                assert q_sign(q_sub(Lv, (Laux, F(0)))) >= 0, "aux rational lower exceeds algebraic lower"
        # upper
        if up["type"] == "const_rule":
            Uv = verify_const_rule_upper(up, K, floor)
        elif up["type"] == "finite_rule_upper":
            Uv = verify_finite_rule_upper(up, K, floor)
        elif up["type"] == "universal_regret_upper":
            Uv = P(up["value"])
            assert Uv == 1
        else:
            raise AssertionError("unknown upper type " + up["type"])
        # consistency
        if isinstance(Lv, tuple):
            assert it["exact"] is False
            assert q_sign(q_sub((Uv, F(0)), Lv)) > 0, "need lower < upper"
        else:
            assert Lv <= Uv, f"lower {Lv} > upper {Uv}"
            if it["exact"]:
                assert Lv == Uv, f"item marked exact but L={Lv} != U={Uv}"
        if it["scope"] == "two_world_subgame":
            assert K == 3 and floor == "3/5"
        npass += 1
        if isinstance(Lv, tuple):
            Ltxt = f"{Lv[0]}+{Lv[1]}*sqrt(10)"
        else:
            Ltxt = str(Lv)
        print(f"[PASS] {it['id']}: K={K} floor={floor} {it['rule_type']} scope={it['scope']} "
              f"L={Ltxt} U={Uv} exact={it['exact']} status={it['status']}")
    print(f"ALL PASS: witness + {npass} items")
    return True

if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "certificates.json")
    verify_cert(path)
#（注：内容由AI生成）
