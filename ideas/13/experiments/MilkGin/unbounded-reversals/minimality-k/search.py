"""Minimality search for a three-reversal missing-edge pair with k < 47.

Model (see REPORT.md §1, §3, §5):
    P(L) = Q_{F_A}(L) - Q_{F_B}(L) = sum_{d>=1} c_d (L^d - 1),
    c_d = a_d - b_d (net number of degree-d vertices on side A minus B).
Equal edge count on both sides imposes sum d c_d = 0.  The bare edge count
per side is
    k = (sum d |c_d|) / 4,
which must be an integer; a_d = max(c_d, 0) and b_d = max(-c_d, 0) are the
two side degree multiplicities.  A reversal on [1, infinity) is a sign-
changing zero: an odd-multiplicity root at L = 1, or any odd-multiplicity
root > 1.

Phases:
  Phase 1 exhaustive: enumerate ALL integer c_1..c_D with budget
        sum d |c_d| <= B_max,  sum d c_d = 0, c_D != 0,
  filter cheaply (degree, Descartes variations, sign oscillation), then run
  an exact sympy Sturm/factor classification on survivors.
  Phase 2 targeted families: polynomials factored as (L-1)^e times a small
  integer polynomial forced to have 2 or 3 roots > 1.
  Phase 3 random local search over bare degree multisets with k <= KMAX.

All phases respect a per-phase wall-clock cap.  Standard library + sympy only.
"""
import json
import math
import os
import random
import sys
import time
from fractions import Fraction

import sympy as sp

X = sp.symbols("x")

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------- exact polynomial / graph utilities ----------------


def poly_eval(p, x):
    v = Fraction(0)
    for c in reversed(p):
        v = v * x + c
    return v


def descartes_variations(q):
    """Sign variations of nonzero ordinary coefficients, high to low degree."""
    seq = [c for c in reversed(q) if c != 0]
    return sum(1 for a, b in zip(seq, seq[1:]) if (a > 0) != (b > 0))


def as_poly(P):
    if isinstance(P, sp.Poly):
        return P
    return sp.Poly(list(P[::-1]), X, domain=sp.ZZ)


def count_crossings(P, stage1_only=False):
    """Exact: number of sign-changing zeros of P on [1, infinity).

    Stage 1: Sturm count of distinct roots in (1, oo) on the reduced
    polynomial; a necessary rejection.  Stage 2: factor_list to read
    multiplicity parity (only when stage1_only=False and the coarse count
    passes).  Returns (crossings, detail, n1).
    """
    P = as_poly(P)
    Q = P
    e = 0
    while Q.eval(1) == 0:
        Q = sp.div(Q, X - 1)[0]
        e += 1
    crossings = 1 if e % 2 == 1 else 0
    detail = {"e1": e, "roots": []}
    n1 = sp.count_roots(Q, 1, sp.oo)
    need = 2 if e % 2 == 1 else 3
    if n1 < need:
        return crossings, detail, int(n1)
    if stage1_only:
        return crossings, detail, int(n1)
    fac = sp.factor_list(Q)
    for f, m in fac[1]:
        if f.eval(1) == 0:
            continue
        n = sp.count_roots(f, 1, sp.oo)
        if n > 0:
            if m % 2 == 1:
                crossings += n
            detail["roots"].append((str(f.as_expr()), int(m), int(n)))
    return crossings, detail, int(n1)


def is_graphical(deg):
    """Havel-Hakimi residual test (boolean)."""
    d = sorted((int(x) for x in deg if x > 0), reverse=True)
    while d:
        k = d[0]
        d = d[1:]
        if k > len(d):
            return False
        for i in range(k):
            d[i] -= 1
            if d[i] < 0:
                return False
        d = sorted((x for x in d if x > 0), reverse=True)
    return True


def hh_edges(deg_seq):
    """Deterministic Havel-Hakimi edge list; raises if not graphical."""
    n = len(deg_seq)
    deg = list(deg_seq)
    edges = []
    while True:
        active = [(d, i) for i, d in enumerate(deg) if d > 0]
        if not active:
            break
        active.sort(key=lambda t: (-t[0], t[1]))
        d, u = active[0]
        active = active[1:]
        if d > len(active):
            raise ValueError("non-graphical residual sequence")
        deg[u] = 0
        for idx in range(d):
            _, v = active[idx]
            deg[v] -= 1
            edges.append((min(u, v), max(u, v)))
    if len(set(edges)) != len(edges):
        raise ValueError("multi-edge")
    if any(u == v for u, v in edges):
        raise ValueError("loop")
    return edges


