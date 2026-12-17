"""Independent re-implementation for the pre-registered subset (see INDEPENDENT.md).

No import from study/: summaries, exact coverage vectors (Fraction message
passing on trees, edge-state enumeration on cycles), incompatibility graphs and
DSATUR chromatic numbers are re-written from the definitions.
"""
from __future__ import annotations

import csv
import sys
import time
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def bits(n):
    return (int(n) - 1).bit_length()


# ---------- summaries ----------

def summary_path(s, r):
    w = "#" * r + s + "#" * r
    L = 2 * r + 1
    return tuple(sorted(min(w[i:i + L], w[i:i + L][::-1]) for i in range(len(s))))


def summary_cycle(s, r):
    n = len(s)
    L = 2 * r + 1
    out = []
    for i in range(n):
        x = "".join(s[(i - r + k) % n] for k in range(L))
        out.append(min(x, x[::-1]))
    return tuple(sorted(out))


def comb_adj(n):
    adj = [[] for _ in range(2 * n)]
    for i in range(n - 1):
        adj[i].append(i + 1)
        adj[i + 1].append(i)
    for i in range(n):
        adj[i].append(n + i)
        adj[n + i].append(i)
    return adj


def summary_comb(s, r):
    n = len(s)
    adj = comb_adj(n)
    seeds = [int(c) for c in s] + [0] * n

    def code(v, parent, d):
        if d == 0:
            return (seeds[v],)
        return (seeds[v], tuple(sorted(code(w, v, d - 1) for w in adj[v] if w != parent)))

    return tuple(sorted(code(v, -1, r) for v in range(2 * n)))


# ---------- exact coverage vectors ----------

def coverage_tree(s, family, p):
    """Exact expected coverage F_t (t = 0..n) on a tree by directed-edge DP."""
    n = len(s)
    if family == "comb":
        adj = comb_adj(n)
        N = 2 * n
        seeds = {i for i, c in enumerate(s) if c == "1"}
    else:
        N = n
        adj = [[] for _ in range(N)]
        for i in range(n - 1):
            adj[i].append(i + 1)
            adj[i + 1].append(i)
        seeds = {i for i, c in enumerate(s) if c == "1"}
    T = n
    directed = [(u, v) for u in range(N) for v in adj[u]]
    q = {}
    for u, v in directed:
        q[(u, v)] = [F(0)] + [None] * T
        if u not in seeds:
            q[(u, v)][0] = F(1)
    one_minus_p = 1 - p
    for t in range(1, T + 1):
        prev = t - 1
        for u, v in directed:
            if u in seeds:
                val = F(0)
            else:
                val = F(1)
                for w in adj[u]:
                    if w == v:
                        continue
                    val *= F(1) - p * (F(1) - q[(w, u)][prev])
            q[(u, v)][t] = val
    out = []
    for t in range(T + 1):
        ssum = F(0)
        for v in range(N):
            if v in seeds:
                pv = F(0)
            elif t == 0:
                pv = F(1)
            else:
                pv = F(1)
                for w in adj[v]:
                    pv *= F(1) - p * (F(1) - q[(w, v)][t - 1])
            ssum += pv
        out.append(F(1) - ssum / N)
    return tuple(out)


def coverage_cycle(s, p):
    n = len(s)
    one_minus_p = 1 - p
    edges = [(i, (i + 1) % n) for i in range(n)]
    total = [F(0)] * (n + 1)
    start = 0
    for i, c in enumerate(s):
        if c == "1":
            start |= 1 << i
    for mask in range(1 << n):
        k = mask.bit_count()
        w = (p ** k) * (one_minus_p ** (n - k))
        active = start
        for t in range(n + 1):
            total[t] += w * F(active.bit_count(), n)
            if t == n:
                break
            nxt = active
            for e, (u, v) in enumerate(edges):
                if (mask >> e) & 1:
                    if (active >> u) & 1:
                        nxt |= 1 << v
                    if (active >> v) & 1:
                        nxt |= 1 << u
            active = nxt
    return tuple(total)


# ---------- exact chromatic number (DSATUR backtracking) ----------

def chromatic(adj):
    n = len(adj)
    if n == 0:
        return 0
    if n == 1:
        return 1
    colors = [-1] * n
    best = n

    def bt(done, k):
        nonlocal best
        if k >= best:
            return
        if done == n:
            best = k
            return
        v = -1
        key = None
        for i in range(n):
            if colors[i] < 0:
                sat = len({colors[u] for u in adj[i] if colors[u] >= 0})
                kk = (sat, len(adj[i]))
                if key is None or kk > key:
                    key = kk
                    v = i
        used = {colors[u] for u in adj[v] if colors[u] >= 0}
        for c in range(k):
            if c in used:
                continue
            colors[v] = c
            bt(done + 1, k)
            colors[v] = -1
        if k < best:
            colors[v] = k
            bt(done + 1, k + 1)
            colors[v] = -1

    bt(0, 0)
    return best


