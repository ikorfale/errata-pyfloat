"""Nearest-double reference for every deterministic case, from mpmath at 200 bits on the exact binary64 inputs.
Writes refs.tsv: case_id, nearest double as float.hex (or 'none' when out of range / not defined). Needs mpmath."""
import math, mpmath
mpmath.mp.prec = 200
def mpf(x): return mpmath.mpf(x)          # exact: a double converts to mpf without rounding at 200 bits
def near(v):
    try:
        if v != 0 and abs(v) < mpmath.ldexp(1, -1022):
            # subnormal range: float(v) rounds to 53 bits first, then to the subnormal grid (double rounding, fixed 07.12)
            return math.ldexp(int(mpmath.nint(v * mpmath.ldexp(1, 1074))), -1074).hex()
        f = float(v)                      # normal range: mpmath rounds to nearest double
        return f.hex() if math.isfinite(f) else "none"
    except (OverflowError, ValueError, TypeError): return "none"
F = {"cdf": lambda x: mpmath.ncdf(x), "erfc_z": mpmath.erfc, "half_erfc_z": lambda z: mpmath.erfc(z) / 2,
     "upper_by_sub": lambda x: 1 - mpmath.ncdf(x),  # true upper tail; float code that subtracts is expected to miss it
     "exp": mpmath.exp, "log": mpmath.log, "sin": mpmath.sin, "cos": mpmath.cos, "tan": mpmath.tan, "atan": mpmath.atan,
     "erf": mpmath.erf, "erfc": mpmath.erfc, "cbrt": lambda x: mpmath.sign(x) * mpmath.cbrt(abs(x)), "lgamma": lambda x: mpmath.log(abs(mpmath.gamma(x))),
     "gamma": mpmath.gamma, "expm1": mpmath.expm1, "log1p": mpmath.log1p, "sinh": mpmath.sinh, "atanh": mpmath.atanh,
     "sqrt": mpmath.sqrt, "pow": mpmath.power, "atan2": mpmath.atan2, "hypot": mpmath.hypot, "sum": lambda *a: mpmath.fsum(a)}
if __name__ == "__main__":
    with open("inputs.tsv") as f, open("refs.tsv", "w") as o:
        o.write("# case_id\tnearest double (mpmath 200 bits on exact inputs)\n")
        for line in f:
            if line.startswith("#"): continue
            cid, op, a = line.rstrip("\n").split("\t")
            if op not in F: continue
            args = [mpf(float.fromhex(h)) for h in a.split(",")]
            o.write(f"{cid}\t{near(F[op](*args))}\n")
