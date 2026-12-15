"""Check the two-terminal and first-arrival bounds using component enumeration.

Each trial has a connected simple core H with distinguished h = 0.  Attach
s_v independent terminal edges at vertex v, or regard their other endpoints
as separate leaf seeds.  No logarithms or probabilistic sampling are used.
"""
from fractions import Fraction as F
from itertools import combinations, product
from math import prod


def parts(n, edges, mask):
    blocks = [{i} for i in range(n)]
    for i, (v, w) in enumerate(edges):
        if mask >> i & 1 and blocks[v] is not blocks[w]:
            block = blocks[v] | blocks[w]
            for u in block:
                blocks[u] = block
    return tuple(tuple(sorted(block)) for i, block in enumerate(blocks)
                 if i == min(block))


def two_balls(n, edges, mask):
    """All possible sources of a time-one activation reaching i by step three."""
    adj = [{i} for i in range(n)]
    for j, (v, w) in enumerate(edges):
        if mask >> j & 1:
            adj[v].add(w)
            adj[w].add(v)
    return tuple(set().union(*(adj[j] for j in adj[i])) for i in range(n))


def check_rate(p):
    alpha, fail = 1-p, 1-p*p
    graphs = comparisons = tight = partial = 0
    for n in range(2, 5):
        pairs = tuple(combinations(range(n), 2))
        for mask in range(1 << len(pairs)):
            edges = tuple(edge for i, edge in enumerate(pairs) if mask >> i & 1)
            m = len(edges)
            if len(parts(n, edges, -1)) != 1:
                continue
            graphs += 1
            q = m-n+1
            weights = [p**k * alpha**(m-k) for k in range(m+1)]
            probabilities = {}
            balls = []
            for opened in range(1 << m):
                partition = parts(n, edges, opened)
                balls.append(two_balls(n, edges, opened))
                probabilities[partition] = (probabilities.get(partition, F(0))
                                             + weights[opened.bit_count()])
            assert sum(probabilities.values()) == 1
            x = [sum(w for blocks, w in probabilities.items() if i in blocks[0])
                 for i in range(n)]
            for counts in product(range(4), repeat=n-1):
                if not any(counts):
                    continue
                s = (0,) + counts
                f = [1-alpha**k for k in s]
                disconnected = reached = F(0)
                for blocks, weight in probabilities.items():
                    # First block contains h. For the post-activation bound
                    # force this block reached and exclude h from the count.
                    disconnected += weight*alpha**sum(s[i] for i in blocks[0])
                    reached += weight*(len(blocks[0])-1 + sum(
                        len(block)*(1-alpha**sum(s[i] for i in block))
                        for block in blocks[1:]))
                z = sum(a*b for a, b in zip(x, f))
                assert reached-sum(f) <= p*m-z
                # Test the layout-B gain without forcing h. Include h in
                # this independent test, as here it may be near a seed.
                tally = [[0]*(sum(s)+1) for _ in weights]
                for mask, neighborhoods in enumerate(balls):
                    layer = tally[mask.bit_count()]
                    for ball in neighborhoods:
                        layer[sum(s[i] for i in ball)] += 1
                at_three = sum(weights[k]*count*(1-alpha**j)
                               for k, layer in enumerate(tally)
                               for j, count in enumerate(layer) if count)
                assert at_three-sum(f) >= p*p*sum(alpha**k for k in s if k)
                basic = fail**(q+sum(s))
                assert disconnected >= basic
                extremal = q == 0 and all(k == 1 and (0, i) in edges
                                          for i, k in enumerate(s) if k)
                assert (disconnected == basic) == extremal
                tight += disconnected == basic
                penalties = []
                for k, y in zip(s, x):
                    # Exponentiate the bound with a negative sign. The
                    # strongest (smallest) exponent gives the largest factor.
                    options = [fail**i*(1-y*(1-alpha**k))/(1-y*(1-alpha**i))
                               for i in range(k+1)]
                    best = max([alpha, *options])
                    partial += best > max(alpha, options[0], options[-1])
                    penalties.append(best)
                assert disconnected >= fail**q*prod(penalties)
                comparisons += 1
    assert tight > 0 and graphs == 43
    return dict(p=str(p), rooted_graphs=graphs, terminal_assignments=comparisons,
                tight_basic=tight, strictly_better_partial_terms=partial)


def check():
    if not __debug__:
        raise RuntimeError("Use assertions for exact checks.")
    results = [check_rate(p) for p in (F(1, 2), F(2, 3))]
    assert results[0]["strictly_better_partial_terms"] > 0
    # Three parallel h-x and three parallel x-o edges. Dropping the simplicity
    # assumption at h makes the degree-four theorem false at p=1/2.
    edges = ((0, 1),)*3 + ((1, 2),)*3
    failure = F(sum(2 not in parts(3, edges, mask)[0] for mask in range(64)), 64)
    prediction = F(3, 4)**5
    assert failure == F(15, 64) < prediction
    return dict(rates=results, parallel_both_ends=dict(
        failure=str(failure), invalid_lower_bound=str(prediction)))
