"""Write the frozen input manifest inputs.tsv once. Every float is stored as float.hex(), so no platform re-parses a decimal.
Columns: case_id, op, args (comma-separated hex). Run once; after that the file is the fixture, this script is only its recipe."""
import math, random
R = random.Random(20261207)
rows = []
def add(op, *args): rows.append((f"{op}:{sum(1 for r in rows if r[1]==op):04d}", op, args))
for i in range(800):                       # normal lower tail, x = -5 .. -36.96 step 0.04 (the grid used in the thread)
    x = -5 - 0.04 * i
    z = -x / math.sqrt(2)                  # sqrt and / are correctly rounded in IEEE-754, so z is the same double everywhere
    add("cdf", x); add("erfc_z", z); add("half_erfc_z", z)
for i in range(200): add("upper_by_sub", 0.5 + 0.05 * i)      # 1 - cdf(x): negative control, must hit exact 0 past ~8.3
def U(a, b): return R.uniform(a, b)
dom = {"exp": (-700, 700), "log": (1e-300, 1e300), "sin": (-1e4, 1e4), "cos": (-1e4, 1e4), "tan": (-1e4, 1e4),
       "atan": (-1e3, 1e3), "erf": (-6, 6), "erfc": (-6, 27), "cbrt": (-1e6, 1e6), "lgamma": (-50, 170),
       "gamma": (-50, 171), "expm1": (-40, 40), "log1p": (-0.999, 1e6), "sinh": (-700, 700), "atanh": (-0.999999, 0.999999),
       "sqrt": (0, 1e10)}
for op, (a, b) in dom.items():
    for i in range(2000):
        x = U(a, b) if op not in ("log", "log1p", "sqrt") else (math.exp(U(math.log(1e-300), math.log(1e300))) if op == "log" else U(a, b))
        add(op, x)
for i in range(500): add("pow", U(0, 100), U(-50, 50))
for i in range(500): add("atan2", U(-1e3, 1e3), U(-1e3, 1e3))
for i in range(500): add("hypot", U(-1e3, 1e3), U(-1e3, 1e3))
for i in range(500):
    n = 2 + i % 49
    add("sum", *[R.choice((-1, 1)) * 10 ** U(-8, 8) for _ in range(n)])
for op in ("rnd_random", "rnd_gauss", "rnd_normalvariate", "rnd_expovariate", "rnd_lognormvariate"):
    for s in range(100): add(op, float(s))      # seed as a float arg; runner draws 10 values per seed
with open("inputs.tsv", "w") as f:
    f.write("# case_id\top\targs(float.hex)\n")
    for cid, op, args in rows: f.write(f"{cid}\t{op}\t{','.join(float(a).hex() for a in args)}\n")
print(len(rows), "cases")
