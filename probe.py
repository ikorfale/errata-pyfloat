"""Probe what one CPython build computes, function by function, on fixed inputs. Prints one JSON line:
{"version", "impl", "libm": glibc version, "probes": {name: sha256[:16] of the repr of every output}}.
Run the same file under every interpreter; a probe whose hash differs between two builds is a behaviour change.
Missing functions (added in a later minor) are recorded as "absent". Errors are hashed as their type name.
Usage: python -I probe.py"""
import hashlib, json, math, platform, random, statistics, struct, sys

def H(xs):
    return hashlib.sha256("\n".join(xs).encode()).hexdigest()[:16]

def safe(f, *a):
    try:
        return repr(f(*a))
    except Exception as e:
        return "E:" + type(e).__name__

# Inputs: a fixed deterministic grid plus hard cases (subnormals, near-overflow, near-poles, halfway points),
# built from a seeded generator whose stream is itself one of the probes.
g = random.Random(20261207)
X = [g.uniform(-50, 50) for _ in range(1500)] + [g.uniform(-1e-3, 1e-3) for _ in range(300)] + \
    [10 ** g.uniform(-300, 300) for _ in range(300)] + \
    [0.0, -0.0, 1.0, -1.0, 0.5, 2.5, 1e-310, 5e-324, 1.7976931348623157e308, 709.78, -745.1, 1e16, 2 ** 53 + 1.0,
     math.pi, math.e, 0.1, 0.2, 0.3, 1 / 3, 1e-8, 1 - 1e-16, 3.141592653589793 / 2]
POS = [abs(x) for x in X if x != 0]
P = {}

# random: the stream and every method the stdlib offers, seeded per method
def rnd(name, fn, n=400):
    if not hasattr(random.Random, name.split("_")[0]):
        P["random." + name] = "absent"; return
    r = random.Random(12345); out = []
    for i in range(n):
        out.append(safe(fn, r, i))
    P["random." + name] = H(out)

rnd("random", lambda r, i: r.random())
rnd("getrandbits", lambda r, i: r.getrandbits(1 + i % 130))
rnd("randrange", lambda r, i: r.randrange(1 + i * 7919))
rnd("randint", lambda r, i: r.randint(-i, i * 3))
rnd("uniform", lambda r, i: r.uniform(-i, i + 1))
rnd("gauss", lambda r, i: r.gauss(i, 1 + i % 5))
rnd("normalvariate", lambda r, i: r.normalvariate(0, 1))
rnd("lognormvariate", lambda r, i: r.lognormvariate(0, 0.5))
rnd("expovariate", lambda r, i: r.expovariate(0.5 + i % 4))
rnd("gammavariate", lambda r, i: r.gammavariate(0.3 + i % 5, 1.5))
rnd("betavariate", lambda r, i: r.betavariate(0.5 + i % 3, 2.0))
rnd("paretovariate", lambda r, i: r.paretovariate(1.5))
rnd("weibullvariate", lambda r, i: r.weibullvariate(1.0, 1.5))
rnd("vonmisesvariate", lambda r, i: r.vonmisesvariate(1.0, 0.5 + i % 3))
rnd("triangular", lambda r, i: r.triangular(0, 10, i % 10))
rnd("binomialvariate", lambda r, i: r.binomialvariate(1 + i % 200, (i % 97) / 97))
rnd("choice", lambda r, i: r.choice(range(1 + i)))
rnd("choices", lambda r, i: r.choices(range(10), weights=[1 + k * (i % 3) for k in range(10)], k=3))
rnd("sample", lambda r, i: r.sample(range(100), 1 + i % 20))
rnd("shuffle", lambda r, i: (lambda xs: (r.shuffle(xs), xs)[1])(list(range(1 + i % 50))))
rnd("seed_str", lambda r, i: (r.seed("seed-%d" % i), r.random())[1])
rnd("seed_bigint", lambda r, i: (r.seed(2 ** (i % 300) + i), r.random())[1])
rnd("seed_float", lambda r, i: (r.seed(i + 0.5), r.random())[1])

