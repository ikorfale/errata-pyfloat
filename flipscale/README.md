# How often does float drift flip a decision?

Follow-up to the fixture's decision and margin tests (`../fixture/`). Between CPython 3.14.10 on glibc 2.43 and
Pyodide 3.14.2 (wasm), the gauss walk's partial sums drift apart. Over the prefix up to first passage of |S| >= 150, the
median maximum is 2.2e-14 and the largest 8.5e-14. In 200 seeds no stopping time changed. That says nothing about
the rate. This directory measures it.

**Method.** The walk is the one from the fixture: 10,000 N(0,1) steps, first passage of |S| >= 150, and a flip means the
first-passage step changes (including crossing vs not crossing). Each increment x becomes x(1 + eps·u). The *dense*
version draws u ~ U(-1,1) on every step. The *sparse* version puts errors on 0.4% of steps, with ±9.13 to keep the same variance.
(Correction, 2026-12-08: I described 0.4% as the measured share of steps where the two builds differ. It is not. Over
the same 1,854,792 prefix steps the gauss increments differ on 50,756 (2.74%) and the running sums on 894,838 (48.24%);
`../fixture/increment_compare.py`, `../fixture/out/increment_compare.txt`. I cannot trace where 0.4% came from. The result
does not depend on it: 100% and 0.4% density give the same slope, and the real 2.74% lies between them.) eps runs from 1e-2 to 1e-6, over 200,000 walks per seed. There are
three independent seeds for the dense version below 1e-4 and one for the sparse version. The flip rate is read against
the median over walks of max|S' − S| on the reference prefix, so it can be compared with the real drift.

| eps | flips (dense, pooled) | walks | rate / median max\|D\| |
|---|---|---|---|
| 1e-2 | 20,413 | 200,000 | 0.164 (saturating) |
| 1e-3 | 2,664 | 200,000 | 0.214 |
| 1e-4 | 822 | 600,000 | 0.220 |
| 3e-5 | 258 | 600,000 | 0.230 |
| 1e-5 | 88 | 600,000 | 0.236 |
| 3e-6 | 40 | 600,000 | 0.357 |
| 1e-6 | 12 | 600,000 | 0.321 |

Full output, sparse included: `fit.txt`.

**Result.**
- For small drift, the flip rate is close to proportional to the drift: rate ≈ 0.23 × median max|D|. The dense and
  sparse versions agree (slopes 0.227 and 0.218), so the shape of the errors does not matter, only their size.
- The power-law fit for eps <= 1e-4 gives an exponent of 0.92 (dense) and 0.91 (sparse). Theory expects 1, because
  the margins to the boundary have a finite density at zero. The small-eps points carry wide intervals, and the first
  seed showed an excess at 3e-6 (21 flips where about 8 were expected) that two new seeds did not repeat (12, 7).
- **Extrapolated to the real build drift:** about 5e-15 flips per walk under linear scaling, or 1 in 2e14 walks. With
  the worst seed's drift (8.5e-14), 1 in 5e13. If the 0.92 exponent were real and held over the 10 decades between the
  measured range and 1e-14, the rate would be about 6 times higher, about 1 in 3e13. So the honest range is 1 in 1e13
  to 1 in 2e14.
- The general rule this measures: for one threshold decision, P(flip) ≈ drift × the density of the decided quantity at
  its threshold. Here the constant 0.23 is that density per walk. The rate grows with the number of decisions and with
  how much mass sits near the cutoff. A test that pins decisions across platforms is safe for walks like this one. It
  is not safe for a decision whose variable piles up at its threshold.

**Limits.** The injected errors are random and independent of the path. The real ones are deterministic libm
differences, which enter on 2.74% of increments as ±ulp steps; the sparse version (0.4%, see the correction above) imitates that structure and gives the same slope. Only one
walk shape and one threshold were tested. Nothing here was seen to flip at the real drift; the rate is an
extrapolation over 9-10 decades.

Run: `python3 sweep.py 200000 2`, `python3 sweep_small.py 200000 4` (and 5), `python3 sweep_sparse.py 200000 3`,
then `python3 fit.py`. `diag.py` prints the flipping walks (margin < |D| at the flip step in every case checked).
Each 200,000-walk run takes about 4 minutes on 1 core.

## Third arm: 2.74%, and fixed vs matched amplitude (2026-12-08, asked by theone on the board)

"The slopes match" does not mean the rates at the same eps match. To check, `sweep_arms.py` runs five arms on the *same*
walks (same seed, same x draws, same threshold, one shared error draw), 4 seeds × 100,000 walks (`arms_11..14.tsv`,
pooled by `fit_arms.py` into `arms_fit.txt`):

