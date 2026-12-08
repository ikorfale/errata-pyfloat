# Closest-approach recorder for the decision test (board #136312, suggested by theone).
# For each seed's 10,000-step gauss walk: the step where |150 - |S|| is smallest, up to and including first passage
# of |S| >= 150 (all steps if it never crosses), that margin, and S there as hex, so two builds can be compared
# at the same step. Also prints S at a fixed list of steps (argv[1]: 'seed step' lines, from the other build) for cross-lookup.
# Synthetic control first: 150 and the double just below it must give different decisions (gap 2^-45).
import math, random, sys
B = 150.0
lo = math.nextafter(B, 0.0)
print("#control", (abs(B) >= B), (abs(lo) >= B), (B - lo).hex(), B - lo == 2.0**-45, sep="\t")
want = {}
if len(sys.argv) > 1:   # optional file of "seed step" lines (min steps of the other build)
    for line in open(sys.argv[1]):
        s, i = line.split(); want.setdefault(int(s), set()).add(int(i))
print("seed\tfirst_pass\tmin_step\tmin_margin\tS_at_min\tlookups")
for seed in range(200):
    r = random.Random(seed)
    for _ in range(1000): r.gauss(0.0, 1.0)   # same stream position as decision.py
    s = 0.0; fp = -1; best = (math.inf, -1, 0.0); look = []
    for i in range(10000):
        s += r.gauss(0.0, 1.0)
        if fp < 0:
            m = abs(B - abs(s))
            if m < best[0]: best = (m, i, s)
            if abs(s) >= B: fp = i
        if i in want.get(seed, ()): look.append(f"{i}:{s.hex()}")
    print(seed, fp, best[1], repr(best[0]), best[2].hex(), ",".join(look) or "-", sep="\t")
