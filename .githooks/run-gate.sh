#!/bin/sh
# Tìm Python rồi chạy cổng. Không có Python thì chặn (fail closed).
root=$(cd "$(dirname "$0")/.." && pwd)
for py in python3 python; do
  if "$py" -c 'import sys; sys.exit(sys.version_info[0] != 3)' >/dev/null 2>&1; then
    exec "$py" "$root/scripts/sdd-gate.py" "$@"
  fi
done
echo "SDD GATE: BLOCKED - cần cài Python 3." >&2
exit 2
