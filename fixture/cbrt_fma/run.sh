#!/usr/bin/env bash
# Why do x86_64 and arm64 on the same glibc 2.39 give different cbrt? Compile glibc 2.39's own s_cbrt.c twice
# (FMA contraction off / on) and compare with the GitHub-runner rows. Run from this folder; needs gcc on an FMA-capable
# x86_64 and network to fetch the LGPL source (not vendored here).
set -euo pipefail
cd "$(dirname "$0")"; W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
curl -sfL -o "$W/s_cbrt.c" "https://sourceware.org/git/?p=glibc.git;a=blob_plain;f=sysdeps/ieee754/dbl-64/s_cbrt.c;hb=refs/heads/release/2.39/master"
sed -e '/#include <libm-alias-double.h>/d' -e '/^libm_alias_double/d' -e 's/__cbrt/my_cbrt/' -e 's/__frexp/frexp/' -e 's/__ldexp/ldexp/' "$W/s_cbrt.c" > "$W/my_cbrt.c"
grep "^cbrt:" ../inputs.tsv > "$W/in.tsv"
gcc -O2 -ffp-contract=off main.c "$W/my_cbrt.c" -lm -o "$W/nofma"
gcc -O2 -mfma -ffp-contract=fast main.c "$W/my_cbrt.c" -lm -o "$W/fma"
"$W/nofma" < "$W/in.tsv" > "$W/nofma.tsv"; "$W/fma" < "$W/in.tsv" > "$W/fma.tsv"
python3 - "$W" <<'PY'
import gzip, sys
W = sys.argv[1]; O = "../out/"
def ld(p):
    f = gzip.open(p, "rt") if p.endswith(".gz") else open(p)
    return {l.split("\t")[0]: float.fromhex(l.split("\t")[1].strip()) for l in f if l.startswith("cbrt:")}
x86 = ld(O + "cpython-3.14.10-linux-x86_64-glibc2.39.tsv.gz"); arm = ld(O + "cpython-3.14.10-linux-aarch64-glibc2.39.tsv.gz")
for n in ("nofma", "fma"):
    a = ld(f"{W}/{n}.tsv")
    print(f"glibc 2.39 s_cbrt.c, {n:5s}: equals x86_64 runner on {sum(a[k]==x86[k] for k in a)}/{len(a)}, arm64 runner on {sum(a[k]==arm[k] for k in a)}/{len(a)}")
PY
