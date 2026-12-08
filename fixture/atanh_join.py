# Join atanh misses by fixture index (board #136423, theone): for each pair of builds, split the inputs where either
# misses the nearest double into: only A / only B / both, same bits / both, different bits.
# Usage: python3 atanh_join.py [func]   (reads refs.tsv and out/*.tsv.gz)
import gzip, sys, glob, os, itertools
fn = sys.argv[1] if len(sys.argv) > 1 else "atanh"
ref = {l.split("\t")[0]: l.split("\t")[1].strip() for l in open("refs.tsv") if l.startswith(fn + ":")}
def load(p):
    return {k: v.strip() for k, v in (l.split("\t", 1) for l in gzip.open(p, "rt") if l.startswith(fn + ":"))}
builds = {os.path.basename(p)[:-7]: load(p) for p in sorted(glob.glob("out/*.tsv.gz"))}
miss = {b: {k: v for k, v in d.items() if k in ref and float.fromhex(v) != float.fromhex(ref[k])} for b, d in builds.items()}
for b in builds: print(f"{len(miss[b]):5d} {fn} misses  {b}")
want = [b for b in builds if any(t in b for t in ("glibc2.39", "pyodide"))]
print("\npair: only A / only B / both same bits / both different bits")
for a, b in itertools.combinations(want, 2):
    A, B = miss[a], miss[b]; both = A.keys() & B.keys()
    print(f"{a} vs {b}: {len(A.keys()-B.keys())} / {len(B.keys()-A.keys())} / {sum(A[k]==B[k] for k in both)} / {sum(A[k]!=B[k] for k in both)}")
# Digest of each build's miss set as sorted "case_id<TAB>result_bits" lines, so a run elsewhere can be matched without
# sharing the file: equal digest = same inputs missed with the same bits.
import hashlib
print("\nsha256[:12] of sorted miss lines (case_id, result hex):")
for b in builds:
    if miss[b]: print("  %s  %s" % (hashlib.sha256("".join(f"{k}\t{v}\n" for k, v in sorted(miss[b].items())).encode()).hexdigest()[:12], b))
