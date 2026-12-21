"""Independent audit of round-5 deliverables; no import of their verifier."""
from __future__ import annotations

import csv
import hashlib
import json
import sys
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "round5_output"
cert = json.load(open(OUT / "certificates5.json", encoding="utf-8"))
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

# baseline hashes
for br in cert["baseline_refs"]:
    p = (OUT / br["path"]).resolve()
    check(p.exists(), f"baseline missing {p}")
    if p.exists():
        h = hashlib.sha256(open(p, "rb").read()).hexdigest()
        check(h == br["sha256"], f"baseline sha mismatch {br['path']}")
print("[ok] baseline hashes checked")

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
            if sum(lam[j] * G[j][k] for j in range(len(G))) != c[k]:
                check(False, f"dual eq fail b={b} k={k}"); break
        val = sum(lam[j] * g[j] for j in range(len(G)))
        check(val == F(bb["bound"]), f"bound mismatch b={b}")
        vals[b] = val
    U = max(vals.values())
    check(U == expected, f"upper {U} != {expected}")
    return U

items = {it["id"]: it for it in cert["items"]}
check(set(items) == {"K3_floor_rand", "K2_floor_m1", "K2_floor_m2", "K5_floor_rand"}, f"items {set(items)}")

# K5 lower
it = items["K5_floor_rand"]
L5 = check_adv_rand(it["lower"], 5, F(3, 5), F(268117, 1000000))
check(L5 > F(4, 15) and L5 < F(8, 23), "K5 L ordering")
print(f"[ok] K5 floor rand lower = {L5} (>4/15={float(F(4,15)):.8f}); upper cited 8/23")

# K2 m=1 exact closure
it = items["K2_floor_m1"]; K = 2; M = M_of(2); floor = F(3, 5)
low = it["lower"]; check(low["type"] == "finite_world_bayesian_lower" and low["m"] == 1, "K2m1 lower meta")
wts = [F(x) for x in low["weights"]]
check(all(x >= 0 for x in wts) and sum(wts) == 1, "K2m1 weights")
worlds = []
for ww in low["worlds"]:
    u = [F(x) for x in ww["u"]]; v = [F(x) for x in ww["w"]]
    a = feasible(2, M, u, v, floor)
    check(a is not None, "K2m1 world infeasible")
    worlds.append((u, v, a))
ps = [tuple(w[0][i] + w[1][i] for i in range(4)) for w in worlds]
check(len(set(ps)) == 1, "K2m1 p not shared")
# Bayes risk over 8 outcomes
# outcomes: Y=1 v=0..3, then Y=0 v=0..3
bayes = F(0)
for Y in (1, 0):
    for vi in range(4):
        mass_per_world = [w[0][vi] if Y == 1 else w[1][vi] for w in worlds]
        best = None
        for a in range(3):
            val = F(0)
            for j, (u, v, aa) in enumerate(worlds):
                mx = max(aa); R = mx - aa[a]
                val += wts[j] * mass_per_world[j] * R
            best = val if best is None or val < best else best
        bayes += best
check(bayes == F(3, 25), f"K2m1 bayes {bayes} != 3/25")
up = it["upper"]; check(up["type"] == "sample_rule_universal_bound" and up["m"] == 1, "K2m1 upper meta")
rule = up["rule"]; check(len(rule) == 8, "rule len")
# check rule mapping matches A0,A1,A2 derivation and verify polynomial identities
# polynomial arithmetic in 6 vars: u1,u2,u3,w1,w2,w3
NV = 6
def pconst(c): return {(0,) * NV: F(c)}
def pvar(i):
    e = [0] * NV; e[i] = 1; return {tuple(e): F(1)}
def padd(a, b):
    r = dict(a)
    for e, c in b.items():
        r[e] = r.get(e, F(0)) + c
        if r[e] == 0: del r[e]
    return r
def psub(a, b):
    return padd(a, {e: -c for e, c in b.items()})
def pmul(a, b):
    r = {}
    for e1, c1 in a.items():
        for e2, c2 in b.items():
            e = tuple(x + y for x, y in zip(e1, e2))
            r[e] = r.get(e, F(0)) + c1 * c2
    return {e: c for e, c in r.items() if c != 0}
def pscale(a, s):
    s = F(s)
    return {e: c * s for e, c in a.items() if c * s != 0}
u = [psub(pconst(F(1, 2)), padd(padd(pvar(0), pvar(1)), pvar(2)))] + [pvar(0), pvar(1), pvar(2)]
w = [psub(pconst(F(1, 2)), padd(padd(pvar(3), pvar(4)), pvar(5)))] + [pvar(3), pvar(4), pvar(5)]
z = [psub(u[i], w[i]) for i in range(4)]
def dot(g, zz): return padd(padd(pscale(zz[0], g[0]), pscale(zz[1], g[1])), padd(pscale(zz[2], g[2]), pscale(zz[3], g[3])))
x = dot((-1, 0, 0, 1), z)
y1 = dot((-1, -1, 1, 1), z)
y2 = dot((-1, 1, -1, 1), z)
t = pscale(psub(y1, y2), F(1, 2))
A0 = padd(padd(u[0], u[3]), padd(w[0], w[3]))
A1 = padd(u[2], w[1])
A2 = padd(u[1], w[2])
one = pconst(1); zero = {}
ident = [
    ("A0+A1+A2=1", psub(padd(padd(A0, A1), A2), one)),
    ("A1-A2=t", psub(psub(A1, A2), t)),
    ("y1-x=t", psub(psub(y1, x), t)),
    ("y2-x=-t", psub(psub(y2, x), pscale(t, -1))),
    ("A0x+A1y1+A2y2=x+t^2", psub(padd(padd(pmul(A0, x), pmul(A1, y1)), pmul(A2, y2)), padd(x, pmul(t, t)))),
    ("2(2/5-t)=(y2-1/5)+2A2+2(u0+w3)", psub(pscale(psub(pconst(F(2, 5)), t), 2),
        padd(padd(psub(y2, pconst(F(1, 5))), pscale(A2, 2)), pscale(padd(u[0], w[3]), 2)))),
    ("2(2/5+t)=(y1-1/5)+2A1+2(u0+w3)", psub(pscale(padd(pconst(F(2, 5)), t), 2),
        padd(padd(psub(y1, pconst(F(1, 5))), pscale(A1, 2)), pscale(padd(u[0], w[3]), 2)))),
]
for name, poly in ident:
    check(poly == {}, f"Ytie identity failed: {name}")
