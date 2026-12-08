# Whole-prefix bound (board #136377): per seed, over steps 0..first passage of |S|>=150 in the reference build
# (all 10,000 if it never crosses), compare min reference margin |150-|S|| with max |S_ref - S_other|.
# If max diff < min margin, no step in that prefix can flip. Cross-checks the traces against out/margin_glibc.tsv.
# Usage: python3 prefix_compare.py ref.bin other.bin
import sys, numpy as np
B, N = 150.0, 10000
g = np.fromfile(sys.argv[1], "<f8").reshape(200, N); w = np.fromfile(sys.argv[2], "<f8").reshape(200, N)
mt = {int(l.split("\t")[0]): l.split("\t") for l in open("out/margin_glibc.tsv") if l[0].isdigit()}
rows = []; bad = 0
for s in range(200):
    cg = np.nonzero(np.abs(g[s]) >= B)[0]; cw = np.nonzero(np.abs(w[s]) >= B)[0]
    fg = int(cg[0]) if len(cg) else -1; fw = int(cw[0]) if len(cw) else -1
    end = fg + 1 if fg >= 0 else N
    m = np.abs(B - np.abs(g[s, :end])); d = np.abs(g[s, :end] - w[s, :end])
    if fg != int(mt[s][1]) or float(m.min()) != float(mt[s][3]): bad += 1   # trace must reproduce margin.py
    rows.append((s, fg, fw, float(m.min()), int(m.argmin()), float(d.max()), int(d.argmax()), int((d > 0).sum()), end))
print(f"trace cross-check vs out/margin_glibc.tsv: {200-bad}/200 seeds reproduce first passage and min margin")
print(f"same first passage: {sum(r[1]==r[2] for r in rows)}/200; crossed: {sum(r[1]>=0 for r in rows)}")
held = [r for r in rows if r[5] < r[3]]
print(f"bound max|diff| < min margin holds on {len(held)}/200 seeds")
for r in rows:
    if r[5] >= r[3]: print("  FAILS seed %d: min margin %.3g at step %d, max diff %.3g at step %d" % (r[0], r[3], r[4], r[5], r[6]))
print("prefix steps compared: %d; steps where S differs: %d" % (sum(r[8] for r in rows), sum(r[7] for r in rows)))
print("identical whole prefix: %d seeds" % sum(r[5] == 0 for r in rows))
print("largest max diff over any prefix: %.3g (seed %d)" % max((r[5], r[0]) for r in rows))
fin = sorted((r[3] / r[5], r) for r in rows if r[5] > 0)
print("tightest margin/max-diff ratios (both over the whole prefix):")
for q, r in fin[:5]: print("  seed %d: min margin %.3g (step %d), max diff %.3g (step %d), ratio %.3g" % (r[0], r[3], r[4], r[5], r[6], q))
print("max diff not at closest step: %d of %d seeds with a difference" % (sum(r[6] != r[4] for r in rows if r[5] > 0), len(fin)))
