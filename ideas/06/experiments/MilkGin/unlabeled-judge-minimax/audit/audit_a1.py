"""Independent audit of Doubao's A1 deliverables (does not import their verify_cert.py)."""
from __future__ import annotations

import ast
import csv
import json
import sys
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "doubao_output"
cert = json.load(open(OUT / "certificates.json", encoding="utf-8"))

fails = []
def check(cond, msg):
    if not cond:
        fails.append(msg)
        print("FAIL:", msg)

def states(K):
    return [tuple((i >> (K - 1 - j)) & 1 for j in range(K)) for i in range(1 << K)]

def action_matrix(K):
    st = states(K)
    N = 1 << K
    M = []
    maj = []
    for v in st:
        s = sum(v)
        maj.append(F(1) if 2 * s > K else (F(0) if 2 * s < K else F(1, 2)))
    M.append(maj)
    for j in range(K):
        M.append([F(v[j]) for v in st])
    return M

def accs(M, u, w):
    N = len(u)
    return [sum(u[i] * M[a][i] + w[i] * (1 - M[a][i]) for i in range(N)) for a in range(len(M))]

def feasible(K, M, u, w, floor):
    N = 1 << K
    ok = all(x >= 0 for x in u + w) and sum(u) == F(1, 2) and sum(u) + sum(w) == 1
    if not ok:
        return None
    a = accs(M, u, w)
    if floor is not None and any(a[1 + j] < floor for j in range(K)):
        return None
    return a

# Q(sqrt10)
def qadd(x, y): return (x[0] + y[0], x[1] + y[1])
def qsub(x, y): return (x[0] - y[0], x[1] - y[1])
def qmul(x, y): return (x[0] * y[0] + 10 * x[1] * y[1], x[0] * y[1] + x[1] * y[0])
def qsign(x):
    a, b = x
    if a == 0 and b == 0: return 0
    if a >= 0 and b >= 0: return 1
    if a <= 0 and b <= 0: return -1
    if a > 0:
        return 1 if a * a > 10 * b * b else (-1 if a * a < 10 * b * b else 0)
    return 1 if 10 * b * b > a * a else (-1 if 10 * b * b < a * a else 0)
def Q(pair): return (F(str(pair[0])), F(str(pair[1])))

# ---- witness ----
w = cert["witness"]
p = [F(x) for x in w["p"]]
check(p == [F(int(x), 60) for x in "21 11 3 10 4 5 3 3".split()], "witness p mismatch")
for idx, ww in enumerate(w["worlds"]):
    u = [F(x) for x in ww["u"]]; v = [F(x) for x in ww["w"]]
    M3 = action_matrix(3)
    a = feasible(3, M3, u, v, F(3, 5))
    check(a is not None, f"witness W{idx+1} infeasible")
    check([u[i] + v[i] for i in range(8)] == p, f"witness W{idx+1} p mismatch")
    if a:
        check(a == [F(49, 60), F(37, 60), F(43, 60), F(43, 60)] if idx == 0 else
              a == [F(35, 60), F(39, 60), F(37, 60), F(41, 60)], f"witness W{idx+1} acc mismatch")
print("[ok] witness numbers recomputed")

# ---- items ----
M_cache = {}
G_cache = {}
def get_M(K):
    if K not in M_cache: M_cache[K] = action_matrix(K)
    return M_cache[K]

def constraints(K, floor):
    key = (K, floor)
    if key in G_cache: return G_cache[key]
    M = get_M(K); N = 1 << K; A = K + 1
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
                row[i] = -M[j][i]
                row[N + i] = -(1 - M[j][i])
            G.append(row); g.append(-floor)
    G_cache[key] = (G, g)
    return G, g

def coef(K, a):
    M = get_M(K); N = 1 << K
    return [M[a][i] for i in range(N)] + [1 - M[a][i] for i in range(N)]

