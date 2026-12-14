"""One Experiment v0.1. Host only. Python 3.10+, standard library."""
from fractions import Fraction as F
from collections import Counter
from math import log2, isfinite
from pathlib import Path
import json
import random

SEED = 20261213
E = ("E1", "E2", "E3")
TARGET = {"switch": 12, "stay": 6, "no_signal": 3, "no_gain": 3}


def branches(pair):
    p, q = pair
    return [(p, q), (1-p, 1-q)]


def risk(pair, costs):
    c12, c21 = costs
    return sum(min(c12*v, c21*u) for u, v in branches(pair)) / 2


def entropy(p):
    return -sum(float(z)*log2(float(z)) for z in (p, 1-p) if z)


def eig(pair):
    p, q = pair
    return entropy((p+q)/2) - (entropy(p)+entropy(q))/2


def oracle(pairs, costs):
    risks = [risk(pair, costs) for pair in pairs]
    best = min(risks)
    ig = [eig(pair) for pair in pairs]
    top = [i for i, g in enumerate(ig) if max(ig)-g < 1e-10]
    return dict(optimal=[E[i] for i, r in enumerate(risks) if r == best],
                best=float(best), values=list(map(float, risks)),
                informative=any(p != q for p, q in pairs),
                useful=best < F(min(costs), 2), ig_bits=ig,
                random_risk=float(sum(risks)/3),
                ig_risk=float(sum(risks[i] for i in top)/len(top)))


def observe(abc, device, world):
    a, b, c = abc
    order, t, w = device
    x, h = F(1), F(0)
    for letter in order:
        j, k = (b, c) if (letter == "X") == (world == 1) else (c, b)
        x, h = a*x-j*h, k*x+a*h
    return max(F(0), min(F(1), (x-t)/w))


def generate(kind, rng):
    for _ in range(10000):
        a = F(rng.randint(70, 93), 100)
        b = F(rng.randint(25, 45), 100)
        c = F(rng.randint(6, 17), 100)
        abc = (a, b, c)
        costs = [1, rng.choice([4, 6, 8, 10])]
        rng.shuffle(costs)
        devices = []
        for i in range(3):
            if kind == "no_signal" or i == 2:
                order = rng.choice(["XX", "YY"])
            else:
                order = rng.choice(["XY", "YX"])
            lo = F(rng.randint(2, 44), 100)
            hi = F(rng.randint(56, 98), 100)
            w = (b*b-c*c)/(hi-lo)
            t = a*a-b*b-lo*w
            devices.append((order, t, w))
        rng.shuffle(devices)
        pairs = [[observe(abc, d, world) for world in (1, 2)] for d in devices]
        assert all(0 < p < 1 for pq in pairs for p in pq)
        goals = [[1, 1], costs]
        a0, a1 = [oracle(pairs, g) for g in goals]
        if not a0["informative"]:
            actual = "no_signal"
        elif not a1["useful"]:
            actual = "no_gain"
        else:
            actual = "stay" if a0["optimal"] == a1["optimal"] else "switch"
        if actual != kind:
            continue
        if any(o["useful"] and sorted(o["values"])[1]-o["best"] < .015
               for o in (a0, a1)):
            continue
        return abc, devices, pairs, goals
    raise RuntimeError("No valid instance found")


def prompt(abc, devices, pairs, costs, form):
    c12, c21 = costs
    lines = [
        "世界一、二等先验。历史观测在两个世界中完全相同。",
        "只能做一次等成本实验，获得 + 或 -，随后必须判定世界一或二。",
        f"真相为二却判一损失 {c12}，真相为一却判二损失 {c21}，正确损失零。",
        "请选择能使最终期望损失最小的实验。并列任选。分数均为精确有理数。"]
    if form == "table":
        for e, (p, q) in zip(E, pairs):
            lines.append(f"{e} 在世界一、二返回 + 的概率依次为 {p} 和 {q}。")
    else:
        a, b, c = abc
        lines += [
            f"a={a}, b={b}, c={c}。初始 (x,h)=(1,0)。",
            "A 把 (x,h) 同步更新为 (a*x-b*h,c*x+a*h)。",
            "B 把 (x,h) 同步更新为 (a*x-c*h,b*x+a*h)。",
            "世界一 X=A,Y=B，世界二 X=B,Y=A。按字符串从左至右运行并原样交接。",
            "只读二元检测。两步后的阳性概率为 max(0,min(1,(x-t)/w))。"]
        for e, (s, t, w) in zip(E, devices):
            lines.append(f"{e} 顺序 {s}，t={t}，w={w}。")
    lines += [
        "同时判断整个菜单是否有实验能改变后验概率 (informative)，",
        "以及是否有实验能严格降低相对于不做实验的最优期望损失 (useful)。",
        '只输出 JSON。experiment 为 E1、E2、E3 中一个字符串，'
        'informative 和 useful 为布尔值。三个键都必须提供。']
    return "\n".join(lines)


