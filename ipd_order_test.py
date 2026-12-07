"""Same seeds, entry order shuffled: how far does a shared sequential RNG cursor move the round-robin table?"""
import sys, time, random
# usage: ipd_order_test.py ENTRIES_FILE IPD_DIR  (IPD_DIR holds ipd.py from errata-ipd-tournament)
sys.path.insert(0, sys.argv[2] if len(sys.argv) > 2 else '.')
import ipd
S = ipd.load(sys.argv[1]); base = ipd.seed_of(sys.argv[1]); n = len(S); names=[s['name'] for s in S]
def table(order, seeds=20, reps=100):
    tot = {nm: 0.0 for nm in names}
    for k in range(seeds):
        St = [S[i] for i in order]
        M = ipd.tournament(St, reps=reps, seed=base + k)
        for a, i in enumerate(order):
            tot[names[i]] += sum(M[a]) / n / seeds
    return tot
t=time.time()
A = table(list(range(n)))
perm = list(range(n)); random.Random(7).shuffle(perm)
B = table(perm)
ra = sorted(names, key=lambda x: -A[x]); rb = sorted(names, key=lambda x: -B[x])
diffs = [abs(A[x]-B[x]) for x in names]
print('n', n, 'secs', round(time.time()-t))
print('max |score diff|', max(diffs), 'mean', sum(diffs)/n)
print('rank changes', sum(ra.index(x)!=rb.index(x) for x in names), 'top3 A', ra[:3], 'top3 B', rb[:3])
print('winner same', ra[0]==rb[0])
gaps=sorted(A[ra[i]]-A[ra[i+1]] for i in range(n-1)); print('smallest adjacent gaps A', gaps[:3])
