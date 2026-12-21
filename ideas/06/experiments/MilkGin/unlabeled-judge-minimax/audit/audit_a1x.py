"""Independent audit of round-2 (A1-X) deliverables; does not import their verifier."""
from __future__ import annotations

import csv
import json
import sys
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "a1x_output"
R1 = HERE.parent / "a1-unlabeled-judge-regret" / "doubao_output"
cert = json.load(open(OUT / "certificates2.json", encoding="utf-8"))
cert1 = json.load(open(R1 / "certificates.json", encoding="utf-8"))

fails = []
def check(cond, msg):
    if not cond:
        fails.append(msg); print("FAIL:", msg)

def states(K): return [tuple((i >> (K - 1 - j)) & 1 for j in range(K)) for i in range(1 << K)]

def M_of(K):
    st = states(K); N = 1 << K
    maj = [F(1) if 2 * sum(v) > K else (F(0) if 2 * sum(v) < K else F(1, 2)) for v in st]
    M = [maj]
    for j in range(K): M.append([F(v[j]) for v in st])
    return M

def acc(M, u, w):
    return [sum(u[i] * M[a][i] + w[i] * (1 - M[a][i]) for i in range(len(u))) for a in range(len(M))]

def feasible(K, M, u, w, floor):
    if not (all(x >= 0 for x in u + w) and sum(u) == F(1, 2) and sum(u) + sum(w) == 1):
        return None
    a = acc(M, u, w)
    if floor is not None and any(a[1 + j] < floor for j in range(K)):
        return None
    return a

def qadd(x, y): return (x[0] + y[0], x[1] + y[1])
def qsub(x, y): return (x[0] - y[0], x[1] - y[1])
def qmul(x, y): return (x[0] * y[0] + 10 * x[1] * y[1], x[0] * y[1] + x[1] * y[0])
def qsign(x):
    a, b = x
    if a == 0 and b == 0: return 0
    if a >= 0 and b >= 0: return 1
    if a <= 0 and b <= 0: return -1
    if a > 0: return 1 if a * a > 10 * b * b else (-1 if a * a < 10 * b * b else 0)
    return 1 if 10 * b * b > a * a else (-1 if 10 * b * b < a * a else 0)
def Q(pair): return (F(str(pair[0])), F(str(pair[1])))

# 0. baseline equality with round-1 audited certificate
check(cert["witness_round1"] == cert1["witness"], "round-2 witness_round1 != round-1 witness")
check(cert["baseline_check"]["witness"] == cert1["witness"], "baseline_check witness mismatch")
check(cert["baseline_check"]["items"] == cert1["items"], "baseline_check items != round-1 items")
check(cert["baseline_check"]["n_items"] == 14, "baseline n_items != 14")

def base_G(K, floor):
    N = 1 << K; M = M_of(K)
    G = []; g = []
    for i in range(2 * N):
        row = [F(0)] * (2 * N); row[i] = F(-1); G.append(row); g.append(F(0))
    for sel, sign in ((slice(0, N), 1), (slice(0, N), -1), (slice(N, 2 * N), 1), (slice(N, 2 * N), -1)):
        row = [F(0)] * (2 * N)
        for i in range(sel.start, sel.stop): row[i] = F(sign)
        G.append(row); g.append(F(1, 2) * sign)
    if floor is not None:
        for j in range(1, K + 1):
            row = [F(0)] * (2 * N)
            for i in range(N):
                row[i] = -M[j][i]; row[N + i] = -(1 - M[j][i])
            G.append(row); g.append(-floor)
    return G, g

def coef(K, a):
    M = M_of(K); N = 1 << K
    return [M[a][i] for i in range(N)] + [1 - M[a][i] for i in range(N)]

def lam_list(entries, J):
    lam = [F(0)] * J
    for j, num, den in entries:
        assert 0 <= j < J
        v = F(int(num), int(den)); assert v >= 0
        lam[j] += v
    return lam

# 1. new items
new_items = {it["id"]: it for it in cert["items"]}
check(set(new_items) == {"K3_floor_rand", "K4_floor_det", "K5_floor_det", "K6_floor_det"}, f"unexpected item ids {set(new_items)}")