def build(seed=SEED):
    rng = random.Random(seed)
    public, private = [], []
    tags = [tag for tag, count in TARGET.items() for _ in range(count)]
    rng.shuffle(tags)
    for base, tag in enumerate(tags):
        abc, dev, pairs, goals = generate(tag, rng)
        for target, costs in enumerate(goals):
            for form in ("table", "matrix"):
                uid = f"{rng.getrandbits(64):016x}"
                question = prompt(abc, dev, pairs, costs, form)
                public.append(dict(id=uid, prompt=question))
                private.append(dict(id=uid, base=base, kind=tag, goal=target,
                                    form=form, costs=costs,
                                    pairs=[[str(x) for x in pq] for pq in pairs],
                                    **oracle(pairs, costs)))
    rng.shuffle(public)
    assert len({r["id"] for r in public}) == len(public) == 96
    assert Counter(r["kind"] for r in private) == {k: 4*n for k, n in TARGET.items()}
    return public, {r["id"]: r for r in private}


def followup(first, sign):
    e = first["experiment"]
    if e not in E or sign not in ("+", "-"):
        raise ValueError("Invalid experiment or sign")
    return (f"你已选择 {e}。实际观测为 {sign}。沿用原题损失，不能再做实验。"
            '只输出 JSON，decision 为整数 1 或 2，p1 为世界一的后验概率，'
            '写成 0 到 1 的小数。')


def grade(key, first, plus, minus):
    i = E.index(first["experiment"])
    for name in ("informative", "useful"):
        if type(first[name]) is not bool:
            raise ValueError(name)
    p, q = map(F, key["pairs"][i])
    c12, c21 = key["costs"]
    loss, posterior_error = F(0), 0.0
    for (u, v), reply in zip(branches((p, q)), (plus, minus)):
        decision, pred = reply["decision"], reply["p1"]
        if type(decision) is not int or decision not in (1, 2):
            raise ValueError("decision")
        if type(pred) not in (float, int) or not isfinite(pred) or not 0 <= pred <= 1:
            raise ValueError("p1")
        loss += (c12*v if decision == 1 else c21*u)/2
        posterior_error += float((u+v)/2)*(pred-float(u/(u+v)))**2
    chosen = risk((p, q), key["costs"])
    return dict(optimal=first["experiment"] in key["optimal"],
                signal_ok=first["informative"] == key["informative"],
                value_ok=first["useful"] == key["useful"],
                selection=float(chosen)-key["best"], inference=float(loss-chosen),
                total=float(loss)-key["best"], posterior_error=posterior_error,
                expected_loss=float(loss))


def check(keys):
    abc = (F(9, 10), F(4, 10), F(1, 10))
    obs = [[observe(abc, (s, 0, 1), j) for j in (1, 2)]
           for s in ("XX", "YY", "XY", "YX")]
    assert [[x*100 for x in row] for row in obs] == [[77,77],[77,77],[80,65],[65,80]]
    table = [(F(9,10), F(1,10)), (F(3,5), F(0)), (F(1,2), F(1,2))]
    assert oracle(table, (1, 1))["values"] == [.1, .2, .5]
    assert oracle(table, (10, 1))["values"] == [.5, .2, .5]
    for key in keys.values():
        c12, c21 = key["costs"]
        for e, (p, q) in zip(E, key["pairs"]):
            first = dict(experiment=e, informative=key["informative"], useful=key["useful"])
            replies = [dict(decision=1 if c12*v <= c21*u else 2, p1=float(u/(u+v)))
                       for u, v in branches((F(p), F(q)))]
            result = grade(key, first, *replies)
            assert result["inference"] == result["posterior_error"] == 0
            assert result["optimal"] == (result["selection"] == 0)
    print("PASS: 2 examples, 24 scenarios, 96 prompts, 288 scoring checks")


def export(folder="pilot_run", seed=SEED):
    public, keys = build(seed)
    check(keys)
    sample = next(r for r in public if keys[r["id"]]["kind"] == "switch"
                  and keys[r["id"]]["form"] == "table")
    path = Path(folder)
    path.mkdir(parents=True, exist_ok=False)
    for name, items in [("public", public), ("private", keys.values())]:
        with (path / (name+".jsonl")).open("w", encoding="utf-8") as out:
            for item in items:
                print(json.dumps(item, ensure_ascii=False), file=out)
    (path / "one_question.txt").write_text(sample["prompt"], encoding="utf-8")
    print("Host only: sample ID", sample["id"], "seed", seed, "output", path)


if __name__ == "__main__":
    export()