# ---------- evaluation per parameter set ----------

EPS = {"0": F(0), "1/100": F(1, 100), "3/100": F(3, 100), "1/10": F(1, 10)}


def evaluate(family, n, r, p, eps_list):
    layouts = [format(m, "0%db" % n) for m in range(1, 1 << n)]
    groups = {}
    for x in layouts:
        key = summary_path(x, r) if family in ("path", "comb") else summary_cycle(x, r)
        if family == "comb":
            key = summary_comb(x, r)
        groups.setdefault(key, []).append(x)
    curves = {}
    for key, xs in groups.items():
        vecs = []
        seen = set()
        for x in xs:
            v = coverage_cycle(x, p) if family == "cycle" else coverage_tree(x, family, p)
            if v not in seen:
                seen.add(v)
                vecs.append(v)
        curves[key] = vecs
    result = {}
    for eps in eps_list:
        two_eps = 2 * EPS[eps]
        worst = 1
        for key, vecs in curves.items():
            m = len(vecs)
            if m <= 1:
                continue
            # fast check: if all pairwise distances <= 2eps then 1 colour
            adj = [set() for _ in range(m)]
            any_edge = False
            for i in range(m):
                vi = vecs[i]
                for j in range(i + 1, m):
                    vj = vecs[j]
                    if max(abs(a - b) for a, b in zip(vi, vj)) > two_eps:
                        adj[i].add(j)
                        adj[j].add(i)
                        any_edge = True
            if not any_edge:
                continue
            k = chromatic(adj)
            worst = max(worst, k)
        result[eps] = (len(groups), sum(len(v) for v in curves.values()), worst, bits(worst))
    return result


def main(argv):
    costs = {}
    for row in csv.DictReader(open(HERE / "costs.csv", encoding="utf-8")):
        costs[(row["family"], int(row["backbone_n"]), int(row["r"]), row["p"], row["eps"])] = row
    eps_map = {"0": F(0), "1/100": F(1, 100), "3/100": F(3, 100), "1/10": F(1, 10)}
    pvals = [(F(3, 10), "3/10"), (F(1, 2), "1/2"), (F(4, 5), "4/5")]
    tasks = []
    for n in range(5, 9):
        for r in range(1, 4):
            if 2 * r + 1 < n:
                tasks.append((n, r))
    out_rows = []
    t_start = time.time()
    for family in ("path", "cycle", "comb"):
        for n, r in tasks:
            for p, pstr in pvals:
                t0 = time.time()
                res = evaluate(family, n, r, p, ["0", "1/100", "3/100", "1/10"])
                for eps_str, (summaries, curves, worst_m, worst_b) in res.items():
                    c = costs[(family, n, r, pstr, eps_str)]
                    ok = (int(c["summaries"]) == summaries and int(c["curves"]) == curves
                          and int(c["worst_messages"]) == worst_m and int(c["worst_bits"]) == worst_b)
                    out_rows.append((family, n, r, pstr, eps_str, summaries, curves, worst_m, worst_b, int(ok)))
                    if not ok:
                        print("MISMATCH", family, n, r, pstr, eps_str, (summaries, curves, worst_m, worst_b),
                              (c["summaries"], c["curves"], c["worst_messages"], c["worst_bits"]), flush=True)
                print(f"{family} n={n} r={r} p={pstr} done {time.time()-t0:.1f}s", flush=True)
    print("n<=8 rows", len(out_rows), "done in", round(time.time() - t_start, 1), "s", flush=True)
    # spot checks: path n=14 r=1 p=4/5 eps=0,3/100
    for eps_str in ("0", "3/100"):
        t0 = time.time()
        res = evaluate("path", 14, 1, F(4, 5), [eps_str])
        summaries, curves, worst_m, worst_b = res[eps_str]
        c = costs[("path", 14, 1, "4/5", eps_str)]
        ok = (int(c["summaries"]) == summaries and int(c["curves"]) == curves
              and int(c["worst_messages"]) == worst_m and int(c["worst_bits"]) == worst_b)
        out_rows.append(("path", 14, 1, "4/5", eps_str, summaries, curves, worst_m, worst_b, int(ok)))
        print("spot path n=14 eps", eps_str, (summaries, curves, worst_m, worst_b), "match", ok,
              "in", round(time.time() - t0, 1), "s", flush=True)

    with open(HERE / "independent_check.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["family", "backbone_n", "r", "p", "eps", "summaries", "curves",
                    "worst_messages", "worst_bits", "match"])
        w.writerows(out_rows)
    bad = sum(1 for row in out_rows if not row[-1])
    print("TOTAL rows", len(out_rows), "mismatches", bad)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
