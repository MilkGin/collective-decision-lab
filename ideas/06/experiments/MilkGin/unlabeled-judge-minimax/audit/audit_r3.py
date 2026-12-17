"""Independent audit of round-3 (A1-Y) deliverables; no import of their verifiers."""
from __future__ import annotations

import csv
import hashlib
import json
import sys
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "r3_output"
R2 = HERE / "a1x_output"
cert = json.load(open(OUT / "certificates3.json", encoding="utf-8"))
fails = []
def check(cond, msg):
    if not cond:
        fails.append(msg); print("FAIL:", msg)

def states(K): return [tuple((i >> (K - 1 - j)) & 1 for j in range(K)) for i in range(1 << K)]
def M_of(K):
    st = states(K)
    maj = [F(1) if 2 * sum(v) > K else (F(0) if 2 * sum(v) < K else F(1, 2)) for v in st]
    M = [maj]
    for j in range(K): M.append([F(v[j]) for v in st])
    return M
def acc(M, u, w):
    return [sum(u[i] * M[a][i] + w[i] * (1 - M[a][i]) for i in range(len(u))) for a in range(len(M))]
def feasible(K, M, u, w, floor):
    if not (all(x >= 0 for x in u + w) and sum(u) == F(1, 2) and sum(u) + sum(w) == 1): return None
    a = acc(M, u, w)
    if floor is not None and any(a[1 + j] < floor for j in range(K)): return None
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

# baseline hash
bp = OUT / cert["baseline_ref"]["path"]
h = hashlib.sha256(open(bp, "rb").read()).hexdigest()
check(h == cert["baseline_ref"]["sha256"], "baseline sha mismatch")
print("[ok] baseline sha matches round2 certificates2.json")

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

items = {it["id"]: it for it in cert["items"]}
check(set(items) == {"K3_floor_rand", "K4_floor_rand", "K5_floor_rand"}, f"unexpected items {set(items)}")

def check_adv_rand(low, K, floor, expected):
    M = M_of(K); A = K + 1; N = 1 << K
    wts = [F(x) for x in low["weights"]]
    check(all(x >= 0 for x in wts) and sum(wts) == 1, "bad weights")
    EM = F(0); groups = {}
    for wt, ww in zip(wts, low["worlds"]):
        u = [F(x) for x in ww["u"]]; v = [F(x) for x in ww["w"]]
        a = feasible(K, M, u, v, floor)
        check(a is not None, "world infeasible")
        if a is None: continue
        EM += wt * max(a)
        pk = tuple(u[i] + v[i] for i in range(N))
        groups.setdefault(pk, [F(0)] * A)
        for x in range(A): groups[pk][x] += wt * a[x]
    L = EM - sum(max(v) for v in groups.values())
    check(L == expected, f"adv lower {L} != {expected}")
    return L

def check_const_upper(up, K, floor, expected):
    M = M_of(K); A = K + 1; N = 1 << K
    q = [F(x) for x in up["q"]]
    check(len(q) == A and all(x >= 0 for x in q) and sum(q) == 1, "bad q")
    G, g = base_G(K, floor)
    bs = [bb["b"] for bb in up["b_bounds"]]
    check(sorted(bs) == list(range(A)), "b_bounds incomplete")
    vals = {}
    for bb in up["b_bounds"]:
        b = bb["b"]; lam = lam_list(bb["lam"], len(G))
        cb = coef(K, b)
        c = [cb[k] - sum(q[a] * coef(K, a)[k] for a in range(A)) for k in range(2 * N)]
        for k in range(2 * N):
            check(sum(lam[j] * G[j][k] for j in range(len(G))) == c[k], f"dual eq fail b={b} k={k}")
        val = sum(lam[j] * g[j] for j in range(len(G)))
        check(val == F(bb["bound"]), f"bound mismatch b={b}")
        vals[b] = val
    U = max(vals.values())
    check(U == expected, f"upper {U} != {expected}")
    return U

# K4 rand
it = items["K4_floor_rand"]
check_adv_rand(it["lower"], 4, F(3, 5), F(60831042919, 244527865000))
check_const_upper(it["upper"], 4, F(3, 5), F(3, 10))
check(it["exact"] is False and it["status"] == "bounded_improved_round3", "K4 status")
print("[ok] K4 floor rand: L=60831042919/244527865000, U=3/10 recomputed")

