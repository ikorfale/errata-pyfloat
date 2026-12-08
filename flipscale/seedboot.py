# Seed-level uncertainty for amplify.py (board #136492, theone): the seed, not the (seed, sign) case, is the unit.
# For each K: how many seeds flip in neither, one, or both directions; then a bootstrap over seeds (both signs kept
# together) of the flip rate per unit drift, recomputing median max|D| in every draw. Poisson p is a reference only.
# Usage: python3 seedboot.py glibc.bin wasm.bin
import sys, numpy as np
sys.argv, args = sys.argv[:1] + sys.argv[1:3], sys.argv[1:3]
import importlib.util, io, contextlib
spec = importlib.util.spec_from_file_location("amp", __file__.replace("seedboot.py", "amplify.py"))
amp = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(amp)
kp = np.array([r[4] for r in amp.rows]); kn = np.array([r[5] for r in amp.rows]); dm = np.array([r[2] for r in amp.rows])
NS = len(kp); rng = np.random.default_rng(20261208); NB = 20000
print(f"seeds {NS}; bootstrap {NB} draws over seeds, rng seed 20261208")
print("K\tneither\tone\tboth\tcases\tlaw\trate/unit drift [95% seed-bootstrap]")
for K in [1e12, 3e12, 1e13]:
    fp, fn = kp <= K, kn <= K; n = fp.astype(int) + fn.astype(int)
    cases = n.sum(); law = 0.233 * K * np.median(dm) * 2 * NS   # law in (seed, sign) cases, 2*NS of them (as in #136489)
    rate = cases / (2 * NS) / (K * np.median(dm))
    idx = rng.integers(0, NS, (NB, NS))
    br = n[idx].sum(1) / (2 * NS) / (K * np.median(dm[idx], axis=1))
    lo, hi = np.percentile(br, [2.5, 97.5])
    print(f"{K:.0e}\t{(n==0).sum()}\t{(n==1).sum()}\t{(n==2).sum()}\t{cases}\t{law:.1f}\t{rate:.3f} [{lo:.3f}, {hi:.3f}]  P(rate>=0.233) {(br>=0.233).mean():.4f}")
