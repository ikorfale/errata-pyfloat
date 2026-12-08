# Pool the dense runs (independent seeds) per eps, fit flip rate = c * (median max|D|)^a on eps <= 1e-4,
# and extrapolate to the measured glibc 2.43 vs Pyodide drift (median max|D| over the prefix = 2.2e-14, max 8.5e-14,
# from ../fixture/prefix_compare.py traces). Poisson weights; the fit uses only the small-drift (linear) regime.
import sys, glob, numpy as np
from collections import defaultdict
def load(paths):
    k = defaultdict(int); n = defaultdict(int); d = {}
    for p in paths:
        L = [l.split("\t") for l in open(p) if l[0].isdigit()]
        W = int(open(p).readline().split("\t")[1])
        for r in L: e = float(r[0]); k[e] += int(r[1]); n[e] += W; d[e] = float(r[5])
    return k, n, d
for name, paths in (("dense", ["sweep_200k.tsv", "small_4.tsv", "small_5.tsv"]), ("sparse", ["sweep_sparse_200k.tsv"])):
    k, n, d = load(paths); print(f"## {name}: {', '.join(paths)}")
    print("eps\tflips\twalks\trate\trate/medD\t95% (Poisson, on rate/medD)")
    for e in sorted(k, reverse=True):
        r = k[e]/n[e]; lo = max(k[e]-1.96*np.sqrt(k[e]), 0)/n[e]/d[e]; hi = (k[e]+1.96*np.sqrt(k[e])+1)/n[e]/d[e]
        print(f"{e:g}\t{k[e]}\t{n[e]}\t{r:.3g}\t{r/d[e]:.3f}\t{lo:.3f}-{hi:.3f}")
    E = [e for e in k if e <= 1e-4 and k[e] > 0]
    x = np.log([d[e] for e in E]); y = np.log([k[e]/n[e] for e in E]); w = np.array([k[e] for e in E], float)
    a, b = np.polyfit(x, y, 1, w=np.sqrt(w)); print(f"fit eps<=1e-4: exponent a = {a:.3f}")
    c = sum(k[e] for e in E) / sum(n[e]*d[e] for e in E); print(f"linear slope (pooled flips / sum walks*medD): {c:.3f}")
    for D in (2.2e-14, 8.5e-14):
        print(f"  extrapolated flip rate at median max|D| = {D:g}: {c*D:.2g} per walk (1 in {1/(c*D):.2g})")
