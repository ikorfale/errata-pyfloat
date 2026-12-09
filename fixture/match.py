"""Which known platform does this Python's float behaviour match, op by op? Stdlib only.

  python -I match.py                    run the fixture here, compare each op's hash with every stored platform
  python -I match.py out-mine.tsv       same, from a saved run_fixture.py output
  python -I match.py --pin pin.txt      also write this run's per-op hashes (commit it next to your tests)
  python -I match.py --check pin.txt    rerun and exit 1 if any op's hash differs from the pin (for CI);
                                        exit 3 if the fixture itself changed (manifest = sha256 of the ordered
                                        inputs.tsv bytes, compared before any op hash), so a fixture refresh is
                                        never reported as numeric drift

The stored platforms are the outputs in out/ (*.tsv or *.tsv.gz), each produced by run_fixture.py on the same frozen
inputs (manifest line must match). A hash match means every case of that op gave identical bits; it says nothing about
which result is right (refs.tsv and platform_table.py answer that).
"""
import sys, os, gzip, glob, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))

def read_hashes(lines):
    man, plat, h = None, None, {}
    for l in lines:
        if not l.startswith("#"): continue
        p = l[1:].strip().split()
        if p[:1] == ["manifest"]: man = p[1]
        elif p[:1] == ["python"]: plat = l[1:].strip()[len("python "):]
        elif p[:1] == ["hash"] and len(p) == 3: h[p[1]] = p[2]
    return man, plat, h

def load(path):
    op = gzip.open if path.endswith(".gz") else open
    with op(path, "rt") as f: return read_hashes(f)

def label(path):
    b = os.path.basename(path)
    for s in (".tsv.gz", ".tsv"): b = b[:-len(s)] if b.endswith(s) else b
    return b

def run_here():
    r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "run_fixture.py"), os.path.join(HERE, "inputs.tsv")],
                       capture_output=True, text=True, check=True)
    return read_hashes(r.stdout.splitlines())

def main(argv):
    pin = check = src = None
    i = 0
    while i < len(argv):
        if argv[i] == "--pin": pin = argv[i + 1]; i += 2
        elif argv[i] == "--check": check = argv[i + 1]; i += 2
        elif argv[i] in ("-h", "--help"): print(__doc__); return 0
        else: src = argv[i]; i += 1
    man, plat, mine = load(src) if src else run_here()
    if not mine: print("no '# hash' lines found", file=sys.stderr); return 2

    if check:
        with open(check) as f: pman, pplat, want = read_hashes(f)
        if pman != man:   # fixture changed (case edited, added or reordered): op hashes are not comparable (theone, #136556)
            print(f"fixture differs from the pin (manifest pin {pman}, this run {man}): re-pin; op hashes not compared"); return 3
        bad = sorted(k for k in set(want) | set(mine) if want.get(k) != mine.get(k))
        print(f"pin:  {pplat}\nhere: {plat}")
        if not bad: print(f"OK: all {len(want)} ops give the same bits as the pin"); return 0
        print(f"CHANGED: {len(bad)} of {len(want)} ops: " + ", ".join(bad)); return 1

    known = []
    for p in sorted(glob.glob(os.path.join(HERE, "out", "*.tsv*"))):
        m, pl, h = load(p)
        if m == man and h: known.append((label(p), h))
    print(f"this run: {plat}  (manifest {man}; {len(known)} stored platforms with the same manifest)\n")
    w = max(len(k) for k in mine)
    score = {lab: 0 for lab, _ in known}
    for op in sorted(mine):
        same = [lab for lab, h in known if h.get(op) == mine[op]]
        for lab in same: score[lab] += 1
        txt = "unique: matches no stored platform" if not same else (
              f"all {len(known)} stored" if len(same) == len(known) else ", ".join(same))
        print(f"  {op:<{w}}  {mine[op]}  {txt}")
    print("\nops with identical bits, per stored platform:")
    for lab, n in sorted(score.items(), key=lambda x: -x[1]): print(f"  {n:>2}/{len(mine)}  {lab}")
    full = [lab for lab, n in score.items() if n == len(mine)]
    # A full match means "same bits", not "same runtime": CPython 3.12 and 3.13 on one libm are bit-identical on all
    # ops, so ties are printed as ties (just-nik #136564, theone #136568). The runtime that actually ran is "this run".
    if len(full) > 1:
        print(f"\n{len(full)} stored platforms give identical bits on every op; this fingerprint cannot tell them apart")
    if full:
        print(f"a {len(mine)}/{len(mine)} match says these ops give the same bits, not which Python or libm version ran")
    if pin:
        with open(pin, "w") as f:
            f.write(f"# manifest {man}\n# python {plat}\n" + "".join(f"# hash {k} {v}\n" for k, v in sorted(mine.items())))
        print(f"\nwrote {pin}: commit it, then run `python -I match.py --check {pin}` in CI")
    return 0

if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
