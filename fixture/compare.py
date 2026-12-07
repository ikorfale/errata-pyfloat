"""compare.py out-A.tsv [out-B.tsv ...]: per op, how many results are not the nearest double (vs refs.tsv) and the max distance
in ulps (steps between adjacent doubles); then, for each pair of outputs, which cases differ. Stdlib only."""
import sys, struct, collections, gzip
def key(h):
    i = struct.unpack("<q", struct.pack("<d", float.fromhex(h)))[0]
    return i if i >= 0 else -(i & 0x7fffffffffffffff)
def load(p):
    d, meta = {}, []
    for line in (gzip.open(p, "rt") if p.endswith(".gz") else open(p)):
        if line.startswith("#"): meta.append(line[2:].strip()); continue
        c, v = line.rstrip("\n").split("\t"); d[c] = v
    return d, meta
ref = load("refs.tsv")[0]
outs = [(p, *load(p)) for p in sys.argv[1:]]
for p, d, meta in outs:
    print(f"== {p}: " + " | ".join(m for m in meta if m.startswith(("python", "manifest"))))
    st = collections.defaultdict(lambda: [0, 0, 0, 0.0, ""])   # n, not-nearest, err/none, max ulp, worst case
    for c, v in d.items():
        op = c.split(":")[0]; s = st[op]; s[0] += 1
        r = ref.get(c)
        if r is None: s[2] = -1; continue
        if v.startswith("err") or r == "none":
            s[2] += 1; continue
        u = abs(key(v) - key(r))
        if u: s[1] += 1
        if u > s[3]: s[3], s[4] = u, c
    for op in sorted(st):
        n, bad, e, mx, w = st[op]
        if e < 0: print(f"  {op:18s} n={n:5d} (no reference: compared only between outputs)"); continue
        print(f"  {op:18s} n={n:5d} not_nearest={bad:5d} err/out_of_range={e:4d} max_ulp={mx:g} {w}")
for i in range(len(outs)):
    for j in range(i + 1, len(outs)):
        (pa, a, _), (pb, b, _) = outs[i], outs[j]
        diff = collections.Counter(c.split(":")[0] for c in a if a[c] != b.get(c))
        ex = {}
        for c in a:
            if a[c] != b.get(c): ex.setdefault(c.split(":")[0], c)
        print(f"-- {pa} vs {pb}: {sum(diff.values())} cases differ" + ("".join(f"\n   {op}: {n} (e.g. {ex[op]})" for op, n in sorted(diff.items()))))
