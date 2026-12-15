"""Recompute the supplements. C++17 is needed only for equitable type counts."""
from fractions import Fraction as F
from pathlib import Path
import argparse
import os
import subprocess
import tempfile
import json

import crossing
import finite
import outside
import regular
import strengthen


def elementary():
    """Redundant rational checks of some finite arithmetic used in the text."""
    margins = []
    for d, p, z, q in ((3, '0.85', '.177', '.151'), (4, '.75', '.264', '.053'),
                       (5, '.5', '.544', '.081'), (6, '.5', '.52', '.036559')):
        p, z, q = map(F, (p, z, q))
        assert 1-p+p*z**(d-1) < z and p*z**(d-2) < q
        assert d*(1-z) > 1 and (1-q)**(d-1) > z and (d-1)*q < 1
        w = q/(1-(d-1)*q)
        if d == 5:
            for j, target in enumerate((29,13,4,1,3)):
                value = (1-q)**j - z*(2-z) + z*w*(j-6*(1-z))
                assert value > F(target, 1000)
                margins.append(int(10**6*value))
        else:
            assert 1-z > (d-1)*q + z*(d+1)*w
        if d == 6:
            assert 5*q < F('.183') and 7*w < F('.314')

    for i in range(1, 13):
        c = lambda k: F(min(2, max(0,k-3)),64)
        assert F(1,2**i) >= F(4-i,8)+i*c(i)
        for j in range(1,13):
            assert F(4,2**(i+j)) >= F(1,32)-c(i)-c(j)
    return dict(H_j_floor_millionths=margins)


def negative_controls():
    # On the diagonal at d=5 and p=1/2, a lower cap must be violated.
    p, center, fail, c, cap = regular.endpoint(5, F(1,2))
    x = regular.ONE - p*(regular.ONE-center)
    f = x*center
    value = regular.TWO*x.neglog()*(c-f)/f.neglog()
    assert value.lo <= cap.hi and value.hi >= cap.lo
    assert value.lo > cap.hi-regular.P//10**9
    assert fail.lo <= f.hi and fail.hi >= f.lo
    # An intentionally overstrong lower cost must be rejected, already at
    # s=d=2, i=1 for some rational r. Use a lower bound on gamma and ell.
    s, d, i = 2, 2, 1
    a = F(1, 4)
    cost = strengthen.coefficient(s,d,i)
    for j in range(250,501):
        r = F(j,1000)
        gam = (s+i)*(strengthen.C-a*r)*strengthen.logbounds(F(1,2))[0]/strengthen.logbounds(a*r)[1]
        ell = strengthen.logbounds(a+(1-a)*r)[0]
        if cost-strengthen.B*gam < F('1.34')*ell:
            return dict(rejected_charge_decrement="1e-9", rejected_scalar="1.34", at_r=str(r))
    raise AssertionError("Expected a violating test point")


def run():
    if not __debug__:
        raise RuntimeError("Keep Python assertions enabled")
    parser = argparse.ArgumentParser()
    parser.add_argument("--python-only", action="store_true",
                        help="skip both C++ checks and their type optimality claims")
    args = parser.parse_args()
    data = {}
    for name, check in (("elementary", elementary), ("controls", negative_controls),
                        ("crossing", crossing.check), ("regular", regular.check),
                        ("strengthen", strengthen.check), ("outside", outside.check),
                        ("finite", finite.check)):
        data[name] = check()
        print("PASS", name, flush=True)
    windows = [w for w in data["regular"]["windows"] if w["p"][0] != w["p"][1]]
    assert len(windows) == 6
    assert [sum(w[k] for w in windows) for k in ["direct","gradient","hessian"]] == [95307,91392,3015]
    if args.python_only:
        data["types"] = data["unbounded"] = "SKIPPED"
    else:
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("types","unbounded"):
                path = Path(__file__).resolve().with_name(name+".cpp")
                target = Path(tmp)/(name+(".exe" if os.name=="nt" else ""))
                subprocess.run([os.environ.get("CXX", "g++"), "-O3", "-std=c++17",
                                "-Wall", "-Wextra", "-pedantic", str(path), "-o", str(target)],
                               check=True)
                data[name] = subprocess.run([str(target)], capture_output=True,
                                            text=True, check=True).stdout.splitlines()
                print("PASS", name, flush=True)
    print(json.dumps(data, indent=2, sort_keys=True))


if __name__ == "__main__":
    run()
