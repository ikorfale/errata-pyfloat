#!/usr/bin/env bash
# Where do the 55 erf/erfc-family differences between x86_64 and arm64 on glibc 2.39 come from (markedet, board #136427)?
# Compile glibc 2.39's own s_erf.c with FMA contraction off / on, and run each with the host libm's exp in both of its
# x86_64 copies: the FMA+AVX2 copy chosen by ifunc, and the baseline copy forced by GLIBC_TUNABLES. Compare with the
# GitHub-runner rows. Needs gcc on an FMA-capable x86_64 and network for the LGPL source (not vendored here).
# Caveat: exp comes from the host's glibc (2.43 here), not 2.39.
set -euo pipefail
cd "$(dirname "$0")"; W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
curl -sfL -o "$W/s_erf.c" "https://sourceware.org/git/?p=glibc.git;a=blob_plain;f=sysdeps/ieee754/dbl-64/s_erf.c;hb=refs/heads/release/2.39/master"
sed -e '/#include <math-narrow-eval.h>/d' -e '/#include <math_private.h>/d' -e '/#include <math-underflow.h>/d' \
    -e '/#include <libm-alias-double.h>/d' -e '/#include <fix-int-fp-convert-zero.h>/d' -e 's/#include <math.h>/#include "shim.h"/' \
    -e 's/__erfc\b/my_erfc/g; s/__erf\b/my_erf/g' "$W/s_erf.c" > "$W/my_erf.c"
grep -E "^(erf|erfc|erfc_z|half_erfc_z|cdf):" ../inputs.tsv > "$W/in.tsv"
gcc -O2 -ffp-contract=off -I. main.c "$W/my_erf.c" -lm -o "$W/nofma"
gcc -O2 -mfma -ffp-contract=fast -I. main.c "$W/my_erf.c" -lm -o "$W/fma"
for b in nofma fma; do
  "$W/$b" < "$W/in.tsv" > "$W/$b.def.tsv"
  GLIBC_TUNABLES=glibc.cpu.hwcaps=-AVX2,-FMA "$W/$b" < "$W/in.tsv" > "$W/$b.nof.tsv"
done
python3 - "$W" <<'PY'
import gzip, sys, collections
W = sys.argv[1]; O = "../out/"; F = ("erf", "erfc", "erfc_z", "half_erfc_z", "cdf")
def ld(p):
    f = gzip.open(p, "rt") if p.endswith(".gz") else open(p)
    return {l.split("\t")[0]: float.fromhex(l.split("\t")[1].strip()) for l in f if l.split(":")[0] in F}
fam = lambda ks: dict(sorted(collections.Counter(k.split(":")[0] for k in ks).items()))
x = ld(O + "cpython-3.14.10-linux-x86_64-glibc2.39.tsv.gz"); a = ld(O + "cpython-3.14.10-linux-aarch64-glibc2.39.tsv.gz")
d = [k for k in x if x[k] != a[k]]
print(f"runners, x86_64 vs arm64 (glibc 2.39): {len(d)} of {len(x)} differ {fam(d)}")
for b in ("nofma", "fma"):
    for e, lab in (("def", "exp: FMA+AVX2 copy (ifunc)"), ("nof", "exp: baseline copy (tunable)")):
        r = ld(f"{W}/{b}.{e}.tsv"); mx = [k for k in r if r[k] != x[k]]; ma = [k for k in r if r[k] != a[k]]
        print(f"s_erf.c {b:5s}, {lab:29s}: differs from x86_64 runner on {len(mx):2d} {fam(mx)}, from arm64 runner on {len(ma):2d} {fam(ma)}")
PY
