import os as _os
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))  # experiment root of this file
# -*- coding: utf-8 -*-
"""Emit platform certificates: rational kappa points where orbit prior gives
exact Ls=Lq=2k-3 (Fraction exact, static enumeration + seq backward induction).
"""
import sys, os, json
from fractions import Fraction as F
BASE = _ROOT
sys.path.insert(0, os.path.join(BASE, "static"))
sys.path.insert(0, os.path.join(BASE, "seq"))
import certify_static as cs
import certify_seq as cseq

C = F(1, 5)
HERE = os.path.dirname(os.path.abspath(__file__))

# (kappa, t) pairs verified in platform_lb.py
CASES = [
    ("3/2", "1/3"),
    ("61/40", "1/3"),
    ("31/20", "1/4"),
    ("63/40", "1/3"),
    ("8/5", "1/3"),
]

out = []
for ks, ts in CASES:
    k = F(ks); t = F(ts); h = k - 1
    worlds = [[h, t, t], [t, h, t], [t, t, h]]
    w = [F(1, 3)] * 3
    Ls, info = cs.lower_bound_exact(worlds, w)
    Lq, _, _ = cseq.backward_induction(worlds, w)
    plat = 2 * k - 3  # d-unit (F=V/c)
    eq = (Ls / C == plat and Lq / C == plat)
    rec = dict(kappa=ks, t=ts, worlds=[[str(x) for x in r] for r in worlds],
               weights=["1/3"] * 3, Ls_acc=str(Ls), Lq_acc=str(Lq),
               plat_d=str(plat), Ls_c=float(Ls / C), Lq_c=float(Lq / C),
               exact_equality=bool(eq), design=list(map(str, info[0])))
    out.append(rec)
    print(f"k={ks} t={ts} Ls/c={float(Ls/C):.4f} Lq/c={float(Lq/C):.4f} "
          f"plat_d={float(plat):.4f} equality={eq}")
    assert eq, f"equality failed at {ks}"

json.dump(out, open(os.path.join(HERE, "platform_cert.json"), "w"), indent=1)
print("platform_cert.json written")
