"""Exact integer certificate for the degree-dependent charge in density.tex."""
from functools import lru_cache
from math import isqrt
from pathlib import Path

P = 10**18
C = 81520 * P // 100000
M = 855038 * P // 1000000
Q = (C + M - P)//2
ERR = 10000

# f in millionths, A_3, A_4, A_5, A_6, A_{>=7}, B in billionths
ROWS = (
    (40000, 240829421, 240829421, 240829421, 240829421, 240829421, 0),
    (55000, 278329421, 278329421, 278329421, 259876444, 258488067, 0),
    (65000, 294374637, 303329421, 271294556, 270100242, 266321756, 0),
    (75000, 285625548, 285230757, 284652092, 278044098, 262925973, 0),
    (80000, 291041889, 291089932, 290859746, 289812710, 250783273, 0),
    (81500, 292648087, 292662814, 292674884, 286062710, 247033273, 0),
    (82000, 293188259, 293233014, 293309126, 284812710, 245783273, 0),
    (85000, 296482026, 296679023, 297438295, 277312710, 246214680, 0),
    (90000, 301690851, 302294522, 304273668, 271169169, 251169593, 0),
    (95000, 306679749, 307439229, 310968719, 262687277, 255963130, 0),
    (100000, 310994715, 311443311, 314930018, 260607413, 260607413, 0),
    (105000, 315136965, 315197711, 315072880, 265112964, 265112964, 0),
    (106000, 316076937, 316286333, 315103676, 265997489, 265997489, 0),
    (107000, 317044068, 317462571, 315105594, 266878438, 266878438, 0),
    (110000, 319897018, 320990392, 317257033, 269488975, 269488975, 0),
    (115000, 324448233, 326750638, 305873914, 273743529, 273743529, 0),
    (120000, 328717789, 332300658, 293373914, 277883769, 277883769, 0),
    (125000, 332760578, 337671760, 281916039, 281916039, 281916039, 0),
    (130000, 336471382, 343375873, 285845998, 285845998, 285845998, 0),
    (133500, 338902296, 344853459, 288535850, 288535850, 288535850, 0),
    (134000, 339230220, 344660817, 288917458, 288917458, 288917458, 0),
    (135000, 339912094, 344360141, 289678713, 289678713, 289678713, 0),
    (140000, 343169543, 342537417, 293418740, 293418740, 293418740, 0),
    (150000, 351646267, 319224962, 300636757, 300636757, 300636757, 0),
    (160000, 359441056, 307528444, 307528444, 307528444, 307528444, 0),
    (170000, 362557300, 314117220, 314117220, 314117220, 314117220, 7670196),
    (175000, 366476407, 317304231, 317304231, 317304231, 317304231, 2034327),
    (177000, 365737664, 318559688, 318559688, 318559688, 318559688, 0),
    (177400, 365690072, 318809375, 318809375, 318809375, 318809375, 894264),
    (177640, 365651538, 318959041, 318959041, 318959041, 318959041, 1430823),
    (177800, 365624576, 319058758, 319058758, 319058758, 319058758, 1886917),
    (178000, 365731745, 319183336, 319183336, 319183336, 319183336, 6670778),
    (178500, 365418351, 319494045, 319494045, 319494045, 319494045, 7321597),
    (179000, 364908658, 319804283, 319804283, 319804283, 319804283, 5360034),
    (180000, 364128600, 320422546, 320422546, 320422546, 320422546, 3848849),
    (182000, 362690537, 321651078, 321651078, 321651078, 321651078, 4266605),
    (183600, 361334828, 322626040, 322626040, 322626040, 322626040, 237429),
    (184000, 360702783, 322869046, 322869046, 322869046, 322869046, 0),
    (185000, 360538185, 323474105, 323474105, 323474105, 323474105, 0),
    (190000, 352964639, 326460680, 326460680, 326460680, 326460680, 0),
    (200000, 341019531, 332245252, 332245252, 332245252, 332245252, 0),
    (210000, 337787699, 337787699, 337787699, 337787699, 337787699, 0),
    (220000, 343097615, 343097615, 343097615, 343097615, 343097615, 0),
    (235000, 370205619, 370205619, 370205619, 370205619, 370205619, 0),
    (250000, 407705619, 407705619, 407705619, 407705619, 407705619, 0),
)