summary = []
for it in cert["items"]:
    K = it["K"]; floor = F(it["floor"]) if it["floor"] else None
    M = get_M(K); A = K + 1; N = 1 << K
    low = it["lower"]; up = it["upper"]
    L = None
    if low["type"] == "det_worlds":
        ps = set(); parsed = []
        for ww in low["worlds"]:
            u = [F(x) for x in ww["u"]]; v = [F(x) for x in ww["w"]]
            a = feasible(K, M, u, v, floor)
            check(a is not None, f"{it['id']} det world infeasible")
            ps.add(tuple(u[i] + v[i] for i in range(N)))
            if a:
                m = max(a); parsed.append([m - x for x in a])
        check(len(ps) == 1, f"{it['id']} det worlds do not share p")
        L = min(max(r[a] for r in parsed) for a in range(A))
        check(L == F(low["value"]), f"{it['id']} det lower {L} != {low['value']}")
    elif low["type"] == "adversary_rand":
        wts = [F(x) for x in low["weights"]]
        check(all(x >= 0 for x in wts) and sum(wts) == 1, f"{it['id']} bad weights")
        EM = F(0); groups = {}
        for wt, ww in zip(wts, low["worlds"]):
            u = [F(x) for x in ww["u"]]; v = [F(x) for x in ww["w"]]
            a = feasible(K, M, u, v, floor)
            check(a is not None, f"{it['id']} rand world infeasible")
            if a is None: continue
            EM += wt * max(a)
            pk = tuple(u[i] + v[i] for i in range(N))
            groups.setdefault(pk, [F(0)] * A)
            for x in range(A): groups[pk][x] += wt * a[x]
        L = EM - sum(max(v) for v in groups.values())
        check(L == F(low["value"]), f"{it['id']} rand lower {L} != {low['value']}")
    elif low["type"] == "qsqrt10_adversary":
        pp = [Q(x) for x in low["p"]]
        wts = [Q(x) for x in low["weights"]]
        check(all(qsign(x) >= 0 for x in wts), f"{it['id']} neg q10 weight")
        sw = (F(0), F(0))
        for x in wts: sw = qadd(sw, x)
        check(sw == (F(1), F(0)), f"{it['id']} q10 weights sum {sw}")
        EM = (F(0), F(0)); groups = {}
        for wt, ww in zip(wts, low["worlds"]):
            u = [Q(x) for x in ww["u"]]; v = [Q(x) for x in ww["w"]]
            check(all(qsign(x) >= 0 for x in u + v), f"{it['id']} q10 negative mass")
            su = (F(0), F(0)); st = (F(0), F(0))
            for x in u: su = qadd(su, x)
            for x in u + v: st = qadd(st, x)
            check(su == (F(1, 2), F(0)), f"{it['id']} q10 prior {su}")
            check(st == (F(1), F(0)), f"{it['id']} q10 total {st}")
            for i in range(N):
                check(qadd(u[i], v[i]) == pp[i], f"{it['id']} q10 p mismatch at {i}")
            aa = []
            for a in range(A):
                s = (F(0), F(0))
                for i in range(N):
                    s = qadd(s, qadd(qmul(u[i], (M[a][i], F(0))), qmul(v[i], (1 - M[a][i], F(0)))))
                aa.append(s)
            if floor is not None:
                for j in range(K):
                    check(qsign(qsub(aa[1 + j], (floor, F(0)))) >= 0, f"{it['id']} q10 floor judge {j}")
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
        check(L == Q(low["value"]), f"{it['id']} q10 lower {L} != {low['value']}")
        check(qsign(L) > 0, f"{it['id']} q10 lower not positive")
        if "aux_rational_lower" in it:
            aux = it["aux_rational_lower"]
            check(qsign(qsub(L, (F(aux["value"]), F(0)))) >= 0, f"{it['id']} aux rational exceeds algebraic lower")
    else:
        raise AssertionError("unknown lower " + low["type"])

    U = None
    if up["type"] == "const_rule":
        q = [F(x) for x in up["q"]]
        check(all(x >= 0 for x in q) and sum(q) == 1, f"{it['id']} bad q")
        G, g = constraints(K, floor)
        bs = [bb["b"] for bb in up["b_bounds"]]
        check(sorted(bs) == list(range(A)), f"{it['id']} b_bounds not all actions: {bs}")
        bounds = {}
        for bb in up["b_bounds"]:
            b = bb["b"]
            lam = [F(0)] * len(G)
            for j, num, den in bb["lam"]:
                check(0 <= j < len(G), f"{it['id']} lam index out of range")
                lam[j] = F(int(num), int(den))
            check(all(x >= 0 for x in lam), f"{it['id']} neg lambda")
            cb = coef(K, b)
            c = [cb[k] - sum(q[a] * coef(K, a)[k] for a in range(A)) for k in range(2 * N)]
            for k in range(2 * N):
                lhs = sum(lam[j] * G[j][k] for j in range(len(G)))
                if lhs != c[k]:
                    check(False, f"{it['id']} dual equality fail b={b} k={k}")
            val = sum(lam[j] * g[j] for j in range(len(G)))
            check(val == F(bb["bound"]), f"{it['id']} bound mismatch b={b}: {val} != {bb['bound']}")
            bounds[b] = val
        U = max(bounds.values())
        check(U == F(up["value"]), f"{it['id']} upper value {U} != {up['value']}")
    elif up["type"] == "finite_rule_upper":
        q = [F(x) for x in up["q"]]
        check(all(x >= 0 for x in q) and sum(q) == 1, f"{it['id']} bad q")
        worst = None
        for ww in up["worlds"]:
            u = [F(x) for x in ww["u"]]; v = [F(x) for x in ww["w"]]
            a = feasible(K, M, u, v, floor)
            check(a is not None, f"{it['id']} upper world infeasible")
            if a is None: continue
            reg = max(a) - sum(q[x] * a[x] for x in range(A))
            worst = reg if worst is None or reg > worst else worst
        U = worst
        check(U == F(up["value"]), f"{it['id']} finite upper {U} != {up['value']}")
    elif up["type"] == "universal_regret_upper":
        U = F(up["value"]); check(U == 1, f"{it['id']} universal upper != 1")
    else:
        raise AssertionError("unknown upper " + up["type"])

    if isinstance(L, tuple):
        check(it["exact"] is False, f"{it['id']} q10 item marked exact")
        check(qsign(qsub((U, F(0)), L)) > 0, f"{it['id']} need L < U")
        ltxt = f"{L[0]}+({L[1]})*sqrt(10)"
    else:
        check(L <= U, f"{it['id']} L={L} > U={U}")
        if it["exact"]:
            check(L == U, f"{it['id']} exact but L!=U")
        ltxt = str(L)
    if it["value"] is not None:
        if isinstance(it["value"], dict):
            check(Q(it["value"]["qsqrt10"]) == L, f"{it['id']} value dict != lower")
        elif isinstance(L, tuple):
            pass
        else:
            check(F(str(it["value"])) == L, f"{it['id']} value != lower")
    summary.append((it["id"], K, str(floor), it["rule_type"], it["scope"], ltxt, str(U), it["exact"], it["status"]))