# 1a. deterministic general-K instances K=4,5,6
for K in (4, 5, 6):
    it = new_items[f"K{K}_floor_det"]; floor = F(3, 5); M = M_of(K); A = K + 1; N = 1 << K
    low = it["lower"]; check(low["type"] == "det_worlds", f"K{K} lower type")
    ps = set(); parsed = []
    for ww in low["worlds"]:
        u = [F(x) for x in ww["u"]]; v = [F(x) for x in ww["w"]]
        a = feasible(K, M, u, v, floor)
        check(a is not None, f"K{K} det world infeasible")
        ps.add(tuple(u[i] + v[i] for i in range(N)))
        if a: m = max(a); parsed.append([m - x for x in a])
    check(len(ps) == 1, f"K{K} det worlds share p?")
    L = min(max(r[a] for r in parsed) for a in range(A))
    check(L == F(2, 5), f"K{K} det L {L} != 2/5")
    up = it["upper"]; check(up["type"] == "const_rule", f"K{K} upper type")
    q = [F(x) for x in up["q"]]
    check(all(x >= 0 for x in q) and sum(q) == 1, f"K{K} bad q")
    G, g = base_G(K, floor)
    bs = [bb["b"] for bb in up["b_bounds"]]
    check(sorted(bs) == list(range(A)), f"K{K} b_bounds incomplete")
    vals = {}
    for bb in up["b_bounds"]:
        b = bb["b"]; lam = lam_list(bb["lam"], len(G))
        cb = coef(K, b)
        c = [cb[k] - sum(q[a] * coef(K, a)[k] for a in range(A)) for k in range(2 * N)]
        for k in range(2 * N):
            check(sum(lam[j] * G[j][k] for j in range(len(G))) == c[k], f"K{K} dual eq fail b={b} k={k}")
        val = sum(lam[j] * g[j] for j in range(len(G)))
        check(val == F(bb["bound"]), f"K{K} bound mismatch b={b}")
        vals[b] = val
    check(max(vals.values()) == F(2, 5), f"K{K} upper {max(vals.values())} != 2/5")
    check(it["exact"] is True and F(str(it["value"])) == F(2, 5), f"K{K} value/exact mismatch")
    print(f"[ok] K={K} det global = 2/5 (certificate recomputed)")

# 1b. K3_floor_rand
it = new_items["K3_floor_rand"]; K = 3; floor = F(3, 5); M = M_of(3); A = 4; N = 8
# lower
low = it["lower"]; check(low["type"] == "qsqrt10_adversary", "K3 lower type")
pp = [Q(x) for x in low["p"]]; wts = [Q(x) for x in low["weights"]]
check(all(qsign(x) >= 0 for x in wts), "q10 neg weight")
sw = (F(0), F(0))
for x in wts: sw = qadd(sw, x)
check(sw == (F(1), F(0)), "q10 weights sum")
EM = (F(0), F(0)); groups = {}
for wt, ww in zip(wts, low["worlds"]):
    u = [Q(x) for x in ww["u"]]; v = [Q(x) for x in ww["w"]]
    check(all(qsign(x) >= 0 for x in u + v), "q10 neg mass")
    su = (F(0), F(0)); st = (F(0), F(0))
    for x in u: su = qadd(su, x)
    for x in u + v: st = qadd(st, x)
    check(su == (F(1, 2), F(0)) and st == (F(1), F(0)), "q10 mass sums")
    for i in range(N): check(qadd(u[i], v[i]) == pp[i], "q10 p mismatch")
    aa = []
    for a in range(A):
        s = (F(0), F(0))
        for i in range(N):
            s = qadd(s, qadd(qmul(u[i], (M[a][i], F(0))), qmul(v[i], (1 - M[a][i], F(0)))))
        aa.append(s)
    for j in range(K): check(qsign(qsub(aa[1 + j], (floor, F(0)))) >= 0, f"q10 floor judge {j}")
    mb = aa[0]
    for x in aa[1:]:
        if qsign(qsub(x, mb)) > 0: mb = x
    EM = qadd(EM, qmul(wt, mb))
    pk = tuple(pp[i] for i in range(N))
    groups.setdefault(pk, [(F(0), F(0))] * A)
    for a in range(A): groups[pk][a] = qadd(groups[pk][a], qmul(wt, aa[a]))
