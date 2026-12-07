"""Compare two dump_*.json files value by value: how many differ, in ulps where both are finite nonzero floats of one
sign, plus zero-vs-nonzero and error-vs-value counts. Usage: ulps.py A.json B.json"""
import json, math, struct, sys
def ulps(a, b):
    ia, ib = (struct.unpack('<q', struct.pack('<d', x))[0] for x in (a, b))
    return abs(ia - ib)
A, B = (json.load(open(f)) for f in sys.argv[1:3]); va, vb = sys.argv[1][5:-5], sys.argv[2][5:-5]
for k in A:
    n = len(A[k]); diff = ulp = zero = err = 0; us = []; rel = 0.0
    for a, b in zip(A[k], B[k]):
        if a == b or (isinstance(a, float) and isinstance(b, float) and math.isnan(a) and math.isnan(b)): continue
        diff += 1
        if isinstance(a, str) or isinstance(b, str): err += 1; continue
        if (a == 0) != (b == 0) or (a < 0) != (b < 0): zero += 1; continue
        us.append(ulps(a, b)); rel = max(rel, abs(a - b) / max(abs(a), abs(b)))
    us.sort()
    print(f"{k:24s} {va}->{vb}: {diff}/{n} differ" + (f"; ulp max {us[-1]}, median {us[len(us)//2]}, max rel {rel:.1e}" if us else "") +
          (f"; zero<->nonzero {zero}" if zero else "") + (f"; error<->value {err}" if err else ""))
