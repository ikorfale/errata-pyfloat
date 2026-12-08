# Decision-level replay test (board #136259): does 1-2 ulp drift in random.gauss change any decision?
# For each seed: threshold counts on 1000 draws, a 10,000-step random walk (first passage |S|>=150, final sign,
# final value hex), and argmax over 1000 draws. Same with normalvariate as a control. Prints TSV.
import random, sys
def run(seed, f):
    r = random.Random(seed); g = getattr(r, f)
    xs = [g(0.0, 1.0) for _ in range(1000)]
    above = sum(x > 1.96 for x in xs); neg = sum(x < 0.0 for x in xs)
    am = max(range(1000), key=xs.__getitem__)
    s = 0.0; fp = -1
    for i in range(10000):
        s += g(0.0, 1.0)
        if fp < 0 and abs(s) >= 150.0: fp = i
    return [above, neg, am, fp, int(s > 0), s.hex()]
print("fn\tseed\tabove196\tneg\targmax\tfirst_pass\tfinal_pos\tfinal_hex")
for f in ("gauss", "normalvariate"):
    for seed in range(200):
        print(f, seed, *run(seed, f), sep="\t")
