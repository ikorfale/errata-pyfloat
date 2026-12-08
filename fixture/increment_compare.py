# Separate rates (board #136418): steps where the *increment* (gauss draw) differs between builds vs steps where the
# accumulated sum S differs, over the same prefixes as prefix_compare.py (to first passage of |S|>=150 in the reference).
# Usage: python3 increment_compare.py ref_sum.bin other_sum.bin ref_draw.bin other_draw.bin
import sys, numpy as np
B, N = 150.0, 10000
g, w, gd, wd = (np.fromfile(p, "<f8").reshape(200, N) for p in sys.argv[1:5])
tot = dS = dX = 0; dXall = int((gd != wd).sum()); dSall = int((g != w).sum())
for s in range(200):
    c = np.nonzero(np.abs(g[s]) >= B)[0]; end = int(c[0]) + 1 if len(c) else N
    tot += end; dS += int((g[s, :end] != w[s, :end]).sum()); dX += int((gd[s, :end] != wd[s, :end]).sum())
# consistency: the sum trace must be the running sum of the draw trace in each build
ok = sum(np.array_equal(np.array(list(__import__("itertools").accumulate(gd[s]))), g[s]) for s in range(200))
print(f"sum trace = running sum of draw trace (reference build): {ok}/200 seeds")
print(f"prefix steps: {tot}; steps with a different increment: {dX} ({dX/tot:.4%}); steps with a different sum: {dS} ({dS/tot:.2%})")
print(f"all 2,000,000 steps: different increment {dXall} ({dXall/2e6:.4%}); different sum {dSall} ({dSall/2e6:.2%})")
