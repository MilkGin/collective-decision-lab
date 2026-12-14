import random
from itertools import product
from statistics import mean
def probe14(seed,pack,world_count):
    # Synthetic topics. Each solved target can also yield one reusable component.
    # A fixed population of policies competes for a fixed per-round bonus pool.
    def world(index,price,rule):
        rng = random.Random(seed+index)
        base = [8]*6
        bonus = [2]*6
        library = {}
        done = set()
        for t in range(8):
            credit = [0]*6
            order = rng.sample(range(6),6)
            for agent in order:
                funds = base[agent]+bonus[agent]
                for j in range(6):
                    # Each pair covers the same topics. Odd agents package reusable work.
                    topic = (agent//2 + 3*rng.randrange(2))%6
                    target = (topic, rng.randrange(48))
                    key = (topic,target[1]%6)
                    if target in done:
                        continue
                    use = key in library and 1 < 2*price
                    cost = price+(1 if use else 2*price)
                    if funds<cost:
                        continue
                    funds -= cost
                    done.add(target)
                    credit[agent] += 1
                    others = [v for (k,_),v in library.items() if k==topic and v!=agent]
                    if rule=='citation' and others:
                        credit[others[-1]] += 2
                    if rule=='reuse' and use and library[key]!=agent:
                        credit[library[key]] += 2
                    if agent%2 and key not in library and funds>=pack:
                        library[key] = agent
                        funds -= pack
            # Allocate 12 indivisible bonus units by largest remainder, rotating ties.
            total = sum(credit)
            if total and rule!='equal':
                bonus = [12*x//total for x in credit]
                rank = sorted(order,key=lambda i:-(12*credit[i]%total))
                for i in rank[:12-sum(bonus)]:
                    bonus[i] += 1
            else:
                bonus = [2]*6
            assert sum(bonus)==12
        # New target IDs, frozen components. Unseen topics 6..11 have no usable components.
        def test(lib,shift):
            funds,hits = 120,0
            test_rng = random.Random(seed+index+100000)
            for j in range(60):
                topic = test_rng.randrange(6)+6*(test_rng.random()<shift)
                key = (topic,test_rng.randrange(6))
                cost = price+(1 if key in lib else 2*price)
                if funds>=cost:
                    funds -= cost
                    hits += 1
            return hits/60
        random_keys = random.Random(seed+index+200000).sample([(a,b) for a in range(6) for b in range(6)],len(library))
        return test(random_keys,0)-test({},0),len(done),len(library),test(library,0)-test({},0),test(library,.5)-test({},.5)
    rows = []
    for price,rule in product((1,2),('first','citation','reuse','equal')):
        runs = [world(i,price,rule) for i in range(world_count)]
        _,solved,size,near,far = map(mean,zip(*runs))
        rows.append(dict(price=price,rule=rule,worlds=world_count,targets=solved,components=size,
                         new_gain=near,shifted_gain=far,unique_outcomes=len(set(runs)),
                         by_world=runs))
    return rows
