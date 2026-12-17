#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_cert4.py — 独立验证 certificates4.json（总攻轮）。
纯 Python 标准库（json/sys/os/hashlib/fractions）；不 import solve4.py，不调用 scipy/linprog。
支持:
  下界: adversary_rand, qsqrt10_adversary, audit_two_world_lower
  上界: const_rule, decision_tree_rule
另验证:
  - 前三轮基线证书 SHA256（a1_unlabeled/doubao certificates.json, a1x certificates2.json, r3 certificates3.json）；
  - K4 floor 精确闭合 3/10、P1 K3 gap<=0.01、P2 审计标签 m=1,2,3 下界、K6/K7 常规则精确对偶。
"""
import json, sys, os, hashlib, time
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))

EXPECTED_BASELINES = {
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

# ---------- Q(sqrt(10)) ----------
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
    N = 1 << K; A = K + 1
    return [[S[a][v] for v in range(N)] + [F(1) - S[a][v] for v in range(N)] for a in range(A)]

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
            assert q_eq(q_add(u[i], ww[i]), p[i]), f"qsqrt10 world p mismatch at {i}"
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

def verify_audit_two_world_lower(lower, K, floor):
    """Two-world audit-label lower bound by exact overlap argument.

    Two worlds share prior p over K-judge votes and have joint labelled masses
    (u_i,w_i) each summing to 1/2.  If on the common support the two worlds
    assign equal per-coordinate mass, then on the all-overlap sample event
    (probability overlap_mass^m under both worlds) the posterior is unchanged
    and the symmetrized Bayes risk is avg_min_regret.  Hence any randomized
    rule has worst-world expected regret >= avg_min_regret*overlap_mass^m.
    """
    worlds = lower["worlds"]
    assert len(worlds) == 2, "audit_two_world_lower requires exactly 2 worlds"
    m = lower["m"]; assert isinstance(m, int) and m >= 1
    N = 1 << K
    ps = []; data = []; accs_all = []
    for wj in worlds:
        u, ww = parse_world(wj, K)
        accs = check_world(u, ww, K, floor)
        ps.append(p_of(u, ww)); data.append((u, ww)); accs_all.append(accs)
    assert ps[0] == ps[1], "two audit worlds must share identical p"
    # overlap coordinate distributions (N Y=1 coordinates, then N Y=0 coordinates)
    overlap_mass = F(0)
    for coord in range(2 * N):
        i = coord % N; side = coord // N
        p0 = data[0][side][i]; p1 = data[1][side][i]
        if p0 > 0 and p1 > 0:
            assert p0 == p1, f"overlap coordinate {coord} masses differ: {p0} vs {p1}"
            overlap_mass += p0
    assert overlap_mass == P(lower["overlap_mass"]), f"overlap mass mismatch: {overlap_mass}"
    avg_min = []
    A = K + 1
    for a in range(A):
        avg_min.append((regrets_from_accs(accs_all[0])[a] + regrets_from_accs(accs_all[1])[a]) / 2)
    mn = min(avg_min)
    assert mn == P(lower["avg_min_regret"]), f"avg_min_regret mismatch: {mn}"
    L = mn * (overlap_mass ** m)
    assert L == P(lower["value"]), f"audit_two_world_lower value mismatch: computed {L}"
    return L, None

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

def verify_const_rule_upper(upper, K, floor):
    S, alpha, gamma = action_data(K)
    N = 1 << K; A = K + 1
    G, g = base_constraints(K, floor)
    coef = action_coef(K)
    q = [P(x) for x in upper["q"]]
    assert len(q) == A and all(x >= 0 for x in q) and sum(q) == 1, "bad q"
    bound_max = None
    seen_b = set()
    # precompute nonzero positions of G rows to speed exact dual equality
    row_nz = [[(k, val) for k, val in enumerate(row) if val != 0] for row in G]
    for bb in upper["b_bounds"]:
        b = bb["b"]
        assert isinstance(b, int) and 0 <= b < A and b not in seen_b, "bad/duplicate b"
        seen_b.add(b)
        lam = parse_lam_entries(bb["lam"], len(G), f"const_rule b={b}")
        c = [coef[b][k] - sum(q[a] * coef[a][k] for a in range(A)) for k in range(2 * N)]
        lhs = [F(0)] * (2 * N)
        for j, v in enumerate(lam):
            if v != 0:
                for k, val in row_nz[j]:
                    lhs[k] += v * val
        assert lhs == c, f"dual equality failed at b={b}"
        val = sum(lam[j] * g[j] for j in range(len(G)))
        assert val == P(bb["bound"]), f"dual bound mismatch b={b}: {val}"
        if bound_max is None or val > bound_max: bound_max = val
    assert seen_b == set(range(A)), "const_rule must cover every b=0..K"
    assert bound_max is not None and P(upper["value"]) == bound_max, "upper value != max over b"
    return bound_max

def verify_decision_tree_rule(upper, K, floor):
    N = 1 << K; A = K + 1
    coef = action_coef(K)
    tree = upper["tree"]
    U = P(upper["value"])
    BG, Bg = base_constraints(K, floor)
    Jbase = len(BG)
    S, alpha, gamma = action_data(K)
    # Verify base_constraints layout assumptions used by sparse evaluator.
    assert Jbase == 2 * N + 4 + K
    stack = [(tree, [])]
    leaf_count = 0
    global_max = None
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
            # precompute difference vectors c_b = coef[b] - sum_a q[a]*coef[a]
            cvecs = []
            for b in range(A):
                cvecs.append([coef[b][k] - sum(q[a] * coef[a][k] for a in range(A)) for k in range(2 * N)])
            for b in range(A):
                lam = parse_lam_entries(dual[b], J, f"leaf {leaf_count} b={b}")
                lhs = [F(0)] * (2 * N)
                val = F(0)
                for j, v in enumerate(lam):
                    if v == 0: continue
                    if j < 2 * N:
                        lhs[j] -= v
                        # g=0
                    elif j == 2 * N:       # sum u <= 1/2
                        for i in range(N): lhs[i] += v
                        val += v * F(1, 2)
                    elif j == 2 * N + 1:   # -sum u <= -1/2
                        for i in range(N): lhs[i] -= v
                        val -= v * F(1, 2)
                    elif j == 2 * N + 2:   # sum w <= 1/2
                        for i in range(N): lhs[N + i] += v
                        val += v * F(1, 2)
                    elif j == 2 * N + 3:   # -sum w <= -1/2
                        for i in range(N): lhs[N + i] -= v
                        val -= v * F(1, 2)
                    elif j < Jbase:        # floor row for judge j - (2N+4)
                        jj = j - (2 * N + 4)
                        assert 0 <= jj < K
                        for i in range(N):
                            lhs[i] += v * (-S[1 + jj][i])
                            lhs[N + i] += v * (-(F(1) - S[1 + jj][i]))
                        val += v * (-P(floor))
                    else:                  # path inequality a.p <= d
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
            c = [P(x) for x in test[:N]]
            d = P(test[N])
            stack.append((node["right"], path + [([-x for x in c], -d)]))
            stack.append((node["left"], path + [(c, d)]))
    assert leaf_count > 0 and leaf_count == upper.get("n_leaves", leaf_count), f"leaf count mismatch: {leaf_count}"
    assert global_max is not None and global_max == U, f"upper value {U} not attained by leaf dual max {global_max}"
    return U

# ---------- item checkers ----------
def verify_item(it, prev_items):
    K = it["K"]; floor = it["floor"]; A = K + 1
    low = it["lower"]; up = it["upper"]
    if low["type"] == "adversary_rand":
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
            assert q_sign(q_sub(Lv, (Laux, F(0)))) >= 0, "aux rational lower exceeds algebraic lower"
    if up["type"] == "const_rule":
        Uv = verify_const_rule_upper(up, K, floor)
    elif up["type"] == "decision_tree_rule":
        Uv = verify_decision_tree_rule(up, K, floor)
    else:
        raise AssertionError("unknown upper type " + up["type"])
    if isinstance(Lv, tuple):
        assert it["exact"] is False
        assert q_sign(q_sub((Uv, F(0)), Lv)) > 0, "need lower < upper"
        assert P(it["value"]["upper_rational"]) == Uv, "item value upper mismatch"
        if it["id"] == "K3_floor_rand":
            # exact check U - L0 <= 1/100 in Q(sqrt(10))
            # L0 = (22 - 4 sqrt(10))/45
            # gap = U - L0 - 1/100 <= 0
            gap_expr = q_sub((Uv, F(0)), (F(22, 45), F(-4, 45)))
            gap_expr = q_sub(gap_expr, (F(1, 100), F(0)))
            assert q_sign(gap_expr) <= 0, "K3 gap exceeds 0.01"
    else:
        assert Lv <= Uv, f"lower {Lv} > upper {Uv}"
        if it["exact"]:
            assert Lv == Uv, f"item marked exact but L={Lv} != U={Uv}"
        if it.get("status", "").startswith("bounded"):
            assert Lv < Uv, "bounded item must have L<U"
        if "value" in it and isinstance(it["value"], dict):
            if "lower_rational" in it["value"]:
                assert P(it["value"]["lower_rational"]) == Lv, "item value lower mismatch"
            if "upper_rational" in it["value"]:
                assert P(it["value"]["upper_rational"]) == Uv, "item value upper mismatch"
    if "previous_round3_lower" in it and not isinstance(Lv, tuple):
        prevL = P(it["previous_round3_lower"])
        if Lv != prevL:
            assert Lv > prevL, f"new lower {Lv} not strictly above round3 lower {prevL}"
    if "previous_round3_upper" in it:
        prevU = P(it["previous_round3_upper"])
        assert Uv <= prevU, f"new upper {Uv} exceeds round3 upper {prevU}"
        if it["id"] == "K3_floor_rand":
            assert Uv < prevU, "K3 upper must strictly improve round3"
    if it["id"] == "K4_floor_rand":
        assert Lv == F(3, 10) and Uv == F(3, 10) and it["exact"] is True
    if it["id"] == "K5_floor_rand":
        assert Lv == F(4, 15) and Uv == F(8, 23)
    if isinstance(Lv, tuple):
        Ltxt = f"{Lv[0]}+{Lv[1]}*sqrt(10)"
    else:
        Ltxt = str(Lv)
    print(f"[PASS] {it['id']}: K={K} floor={floor} {it['rule_type']} scope={it['scope']} "
          f"L={Ltxt} U={Uv} exact={it['exact']} status={it['status']}", flush=True)
    return Lv, Uv

def verify_p2_audit(cert):
    by_id = {it["id"]: it for it in cert["items"]}
    seen = set()
    for it in cert.get("p2_audit_items", []):
        assert it["id"] not in seen, "duplicate p2 audit id"; seen.add(it["id"])
        K = it["K"]; floor = cert["meta"]["floor"]
        assert K in (2, 3) and it["m"] in (1, 2, 3)
        assert it["rule_type"] == "randomized_audit_labels"
        assert it["scope"] == "global_audit_labels"
        low = it["lower"]
        assert low["type"] == "audit_two_world_lower"
        Lv, _ = verify_audit_two_world_lower(low, K, floor)
        assert Lv == P(it["lower_value"]), "p2 lower_value mismatch"
        assert it["upper_source"] in by_id, "p2 upper source missing"
        src = by_id[it["upper_source"]]
        assert src["K"] == K
        Uv = P(it["upper_value"])
        if "upper_rational" in src["value"]:
            assert P(src["value"]["upper_rational"]) == Uv, "p2 upper value mismatch"
        elif isinstance(src["value"], str):
            assert P(src["value"]) == Uv
        assert Lv < Uv, "p2 lower must be below upper"
        print(f"[PASS] P2 audit {it['id']}: K={K} m={it['m']} L={Lv} <= U={Uv} (source {it['upper_source']})", flush=True)
    assert len(seen) == 6, "expected 6 P2 audit entries (K=2,3; m=1,2,3)"

def verify_const_rule_items(cert):
    seen = set()
    for it in cert.get("const_rule_items", []):
        assert it["id"] not in seen; seen.add(it["id"])
        K = it["K"]; floor = it["floor"]
        up = it["upper"]
        assert up["type"] == "const_rule"
        Uv = verify_const_rule_upper(up, K, floor)
        assert Uv == P(it["value"]), "const_rule_items value mismatch"
        assert up["q"] == it["q"]
        if it["id"] == "K6_floor_const_rule":
            assert Uv == F(1, 3)
        if it["id"] == "K7_floor_const_rule":
            assert Uv == F(42, 115)
        print(f"[PASS] const rule {it['id']}: K={K} q={it['q']} exact dual optimum={Uv}", flush=True)
    assert seen == {"K6_floor_const_rule", "K7_floor_const_rule"}

def verify_cert4(path):
    t0 = time.time()
    cert = json.load(open(path, encoding="utf-8"))
    for key in ("meta", "baseline_refs", "items", "const_rule_items", "p2_audit_items"):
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
    print(f"Round-4 new items: {len(cert['items'])}, const_rule_items: {len(cert['const_rule_items'])}, "
          f"p2_audit_items: {len(cert['p2_audit_items'])}", flush=True)
    for it in cert["items"]:
        verify_item(it, cert["items"])
    verify_const_rule_items(cert)
    verify_p2_audit(cert)
    print(f"ALL PASS: round-4 certificates verified in {time.time()-t0:.2f}s", flush=True)
    return True

if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "certificates4.json")
    verify_cert4(path)