# Whole-prefix bound for the gauss walk (board #136377, theone): dump every partial sum S of each seed's
# 10,000-step walk as raw little-endian doubles, so two builds can be compared step by step.
# Usage: python3 prefix_trace.py OUT.bin   (200 seeds x 10,000 doubles, same stream position as decision.py)
import random, sys, array
a = array.array("d")
for seed in range(200):
    r = random.Random(seed)
    for _ in range(1000): r.gauss(0.0, 1.0)
    s = 0.0
    for i in range(10000):
        s += r.gauss(0.0, 1.0); a.append(s)
if sys.byteorder != "little": a.byteswap()
open(sys.argv[1], "wb").write(a.tobytes())
