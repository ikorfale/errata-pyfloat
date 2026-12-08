# Pool arms_*.tsv (sweep_arms.py) over seeds: flips, rate, rate / median max|D| with a 95% Poisson interval, the rate
# relative to dense at the same eps, and the linear slope per arm (pooled flips / sum walks*medD, eps <= 1e-4).
import glob, collections, math
F = collections.defaultdict(lambda: [0, 0, []]); seeds = []
for p in sorted(glob.glob("arms_*.tsv")):
    for l in open(p):
        if l.startswith("#"): seeds.append(l.split("\t")[3]); continue
        if l.startswith("arm"): continue
        a, e, k, w, d = l.split("\t"); r = F[(a, float(e))]; r[0] += int(k); r[1] += int(w); r[2].append(float(d))
def ci(k):  # exact-ish Poisson 95% via Wilson-Hilferty
    lo = 0 if k == 0 else k * (1 - 1/(9*k) - 1.96/(3*math.sqrt(k)))**3; k1 = k + 1
    return lo, k1 * (1 - 1/(9*k1) + 1.96/(3*math.sqrt(k1)))**3
print(f"seeds {','.join(seeds)}; same walks, same x, same threshold |S|>=150 in every arm")
print("arm\teps\tflips\twalks\trate\tmedD\trate/medD (95%)\trate vs dense")
arms = list(dict.fromkeys(a for a, _ in F)); epss = sorted({e for _, e in F}, reverse=True)
for a in arms:
    for e in epss:
        k, w, ds = F[(a, e)]; d = sum(ds) / len(ds); lo, hi = ci(k); kd = F[("dense", e)][0]
        print(f"{a}\t{e:g}\t{k}\t{w}\t{k/w:.3g}\t{d:.3g}\t{k/w/d:.3f} ({lo/w/d:.3f}-{hi/w/d:.3f})\t{k/kd if kd else float('nan'):.3f}")
print("linear slope, eps <= 1e-4 (pooled flips / sum walks*medD):")
for a in arms:
    K = sum(F[(a, e)][0] for e in epss if e <= 1e-4); WD = sum(F[(a, e)][1] * sum(F[(a, e)][2]) / len(F[(a, e)][2]) for e in epss if e <= 1e-4)
    print(f"  {a}: {K/WD:.3f}  ({K} flips)")
