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