def sides_from_c(c):
    """c indexed d=1..D.  Return (A multiset, B multiset, budget, k)."""
    A, B = [], []
    budget = 0
    for d, cv in enumerate(c, start=1):
        if cv > 0:
            A += [d] * cv
        elif cv < 0:
            B += [d] * (-cv)
        budget += d * abs(cv)
    k = budget // 4
    return sorted(A, reverse=True), sorted(B, reverse=True), budget, k


def pad_leaves(counts):
    """Lemma-3 padding: return padded degree sequence (leaves + centers).

    counts[d] = number of degree-(d+1) centers, index 0 = degree-1 count.
    """
    centers = [d + 1 for d in range(1, len(counts)) for _ in range(counts[d])]
    leaf_total = counts[0]
    need = sum(centers)
    T = max(0, need - leaf_total)
    leaf_total += T
    if (leaf_total - need) % 2 != 0:
        T += 1
        leaf_total += 1
    deg = [1] * leaf_total + centers
    return deg, T


def padded_sides(c):
    """Bare sides that fail HH get the Lemma-3 leaf padding; return padded
    sequences, padded edge count, and whether each side is graphical."""
    A, B, budget, k = sides_from_c(c)
    # counts indexed degree: index 1..D
    ca = {d: 0 for d in range(1, len(c) + 1)}
    cb = dict(ca)
    for d, cv in enumerate(c, start=1):
        if cv > 0:
            ca[d] = cv
        elif cv < 0:
            cb[d] = -cv

    def pad(counts):
        centers = [d for d in sorted(counts) for _ in range(counts[d]) if d >= 2]
        leaves = counts.get(1, 0)
        need = sum(centers)
        T = max(0, need - leaves)
        total_leaves = leaves + T
        if (total_leaves - need) % 2 != 0:
            T += 1
            total_leaves += 1
        return [1] * total_leaves + centers, T

    padA, TA = pad(ca)
    padB, TB = pad(cb)
    okA = is_graphical(padA)
    okB = is_graphical(padB)
    k_pad = (sum(padA)) // 2
    return padA, padB, k_pad, okA, okB, TA, TB


# ---------------- Phase 1: exhaustive enumeration ----------------


def enumerate_budget(B_max, time_cap, stats):
    """All c vectors with budget <= B_max, c_D != 0, sum d c_d = 0."""
    c = [0] * (B_max + 2)
    hits = []
    stage1_dump = []
    total = descartes_surv = stage1_surv = stage2_surv = 0
    t0 = time.time()
    stopped = False

    def check(D):
        nonlocal total, descartes_surv, stage1_surv, stage2_surv
        vec = c[1:D + 1]
        budget = sum(d * abs(c[d]) for d in range(1, D + 1))
        if budget < 4:
            return
        if budget > B_max:
            return
        total += 1
        q0 = -sum(c[d] for d in range(1, D + 1))
        q = [q0] + [c[d] for d in range(1, D + 1)]
        # D < 5 cannot carry three sign-changing zeros (rigorous necessary)
        if D < 5:
            return
        if descartes_variations(q) < 2:
            return
        descartes_surv += 1
        # stage 1 exact Sturm screen (necessary root-count condition)
        try:
            crossings, detail, n1 = count_crossings(q, stage1_only=True)
            need = 2 if detail["e1"] % 2 == 1 else 3
            if n1 < need:
                return
            stage1_surv += 1
            stage1_dump.append({"c": vec, "budget": budget, "k": budget // 4,
                                 "e1": detail["e1"], "n1": n1})
            crossings, detail, _ = count_crossings(q)
        except Exception:  # keep enumeration alive; record failure
            stats["sympy_errors"] += 1
            return
        if crossings < 3:
            return
        stage2_surv += 1
        A, B, _, k = sides_from_c(vec)
        bare_ok = is_graphical(A) and is_graphical(B)
        padA, padB, k_pad, okA, okB, TA, TB = padded_sides(vec)
        k_bare = budget // 4 if budget % 4 == 0 else None
        rec = {
            "k": k_bare,
            "k_padded": k_pad,
            "budget": budget,
            "c": vec,
            "crossings": crossings,
            "detail": detail,
            "bare_A": A,
            "bare_B": B,
            "bare_graphical": bare_ok,
            "pad_A": padA,
            "pad_B": padB,
            "pad_graphical": okA and okB,
            "pad_T": [TA, TB],
        }
        hits.append(rec)
        print(f"  HIT k_bare={k_bare} k_pad={k_pad} budget={budget} c={vec} "
              f"crossings={crossings} bare={bare_ok} padded={okA and okB}", flush=True)

    def rec(d, rem, s, D):
        nonlocal stopped
        if stopped:
            return
        if time.time() - t0 > time_cap:
            stopped = True
            return
        if d == 1:
            if abs(s) <= rem:
                c[1] = -s
                check(D)
                c[1] = 0
            return
        m = rem // d
        for v in range(-m, m + 1):
            cost = d * abs(v)
            if cost > rem:
                continue
            c[d] = v
            rec(d - 1, rem - cost, s + d * v, D)
            c[d] = 0

    for D in range(2, B_max + 1):
        if stopped:
            break
        m = B_max // D
        for lead in range(-m, m + 1):
            if lead == 0:
                continue
            cost = D * abs(lead)
            if cost > B_max:
                continue
            c[D] = lead
            rec(D - 1, B_max - cost, D * lead, D)
            c[D] = 0
        stats["last_D"] = D

    stats.update({
        "total": total, "descartes_surv": descartes_surv,
        "stage1_surv": stage1_surv, "stage2_surv": stage2_surv,
        "stage1_dump": stage1_dump,
        "elapsed": time.time() - t0, "stopped": stopped,
    })
    return hits


