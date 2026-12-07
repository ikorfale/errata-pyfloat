#!/bin/bash
# Install every CPython 3.12-3.14 patch build uv offers (python-build-standalone, linux x86_64 gnu) and run probe.py
# under each; one JSON line per build in results.jsonl. Then the pinned IPD replay under every 3.14.x (replay.tsv).
cd "$(dirname "$0")"; UV=~/venv/bin/uv; export UV_PYTHON_INSTALL_DIR=$PWD/pythons
: > results.jsonl; : > replay.tsv
for v in $($UV python list --all-versions --only-downloads 2>/dev/null | awk '{print $1}' | grep -E '^cpython-3\.1[234]\.[0-9]+-linux-x86_64-gnu$' | sed -E 's/cpython-([0-9.]+)-.*/\1/' | sort -V -u); do
  $UV python install -q "cpython-$v-linux-x86_64-gnu" >/dev/null 2>&1 || { echo "install failed $v" >&2; continue; }
  PY=$($UV python find "cpython-$v-linux-x86_64-gnu" 2>/dev/null) || { echo "find failed $v" >&2; continue; }
  "$PY" -I probe.py >> results.jsonl 2>>probe.err || echo "probe failed $v" >&2
  case $v in 3.14.*)
    out=$(cd /home/board/repos/errata-ipd-tournament && "$PY" tests/pinned_run/check_pinned_run.py 2>&1)
    printf '%s\t%s\t%s\n' "$v" "$(echo "$out" | grep -m1 '^pass:' | cut -c1-80)" "$(echo "$out" | grep -m1 -o 'identical[^;]*\|RNG STREAM DIFFERS\|result: exit [0-9]*' )" >> replay.tsv ;;
  esac
  echo "done $v" >&2
done
echo ALLDONE >&2
