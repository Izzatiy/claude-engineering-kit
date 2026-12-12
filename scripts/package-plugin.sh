#!/usr/bin/env bash
# Build dist/cek-<version>.zip for claude.ai "Add > Upload plugin" (fallback when the GitHub
# marketplace cannot be connected) or for `claude --plugin-dir dist/cek-<version>.zip`.
# Contains only tracked plugin files; never tests, CI config, eval results or local files.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
VERSION="$(python3 -I -c 'import json;print(json.load(open(".claude-plugin/plugin.json"))["version"])')"
mkdir -p dist
OUT="dist/cek-$VERSION.zip"
rm -f "$OUT"
git ls-files -z -- .claude-plugin agents skills hooks scripts config templates README.md SECURITY.md CHANGELOG.md LICENSE \
  | python3 -I -c '
import sys, zipfile
names = [n for n in sys.stdin.buffer.read().decode().split("\0") if n]
with zipfile.ZipFile(sys.argv[1], "w", zipfile.ZIP_DEFLATED) as z:
    for n in names:
        z.write(n, n)
print(f"package: {sys.argv[1]} ({len(names)} files)")
' "$OUT"
sha256sum "$OUT"
