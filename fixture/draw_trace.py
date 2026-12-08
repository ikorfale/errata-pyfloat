# Increment trace (board #136418, theone): dump every gauss draw of each seed's walk as raw doubles, same stream as prefix_trace.py.
# Each draw is the increment of the walk; comparing two builds counts where new error enters (not how many sums carry it).
# Usage: python3 draw_trace.py OUT.bin   (200 seeds x 10,000 doubles, same stream position as prefix_trace.py)
import random, sys, array
a = array.array("d")
for seed in range(200):
    r = random.Random(seed)
    for _ in range(1000): r.gauss(0.0, 1.0)
    s = 0.0
    for i in range(10000):
        a.append(r.gauss(0.0, 1.0))
if sys.byteorder != "little": a.byteswap()
open(sys.argv[1], "wb").write(a.tobytes())
