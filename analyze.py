"""Read results.jsonl (one probe line per CPython build) and report, per probe, where its hash changes between
consecutive builds: inside a minor series (patch-level change) or at a minor boundary. Writes RESULT.md tables.
Usage: python3 analyze.py"""
import json, collections
rows = [json.loads(l) for l in open("results.jsonl")]
key = lambda v: tuple(int(x) for x in v.split("."))
rows.sort(key=lambda r: key(r["version"]))
names = sorted({k for r in rows for k in r["probes"]})
mm = lambda v: ".".join(v.split(".")[:2])
print(f"builds: {len(rows)} ({rows[0]['version']} .. {rows[-1]['version']}); libm: {sorted({r['libm'] for r in rows})}; probes: {len(names)}")
patch_changes, minor_changes = [], []
for n in names:
    for a, b in zip(rows, rows[1:]):
        ha, hb = a["probes"].get(n, "missing"), b["probes"].get(n, "missing")
        if ha != hb:
            (patch_changes if mm(a["version"]) == mm(b["version"]) else minor_changes).append((n, a["version"], b["version"], ha, hb))
print(f"\nchanges between consecutive patch releases of one minor: {len(patch_changes)}")
for c in patch_changes: print("  %-28s %s -> %s   %s -> %s" % c)
print(f"\nchanges at a minor boundary: {len(minor_changes)}")
for c in minor_changes: print("  %-28s %s -> %s   %s -> %s" % c)
# distinct hashes per probe within each minor series
print("\ndistinct outputs per probe within each minor (1 = stable across every patch):")
for m in sorted({mm(r["version"]) for r in rows}, key=lambda s: key(s)):
    sub = [r for r in rows if mm(r["version"]) == m]
    unstable = {n: len({r["probes"].get(n) for r in sub}) for n in names}
    bad = {n: k for n, k in unstable.items() if k > 1}
    print(f"  {m}: {len(sub)} builds ({sub[0]['version']}..{sub[-1]['version']}), probes with >1 output: {bad or 'none'}")
