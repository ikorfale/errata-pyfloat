"""platform_table.py: per op, results that are not the nearest double (vs refs.tsv) on each 3.14 platform, and seeded
random draws that differ from CPython 3.14.10 on glibc 2.43 (of 1,000 per method). Stdlib only."""
import gzip
P = [("glibc 2.43 x86_64", "cpython-3.14.10-linux-glibc"), ("glibc 2.39 x86_64", "cpython-3.14.10-linux-x86_64-glibc2.39"),
     ("glibc 2.39 arm64", "cpython-3.14.10-linux-aarch64-glibc2.39"), ("Windows x64", "cpython-3.14.10-win32-amd64"),
     ("macOS x86_64", "cpython-3.14.7-darwin-x86_64"), ("macOS arm64 (3.13)", "cpython-3.1*-darwin-arm64"),
     ("Pyodide wasm32", "pyodide-314.0.8-cpython-3.14.2-wasm32-emscripten")]
import glob
def load(p):
    d = {}
    for l in gzip.open(p, "rt"):
        if l[0] == "#": continue
        c, v = l.rstrip("\n").split("\t"); d[c] = v
    return d
ref = {l.split("\t")[0]: l.rstrip("\n").split("\t")[1] for l in open("refs.tsv") if l[0] != "#"}
cols = []
for name, pat in P:
    f = sorted(glob.glob(f"out/{pat}.tsv.gz"))
    if f: cols.append((name, load(f[-1])))
base = cols[0][1]
ops = ["sin", "cos", "tan", "atan", "atan2", "sinh", "atanh", "erf", "erfc", "cbrt", "expm1", "log1p", "exp", "log", "pow", "gamma"]
print("| not the nearest double | " + " | ".join(n for n, _ in cols) + " |"); print("|---" * (len(cols) + 1) + "|")
for op in ops:
    row = []
    for _, d in cols:
        b = sum(1 for c, v in d.items() if c.split(":")[0] == op and ref.get(c) not in (None, "none") and not v.startswith("err")
                and float.fromhex(v) != float.fromhex(ref[c]))
        row.append(f"{b:,}")
    n = sum(1 for c in base if c.split(":")[0] == op)
    print(f"| {op} ({n:,}) | " + " | ".join(row) + " |")
print("| **random draws ≠ glibc 2.43** (of 1,000) | " + " | ".join("" for _ in cols) + " |")
for op in ["rnd_gauss", "rnd_normalvariate", "rnd_expovariate", "rnd_lognormvariate", "rnd_random"]:
    row = []
    for _, d in cols:
        k = 0
        for c, v in d.items():
            if c.split(":")[0] != op: continue
            k += sum(a != b for a, b in zip(v.split(","), base[c].split(",")))
        row.append(str(k))
    print(f"| {op[4:]} | " + " | ".join(row) + " |")