def series(x):
    """Floor computation of -P ln(x/P) on [1/2,1], error < 200."""
    assert P//2 <= x <= P
    t = P*(P-x)//(P+x)
    z = t*t//P
    v = t
    total = 0
    for j in range(1, 45, 2):
        total += v//j
        v = v*z//P
    return 2*total


LOG_TWO = series(P//2)
assert 9*P < 4*45*3**45


@lru_cache(None)
def log_lo(x):
    assert 0 < x <= P
    k = P.bit_length() - x.bit_length()
    if x << k > P:
        k -= 1
    assert 0 <= k < 49
    return k*LOG_TWO + series(x << k)


def a_hi(f, g):
    """Upper bound for -P ln x, rounding sqrt down. Clamp above 1."""
    x = (P-2*(f-g)+isqrt(P*P+4*P*(f+g)+4*(f-g)**2))//4
    return log_lo(min(x, P))+ERR


KNOTS = tuple(row[0]*(P//1000000) for row in ROWS)
VALS = tuple(tuple(v*(P//10**9) for v in row[1:]) for row in ROWS)


@lru_cache(None)
def coefficients(i, f):
    l, r = KNOTS[i:i+2]
    assert l <= f <= r
    return tuple((x*(r-f)+y*(f-l))//(r-l)
                 for x, y in zip(VALS[i], VALS[i+1]))


TARGETS = tuple(v*(P//1000) for v in (543,554,565,576))


@lru_cache(None)
def distance_lo(x,y):
    """Lower bound on distance of -ln(f)/3 from TARGETS over [x,y]."""
    low,high = log_lo(y),log_lo(x)+ERR
    return min(max(0,low-3*t,3*t-high) for t in TARGETS)//3


def charge(i, f, a, z, target):
    """Corner upper estimate. Index -1 denotes the unmodified charge."""
    if i < 0:
        if not f or f >= C:
            return 0
        return 1+(C-f)*a//log_lo(f)
    F = log_lo(f)
    values = coefficients(i, f)
    bound = (values[4]+1)*a//P
    for d, A in enumerate(values[:5], 3):
        total = (C-f)*P+(A+1)*a*d-A*F
        if d == 3:
            B = values[5]
            total += d*((B+1)*abs(a-target)-B*z)
        bound = max(bound, total//(d*P))
    return bound+1


@lru_cache(None)
def corner(i, j, f, g, zf, zg, tf, tg):
    return charge(i,f,a_hi(f,g),zf,tf)+charge(j,g,a_hi(g,f),zg,tg)


def coarse(i, f, h, g):
    """One-sided maximum over [f,h] with opposite failure at least g."""
    a = a_hi(h,g)
    if i < 0:
        if f >= C:
            return 0
        if h >= C:
            return C-f
        return 1+(C-f)*min(a,log_lo(h))//log_lo(h)
    F = log_lo(h)
    bound = 0
    for d, (u,v) in enumerate(zip(coefficients(i,f)[:5],coefficients(i,h)[:5]),3):
        l,r = min(u,v),max(u,v)+1
        bound = max(bound, ((C-f)*P+r*a*d-l*F)//(d*P))
    penalty = max(coefficients(i,f)[5],coefficients(i,h)[5])+1
    return max(bound,r*a//P)+1+penalty


@lru_cache(None)
def curvature(i,f,h):
    """Integer ceiling for the negative pure f-derivative of the charge."""
    F = log_lo(h)
    if i < 0:
        return 7+2*P//F+(C+h)*P**3//(f*f*F*F)
    K = 0
    l, r = KNOTS[i:i+2]
    for d,(u,v) in enumerate(zip(VALS[i][:5],VALS[i+1][:5]),3):
        b = max(0,u-v)
        t = max(u,v)
        K = max(K, 2+t*(5*d*f*f+P*P)//(P*d*f*f)
                +2*b*(d*f+P)//((r-l)*d*f))
    u, v = VALS[i][5], VALS[i+1][5]
    return K+2+5*max(u,v)//P+2*abs(u-v)//(r-l)


def cover():
    cuts = (0, *KNOTS, P//2, P)
    spans = [(a,b,i if 0 <= i < len(KNOTS)-1 else -1)
             for i,(a,b) in enumerate(zip(cuts,cuts[1:]),-1)]
    todo = [(x,y,i,u,v,j,0,1 if x==u else 2) for x,y,i in spans for u,v,j in spans if x>=u]
    easy = curved = depth = area = 0
    while todo:
        x,y,i,u,v,j,d,multiplier = todo.pop()
        tf = TARGETS[-1] if v <= 95*P//1000 else TARGETS[0]
        tg = TARGETS[-1] if y <= 95*P//1000 else TARGETS[0]
        if coarse(i,x,y,u)+coarse(j,u,v,x) <= Q:
            easy += 1
        elif x*u > 0 and max(y,v) <= P//2 and (
                8*P*(Q-max(corner(i,j,f,g,distance_lo(x,y),distance_lo(u,v),tf,tg)
                           for f in (x,y) for g in (u,v)))
                >= curvature(i,x,y)*(y-x)**2 + curvature(j,u,v)*(v-u)**2):
            curved += 1
        else:
            assert d < 32
            if y-x >= v-u:
                z = (x+y)//2
                todo.extend(((x,z,i,u,v,j,d+1,multiplier),(z,y,i,u,v,j,d+1,multiplier)))
            else:
                z = (u+v)//2
                todo.extend(((x,y,i,u,z,j,d+1,multiplier),(x,y,i,z,v,j,d+1,multiplier)))
            continue
        depth = max(depth,d)
        area += (y-x)*(v-u)*multiplier
    assert area == P*P
    return dict(coarse=easy, interpolation=curved, max_depth=depth)


def check():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled.")
    printed = Path(__file__).with_name("coefficients.tex").read_text(encoding="utf-8")
    table = tuple(tuple(map(int, line.rstrip(" \\").split(" & ")))
                  for line in printed.splitlines() if line[:1].isdigit())
    assert table == ROWS
    assert all(row[0] >= row[5] >= 0 for row in VALS)
    assert all(min(row) >= 0 for row in VALS)
    assert all(a < b for a,b in zip(KNOTS,KNOTS[1:]))
    assert KNOTS[0] == P//25 and KNOTS[-1] == P//4
    assert 95*P//1000 in KNOTS
    # At the root g = 0, so the whole charge is at the other endpoint.
    root_cap = 317066*P//10**6
    assert Q-root_cap == 18053*P//10**6
    cuts = (0, *KNOTS)
    for i, (u, v) in enumerate(zip(cuts, cuts[1:]), -1):
        assert coarse(i, u, v, 0) <= root_cap
    # On [1/4, 1/2] the charge is at most s*ln(2) by the tangent bound.
    s = 45742953*P//10**8
    assert C*P < s*(P+log_lo(s))
    assert s*(LOG_TWO+ERR) < root_cap*P
    assert Q*2 == C+M-P
    assert M == 855038 * P // 1000000 and Q == 335119 * P // 1000000
    return dict(cover=cover(), upper='0.855038', edge_cap='0.335119',
                intercept='0.184800', root_cap='0.317066', root_cells=len(cuts)-1)


if __name__ == '__main__':
    import json
    print(json.dumps(check(), indent=2, sort_keys=True))