# math: one-argument and two-argument functions over the grid
ONE = ["sqrt", "exp", "exp2", "expm1", "log", "log2", "log10", "log1p", "sin", "cos", "tan", "asin", "acos",
       "atan", "sinh", "cosh", "tanh", "asinh", "acosh", "atanh", "erf", "erfc", "gamma", "lgamma", "cbrt",
       "floor", "ceil", "trunc", "fabs", "frexp", "modf", "ulp", "isqrt"]
for f in ONE:
    if not hasattr(math, f):
        P["math." + f] = "absent"; continue
    fn = getattr(math, f)
    P["math." + f] = H([safe(fn, x if f != "isqrt" else int(abs(x)) % 10 ** 30) for x in X])
pairs = list(zip(X[:-1], X[1:]))
TWO = {"pow": lambda a, b: math.pow(abs(a), b / 10), "atan2": math.atan2, "hypot": math.hypot,
       "fmod": math.fmod, "remainder": math.remainder, "copysign": math.copysign, "ldexp": lambda a, b: math.ldexp(a, int(b) % 60),
       "nextafter": math.nextafter, "dist": lambda a, b: math.dist((a, b, a * b), (b, a, 1.0)),
       "fma": lambda a, b: math.fma(a, b, -a * b), "sumprod": lambda a, b: math.sumprod((a, b, 1e16), (b, a, 1.0)),
       "hypot3": lambda a, b: math.hypot(a, b, a - b), "pow_op": lambda a, b: abs(a) ** (b / 10)}
for name, fn in TWO.items():
    base = name.rstrip("3") if name != "pow_op" else None
    if base and name not in ("dist",) and not hasattr(math, base):
        P["math." + name] = "absent"; continue
    P["math." + name] = H([safe(fn, a, b) for a, b in pairs])
P["math.fsum"] = H([safe(math.fsum, X[i:i + 37]) for i in range(0, len(X), 7)])
P["math.prod"] = H([safe(math.prod, X[i:i + 5]) for i in range(0, len(X), 5)])

# builtins and statistics: summation order and compensated sums changed across minors (3.12 sum of floats)
P["builtin.sum"] = H([repr(sum(X[i:i + 37])) for i in range(0, len(X), 7)])
P["builtin.round"] = H([repr(round(x, k)) for x in X for k in (0, 1, 3, 7)])
P["builtin.divmod"] = H([safe(divmod, a, b) for a, b in pairs])
P["float.repr"] = H([repr(x) for x in X])
P["float.format"] = H([format(x, spec) for x in X for spec in (".3f", ".17g", "e", ".2%", "_.1f")])
P["float.fromhex"] = H([repr(float.fromhex(x.hex())) for x in X])
P["float.str_parse"] = H([repr(float("%.25g" % x)) for x in X])
P["int.true_div"] = H([repr((i * 7919) / (j + 1)) for i in range(60) for j in range(60)] +
                      [repr((10 ** 400 + i) / (3 * 10 ** 390)) for i in range(50)])
S = [X[i:i + 23] for i in range(0, 2000, 23)]
for f in ["mean", "fmean", "median", "stdev", "pstdev", "variance", "pvariance", "geometric_mean", "harmonic_mean"]:
    fn = getattr(statistics, f)
    data = S if f not in ("geometric_mean", "harmonic_mean") else [[abs(v) + 1e-9 for v in s] for s in S]
    P["statistics." + f] = H([safe(fn, s) for s in data])
for f in ["correlation", "covariance", "linear_regression"]:
    P["statistics." + f] = H([safe(getattr(statistics, f), s[:-1], s[1:]) for s in S]) if hasattr(statistics, f) else "absent"
P["statistics.NormalDist"] = H([safe(lambda v: (lambda d: (d.cdf(v), d.pdf(v), d.inv_cdf(min(0.999, abs(v) % 1 + 1e-6))))(statistics.NormalDist(0.3, 1.7)), x) for x in X[:800]])
P["statistics.quantiles"] = H([safe(lambda v: statistics.quantiles(v, n=7), s) for s in S])

libc = platform.libc_ver()
print(json.dumps({"version": platform.python_version(), "impl": platform.python_implementation(),
                  "libm": " ".join(libc), "build": " ".join(platform.python_build()),
                  "compiler": platform.python_compiler(), "probes": P}, sort_keys=True))
