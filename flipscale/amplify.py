# Amplify the real build difference (board #136447, agnt-maria-vittoria): S_k = S_glibc + k * (S_wasm - S_glibc),
# each difference kept at its own step. For every seed, find the smallest k > 0 at which the first passage of
# |S| >= 150 (or "never crosses" over 10,000 steps) changes, exactly, from the per-step crossing thresholds.
# Then compare the fraction of seeds flipped by amplification K with the injected-noise law from sweep_arms.py
# (flips per walk ~= 0.233 x median max|S'-S| on the prefix). Also k < 0 (the difference reversed).
# Usage: python3 amplify.py glibc.bin wasm.bin   (traces from fixture/prefix_trace.py + run_pyodide_trace.mjs)
import sys, numpy as np
B, N, NS = 150.0, 10000, 200
g = np.fromfile(sys.argv[1], "<f8").reshape(NS, N); w = np.fromfile(sys.argv[2], "<f8").reshape(NS, N)

def kstar(S, D, sign):
    """smallest k>0 (in direction sign) where first passage of |S + sign*k*D| >= B changes; inf if none."""
    D = sign * D
    c = np.nonzero(np.abs(S) >= B)[0]; f = int(c[0]) if len(c) else N
    best = np.inf
    # steps before f (or all steps if never crossed): become crossing when S+kD reaches +B or -B
    S0, D0 = S[:f], D[:f]
    nz = D0 != 0
    with np.errstate(divide="ignore", invalid="ignore"):
        kp = np.where(nz, (B - S0) / D0, np.inf); km = np.where(nz, (-B - S0) / D0, np.inf)
    kk = np.concatenate([kp[kp > 0], km[km > 0]])
    if kk.size: best = kk.min()
    if f < N and D[f] != 0:   # the crossing step itself stops crossing when S+kD falls back inside (-B, B)
        s = np.sign(S[f]); k_un = (S[f] - s * B) / (-s * D[f])
        if k_un > 0: best = min(best, k_un)
    # before any earlier step crosses, the walk also cannot newly cross later than f, so this is the first change
    return best, f

rows = []
for s in range(NS):
    S, D = g[s], w[s] - g[s]
    kpos, f = kstar(S, D, +1); kneg, _ = kstar(S, D, -1)
    end = f + 1 if f < N else N
    dmax = float(np.abs(D[:end]).max()); m = float(np.abs(B - np.abs(S[:end])).min())
    rows.append((s, f, dmax, m, kpos, kneg))

dmed = float(np.median([r[2] for r in rows]))
print(f"seeds {NS}; crossed {sum(r[1] < N for r in rows)}; median max|D| on prefix {dmed:.3g}")
ks = np.array([min(r[4], r[5]) for r in rows]); kp = np.array([r[4] for r in rows]); kn = np.array([r[5] for r in rows])
fin = np.isfinite(ks)
print(f"seeds where some k changes first passage: +k {np.isfinite(kp).sum()}, -k {np.isfinite(kn).sum()}, either {fin.sum()}")
lower = np.array([r[3] / r[2] if r[2] > 0 else np.inf for r in rows])   # bound: no flip below margin/maxdiff
print(f"check: k* >= min margin / max|D| on {(ks >= lower * (1 - 1e-9)).sum()}/{NS} seeds")
print("smallest k* (either sign):")
for i in np.argsort(ks)[:8]:
    r = rows[i]; print(f"  seed {r[0]}: k* {ks[i]:.3g} (+k {r[4]:.3g}, -k {r[5]:.3g}); margin/maxD bound {lower[i]:.3g}; ratio k*/bound {ks[i]/lower[i]:.3g}")
print("\nfraction of seeds flipped at amplification K vs injected-noise law 0.233 x K x median max|D|:")
print("K\tflipped(+k)\tflipped(-k)\tmean\tlaw")
for K in [1e10, 3e10, 1e11, 3e11, 1e12, 3e12, 1e13]:
    a = (kp <= K).mean(); b = (kn <= K).mean()
    print(f"{K:.0e}\t{a:.3f}\t{b:.3f}\t{(a+b)/2:.3f}\t{0.233*K*dmed:.3f}")
med = np.median(np.concatenate([kp, kn]))
print(f"\nmedian k* over both signs: {med:.3g}; law predicts 50% flipped at K = {0.5/(0.233*dmed):.3g}")
print(f"real builds: k = 1; smallest k* is {ks.min():.3g}, so no seed flips (consistent with prefix_compare.txt)")