print("[ok] certificates recomputed independently")
print(f"items checked: {len(summary)}")

# results.csv consistency
with open(OUT / "results.csv", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
check(len(rows) == len(summary) == 14, f"row counts results={len(rows)} cert={len(summary)}")
for row in rows:
    if row["scope"] == "two_world_subgame":
        continue
    match = [s for s in summary if s[0] == row["variant"] + "_" + row["rule_type"]]
    # results ids don't match cert ids directly; check numeric fields by (K, floor, rule, scope, status)
    cands = [s for s in summary if s[1] == int(row["K"]) and s[2] == (row["floor"] if row["floor"] != "none" else "None")
             and s[3] == row["rule_type"] and s[4] == row["scope"] and s[7] == (row["exact"] == "true")]
    check(len(cands) >= 1, f"results row not matched: {row}")

# verify_cert.py import hygiene
tree = ast.parse(open(OUT / "verify_cert.py", encoding="utf-8").read())
mods = set()
for node in ast.walk(tree):
    if isinstance(node, ast.Import):
        for n in node.names: mods.add(n.name.split(".")[0])
    elif isinstance(node, ast.ImportFrom):
        mods.add((node.module or "").split(".")[0])
check(mods <= {"json", "sys", "os", "fractions"}, f"verify_cert imports unexpected modules: {mods}")

# REPORT typos check
rep = open(OUT / "REPORT.md", encoding="utf-8").read()
check("(16,6,3,0,3,0,0,0)" not in rep and "(20,0,0,5,0,1,0,0)" not in rep,
      "REPORT.md witness w vectors contain arithmetic typos")

print("verify_cert imports:", sorted(mods))
print("FAILS:", len(fails))
sys.exit(1 if fails else 0)