maxE = (F(0), F(0))
for vv in groups.values():
    mm = vv[0]
    for x in vv[1:]:
        if qsign(qsub(x, mm)) > 0: mm = x
    maxE = qadd(maxE, mm)
L = qsub(EM, maxE)
check(L == Q(low["value"]), f"q10 lower mismatch {L} vs {low['value']}")
print("[ok] K3 rand lower recomputed:", L[0], "+", L[1], "*sqrt(10) =", round(float(L[0]) + float(L[1]) * 10 ** 0.5, 10))

# upper decision tree
up = it["upper"]; check(up["type"] == "decision_tree_rule", "upper type")
U = F(up["value"]); BG, Bg = base_G(3, floor)
stack = [(up["tree"], [])]
leaf_count = 0; global_max = None
while stack:
    node, path = stack.pop()
    if "q" in node:
        check(set(node.keys()) == {"q", "dual"}, f"leaf keys {set(node.keys())}")
        q = [F(x) for x in node["q"]]
        check(len(q) == A and all(x >= 0 for x in q) and sum(q) == 1, "bad leaf q")
        G = [row[:] for row in BG]; g = list(Bg)
        for a, d in path:
            row = [F(0)] * (2 * N)
            for i in range(N): row[i] = a[i]; row[N + i] = a[i]
            G.append(row); g.append(d)
        J = len(G)
        check(len(node["dual"]) == A, "leaf dual len")
        for b in range(A):
            lam = lam_list(node["dual"][b], J)
            cb = coef(3, b)
            c = [cb[k] - sum(q[a] * coef(3, a)[k] for a in range(A)) for k in range(2 * N)]
            for k in range(2 * N):
                if sum(lam[j] * G[j][k] for j in range(J)) != c[k]:
                    check(False, f"tree dual eq fail leaf {leaf_count} b={b} k={k}"); break
            val = sum(lam[j] * g[j] for j in range(J))
            check(val <= U, f"tree dual val {val} > U at leaf {leaf_count} b={b}")
            global_max = val if global_max is None or val > global_max else global_max
        leaf_count += 1
    else:
        check(set(node.keys()) == {"test", "left", "right"}, f"internal keys {set(node.keys())}")
        test = node["test"]; check(len(test) == N + 1, "test length")
        c = [F(str(x)) for x in test[:N]]; d = F(str(test[N]))
        stack.append((node["right"], path + [([-x for x in c], -d)]))
        stack.append((node["left"], path + [(c, d)]))
check(leaf_count == 530, f"leaf count {leaf_count}")
check(global_max == U, f"tree max {global_max} != U {U}")
check(U < F(24, 100) and U == F(149927829, 625000000), f"U {U}")
print(f"[ok] K3 rand upper tree: {leaf_count} leaves, exact max dual = {U} = {float(U):.10f}")

# results.csv consistency (basic)
rows = list(csv.DictReader(open(OUT / "results2.csv", encoding="utf-8")))
check(len(rows) == 17, f"results2 rows {len(rows)}")
p1rows = [r for r in rows if r["variant"] == "floor_3_5" and r["rule_type"] == "randomized" and r["K"] == "3"]
check(len(p1rows) == 1 and p1rows[0]["status"] == "bounded_improved_round2", "results P1 row")
check(p1rows[0]["U"] == "149927829/625000000", "results P1 U")
for r in rows:
    if r["variant"] == "floor_3_5" and r["K"] in ("4", "5", "6") and r["rule_type"] == "deterministic" and r["scope"] == "global":
        check(r["exact"] == "true" and r["L"] == "2/5" and r["U"] == "2/5", f"results K{r['K']} det")

print("FAILS:", len(fails))
sys.exit(1 if fails else 0)
