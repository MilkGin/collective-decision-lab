"""Exact two-missing-edge reliability and crossing certificates.

Python 3.10+, standard library only. Enumerates partition types under the
ordinary-vertex permutations. Uses a bounded cache of packed integer
polynomials, processing missing-edge endpoints before ordinary vertices.
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
import time
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from pathlib import Path


HERE = Path(__file__).resolve().parent


def set_partitions(n):
    def visit(labels, count):
        if len(labels) == n:
            yield tuple(tuple(i for i, label in enumerate(labels) if label == j) for j in range(count))
        else:
            for label in range(count + 1):
                yield from visit(labels + (label,), max(count, label + 1))

    yield from visit((0,), 1)


def partial_compositions(total, length):
    if not length:
        yield (), total
    else:
        for first in range(total + 1):
            for tail, left in partial_compositions(total - first, length - 1):
                yield (first,) + tail, left


@lru_cache(maxsize=None)
def integer_partitions(total, minimum=1):
    if not total:
        return ((),)
    return tuple((first,) + rest for first in range(minimum, total + 1)
                 for rest in integer_partitions(total - first, first))


def bell_and_norm(n):
    """Independent Stirling recurrence for the partition count and absolute Möbius sum."""
    row = [1]
    for size in range(1, n + 1):
        row = [0] + [row[k - 1] + (k * row[k] if k < len(row) else 0)
                     for k in range(1, size + 1)]
    return sum(row), sum(row[k] * math.factorial(k - 1) for k in range(1, n + 1))


@lru_cache(maxsize=8192)
def geometric(bits, count):
    return ((1 << (bits*count))-1)//((1 << bits)-1)


def repack_balanced(value, old_bits, new_bits):
    """Widen balanced signed digits using byte slices, once per completed state."""
    if not value or old_bits == new_bits:
        return value
    assert new_bits > old_bits and old_bits % 8 == new_bits % 8 == 0
    # One extra slot is enough even if the leading signed digit is negative.
    count = (abs(value).bit_length()+old_bits-1)//old_bits + 1
    bias = 1 << (old_bits-1)
    unsigned = value + bias*geometric(old_bits,count)
    old_bytes, new_bytes = old_bits//8, new_bits//8
    raw = unsigned.to_bytes(count*old_bytes,'little')
    expanded = bytearray(count*new_bytes)
    for i in range(old_bytes):
        expanded[i::new_bytes] = raw[i::old_bytes]
    return int.from_bytes(expanded,'little')-bias*geometric(new_bits,count)


class PackedSolver:
    def __init__(self, n, missing, cache_size, external_ordinary=None, pattern_first=False,
                 compact_digits=False, *, bivariate=False):
        self.n = n
        self.missing = tuple((u + 1, v + 1) for u, v in missing)
        self.s = max(itertools.chain.from_iterable(self.missing))
        self.nbrs = {tag: tuple(v if u == tag else u for u, v in self.missing if tag in (u, v))
                     for tag in range(self.s + 1)}
        self.m = math.comb(n, 2) - len(missing)
        self.shocks = sum(math.comb(n - 1 - len(self.nbrs[v + 1]) if v < self.s else n - 1, 2)
                          for v in range(n))
        # Optional joint index N(B) + (N(G)+1)*|B| for the mixed model.
        self.edge_stride = self.shocks + 1 if bivariate else 0
        self.degree_bits = (n - 1).bit_length()
        self.unit = 1 << self.degree_bits
        self.mask = self.unit - 1
        self.bell, self.norm = bell_and_norm(n)
        self.bits = (self.norm << self.m).bit_length() + 1
        self.compact_digits = compact_digits
        if compact_digits:
            # A state on r remaining vertices has at most 2^C(r,2) terms.
            # Its children return a packed polynomial of this width.
            self.bits = 8*((self.bits+7)//8)
            self.widths = [8*((math.comb(r,2)+2+7)//8) for r in range(n+2)]
        self.base = 1 << self.bits
        self.external_ordinary = external_ordinary
        self.pattern_first = pattern_first
        self.solve = lru_cache(maxsize=cache_size)(self._solve)
        self.block_options = lru_cache(maxsize=100_000)(self._block_options)
        self.group_options = lru_cache(maxsize=100_000)(self._group_options)

    def lookup(self, state):
        if self.external_ordinary is not None and not any(block[-1] >= self.unit for block in state):
            return self.external_ordinary(state)
        return self.solve(state)

    def canonical(self, blocks):
        """Discard missing-edge tags no longer relevant to any optional edge."""
        if not any(block[-1] >= self.unit for block in blocks):
            return tuple(sorted(blocks))
        positions = {v >> self.degree_bits: i for i, block in enumerate(blocks)
                     for v in block if v >= self.unit}
        active = [(u, v) for u, v in self.missing if u in positions and v in positions
                  and positions[u] != positions[v]]
        if len(active) == 2:
            return tuple(sorted(blocks))
        if active:
            # Once only one missing optional edge remains, use the common tags 1,2.
            u, v = active[0]
            mapping = {u: self.unit, v: 2 * self.unit}
            normalized = [tuple(sorted((x & self.mask) | mapping.get(x >> self.degree_bits, 0)
                                       for x in block)) for block in blocks]
        else:
            normalized = [tuple(sorted(x & self.mask for x in block)) for block in blocks]
        return tuple(sorted(normalized))

    def initial(self):
        """Aggregate partition types, with their number of labeled realizations."""
        weights = defaultdict(int)
        ordinary = self.n - self.s
        ordinary_factorial = math.factorial(ordinary)
        label_count = 0
        abs_mu_count = 0
        for special_blocks in set_partitions(self.s):
            for attached, left in partial_compositions(ordinary, len(special_blocks)):
                for other_sizes in integer_partitions(left):
                    blocks = []
                    multiplicity_denominator = 1
                    degree_sum = 0
                    for special, count in zip(special_blocks, attached):
                        multiplicity_denominator *= math.factorial(count)
                        size = len(special) + count
                        tags = {v + 1 for v in special}
                        block = [size - 1] * count
                        for tag in tags:
                            degree = size - 1 - sum(neighbor in tags for neighbor in self.nbrs[tag])
                            block.append(tag * self.unit + degree)
                        blocks.append(tuple(sorted(block)))
                        degree_sum += sum(v & self.mask for v in block)
                    for size in other_sizes:
                        multiplicity_denominator *= math.factorial(size)
                        blocks.append((size - 1,) * size)
                        degree_sum += size * (size - 1)
                    for copies in Counter(other_sizes).values():
                        multiplicity_denominator *= math.factorial(copies)
                    multiplicity, remainder = divmod(ordinary_factorial, multiplicity_denominator)
                    assert not remainder
                    label_count += multiplicity
                    mu = (-1) ** (len(blocks) - 1) * math.factorial(len(blocks) - 1)
                    abs_mu_count += multiplicity * abs(mu)
                    cross = self.m - degree_sum // 2
                    weights[self.canonical(blocks)] += multiplicity * mu * (-1) ** cross
        assert label_count == self.bell and abs_mu_count == self.norm
        return {state: weight for state, weight in weights.items() if weight}

    def _block_options(self, block, blocked):
        groups = tuple(Counter(block).items())
        ranges = [range(count + 1) if (v >> self.degree_bits) not in blocked else (0,)
                  for v, count in groups]
        outcomes = []
        for chosen in itertools.product(*ranges):
            new = []
            selected = neighbor_degree = 0
            weight = 1
            for (v, count), take in zip(groups, chosen):
                new.extend([v] * (count - take))
                new.extend([v + 1] * take)
                selected += take
                neighbor_degree += (v & self.mask) * take
                weight *= math.comb(count, take)
            outcomes.append((tuple(sorted(new)), selected, neighbor_degree, weight))
        return tuple(outcomes)

    def _group_options(self, block, copies, blocked):
        actual_blocked = tuple(tag for tag in blocked if any(v >> self.degree_bits == tag for v in block))
        outcomes = self.block_options(block, actual_blocked)
        if copies == 1:
            return tuple(((new,), count, degrees, weight) for new, count, degrees, weight in outcomes)
        grouped = []
        for indices in itertools.combinations_with_replacement(range(len(outcomes)), copies):
            weight = math.factorial(copies)
            for count in Counter(indices).values():
                weight //= math.factorial(count)
            blocks = []
            selected = neighbor_degree = 0
            for i in indices:
                new, count, degrees, mult = outcomes[i]
                blocks.append(new)
                selected += count
                neighbor_degree += degrees
                weight *= mult
            grouped.append((tuple(blocks), selected, neighbor_degree, weight))
        return tuple(grouped)

    def _solve(self, state):
        """Packed polynomial, shifted down by the sum C(current degree,2)."""
        if len(state) <= 1:
            return 1
        # Eliminate tagged vertices first. In the adjacent-edge case choose
        # the common missing-edge endpoint; this removes both constraints.
        tagged = [(len(self.nbrs[v >> self.degree_bits]), len(block), v, index)
                  for index, block in enumerate(state) for v in block if v >= self.unit]
        if tagged:
            _, _, chosen, index = max(tagged)
        else:
            if self.pattern_first:
                index = max(range(len(state)), key=lambda i: math.prod(c+1 for c in Counter(state[i]).values()))
            else:
                index = max(range(len(state)), key=lambda i: len(state[i]))
            chosen = state[index][-1]
        tag = chosen >> self.degree_bits
        degree = chosen & self.mask
        chosen_tail = list(state[index])
        chosen_tail.remove(chosen)
        other_blocks = list(state)
        del other_blocks[index]
        blocked = self.nbrs[tag]
        options = [self.group_options(block, copies, blocked)
                   for block, copies in Counter(other_blocks).items()]
        transitions = defaultdict(int)
        original = math.comb(degree, 2)
        shift = [math.comb(degree+s,2)-original for s in range(self.n)]
        for group in itertools.product(*options):
            blocks = [tuple(chosen_tail)] if chosen_tail else []
            selected = neighbor_degree = 0
            weight = 1
            for updated, count, degrees, mult in group:
                blocks.extend(updated)
                selected += count
                neighbor_degree += degrees
                weight *= mult
            exponent = shift[selected] + neighbor_degree + self.edge_stride * selected
            if selected & 1:
                weight = -weight
            # In an entirely ordinary state all descendants are ordinary.
            # Their blocks are already individually sorted.
            next_state = self.canonical(blocks) if tagged else tuple(sorted(blocks))
            transitions[next_state, exponent] += weight
        total = 0
        child_solver = self.lookup if tagged else self.solve
        remaining = sum(map(len,state)) if self.compact_digits else 0
        inner_bits = self.widths[remaining] if self.compact_digits else self.bits
        for (next_state, exponent), weight in transitions.items():
            if weight:
                term = child_solver(next_state) << (inner_bits * exponent)
                if weight == 1:
                    total += term
                elif weight == -1:
                    total -= term
                else:
                    total += weight * term
        if self.compact_digits:
            outer_bits = self.bits if remaining == self.n else self.widths[remaining+1]
            return repack_balanced(total,inner_bits,outer_bits)
        return total

    def polynomial(self, progress=False, retain_cache=False):
        started = time.monotonic()
        shared_before = self.external_ordinary.cache_info() if self.external_ordinary is not None else None
        weights = self.initial()
        states = sorted(weights.items(), key=lambda item: (len(item[0]), item[0]))
        packed = 0
        for index, (state, weight) in enumerate(states, 1):
            low = sum(math.comb(v & self.mask, 2) for block in state for v in block)
            if self.edge_stride:
                low += self.edge_stride * (sum(v & self.mask for block in state for v in block)//2)
            packed += weight * (self.lookup(state) << (self.bits * low))
            if progress and index % 100 == 0:
                print(f'{index}/{len(states)}; {self.solve.cache_info()}; {time.monotonic()-started:.1f}s', flush=True)
        result = []
        for _ in range(self.shocks + self.edge_stride*self.m + 1):
            digit = (packed + self.base // 2) % self.base - self.base // 2
            result.append(digit)
            packed = (packed - digit) // self.base
        assert packed == 0 and sum(result) == 1
        info = dict(initial_states=len(states), cache_hits=self.solve.cache_info().hits,
                    cache_misses=self.solve.cache_info().misses, cache_retained=self.solve.cache_info().currsize,
                    digit_bits=self.bits, norm=self.norm, compact_digits=self.compact_digits)
        if shared_before is not None:
            shared_after = self.external_ordinary.cache_info()
            info.update(shared_hits=shared_after.hits-shared_before.hits,
                        shared_misses=shared_after.misses-shared_before.misses)
        if not retain_cache:
            self.clear()
        print(f'{info}; {time.monotonic()-started:.1f}s', flush=True)
        return result[::-1], info

    def clear(self):
        self.solve.cache_clear()
        self.block_options.cache_clear()
        self.group_options.cache_clear()


def trim(coeffs):
    coeffs = list(coeffs)
    while len(coeffs) > 1 and not coeffs[-1]:
        coeffs.pop()
    return coeffs


def endpoint_factor(coeffs):
    coeffs = list(coeffs)
    a = b = 0
    if not any(coeffs):
        raise ValueError("The two polynomials coincide.")
    while not coeffs[0]:
        coeffs.pop(0)
        a += 1
    while sum(coeffs) == 0 and len(coeffs) > 1:
        partial = 0
        quotient = []
        for c in coeffs[:-1]:
            partial += c
            quotient.append(partial)
        coeffs = quotient
        b += 1
    return a, b, coeffs


def numerator(coeffs, x):
    a, b = x.numerator, x.denominator
    value = coeffs[-1]
    power = b
    for c in reversed(coeffs[:-1]):
        value = a * value + power * c
        power *= b
    return value


def isolate(coeffs, left, right, steps=44):
    left_sign = numerator(coeffs, left) > 0
    assert (numerator(coeffs, right) > 0) != left_sign
    for _ in range(steps):
        middle = (left + right) / 2
        value = numerator(coeffs, middle)
        if not value:
            return [str(middle), str(middle)]
        if (value > 0) == left_sign:
            left = middle
        else:
            right = middle
    return [str(left), str(right)]


def certificate(left, right):
    delta = trim(a - b for a, b in itertools.zip_longest(left, right, fillvalue=0))
    a, b, reduced = endpoint_factor(delta)
    d = len(reduced) - 1
    transformed = [sum(reduced[i] * math.comb(d-i, k-i) for i in range(k+1))
                   for k in range(d+1)]
    sign_indices = [i for i, c in enumerate(transformed) if c]
    changes = [[i,j] for i,j in zip(sign_indices, sign_indices[1:])
               if (transformed[i] > 0) != (transformed[j] > 0)]
    signs = [reduced[0], numerator(reduced,Fraction(1,2)), sum(reduced)]
    brackets = []
    if signs[0] > 0 and signs[1] < 0 and signs[2] > 0:
        brackets = [isolate(reduced,Fraction(0),Fraction(1,2)), isolate(reduced,Fraction(1,2),Fraction(1))]
    return dict(difference=delta, p_factor=a, one_minus_p_factor=b, reduced=reduced,
                descartes_coefficients=transformed, sign_changes=changes,
                endpoint_values=[signs[0], signs[2]], half_numerator=numerator(delta, Fraction(1,2)),
                half_denominator_power_of_two=len(delta)-1, root_brackets=brackets,
                exactly_two_crossings=(len(changes)==2 and len(brackets)==2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('n', type=int, nargs='+')
    parser.add_argument('--cache-size', type=int, default=300_000)
    parser.add_argument('--progress', action='store_true')
    parser.add_argument('--no-share-ordinary', action='store_true')
    parser.add_argument('--pattern-first', action='store_true')
    parser.add_argument('--compact-digits', action='store_true', help='cache each state in the smallest whole-byte digit width needed by its parent')
    parser.add_argument('--checkpoint', action='store_true', help='retain each completed host until the pair finishes')
    parser.add_argument('--resume', action='store_true', help='reuse a completed host checkpoint if available')
    parser.add_argument('--verify-existing', action='store_true', help='recompute and compare a saved complete record without replacing it')
    parser.add_argument('--output-prefix', default='n', help='safe filename prefix for a concurrent independent computation')
    args = parser.parse_args()
    if not __debug__:
        raise SystemExit('Enable assertions.')
    if min(args.n) < 4 or args.cache_size < 0:
        raise SystemExit('Require n >= 4 and a nonnegative cache size.')
    if not args.output_prefix.replace('_','').isalnum():
        raise SystemExit('Output prefix may contain only letters, digits, and underscores.')
    for n in args.n:
        print(f'n={n}', flush=True)
        results = []
        stats = []
        matching_solver = None
        checkpoints = []
        for name, missing in [('matching', ((0,1),(2,3))), ('adjacent', ((0,1),(0,2)))]:
            checkpoint = HERE / f'checkpoint_{args.output_prefix}{n}_{name}.json'
            checkpoints.append(checkpoint)
            if args.resume and checkpoint.exists():
                prior = json.loads(checkpoint.read_text(encoding='utf-8'))
                assert prior['n'] == n and prior['host'] == name
                coeffs, info = prior['coefficients'], prior['stats']
                print(f'{name}: reused completed checkpoint', flush=True)
            else:
                external = None if matching_solver is None else matching_solver.solve
                solver = PackedSolver(n, missing, args.cache_size, external_ordinary=external,
                                      pattern_first=args.pattern_first, compact_digits=args.compact_digits)
                retain = name == 'matching' and not args.no_share_ordinary
                coeffs, info = solver.polynomial(args.progress, retain_cache=retain)
                if retain:
                    matching_solver = solver
                if args.checkpoint:
                    temp = checkpoint.with_suffix('.tmp')
                    temp.write_text(json.dumps(dict(n=n, host=name, coefficients=coeffs, stats=info)),
                                    encoding='utf-8')
                    temp.replace(checkpoint)
            if name == 'adjacent' and matching_solver is not None:
                matching_solver.clear()
                matching_solver = None
            results.append(trim(coeffs))
            stats.append(info)
            print(f'{name}: degree {len(results[-1])-1}', flush=True)
        record = dict(n=n, matching=results[0], adjacent=results[1], stats=stats,
                      **certificate(*results))
        result_path = HERE / f'{args.output_prefix}{n}.json'
        if args.verify_existing:
            saved = json.loads(result_path.read_text(encoding='utf-8'))
            comparisons = {key: record[key] == saved[key] for key in
                           ('matching','adjacent','difference','reduced','descartes_coefficients','root_brackets')}
            assert all(comparisons.values())
            print(f'n={n}: recomputed coefficients equal saved record', flush=True)
        else:
            result_path.write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
        if (args.checkpoint or args.resume) and not args.verify_existing:
            for checkpoint in checkpoints:
                checkpoint.unlink(missing_ok=True)
        print(f'n={n}, changes={record["sign_changes"]}, brackets={record["root_brackets"]}', flush=True)


if __name__ == '__main__':
    main()
