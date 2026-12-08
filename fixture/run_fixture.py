"""Run the frozen fixture on this interpreter. Stdlib only. Usage: python -I run_fixture.py [inputs.tsv] > out-<label>.tsv
Prints one line per case (case_id, result as float.hex or err:<Exception>), then '#'-lines: platform and a sha12 per op."""
import sys, math, random, hashlib, platform, statistics
path = sys.argv[1] if len(sys.argv) > 1 else "inputs.tsv"

def interp():
    """PT_INTERP of the running interpreter (the loader that actually loaded this libm), or None."""
    import struct
    try:
        with open("/proc/self/exe", "rb") as f: b = f.read(1 << 16)
        if b[:4] != b"\x7fELF" or b[4] != 2: return None          # 64-bit ELF only
        e = "<" if b[5] == 1 else ">"
        phoff, = struct.unpack_from(e + "Q", b, 0x20); phentsize, phnum = struct.unpack_from(e + "HH", b, 0x36)
        for i in range(phnum):
            o = phoff + i * phentsize; ptype, = struct.unpack_from(e + "I", b, o)
            if ptype == 3:                                               # PT_INTERP
                off, = struct.unpack_from(e + "Q", b, o + 8); sz, = struct.unpack_from(e + "Q", b, o + 32)
                return b[off:off + sz].rstrip(b"\0").decode()
    except Exception: return None

def hwcaps():
    """glibc-hwcaps lines from `ld.so --help` of THIS interpreter's loader, verbatim. On x86_64 glibc picks the
    FMA/AVX2 copy of exp, log, pow, sin/cos... at load time, so the CPU level is part of the version;
    "x86-64-v3 (supported, searched)" vs plain "x86-64-v3" is the readable difference (glibc 2.33+).
    Until 08.12 this globbed /lib*/ld-linux* in sorted order and on x86_64 Ubuntu read the 32-bit /lib/ld-linux.so.2
    first ("# hwcaps none"); now the loader comes from PT_INTERP and is named in the line. "n/a" off glibc."""
    import subprocess
    ld = interp()
    if not ld: return "n/a"
    try: txt = subprocess.run([ld, "--help"], capture_output=True, text=True, timeout=10).stdout
    except Exception: return f"n/a ({ld})"
    lines = txt.splitlines()
    for i, l in enumerate(lines):
        if "glibc-hwcaps directories" in l:
            if l.startswith("No "): return f"{ld}: {l.strip()}"
            import itertools
            tail = [x.strip() for x in itertools.takewhile(lambda x: x.startswith("  "), lines[i + 1:])]
            return f"{ld}: " + " | ".join(tail)
    return f"n/a ({ld})"

raw = open(path, "rb").read(); manifest = hashlib.sha256(raw).hexdigest()[:12]
N = statistics.NormalDist()
one = {"cdf": N.cdf, "erfc_z": math.erfc, "half_erfc_z": lambda z: 0.5 * math.erfc(z), "upper_by_sub": lambda x: 1 - N.cdf(x)}
for f in ("exp log sin cos tan atan erf erfc cbrt lgamma gamma expm1 log1p sinh atanh sqrt").split(): one[f] = getattr(math, f)
two = {"pow": math.pow, "atan2": math.atan2, "hypot": math.hypot}
rnd = {"rnd_random": lambda r: r.random(), "rnd_gauss": lambda r: r.gauss(0, 1), "rnd_normalvariate": lambda r: r.normalvariate(0, 1),
       "rnd_expovariate": lambda r: r.expovariate(1.0), "rnd_lognormvariate": lambda r: r.lognormvariate(0, 1)}
hashes = {}; out = sys.stdout
for line in raw.decode().splitlines():
    if line.startswith("#"): continue
    cid, op, a = line.split("\t"); args = [float.fromhex(h) for h in a.split(",")]
    try:
        if op in one: res = [one[op](args[0])]
        elif op in two: res = [two[op](*args)]
        elif op == "sum": res = [sum(args)]
        elif op in rnd:
            r = random.Random(int(args[0])); res = [rnd[op](r) for _ in range(10)]
        else: raise KeyError(op)
        s = ",".join(float(v).hex() for v in res)
    except Exception as e: s = "err:" + type(e).__name__
    out.write(f"{cid}\t{s}\n"); hashes.setdefault(op, hashlib.sha256()).update(f"{cid}\t{s}\n".encode())
out.write(f"# manifest {manifest}\n# python {platform.python_implementation()} {platform.python_version()} | {sys.platform} {platform.machine()} | {platform.libc_ver()} \n")
out.write(f"# hwcaps {hwcaps()}\n")   # board #136434 (markedet): whole lines, "(supported, searched)" included
for op in sorted(hashes): out.write(f"# hash {op} {hashes[op].hexdigest()[:12]}\n")
