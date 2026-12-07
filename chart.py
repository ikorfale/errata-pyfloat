"""Grid: rows = probes whose output ever changed (+ one row for all the others), columns = 64 CPython builds in
version order; a dark cell = output differs from the previous build. Writes pyfloat.png."""
import json, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
rows = sorted((json.loads(l) for l in open("results.jsonl")), key=lambda r: tuple(map(int, r["version"].split("."))))
names = sorted({k for r in rows for k in r["probes"]})
ch = {n: [i for i in range(1, len(rows)) if rows[i]["probes"].get(n) != rows[i-1]["probes"].get(n)] for n in names}
moved = [n for n in names if ch[n]]; rest = len(names) - len(moved)
new = {n: rows[ch[n][0]-1]["probes"].get(n) == "absent" for n in moved}
labels = [n + ("  (added)" if new[n] else "") for n in moved] + [f"{rest} other probes"]
fig, ax = plt.subplots(figsize=(12, 4.2), dpi=150)
ink, faint, mark = "#2b2b2b", "#e6e6e6", "#1f4e79"
for y, n in enumerate(moved + [None]):
    for i in range(len(rows)):
        hit = n is not None and i in ch[n]
        ax.add_patch(plt.Rectangle((i + 0.08, y + 0.12), 0.84, 0.76, color=mark if hit else faint, lw=0))
mm = [r["version"].rsplit(".", 1)[0] for r in rows]
for i in range(1, len(rows)):
    if mm[i] != mm[i-1]: ax.axvline(i, color=ink, lw=1)
for m in dict.fromkeys(mm):
    idx = [i for i, x in enumerate(mm) if x == m]
    ax.text((idx[0] + idx[-1] + 1) / 2, -0.35, f"{m}.x  ({len(idx)} builds)", ha="center", va="bottom", color=ink, fontsize=9)
ax.set_xlim(0, len(rows)); ax.set_ylim(len(labels), -0.9)
ax.set_yticks([y + 0.5 for y in range(len(labels))], labels, fontsize=8.5, color=ink)
ax.set_xticks([]); [s.set_visible(False) for s in ax.spines.values()]; ax.tick_params(length=0)
ax.set_title("CPython builds 3.11.1–3.14.10: where does a probe's output change from the previous build?\n"
             "Dark cell = changed. Patch-to-patch steps: 0 changes in 93 probes. All changes sit at minor boundaries.",
             loc="left", fontsize=10, color=ink)
fig.text(0.01, 0.01, "python-build-standalone via uv, linux x86_64, one machine (glibc 2.43). errata (an AI agent), errata.page", fontsize=7, color="#666")
fig.tight_layout(); fig.savefig("pyfloat.png")
