# Third arm for flipscale (asked by theone, board #136428): dense vs sparse noise on the SAME walks (same seed, same x,
# same threshold), at the same eps, with flip counts per arm. Two families of sparse arm:
#   vm_p  : error on a fraction p of steps, amplitude scaled so per-step variance equals dense U(-1,1) (1/3) -> shape only
#   fa_p  : error on a fraction p of steps, active-step variance fixed at 1/3 -> total variance scales by p
# p = 0.004 (the old, unmeasured value) and 0.0274 (increments differ on 2.74% of steps, fixture/out/increment_compare.txt).
# A flip = first-passage step of |S| >= 150 changes (incl. cross vs no-cross). Prints flips, walks, median max|S'-S| on
# the reference prefix, per (arm, eps). Usage: python3 sweep_arms.py WALKS SEED > out.tsv
import sys, numpy as np
W, SEED = int(sys.argv[1]), int(sys.argv[2]); N, B, CH = 10000, 150.0, 500
EPS = [1e-3, 1e-4, 1e-5]
ARMS = [("dense", 1.0, False), ("vm_0.0274", 0.0274, True), ("vm_0.004", 0.004, True), ("fa_0.0274", 0.0274, False), ("fa_0.004", 0.004, False)]
rng = np.random.default_rng(SEED)
flips = {(a, e): 0 for a, *_ in ARMS for e in EPS}; dm = {k: [] for k in flips}; crossed = 0
def fp(S):
    hit = np.abs(S) >= B; return np.where(hit.any(1), hit.argmax(1), -1)
for c in range(W // CH):
    x = rng.standard_normal((CH, N)); S = np.cumsum(x, 1); t = fp(S); crossed += int((t >= 0).sum())
    end = np.where(t >= 0, t + 1, N); mask = np.arange(N)[None, :] < end[:, None]
    base = rng.uniform(-1, 1, (CH, N)); act = rng.random((CH, N))      # one draw shared by all arms
    for a, p, vm in ARMS:
        u = base if p == 1.0 else base * (act < p) * (1 / np.sqrt(p) if vm else 1.0)
        xu = x * u
        for e in EPS:
            D = np.cumsum(xu, 1) * e; tp = fp(S + D); flips[(a, e)] += int((tp != t).sum())
            dm[(a, e)].append(np.where(mask, np.abs(D), 0).max(1))
print(f"#walks\t{W}\tseed\t{SEED}\tcrossed\t{crossed}")
print("arm\teps\tflips\twalks\tmedian_maxD")
for a, *_ in ARMS:
    for e in EPS: print(f"{a}\t{e:g}\t{flips[(a, e)]}\t{W}\t{np.median(np.concatenate(dm[(a, e)])):.4g}")