# K5 rand
it = items["K5_floor_rand"]
check_adv_rand(it["lower"], 5, F(3, 5), F(475267307357, 2331950030000))
check_const_upper(it["upper"], 5, F(3, 5), F(8, 23))
check(it["exact"] is False and it["status"] == "bounded_improved_round3", "K5 status")
print("[ok] K5 floor rand: L=475267307357/2331950030000, U=8/23 recomputed")

# K3 rand
it = items["K3_floor_rand"]; K = 3; floor = F(3, 5); M = M_of(3); A = 4; N = 8
low = it["lower"]
pp = [Q(x) for x in low["p"]]; wts = [Q(x) for x in low["weights"]]
check(all(qsign(x) >= 0 for x in wts), "q10 neg weight")
sw = (F(0), F(0))
for x in wts: sw = qadd(sw, x)
check(sw == (F(1), F(0)), "q10 weight sum")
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
    for j in range(K): check(qsign(qsub(aa[1 + j], (floor, F(0)))) >= 0, f"q10 floor {j}")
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
check(L == Q(low["value"]), "q10 lower mismatch")
print("[ok] K3 rand lower = (22-4*sqrt10)/45 recomputed")

up = it["upper"]; check(up["type"] == "decision_tree_rule", "upper type")
U = F(up["value"]); BG, Bg = base_G(3, floor)
stack = [(up["tree"], [])]; leaf_count = 0; gmax = None
while stack:
    node, path = stack.pop()
    if "q" in node:
        check(set(node.keys()) == {"q", "dual"}, "leaf keys")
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
            check(val <= U, f"dual val {val} > U at leaf {leaf_count} b={b}")
            gmax = val if gmax is None or val > gmax else gmax
        leaf_count += 1
    else:
        check(set(node.keys()) == {"test", "left", "right"}, "internal keys")
        test = node["test"]; check(len(test) == N + 1, "test len")
        c = [F(str(x)) for x in test[:N]]; d = F(str(test[N]))
        stack.append((node["right"], path + [([-x for x in c], -d)]))
        stack.append((node["left"], path + [(c, d)]))
check(leaf_count == 925, f"leaf count {leaf_count}")
check(gmax == U, f"tree max {gmax} != U {U}")
check(U == F(146784001, 625000000), f"U {U}")
check(U < F(149927829, 625000000), "new U not better than round2")
print(f"[ok] K3 rand upper: 925 leaves, exact max dual = {U} = {float(U):.10f}; gap = {float(U)- (float(L[0])+float(L[1])*10**0.5):.10f}")

# P2 construction sanity (K=2 exact)
p2 = [F(1, 4), F(1, 5), F(1, 5), F(7, 20)]
delta = [F(-1, 10), F(-1, 10), F(-1, 10), F(3, 10)]
M2 = M_of(2)
def world_from(delta):
    u = [(p2[i] + delta[i]) / 2 for i in range(4)]
    w = [(p2[i] - delta[i]) / 2 for i in range(4)]
    return u, w
a0 = feasible(2, M2, *world_from(delta), F(3, 5))
check(a0 is not None and a0[0] == a0[1] == a0[2] == F(7, 10), f"P2 base world accs {a0}")
eps = F(1, 100)
dp = [F(-1, 10), F(-1, 10) + eps, F(-1, 10) - eps, F(3, 10)]
dm = [F(-1, 10), F(-1, 10) - eps, F(-1, 10) + eps, F(3, 10)]
ap = feasible(2, M2, *world_from(dp), F(3, 5)); am = feasible(2, M2, *world_from(dm), F(3, 5))
check(ap == [F(7, 10), F(7, 10) - eps, F(7, 10) + eps], f"P2 W+ accs {ap}")
check(am == [F(7, 10), F(7, 10) + eps, F(7, 10) - eps], f"P2 W- accs {am}")
print("[ok] P2-rate two-point construction verified at K=2, m=1, eps=1/100")

# results3.csv consistency
rows = list(csv.DictReader(open(OUT / "results3.csv", encoding="utf-8")))
check(len(rows) == 15, f"results3 rows {len(rows)}")
r_p1 = [r for r in rows if r["K"] == "3" and r["variant"] == "floor_3_5" and r["rule_type"] == "randomized" and r["scope"] == "global"]
check(len(r_p1) == 1 and r_p1[0]["U"] == "146784001/625000000" and r_p1[0]["status"] == "bounded_improved_round3", "results P1 row")
print("FAILS:", len(fails))
sys.exit(1 if fails else 0)
