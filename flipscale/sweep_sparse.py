# Flip rate vs drift size for the 10,000-step gauss walk with first passage of |S| >= 150 (pyfloat fixture follow-up).
# SPARSE variant: the per-step error is nonzero on only 0.4% of steps (as measured glibc vs wasm), scaled to the same variance as the dense U(-1,1) version.
# eps times larger. A flip = the perturbed walk's first-passage step differs (including cross vs no-cross).
# Per eps: flip rate with a 95% Wilson interval and the median over walks of max|S - S'| on the reference prefix,
# so the rate can be read against an absolute drift and extrapolated to the measured glibc-vs-wasm drift.
# Usage: python3 sweep.py WALKS SEED > out.tsv
import sys, numpy as np
W, SEED = int(sys.argv[1]), int(sys.argv[2]); N, B, CH = 10000, 150.0, 1000
EPS = [1e-2, 1e-3, 1e-4, 3e-5, 1e-5, 3e-6, 1e-6]
rng = np.random.default_rng(SEED)
flips = {e: 0 for e in EPS}; dmed = {e: [] for e in EPS}; crossed = 0
def fp(S):
    hit = np.abs(S) >= B; any_ = hit.any(1); return np.where(any_, hit.argmax(1), -1)
for c in range(W // CH):
    x = rng.standard_normal((CH, N)); u = rng.choice([-1.0, 1.0], (CH, N)) * (rng.random((CH, N)) < 0.004) * 9.129   # sparse: jumps on 0.4% of steps, same variance as U(-1,1) dense (0.4% was NOT measured: increments differ on 2.74%, fixture/out/increment_compare.txt)
    S = np.cumsum(x, 1); t = fp(S); crossed += int((t >= 0).sum())
    end = np.where(t >= 0, t + 1, N); mask = np.arange(N)[None, :] < end[:, None]
    for e in EPS:
        D = np.cumsum(x * u, 1) * e                  # S' - S exactly as a sum of the per-step errors
        tp = fp(S + D); flips[e] += int((tp != t).sum())
        dmed[e].append(np.where(mask, np.abs(D), 0).max(1))
print(f"#walks\t{W}\tseed\t{SEED}\tcrossed\t{crossed}")
print("eps\tflips\trate\tlo95\thi95\tmedian_maxD")
for e in EPS:
    k, n = flips[e], W; p = k / n; z = 1.96; d = 1 + z*z/n
    c = (p + z*z/(2*n)) / d; h = z*np.sqrt(p*(1-p)/n + z*z/(4*n*n)) / d
    print(f"{e:g}\t{k}\t{p:.4g}\t{max(c-h,0):.3g}\t{c+h:.3g}\t{np.median(np.concatenate(dmed[e])):.4g}")