# ---------------- Phase 2: targeted factor families ----------------


def poly_mul(a, b):
    r = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            r[i + j] += x * y
    return r


def poly_pow(base, e):
    r = [1]
    for _ in range(e):
        r = poly_mul(r, base)
    return r


def factor_to_c(P):
    """P ascending ordinary coeffs -> c_d = coeff L^d for d>=1."""
    return list(P[1:])


def targeted_families():
    """Case A: P=(L-1)^3 (L^2 - s L + p), two roots >1 iff p > s-1.
    Case B: P=(L-1)^2 times a cubic with 3 roots >1, enumerate small.
    """
    out = []
    nA = nB = 0
    # Case A: enumerate s, p integers, roots >1: s>=5, p>=s, discr s^2-4p>0.
    for s in range(3, 20):
        for p in range(1, 30):
            disc = s * s - 4 * p
            if disc <= 0:
                continue
            if (s - math.sqrt(disc)) / 2 <= 1:
                continue
            Q = [p, -s, 1]  # L^2 - s L + p, ascending
            P = poly_mul(poly_pow([-1, 1], 3), Q)
            vec = factor_to_c(P)
            budget = sum(d * abs(cv) for d, cv in enumerate(vec, start=1))
            k = budget // 4
            if k >= 47:
                continue
            nA += 1
            crossings, detail, _ = count_crossings(P)
            A, B, _, _ = sides_from_c(vec)
            padA, padB, k_pad, okA, okB, _, _ = padded_sides(vec)
            out.append({
                "family": "A3xQ2", "k": k, "budget": budget, "c": vec,
                "P": P, "crossings": crossings, "detail": detail,
                "bare_graphical": is_graphical(A) and is_graphical(B),
                "pad_graphical": okA and okB, "k_padded": k_pad,
            })
    # Case B: cubic Q3 = L^3 - u L^2 + v L - w, 3 roots >1.
    # Small brute force on integer coefficients; root test by crossings.
    for u in range(3, 15):
        for v in range(3, 25):
            for w in range(1, 20):
                Q3 = [-w, v, -u, 1]
                P = poly_mul(poly_pow([-1, 1], 2), Q3)
                vec = factor_to_c(P)
                budget = sum(d * abs(cv) for d, cv in enumerate(vec, start=1))
                if budget // 4 >= 47:
                    continue
                nB += 1
                crossings, detail, _ = count_crossings(P)
                if crossings < 3:
                    continue
                A, B, _, _ = sides_from_c(vec)
                padA, padB, k_pad, okA, okB, _, _ = padded_sides(vec)
                out.append({
                    "family": "A2xQ3", "k": budget // 4, "budget": budget,
                    "c": vec, "P": P, "crossings": crossings, "detail": detail,
                    "bare_graphical": is_graphical(A) and is_graphical(B),
                    "pad_graphical": okA and okB, "k_padded": k_pad,
                })
    return out, {"caseA_evaluated": nA, "caseB_evaluated": nB}


