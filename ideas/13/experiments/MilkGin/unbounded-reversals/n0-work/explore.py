"""Scratch: solve z(a), a(L) and evaluate bounds over the 47-edge windows."""
import math
from fractions import Fraction


def a_of_z(z):
    return math.log(1 + 1 / z) / (2 + z)


def L_of_z(z):
    a = a_of_z(z)
    return (1 + z) * math.exp(-a * z)


def solve_z(Ltarget, it=200):
    lo, hi = 1e-5, 1e3
    # L(z) increasing in z
    for _ in range(it):
        mid = (lo + hi) / 2
        if L_of_z(mid) > Ltarget:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


targets = {
    "r1 lo 1.38": 1.38, "r1 hi 1.39": 1.39,
    "r2 lo 3.61": 3.61, "r2 hi 3.62": 3.62,
}
a_s = 0.9293146194945202
rows = []
for name, Lt in targets.items():
    z = solve_z(Lt)
    a = a_of_z(z)
    zeta = z / (1 + z)
    J = 1 / a + z * (1 + z)
    rows.append((name, Lt, z, a, zeta, J))
    print(f"{name:14s} L={Lt:.4f} z={z:.6f} a={a:.6f} zeta={zeta:.6f} J={J:.6f}")

# union a-range
as_ = [r[3] for r in rows]
print("a window union: [", min(as_), ",", max(as_), "], a_s=", a_s,
      " margin hi=", a_s - max(as_))

# sample J, zeta, z on a grid over the union
print("\ngrid scan a in [", min(as_), ",", max(as_), "]")
zeta_lo = zeta_hi = J_lo = J_hi = z_lo = z_hi = None
for k in range(41):
    a = min(as_) + (max(as_) - min(as_)) * k / 40
    # solve z for this a
    lo, hi = 1e-5, 1e3
    for _ in range(120):
        z = (lo + hi) / 2
        if a_of_z(z) > a:
            lo = z
        else:
            hi = z
    z = (lo + hi) / 2
    zeta = z / (1 + z)
    J = 1 / a + z * (1 + z)
    zeta_lo = zeta if zeta_lo is None else min(zeta_lo, zeta)
    zeta_hi = zeta if zeta_hi is None else max(zeta_hi, zeta)
    J_lo = J if J_lo is None else min(J_lo, J)
    J_hi = J if J_hi is None else max(J_hi, J)
    z_lo = z if z_lo is None else min(z_lo, z)
    z_hi = z if z_hi is None else max(z_hi, z)
print(f"z in [{z_lo:.6f},{z_hi:.6f}]  zeta in [{zeta_lo:.6f},{zeta_hi:.6f}]  J in [{J_lo:.6f},{J_hi:.6f}]")

# P3 example brackets
P3 = [-24, 74, -85, 45, -11, 1]
def peval(P, x):
    v = Fraction(0)
    for c in reversed(P):
        v = v * x + c
    return v
for root, brackets in [(2, ("199/100", "201/100")),
                        (3, ("299/100", "301/100")),
                        (4, ("399/100", "401/100"))]:
    mus = []
    for br in brackets:
        v = peval(P3, Fraction(br))
        mus.append(abs(float(v)))
        print("P3 L=", br, "P=", float(v))
    print("  mu for root", root, "=", min(mus))
