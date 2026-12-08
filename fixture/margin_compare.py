# Compare out/margin_glibc.tsv and out/margin_wasm.tsv: per seed, the decision margin vs the builds' difference.
import csv, sys
def load(p):
    rows = [l.rstrip("\n").split("\t") for l in open(p) if not l.startswith("#")][1:]
    return {int(r[0]): r for r in rows}
g, w = load("out/margin_glibc.tsv"), load("out/margin_wasm.tsv")
def lk(r): return {int(k): float.fromhex(v) for k, v in (x.split(":") for x in r[5].split(","))} if r[5] != "-" else {}
same_fp = sum(g[s][1] == w[s][1] for s in g); crossed = sum(g[s][1] != "-1" for s in g)
print(f"seeds {len(g)}; crossed |S|>=150 {crossed}; same first passage {same_fp}/{len(g)}")
ratios = []; moved = []
for s in sorted(g):
    lg, lw = lk(g[s]), lk(w[s]); mg = float(g[s][3]); i = int(g[s][2])
    d = abs(lg[i] - lw[i]); ratios.append((mg / d if d else float("inf"), s, i, mg, d))
    if g[s][2] != w[s][2]: moved.append((s, g[s][2], w[s][2], g[s][3], w[s][3], d))
fin = [r for r in ratios if r[0] != float("inf")]; fin.sort()
print(f"identical S at closest step: {len(ratios)-len(fin)}; differing: {len(fin)}")
print("closest approach: min margin over seeds = %.6g (seed %d)" % min((r[3], r[1]) for r in ratios))
print("smallest margin/difference ratios (margin, |S_glibc-S_wasm| at that step):")
for r in fin[:5]: print("  seed %d step %d margin %.6g diff %.3g ratio %.3g" % (r[1], r[2], r[3], r[4], r[0]))
print("max diff at closest step: %.3g" % max(r[4] for r in ratios))
print("argmin step differs between builds:", len(moved))
for m in moved: print("  seed %s steps %s vs %s margins %s vs %s (diff at glibc step %.3g)" % m)