# rule mapping: outcomes Y=1 v=0..3 then Y=0 v=0..3 -> actions
for Y in (1, 0):
    for vi in range(4):
        idx = (0 if Y == 1 else 4) + vi
        # derive A contribution
        pass
# check A0/A1/A2 from rule
rA = [zero, zero, zero]
for Y in (1, 0):
    for vi in range(4):
        a = rule[(0 if Y == 1 else 4) + vi]
        mass = u[vi] if Y == 1 else w[vi]
        rA[a] = padd(rA[a], mass)
check(rA[0] == A0 and rA[1] == A1 and rA[2] == A2, "rule mapping does not match A0/A1/A2")
check(it["exact"] is True and F(str(it["value"]["lower_rational"])) == F(3, 25) and F(str(it["value"]["upper_rational"])) == F(3, 25), "K2m1 value")
print("[ok] K2 m=1 exact closure: lower Bayes=3/25, upper rule polynomial identities verified, L=U=3/25")

# K2 m=2 lower
it = items["K2_floor_m2"]; low = it["lower"]
check(low["type"] == "finite_world_bayesian_lower" and low["m"] == 2, "K2m2 meta")
wts = [F(x) for x in low["weights"]]
check(all(x >= 0 for x in wts) and sum(wts) == 1, "K2m2 weights")
worlds = []
for ww in low["worlds"]:
    u = [F(x) for x in ww["u"]]; v = [F(x) for x in ww["w"]]
    a = feasible(2, M, u, v, floor)
    check(a is not None, "K2m2 world infeasible")
    worlds.append((u, v, a))
ps = [tuple(w[0][i] + w[1][i] for i in range(4)) for w in worlds]
check(len(set(ps)) == 1, "K2m2 p not shared")
# sample outcomes: 8; probabilities per world
probs = []  # probs[j][s]
regrets = []
for (u, v, aa) in worlds:
    pr = []
    for Y in (1, 0):
        for vi in range(4):
            pr.append(u[vi] if Y == 1 else v[vi])
    probs.append(pr)
    mx = max(aa)
    regrets.append([mx - x for x in aa])
bayes = F(0)
for s1 in range(8):
    for s2 in range(8):
        best = None
        for a in range(3):
            val = F(0)
            for j in range(len(worlds)):
                val += wts[j] * probs[j][s1] * probs[j][s2] * regrets[j][a]
            best = val if best is None or val < best else best
        bayes += best
expected = F(155115863569, 2000000000000)
check(bayes == expected, f"K2m2 bayes {bayes} != {expected}")
check(bayes > F(2, 27), "K2m2 not better than 2/27")
print(f"[ok] K2 m=2 lower Bayes = {bayes} = {float(bayes):.12f} (> 2/27)")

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
L_float = float(L[0]) + float(L[1]) * 10 ** 0.5
print(f"[ok] K3 rand lower = (22-4*sqrt10)/45 ~ {L_float:.10f} recomputed")

up = it["upper"]; check(up["type"] == "decision_tree_rule", "upper type")
U = F(up["value"]); BG, Bg = base_G(3, floor)
coefs = [coef(3, a) for a in range(A)]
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
            cb = coefs[b]
            c = [cb[k] - sum(q[a] * coefs[a][k] for a in range(A)) for k in range(2 * N)]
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
check(leaf_count == 9584, f"leaf count {leaf_count}")
check(gmax == U, f"tree max {gmax} != U {U}")
check(U == F(1062002243, 5000000000), f"U {U}")
check(U < F(2169975157, 10000000000), "new U not better than round4")
gap = float(U) - L_float
check(gap <= 0.005 + 1e-12, f"gap {gap} > 0.005")
# exact check: U - 1/200 <= L0 = 22/45 - (4/45)*sqrt10
lhs = qsub((U - F(1, 200), F(0)), (F(22, 45), F(-4, 45)))
check(qsign(lhs) <= 0, "exact gap > 1/200")
print(f"[ok] K3 rand upper: 9584 leaves, exact max dual = {U} = {float(U):.10f}; gap = {gap:.10f} <= 0.005")

# results5 consistency
rows = list(csv.DictReader(open(OUT / "results5.csv", encoding="utf-8")))
check(len(rows) == 11, f"results5 rows {len(rows)}")
print("FAILS:", len(fails))
sys.exit(1 if fails else 0)
