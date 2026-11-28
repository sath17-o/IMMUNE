"""Exploratory synthetic falsification, not a SOTA benchmark. Python 3.10+."""
import random
from functools import lru_cache, reduce
from collections import Counter
import json

SEED = 271126
N = 10000
WORLD_COUNT = 6
FULL = (1 << WORLD_COUNT) - 1
H = 4

def generate(rng):
    while True:
        regions = tuple(rng.randint(1, FULL-1) for _ in range(4))
        if reduce(int.__or__, regions) == FULL:
            break
    probes = tuple(rng.sample(range(1,FULL),5))
    probe_deadlines = tuple(rng.randrange(0,4) for _ in probes)
    action_deadlines = tuple(rng.randrange(1,5) for _ in regions)
    return regions, probes, probe_deadlines, action_deadlines

def evaluate(regions, probes, pd, ad, dynamic=True, strategy='exact'):
    @lru_cache(None)
    def solve(B,t,used):
        if any(B & ~r == 0 and (not dynamic or t<=d) for r,d in zip(regions,ad)):
            return True
        if t>=H: return False
        choices=[]
        for j,p in enumerate(probes):
            if used>>j&1 or (dynamic and t>pd[j]): continue
            a,b=B&p,B&~p
            if a and b: choices.append((j,a,b))
        if strategy=='entropy':
            choices=sorted(choices,key=lambda x:(-min(x[1].bit_count(),x[2].bit_count()),x[0]))[:1]
        if strategy=='edf':
            choices=sorted(choices,key=lambda x:(pd[x[0]],-min(x[1].bit_count(),x[2].bit_count()),x[0]))[:1]
        return any(solve(a,t+1,used|1<<j) and solve(b,t+1,used|1<<j) for j,a,b in choices)
    return solve(FULL,0,0)

def reference(regions,probes,pd,ad,dynamic=True):
    # Independent set-based, unmemoized enumeration of observation-contingent trees.
    # Includes non-informative probes, which cannot help in this static-world model.
    universe=set(range(WORLD_COUNT))
    def decode(mask): return {i for i in universe if mask & (1<<i)}
    rs=list(map(decode,regions)); ps=list(map(decode,probes))
    def search(worlds,t,remaining):
        if any(worlds<=r and (not dynamic or t<=d) for r,d in zip(rs,ad)): return True
        if t==H: return False
        for j in remaining:
            if dynamic and t>pd[j]: continue
            branches=[w for w in (worlds & ps[j],worlds-ps[j]) if w]
            if all(search(w,t+1,remaining-{j}) for w in branches): return True
        return False
    return search(universe,0,set(range(len(ps))))

def main():
    rng=random.Random(SEED); counts=Counter(); examples={}; checked=0
    for i in range(N):
        args=generate(rng)
        static=evaluate(*args,dynamic=False); exact=evaluate(*args)
        ent=evaluate(*args,strategy='entropy'); edf=evaluate(*args,strategy='edf')
        assert (not exact or static) and (not ent or exact) and (not edf or exact)
        assert exact==reference(*args) and static==reference(*args,dynamic=False)
        checked+=1
        counts.update({'static':static,'exact':exact,'entropy':ent,'edf':edf})
        for name,flag in [('static_false',static and not exact),('entropy_false',exact and not ent),('edf_false',exact and not edf)]:
            if flag:
                counts[name]+=1
                if name not in examples: examples[name]=args
    print(json.dumps({'seed':SEED,'instances':N,'reference_checked_instances':checked,'counts':counts,'first_counterexamples':examples},indent=2))
if __name__=='__main__': main()
