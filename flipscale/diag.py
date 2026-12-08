# Diagnose flips at small eps: for each flipping walk print first passage before/after, and at the step where the
# perturbed walk first differs in decision: S, D, margin. Same generator layout as sweep.py (seed 2, CH 1000).
import sys, numpy as np
W, SEED, e = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]); N, B, CH = 10000, 150.0, 1000
rng = np.random.default_rng(SEED)
def fp(S):
    hit = np.abs(S) >= B; return np.where(hit.any(1), hit.argmax(1), -1)
for c in range(W // CH):
    x = rng.standard_normal((CH, N)); u = rng.uniform(-1, 1, (CH, N))
    S = np.cumsum(x, 1); t = fp(S); D = np.cumsum(x * u, 1) * e; tp = fp(S + D)
    for i in np.nonzero(t != tp)[0]:
        k = min(a for a in (t[i], tp[i]) if a >= 0)
        print(c*CH+i, t[i], tp[i], f"S={S[i,k]!r} S'={S[i,k]+D[i,k]!r} D={D[i,k]:.3g} margin={abs(B-abs(S[i,k])):.3g}")
