#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_cert5.py — 独立验证 certificates5.json（收尾轮）。
纯 Python 标准库（json/sys/os/hashlib/fractions/itertools/collections）；
不 import solve5.py，不调用 scipy/linprog 或任何外部求解器。
支持证书类型:
  下界: adversary_rand, qsqrt10_adversary, finite_world_bayesian_lower
  上界: decision_tree_rule, sample_rule_universal_bound
另核验:
  - 四轮基线证书文件 SHA-256（相对 round5_output/ 的 ../... 路径）；
  - P1 新树上界严格优于第四轮 U4；P2 m=1 精确闭合 3/25；P2 m=2 新下界 >2/27；
  - P3 K=5 新下界 >4/15；所有未做项在 not_done 中明确标注。
"""
import json, sys, os, hashlib, time, itertools
from fractions import Fraction as F
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))

EXPECTED_BASELINES = {
    "../final_output/certificates4.json":
        "81417df4c4356a54e80be70200046295640702c80e3d82348cde31c1db220ae2",
    "../../a1-unlabeled-judge-regret/doubao_output/certificates.json":
        "11735e6555de3fd613150085aa1028d7ac18c0fad242fcb7183f0c4db6532109",
    "../a1x_output/certificates2.json":
        "99306f8cddc195db7555374aa2e17e215635894a08100401a5d8a57cbc8efaf3",
    "../r3_output/certificates3.json":
        "d8924b888cb9913186507fe9a0231865cba8e46b74d1dc55de3bc84b6a9d7359",
}

def P(x):
    if isinstance(x, F): return x
    if isinstance(x, int): return F(x)
    return F(str(x))

# ---------- Q(sqrt(10)) for baseline P1 lower ----------
def q_add(x, y): return (x[0] + y[0], x[1] + y[1])
def q_sub(x, y): return (x[0] - y[0], x[1] - y[1])
def q_mul(x, y): return (x[0] * y[0] + 10 * x[1] * y[1], x[0] * y[1] + x[1] * y[0])
def q_sign(x):
    a, b = x
    if a == 0 and b == 0: return 0
    if a >= 0 and b >= 0: return 1
    if a <= 0 and b <= 0: return -1
    if a > 0:
        return 1 if a * a > 10 * b * b else (-1 if a * a < 10 * b * b else 0)
    else:
        return 1 if 10 * b * b > a * a else (-1 if 10 * b * b < a * a else 0)
def q_pos(x): return q_sign(x) > 0
def q_ge0(x): return q_sign(x) >= 0
def q_eq(x, y): return x == y
def Q(pair): return (P(pair[0]), P(pair[1]))

# ---------- exact action data / base constraints ----------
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
    N = 1 << K
    return [[S[a][v] for v in range(N)] + [F(1) - S[a][v] for v in range(N)] for a in range(K + 1)]

def parse_world(w, K):
    N = 1 << K
    u = [P(x) for x in w["u"]]; ww = [P(x) for x in w["w"]]
    assert len(u) == N and len(ww) == N, "world vector length mismatch"
    return u, ww

def check_world(u, w, K, floor):
    N = 1 << K
    assert all(x >= 0 for x in u + w), "negative probability"
    assert sum(u) == F(1, 2), "prior P(Y=1)!=1/2"
    assert sum(u) + sum(w) == F(1), "total mass !=1"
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

# ---------- lower-bound checks ----------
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
    return L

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
    EM = (F(0), F(0)); groups = {}
    for wt, w in zip(weights, lower["worlds"]):
        u = [Q(x) for x in w["u"]]; ww = [Q(x) for x in w["w"]]
        assert all(q_ge0(x) for x in u + ww), "qsqrt10 world has negative mass"
        su = (F(0), F(0)); st = (F(0), F(0))
        for x in u: su = q_add(su, x)
        for x in u + ww: st = q_add(st, x)
        assert su == (F(1, 2), F(0)), "qsqrt10 prior != 1/2"
        assert st == (F(1), F(0)), "qsqrt10 total mass != 1"
        for i in range(N):
            assert q_eq(q_add(u[i], ww[i]), p[i]), f"qsqrt10 world p mismatch at {i}"
        accs = []
        for a in range(A):
            acc = (F(0), F(0))
            for i in range(N):
                acc = q_add(acc, q_add(q_mul(u[i], (S[a][i], F(0))),
                                       q_mul(ww[i], (F(1) - S[a][i], F(0)))))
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

def verify_finite_world_bayesian_lower(lower, K, floor):
    """Finite-world Bayesian lower bound for m i.i.d. fully observed samples.

    All worlds share a common prior p over V (so the learner's knowledge of p
    gives no world-identifying information).  The prior over worlds is weights.
    The verifier enumerates ALL ordered m-sample sequences over 2*N outcomes
    (Y=1,V=v for v=0..N-1 then Y=0,V=v), computes the exact Bayes-optimal
    expected regret sum_seq min_a sum_j w_j Pr_j(seq) regret_j(a), and checks
    it equals value.  No sampling or floating point is used.
    """
    m = lower["m"]; assert isinstance(m, int) and m >= 1
    worlds = lower["worlds"]; weights = [P(x) for x in lower["weights"]]
    assert len(worlds) == len(weights) and len(weights) > 0
    assert all(x >= 0 for x in weights) and sum(weights) == 1
    N = 1 << K; A = K + 1
    data = []; regs = []; ps = []
    for wj in worlds:
        u, ww = parse_world(wj, K)
        accs = check_world(u, ww, K, floor)
        data.append((u, ww)); regs.append(regrets_from_accs(accs)); ps.append(p_of(u, ww))
    for pk in ps[1:]:
        assert pk == ps[0], "finite_world_bayesian_lower worlds must share identical p"
    # outcome probabilities per world: idx < N -> u[idx]; idx >= N -> w[idx-N]
    probs = []
    for u, ww in data:
        pr = list(u) + list(ww)
        assert sum(pr) == 1, "world outcome probabilities do not sum to 1"
        probs.append(pr)
    total = F(0); cnt = 0
    for seq in itertools.product(range(2 * N), repeat=m):
        cnt += 1
        best = None
        for a in range(A):
            s = F(0)
            for j, wt in enumerate(weights):
                pj = wt
                for o in seq: pj *= probs[j][o]
                if pj:
                    s += pj * regs[j][a]
            if best is None or s < best: best = s
        total += best
    assert cnt == (2 * N) ** m, "sample-space enumeration incomplete"
    assert total == P(lower["value"]), f"finite-world Bayesian L mismatch: computed {total}"
    return total

# ---------- upper-bound checks ----------
def parse_lam_entries(entries, J, label=""):
    lam = [F(0)] * J
    for ent in entries:
        assert len(ent) == 3, f"bad dual entry {label}: {ent}"
        j, num, den = ent
        assert isinstance(j, int) and 0 <= j < J, f"dual index out of range {label}: {j}/{J}"
        v = F(int(num), int(den))
        assert v >= 0, f"negative dual multiplier {label}: {v}"
        lam[j] += v
    return lam

def verify_decision_tree_rule(upper, K, floor):
    N = 1 << K; A = K + 1
    coef = action_coef(K)
    tree = upper["tree"]
    U = P(upper["value"])
    BG, Bg = base_constraints(K, floor)
    Jbase = len(BG)
    S, alpha, gamma = action_data(K)
    assert Jbase == 2 * N + 4 + K
    stack = [(tree, [])]
    leaf_count = 0; global_max = None
    while stack:
        node, path = stack.pop()
        if "q" in node or "dual" in node:
            assert "test" not in node and "left" not in node and "right" not in node, "leaf must not have children/test"
            assert "q" in node and "dual" in node, "leaf missing q/dual"
            q = [P(x) for x in node["q"]]
            assert len(q) == A and all(x >= 0 for x in q) and sum(q) == 1, f"bad leaf q at leaf {leaf_count}"
            dual = node["dual"]
            assert len(dual) == A, f"leaf {leaf_count}: need dual for every b=0..{K}"
            J = Jbase + len(path)
            cvecs = []
            for b in range(A):
                cvecs.append([coef[b][k] - sum(q[a] * coef[a][k] for a in range(A)) for k in range(2 * N)])
            for b in range(A):
                lam = parse_lam_entries(dual[b], J, f"leaf {leaf_count} b={b}")
                lhs = [F(0)] * (2 * N); val = F(0)
                for j, v in enumerate(lam):
                    if v == 0: continue
                    if j < 2 * N:
                        lhs[j] -= v
                    elif j == 2 * N:
                        for i in range(N): lhs[i] += v
                        val += v * F(1, 2)
                    elif j == 2 * N + 1:
                        for i in range(N): lhs[i] -= v
                        val -= v * F(1, 2)
                    elif j == 2 * N + 2:
                        for i in range(N): lhs[N + i] += v
                        val += v * F(1, 2)
                    elif j == 2 * N + 3:
                        for i in range(N): lhs[N + i] -= v
                        val -= v * F(1, 2)
                    elif j < Jbase:
                        jj = j - (2 * N + 4)
                        assert 0 <= jj < K
                        for i in range(N):
                            lhs[i] += v * (-S[1 + jj][i])
                            lhs[N + i] += v * (-(F(1) - S[1 + jj][i]))
                        val += v * (-P(floor))
                    else:
                        a, d = path[j - Jbase]
                        for i in range(N):
                            if a[i] != 0:
                                lhs[i] += v * a[i]
                                lhs[N + i] += v * a[i]
                        val += v * d
                assert lhs == cvecs[b], f"decision tree dual equality failed leaf {leaf_count} b={b}"
                assert val <= U, f"decision tree dual bound > U at leaf {leaf_count} b={b}: {val} > {U}"
                if global_max is None or val > global_max: global_max = val
            leaf_count += 1
        else:
            assert isinstance(node, dict) and set(node.keys()) == {"test", "left", "right"}, "bad internal node keys"
            test = node["test"]
            assert len(test) == N + 1, "test length must be N+1"
            c = [P(x) for x in test[:N]]; d = P(test[N])
            stack.append((node["right"], path + [([-x for x in c], -d)]))
            stack.append((node["left"], path + [(c, d)]))
    assert leaf_count > 0 and leaf_count == upper.get("n_leaves", leaf_count), f"leaf count mismatch: {leaf_count}"
    assert global_max is not None and global_max == U, f"upper value {U} not attained by leaf dual max {global_max}"
    return U

# ---------- polynomial helper for sample_rule_universal_bound ----------
def _poly_const(c):
    return {(0,) * 6: F(c)} if F(c) != 0 else {}

def _poly_var(i):
    e = [0] * 6; e[i] = 1
    return {tuple(e): F(1)}

def _poly_add(a, b):
    r = defaultdict(F, a)
    for m, v in b.items(): r[m] += v
    return {m: v for m, v in r.items() if v}

def _poly_sub(a, b):
    return _poly_add(a, {m: -v for m, v in b.items()})

def _poly_mul(a, b):
    r = defaultdict(F)
    for m, v in a.items():
        for n, w in b.items():
            r[tuple(m[i] + n[i] for i in range(6))] += v * w
    return {m: v for m, v in r.items() if v}

def _poly_scale(a, c):
    c = F(c)
    return {m: v * c for m, v in a.items() if v * c != 0}

def _poly_sum(items):
    r = {}
    for p in items: r = _poly_add(r, p)
    return r

def verify_sample_rule_universal_bound(upper, K, floor):
    """Exact universal upper bound for an explicit single-sample rule (K=2, m=1).

    The verifier works in the polynomial ring of free variables
    (u1,u2,u3,w1,w2,w3), with u0=1/2-u1-u2-u3 and w0=1/2-w1-w2-w3
    (imposing sum u=sum w=1/2 on all feasible worlds).  It re-derives from
    the rule table:
      sum_a A_a = 1,  y1=x+t, y2=x-t, t=A1-A2,
      rule_score = 2*E[acc_rule]-1 = x + t^2,
      2*(2/5-t) = (y2-1/5)+2*A2+2*(u0+w3),
      2*(2/5+t) = (y1-1/5)+2*A1+2*(u0+w3).
    Since A1,A2,u0,w3 >= 0 and floor gives y1,y2 >= 1/5, the last two
    identities prove t <= 2/5 (t>=0) or -t <= 2/5 (t<=0), hence |t|<=2/5.
    Then max(x,y1,y2)=x+|t| and regret = 1/2(|t|-t^2) <= 3/25:
      6/25 - (s-s^2) = (2/5-s)(3/5-s) >= 0 for 0<=s<=2/5.
    All identities and coverage are checked exactly.
    """
    assert K == 2 and floor == F(3, 5), "sample_rule_universal_bound is for K=2 floor=3/5"
    assert upper.get("m", 1) == 1, "sample_rule_universal_bound is for m=1"
    rule = upper["rule"]
    N = 4; A = 3
    assert len(rule) == 2 * N, "rule table must cover all 8 sample outcomes"
    assert all(isinstance(a, int) and 0 <= a < A for a in rule), "rule action out of range"
    # free variables u1,u2,u3,w1,w2,w3
    u = [None] * 4; w = [None] * 4
    v = [_poly_var(i) for i in range(6)]
    u[1], u[2], u[3] = v[0], v[1], v[2]
    w[1], w[2], w[3] = v[3], v[4], v[5]
    u[0] = _poly_sub(_poly_const(F(1, 2)), _poly_sum([u[1], u[2], u[3]]))
    w[0] = _poly_sub(_poly_const(F(1, 2)), _poly_sum([w[1], w[2], w[3]]))
    z = [_poly_sub(u[i], w[i]) for i in range(4)]
    S, alpha, gamma = action_data(K)
    y = []
    for a in range(A):
        y.append(_poly_sum([_poly_scale(z[i], gamma[a][i]) for i in range(4)]))
    Aacc = [{} for _ in range(A)]
    for idx, a in enumerate(rule):
        # idx 0..3: Y=1, V=state idx probability u[idx]
        # idx 4..7: Y=0, V=state idx-4 probability w[idx-4]
        var = u[idx] if idx < N else w[idx - N]
        Aacc[a] = _poly_add(Aacc[a], var)
    assert _poly_add(_poly_add(Aacc[0], Aacc[1]), Aacc[2]) == _poly_const(1), "rule weights do not sum to 1"
    rule_score = _poly_sum([_poly_mul(Aacc[a], y[a]) for a in range(A)])
    t = _poly_sub(Aacc[1], Aacc[2])
    assert t == _poly_scale(_poly_sub(y[1], y[2]), F(1, 2)), "t != (y1-y2)/2"
    assert y[1] == _poly_add(y[0], t), "y1 != x+t"
    assert y[2] == _poly_sub(y[0], t), "y2 != x-t"
    assert rule_score == _poly_add(y[0], _poly_mul(t, t)), "rule_score != x+t^2"
    # nonnegativity decomposition identities
    term_pos = _poly_add(_poly_add(_poly_sub(y[2], _poly_const(F(1, 5))),
                                   _poly_scale(Aacc[2], 2)),
                         _poly_scale(_poly_add(u[0], w[3]), 2))
    assert _poly_scale(_poly_sub(_poly_const(F(2, 5)), t), 2) == term_pos, "positivity identity failed"
    term_neg = _poly_add(_poly_add(_poly_sub(y[1], _poly_const(F(1, 5))),
                                   _poly_scale(Aacc[1], 2)),
                         _poly_scale(_poly_add(u[0], w[3]), 2))
    assert _poly_scale(_poly_add(_poly_const(F(2, 5)), t), 2) == term_neg, "negativity identity failed"
    # scalar final identity sanity (exact rationals)
    assert F(6, 25) - (F(2, 5) - F(2, 5) ** 2) == 0
    # The decomposition terms are nonnegative:
    # y2-1/5,y1-1/5 >=0 are judge-floor slacks; A1,A2,u0,w3 are sums of
    # nonnegative sample/world masses.  Hence |t|<=2/5 and regret<=3/25.
    assert P(upper["value"]) == F(3, 25), "claimed universal bound must be 3/25"
    return F(3, 25)

# ---------- item checkers ----------
def verify_item(it, cert):
    K = it["K"]; floor = P(it["floor"]); A = K + 1
    low = it["lower"]
    if low["type"] == "adversary_rand":
        Lv = verify_adversary_rand(low, K, floor)
    elif low["type"] == "qsqrt10_adversary":
        Lv, _ = verify_qsqrt10_adversary(low, K, floor)
    elif low["type"] == "finite_world_bayesian_lower":
        Lv = verify_finite_world_bayesian_lower(low, K, floor)
    else:
        raise AssertionError("unknown lower type " + low["type"])
    if "upper" not in it:
        # lower-only new item; upper is an old cited bound, not a new round-5 certificate
        assert isinstance(Lv, F) and it.get("exact") is False
        Uv = P(it["value"]["upper_rational"])
        assert Lv < Uv, f"item {it['id']}: need L<U, got L={Lv}, U={Uv}"
        if "previous_round4_lower" in it:
            prevL = P(it["previous_round4_lower"])
            assert Lv > prevL, f"{it['id']}: new lower {Lv} not strictly above previous {prevL}"
        print(f"[PASS] {it['id']}: K={K} floor={floor} L={Lv} < cited U={Uv} exact=False status={it['status']}", flush=True)
        return Lv, Uv
    up = it["upper"]
    if up["type"] == "decision_tree_rule":
        Uv = verify_decision_tree_rule(up, K, floor)
    elif up["type"] == "sample_rule_universal_bound":
        Uv = verify_sample_rule_universal_bound(up, K, floor)
    else:
        raise AssertionError("unknown upper type " + up["type"])
    if not isinstance(Lv, tuple):
        if it.get("exact"):
            assert Lv == Uv, f"item {it['id']} marked exact but L={Lv} != U={Uv}"
        else:
            assert Lv < Uv, f"item {it['id']}: need L<U, got L={Lv}, U={Uv}"
        if "value" in it and isinstance(it["value"], dict):
            if "lower_rational" in it["value"]:
                assert P(it["value"]["lower_rational"]) == Lv, "value lower mismatch"
            if "upper_rational" in it["value"]:
                assert P(it["value"]["upper_rational"]) == Uv, "value upper mismatch"
        if "previous_round4_lower" in it:
            prevL = P(it["previous_round4_lower"])
            if Lv != prevL:
                assert Lv > prevL, f"{it['id']}: new lower {Lv} below previous {prevL}"
        if "previous_round4_upper" in it:
            prevU = P(it["previous_round4_upper"])
            assert Uv <= prevU, f"{it['id']}: new upper {Uv} exceeds previous {prevU}"
        if it["id"] == "K3_floor_rand":
            assert Uv < P(it["previous_round4_upper"]), "K3 upper must strictly improve round4"
        if it["id"] == "K5_floor_rand":
            assert Lv > F(4, 15), "K5 new lower must strictly exceed 4/15"
            assert Lv == F(268117, 1000000), "K5 lower value mismatch"
        print(f"[PASS] {it['id']}: K={K} floor={floor} L={Lv} U={Uv} exact={it.get('exact')} status={it['status']}", flush=True)
    else:
        # algebraic lower in Q(sqrt(10)) (used by P1 baseline lower)
        assert it.get("exact") is False
        assert q_sign(q_sub((Uv, F(0)), Lv)) > 0, "need L < U"
        val = it.get("value", {})
        if "upper_rational" in val:
            assert P(val["upper_rational"]) == Uv, "value upper mismatch"
        if "lower_qsqrt10" in val:
            assert Q(val["lower_qsqrt10"]) == Lv, "value lower mismatch"
        assert P(it["previous_round4_upper"]) == Uv or Uv <= P(it["previous_round4_upper"])
        if it["id"] == "K3_floor_rand":
            assert Uv < P(it["previous_round4_upper"]), "K3 upper must strictly improve round4 upper"
            gap_new = q_sub((Uv, F(0)), Lv)
            gap_old = q_sub((P(it["previous_round4_upper"]), F(0)), Lv)
            assert q_sign(gap_new) > 0, "K3 gap must be positive"
            assert q_sign(q_sub(gap_old, gap_new)) > 0, "K3 gap must strictly improve"
            if "gap_le_0_005" in it:
                le = q_sign(q_sub(gap_new, (F(1, 200), F(0)))) <= 0
                assert bool(it["gap_le_0_005"]) == le, "gap_le_0_005 flag mismatch"
        if "aux_rational_lower" in it:
            aux = it["aux_rational_lower"]
            assert aux["type"] == "adversary_rand"
            Laux = verify_adversary_rand(aux, K, floor)
            assert q_sign(q_sub(Lv, (Laux, F(0)))) >= 0, "aux rational lower exceeds algebraic lower"
        print(f"[PASS] {it['id']}: K={K} floor={floor} L={Lv[0]}+{Lv[1]}*sqrt(10) U={Uv} exact=False status={it['status']}", flush=True)
    return Lv, Uv

def verify_cert5(path):
    t0 = time.time()
    cert = json.load(open(path, encoding="utf-8"))
    for key in ("meta", "baseline_refs", "items", "not_done"):
        assert key in cert, "missing top-level key " + key
    # baseline SHA256 checks
    refs = cert["baseline_refs"]
    got_paths = set()
    for br in refs:
        rel = br["path"]; h_exp = br["sha256"]
        assert len(h_exp) == 64, "bad baseline sha256 length"
        bpath = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(path)), rel))
        assert os.path.exists(bpath), f"baseline file missing: {bpath}"
        h = hashlib.sha256(open(bpath, "rb").read()).hexdigest()
        assert h == h_exp, f"baseline sha256 mismatch for {rel}: {h} != {h_exp}"
        if rel in EXPECTED_BASELINES:
            assert h == EXPECTED_BASELINES[rel], f"baseline hash differs from pinned expected for {rel}"
        got_paths.add(rel)
        print(f"[PASS] baseline sha256 {rel}: {h}", flush=True)
    for rel in EXPECTED_BASELINES:
        assert rel in got_paths, f"missing baseline ref {rel}"
    byid = {}
    for it in cert["items"]:
        assert it["id"] not in byid, "duplicate item id"
        byid[it["id"]] = it
        verify_item(it, cert)
    assert set(byid) == {"K3_floor_rand", "K5_floor_rand", "K2_floor_m1", "K2_floor_m2"}, "unexpected item set"
    # baseline P1 lower check included in item
    # P2 m=1 exact closure and previous comparison
    m1 = byid["K2_floor_m1"]
    assert m1["exact"] is True and P(m1["value"]["lower_rational"]) == F(3, 25) and P(m1["value"]["upper_rational"]) == F(3, 25)
    m2 = byid["K2_floor_m2"]
    assert P(m2["previous_round4_lower"]) == F(2, 27)
    assert P(m2["value"]["lower_rational"]) > F(2, 27), "K2 m=2 lower must strictly exceed 2/27"
    # not_done labels present
    nd = {x["id"]: x for x in cert["not_done"]}
    for need in ("K2_floor_m3", "K3_floor_m1", "K3_floor_m2", "K6_floor_rand", "K7_floor_rand", "general_K_rand"):
        assert need in nd and nd[need]["status"] == "not_done", f"missing not_done entry {need}"
    print(f"ALL PASS: round-5 certificates verified in {time.time()-t0:.2f}s; not_done entries={len(nd)}", flush=True)
    return True

if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "certificates5.json")
    verify_cert5(path)