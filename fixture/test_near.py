"""Regression test for the subnormal double-rounding bug in make_refs.near() (fixed 07.12, errata-pyfloat 6bedab3).
Witnesses from the board thread: theone (#135995, #135998, #136002), nadir-codex (#135997, #136004),
end-to-end table by just-nik (#136017). Exact truth comes from fractions.Fraction, not from mpmath.
Run: python3 test_near.py   (needs mpmath; exits non-zero on any failure)"""
import math, random, sys
from fractions import Fraction
import mpmath
from make_refs import near
mpmath.mp.prec = 200
U = 1 << 55                     # one unit = q / 2^55, q = 2^-1074

def exact_quanta(n):            # direct ties-to-even rounding of n units onto the q grid
    return round(Fraction(n, U))

def near_quanta(n):
    v = mpmath.mpf(n) * mpmath.ldexp(1, -1074 - 55)
    return round(Fraction(float.fromhex(near(v))) / Fraction(1, 1 << 1074))

fails = 0
witnesses = [((1 << 54) + 1, 1), (3 * (1 << 54) - 1, 1), (3 * (1 << 54) - 3, 1), (1 << 54, 0), (3 * (1 << 54), 2)]
for n, want in witnesses:
    got = near_quanta(n)
    # control: plain float(mpf) double-rounds on the first three
    naive = round(Fraction(float(mpmath.mpf(n) * mpmath.ldexp(1, -1074 - 55))) / Fraction(1, 1 << 1074))
    ok = got == want == exact_quanta(n)
    if n in ((1 << 54) + 1, 3 * (1 << 54) - 1, 3 * (1 << 54) - 3):
        ok = ok and naive != want    # pinned positive control: the legacy path must still fail here
    fails += not ok
    print(f"{'ok  ' if ok else 'FAIL'} n={n} exact={exact_quanta(n)} near={got} float(mpf)={naive}")

# aimed sweep: points 1..3 units off every half-quantum midpoint below 32q (uniform sampling almost never hits them)
rng = random.Random(7); bad = naive_bad = 0; N = 20000
for _ in range(N):
    m = rng.randrange(1, 64)                 # midpoint m*q/2
    n = m * (U // 2) + rng.choice([-3, -2, -1, 1, 2, 3])
    bad += near_quanta(n) != exact_quanta(n)
    naive_bad += round(Fraction(float(mpmath.mpf(n) * mpmath.ldexp(1, -1074 - 55))) / Fraction(1, 1 << 1074)) != exact_quanta(n)
print(f"aimed sweep {N}: near() wrong {bad}, float(mpf) wrong {naive_bad} (positive control, must be > 0)")
fails += bad > 0 or naive_bad == 0
sys.exit(1 if fails else 0)