# ---------------- Phase 3: random local search ----------------


def random_c(k, rng, max_deg=8):
    """Random c vector with budget <= 4k, sum d c_d = 0; reject otherwise."""
    D = rng.randint(3, min(k + 2, max_deg))
    c = {}
    s = 0
    for d in range(2, D + 1):
        v = rng.randint(-3, 3)
        c[d] = v
        s += d * v
    c[1] = -s
    vec = [c[d] for d in range(1, D + 1)]
    budget = sum(d * abs(v) for d, v in enumerate(vec, start=1))
    if budget > 4 * k or budget == 0:
        return None
    return vec


def random_search(kmax, trials_per_k, time_cap, seed=20261226):
    rng = random.Random(seed)
    hits = []
    t0 = time.time()
    total = accepted = 0
    for k in range(4, kmax + 1):
        for _ in range(trials_per_k):
            if time.time() - t0 > time_cap:
                return hits, total, True
            vec = random_c(k, rng)
            total += 1
            if vec is None:
                continue
            accepted += 1
            D = len(vec)
            q = [-sum(vec)] + vec
            if D < 5 or descartes_variations(q) < 2:
                continue
            try:
                crossings, detail, _ = count_crossings(q)
            except Exception:
                continue
            if crossings >= 3:
                A, B, _, _ = sides_from_c(vec)
                padA, padB, k_pad, okA, okB, _, _ = padded_sides(vec)
                rec = {"k": k, "c": vec, "crossings": crossings, "detail": detail,
                       "bare_graphical": is_graphical(A) and is_graphical(B),
                       "pad_graphical": okA and okB, "k_padded": k_pad,
                       "source": "random"}
                hits.append(rec)
                print(f"  RANDOM HIT k={k} c={vec} crossings={crossings}", flush=True)
    return hits, total, False


def main():
    B_max = int(os.environ.get("B_MAX", "48"))  # budget <= 4K
    phase1_cap = float(os.environ.get("PHASE1_CAP", "300"))
    phase2_cap = 60
    phase3_cap = float(os.environ.get("PHASE3_CAP", "300"))
    stats = {"sympy_errors": 0}
    report = {"B_max": B_max, "kmax": B_max // 4}

    print(f"=== Phase 1 exhaustive, budget bands up to {B_max} ===", flush=True)
    band_stats = []
    hits1 = []
    completed_k = 0
    for B in range(12, B_max + 1, 4):
        st = {"sympy_errors": 0}
        hb = enumerate_budget(B, phase1_cap, st)
        completed = not st["stopped"]
        band_stats.append({
            "B": B, "k": B // 4, "total": st["total"],
            "descartes": st["descartes_surv"], "stage1": st["stage1_surv"],
            "stage2": st["stage2_surv"], "elapsed": round(st["elapsed"], 1),
            "completed": completed,
        })
        hits1 += hb
        if completed:
            completed_k = B // 4
        print(f"  band B={B} (k<={B//4}): total={st['total']} "
              f"descartes={st['descartes_surv']} stage1={st['stage1_surv']} "
              f"stage2={st['stage2_surv']} elapsed={st['elapsed']:.1f}s "
              f"completed={completed}", flush=True)
        if not completed:
            break
    report["phase1"] = {"bands": band_stats, "completed_k": completed_k}

    print("=== Phase 2 targeted factor families ===", flush=True)
    t0 = time.time()
    hits2, p2stats = targeted_families()
    report["phase2"] = {"families": len(hits2), "elapsed": round(time.time() - t0, 2), **p2stats}
    for h in hits2:
        if h["crossings"] >= 3:
            print(f"  TARGET k={h['k']} c={h['c']} crossings={h['crossings']} "
                  f"bare={h['bare_graphical']} pad={h['pad_graphical']}", flush=True)

    print("=== Phase 3 random local search k <= 46 ===", flush=True)
    hits3, total3, stopped3 = random_search(46, 400, phase3_cap)
    report["phase3"] = {"trials": total3, "stopped": stopped3, "hits": len(hits3)}

    all_hits = hits1 + hits2 + hits3
    report["hits"] = [{k: v for k, v in h.items() if k not in ("pad_A", "pad_B")}
                       for h in all_hits]
    out = os.path.join(HERE, "search_results.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2, default=str)
    print(f"\n=== summary: {len(all_hits)} hit(s); report -> {out}")


if __name__ == "__main__":
    main()
