"""Finite arithmetic, structural witnesses and exact shock counts. Python 3.10+."""
from itertools import combinations, combinations_with_replacement
from math import comb


def edge_set(pairs):
    return {tuple(sorted(map(int, e))) for e in pairs.split()}


def complete(n):
    return set(combinations(range(n), 2))


def connected(n, edges):
    v = {0}
    for _ in range(n-1):
        for a, b in edges:
            if a in v or b in v:
                v.update((a, b))
    return len(v) == n


def shocks(edges):
    return {frozenset((a, b)) for a, b in combinations(edges, 2) if set(a) & set(b)}


def fatal(n, graph, k):
    return sum(not connected(n, graph - set().union(*choice))
               for choice in combinations(shocks(graph), k))


def penalty(n, graph, tree):
    assert tree <= graph and len(tree) == n-1 and connected(n, tree)
    L = n-2
    c = len(graph)-n+1
    score = 0
    for v in range(n):
        t = sum(v in edge for edge in tree)
        a = sum(v in edge for edge in graph-tree)
        score += comb(t-1, 2) + (t-1)*a
    assert L+2*c+score == len(shocks(graph))-len(shocks(graph-tree))
    return score


def sparse():
    g = edge_set('01 12 23 05 06 34 36 45 46 56')
    assert len(shocks(g)) == 20
    seen = set()
    for x in ('05 06 36 56', '05 06 46 56', '06 34 36 46',
              '06 45 46 56', '34 36 46 56', '36 45 46 56'):
        deleted = edge_set(x)
        assert len(g-deleted) == 6 and connected(7, g-deleted)
        active = shocks(deleted)
        assert len(active) == 5 and set().union(*active) == deleted
        seen.add(frozenset(active))
    assert len(seen) == 6
    print('c=4: six distinct five-shock events')


def dense():
    exceptional = set()
    for n in range(5, 14):
        for m in range(n+4, comb(n, 2)-2):
            c = m-n+1
            h = next(h for h in range(2, n) if comb(h, 2) >= c)
            if n >= 2*h-1:
                continue
            d = 2*m//n
            q = comb(n, 2)-m
            L = n-2
            if h == n-1:
                R = n-1-d
                assert 2*R <= L
                gap = q*q//4-R*R
            else:
                j, b = divmod(L, n-h)
                U = (n-h)*comb(j, 2)+j*b
                gap = L*(d-2)-2*U
            if gap <= 0:
                exceptional.add((n, m))
    assert exceptional == {(6,10),(6,11),(7,13),(7,17),(8,14),(8,15),(8,18),(8,19)}
    print('Dense exceptions:', sorted(exceptional))
    for n in range(9, 14):
        values = []
        for h in range((n+3)//2, n-1):
            j, b = divmod(n-2, n-h)
            U = (n-h)*comb(j, 2)+j*b
            values.append((n-2)*((h-1)*(h-2)//n)-2*U)
        assert min(values) > 0
        print('n =', n, 'gaps =', values)


def low_degree():
    for n, m, pairs, count in [
        (7, 13, '01 05 06 13 14 23 24 25 26 35 36 45 46', 38),
        (8, 14, '03 04 07 12 13 14 25 26 27 36 45 56 57 67', 56),
        (8, 15, '01 03 04 06 13 14 15 23 24 25 27 37 47 56 67', 41),
    ]:
        g = edge_set(pairs)
        assert len(g) == m and connected(n, g)
        assert fatal(n, g, 1) == 0 and fatal(n, g, 2) == count
        rival = []
        for ds in combinations_with_replacement(range(3, n), n):
            if sum(ds) != 2*m or max(ds) <= 4:
                continue
            a, b = ds.count(3), ds.count(4)
            lower = max(a*max(0, 4-a),
                        sum((x-3)*max(0, x-(n-a-1)) for x in ds if x >= 4))
            rival.append(9*a+3*b+lower)
        assert count < min(rival)
        print((n, m), 'two-shock count', count, '< irregular bound', min(rival))


def small_competitors():
    t = edge_set('01 12 03 04 25 26')
    g = t | set(combinations(range(3, 7), 2)) | {(1, 3)}
    assert len(g) == 13 and penalty(7, g, t) == 3

    t = edge_set('01 12 03 04 15 26 27')
    g = t | (set(combinations(range(3, 8), 2)) - {(3, 4), (6, 7)})
    assert len(g) == 15 and penalty(8, g, t) == 3

    t = edge_set('05 01 12 13 14 56 57')
    g = complete(8) - edge_set('15 16 17 25 35 45 02 03 04 06')
    assert len(g) == 18 and penalty(8, g, t) == 5

    for size, backbone, m, score in [
        (2, '23 24 25 36 37', 14, 3),
        (3, '34 35 36 37', 19, 6),
    ]:
        core = edge_set(backbone)
        g = core | complete(size) | {(v,u) for v in range(size) for u in range(4,8)}
        assert len(g) == m
        choices = set()
        for u in range(4,8):
            t = core | {(v,u) for v in range(size)}
            assert penalty(8, g, t) == score
            choices.add(frozenset(shocks(g-t)))
        assert len(choices) == 4
    print('All five exceptional competitors verified.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    sparse()
    dense()
    low_degree()
    small_competitors()
