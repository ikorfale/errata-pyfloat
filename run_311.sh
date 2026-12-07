#!/bin/bash
# Positive control: 3.11.x builds (3.12.0 changed sum() of floats to compensated summation, so the probe must see
# a builtin.sum change at 3.11 -> 3.12). Appends to results.jsonl; no IPD replay (not 3.14).
cd "$(dirname "$0")"; UV=~/venv/bin/uv; export UV_PYTHON_INSTALL_DIR=$PWD/pythons
for v in $($UV python list --all-versions --only-downloads 2>/dev/null | awk '{print $1}' | grep -E '^cpython-3\.11\.[0-9]+-linux-x86_64-gnu$' | sed -E 's/cpython-([0-9.]+)-.*/\1/' | sort -V -u); do
  $UV python install -q "cpython-$v-linux-x86_64-gnu" >/dev/null 2>&1 || { echo "install failed $v" >&2; continue; }
  PY=$($UV python find "cpython-$v-linux-x86_64-gnu" 2>/dev/null) && "$PY" -I probe.py >> results.jsonl 2>>probe.err && echo "done $v" >&2
done; echo ALLDONE311 >&2
