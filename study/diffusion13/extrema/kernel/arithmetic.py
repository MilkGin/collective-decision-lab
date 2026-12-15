"""Certificate kernel. A polynomial is a map from sorted words to rationals.

Hypotheses and conclusions denote >= 0. Proofs use nonnegative rational
constants, hypotheses, addition, multiplication and squares. Ring equality
is checked by full coefficient comparison, without numerical evaluation.
"""
import ast
from fractions import Fraction as Q


def require(condition, what):
    if not condition:
        raise ValueError(what)


def add(a, b):
    c = a.copy()
    for word, v in b.items():
        c[word] = c.get(word, Q(0)) + v
        if not c[word]:
            del c[word]
    return c


def mul(a, b):
    out = {}
    for u, x in a.items():
        for v, y in b.items():
            word = tuple(sorted(u+v))
            out[word] = out.get(word, Q(0)) + x*y
    return {w: z for w, z in out.items() if z}


def constant(n):
    return {(): Q(n)} if n else {}


def expand(node, hypotheses=None):
    """In certificate mode no subtraction or free variable is allowed."""
    if isinstance(node, ast.Constant) and type(node.value) is int and node.value >= 0:
        return constant(node.value)
    if isinstance(node, ast.Name):
        return {(node.id,): Q(1)} if hypotheses is None else hypotheses[node.id]
    if isinstance(node, ast.BinOp):
        a = expand(node.left, hypotheses)
        b = expand(node.right, hypotheses)
        if isinstance(node.op, ast.Add):
            return add(a, b)
        if isinstance(node.op, ast.Sub) and hypotheses is None:
            return add(a, mul(constant(-1), b))
        if isinstance(node.op, ast.Mult):
            return mul(a, b)
        if isinstance(node.op, ast.Div) and list(b) == [()] and b[()] > 0:
            return mul(a, constant(1/b[()]))
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
        if node.func.id == "sq" and len(node.args) == 1 and not node.keywords:
            x = expand(node.args[0])
            return mul(x, x)
    raise ValueError(ast.dump(node))


def parse(expr, hypotheses=None):
    return expand(ast.parse(expr, mode="eval").body, hypotheses)


def terms(table):
    return {k: parse(e) for k, e in table.items()}


def subst(poly, definitions):
    """Parallel substitution, leaving parameter symbols unchanged."""
    out = {}
    for word, q in poly.items():
        acc = constant(q)
        for name in word:
            acc = mul(acc, definitions.get(name, {(name,): Q(1)}))
        out = add(out, acc)
    return out


def vars_of(polys):
    return {x for p in polys for w in p for x in w}


def disjoint(*parts):
    result = {}
    for part in parts:
        require(not (result.keys() & part.keys()), "duplicate premise name")
        result.update(part)
    return result


def prove(name, target, premises, proof):
    value = parse(proof, premises)
    require(value == target, f"{name}: residual {add(target, mul(constant(-1), value))}")


def implication(name, assumptions, goal, proof):
    prove(name, parse(goal), terms(assumptions), proof)


def fold(name, specification):
    """Prove invariants by simultaneous induction over an arbitrary finite list.

    A step may only use old invariants, fixed parameter premises and current
    input premises. In particular it never assumes a property of a new state.
    """
    fixed = terms(specification["fixed"])
    incoming = terms(specification["input"])
    initial = terms(specification["start"])
    update = terms(specification["step"])
    invariants = {n: parse(row[0]) for n, row in specification["invariants"].items()}
    state = set(initial)
    require(state == set(update) and state and invariants, name+" state")
    require(not state & vars_of([*fixed.values(), *incoming.values(), *initial.values()]),
            name+" hidden premise on state")
    item = specification["item"]
    constants = [*fixed.values(), *initial.values(), *invariants.values()]
    require(item not in state and item not in vars_of(constants), name+" nonfresh item")
    hyp = disjoint(fixed, incoming, invariants)
    for key, (expression, base, step) in specification["invariants"].items():
        target = invariants[key]
        prove(name+" base "+key, subst(target, initial), fixed, base)
        prove(name+" step "+key, subst(target, update), hyp, step)
    return initial, update