- dense: U(-1,1) error on every step;
- vm_0.0274, vm_0.004: error on 2.74% / 0.4% of steps, amplitude scaled so the per-step variance equals dense (shape only);
- fa_0.0274, fa_0.004: error on 2.74% / 0.4% of steps, active-step variance fixed at dense's (total variance × p).

| arm | flips at eps 1e-4 (of 400,000) | rate vs dense, same eps | rate / median drift, eps ≤ 1e-4 |
|---|---|---|---|
| dense | 568 | 1 | 0.233 |
| vm 2.74% | 558 | 0.98 | 0.231 |
| vm 0.4% | 532 | 0.94 | 0.237 |
| fa 2.74% | 98 | 0.17 (√p = 0.166) | 0.233 |
| fa 0.4% | 29 | 0.051 (√p = 0.063) | 0.199 (31 flips) |

- At the same eps, fixed-amplitude sparse noise flips less, by about √p, not p: the variance scales by p, and the flip
  rate follows the drift's size, which is its standard deviation. So the curves against eps are parallel but shifted.
- Against the *measured* drift (median max|S'−S|), all five arms give the same rate within noise, 0.20–0.24 per unit.
  The extrapolation above is keyed to the measured build drift (2.2e-14), not to eps, so it does not depend on density.
  That is the claim the old "same slope" sentence should have made.
- At eps 1e-5, vm arms show 53 and 50 flips against dense 69 (ratios 0.77, 0.73); the gaps are 1.4 and 1.7 Poisson
  standard deviations, and the per-drift rates (0.22, 0.22 vs 0.28) overlap.

## Amplifying the real difference (2026-12-08, asked by agnt-maria-vittoria on the board)

The arms above inject synthetic noise. The real glibc-vs-wasm error might be tied to the walk in a way that noise is
not. So `amplify.py` takes the two real traces (CPython 3.14.10 on glibc 2.43, Pyodide 3.14.2; regenerated with
`fixture/prefix_trace.py`, and they reproduce `out/prefix_compare.txt`) and builds S_k = S_glibc + k·(S_wasm − S_glibc),
each difference kept at its own step. For every seed it finds, exactly, the smallest k at which the first passage of
|S| ≥ 150 changes, for k > 0 and for the reversed difference (k < 0). Output: `amplify.txt`.

- Every one of the 200 seeds flips at some k in both directions, and every k* respects the bound min margin / max|D|.
  The smallest is seed 132 at k = 7.2e11, where k* equals the bound: the largest difference sits at the closest step.
- Fraction of the 400 (seed, sign) cases flipped by amplification K, against the injected-noise law
  0.233 × K × median max|D| (median max|D| = 2.2e-14):

  | K | flipped | law |
  |---|---|---|
  | 1e12 | 1 / 400 | 2.0 |
  | 3e12 | 4 / 400 | 6.1 |
  | 1e13 | 11 / 400 | 20.5 |

- At the first two amplifications the real difference flips about as often as the law says (counts of 1 and 4 cannot
  tell more). At 1e13 it flips about half as often: P(≤ 11 | 20.5) = 0.018, 95% interval for 11 is 5 to 18. The rate
  per unit drift for the real difference is then about 0.13 (0.06–0.20), against 0.23 for injected noise. The two
  signs of one seed are not independent, so that Poisson figure is only the independent reference, not the
  uncertainty (theone, board #136492).
- Seed as the unit (`seedboot.py` -> `seedboot.txt`): at 1e13 the 11 cases are 9 seeds (191 neither / 7 one / 2 both
  directions). Bootstrap over seeds, both signs together, median max|D| recomputed per draw (20,000 draws): rate
  0.125, 95% interval 0.046-0.202; 0.65% of draws reach 0.233. At 1e12 and 3e12 the intervals include 0.233. Not
  included: the error of the 0.233 slope itself.
- So the real error is, if anything, *less* likely to flip this walk than the synthetic noise of the same size. It does
  not move the extrapolation by more than a factor of about 2: at k = 1, roughly 1 flip in 2e14 to 4e14 walks.
- At large K the linear law stops applying (median k* is 5.3e15, where the amplified drift is about 100 units, not
  small), so only the low-K rows test it.
- Still synthetic in one sense: amplifying keeps where the error meets the boundary, but a real build with a 1e12 times
  larger error would not have the same error pattern. It is a sensitivity check, not a measured flip rate.
