#!/usr/bin/env bash
# Update the kit on this machine, safely.
#
#   scripts/update.sh            # refresh marketplace + update the plugin + re-merge settings (backup first)
#   scripts/update.sh --check    # show installed vs available version and the changelog, change nothing
#
# Cloud sessions: updates arrive through the account-level marketplace (claude.ai -> Customize ->
# Plugins -> "Check for updates", or "Sync automatically"). See docs/maintenance.md for rollback.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CHECK=0; [ "${1:-}" = "--check" ] && CHECK=1
PLUGIN="$(python3 -I -c 'import json,sys;print(json.load(open(sys.argv[1]))["name"])' "$ROOT/.claude-plugin/plugin.json")"
MARKET="$(python3 -I -c 'import json,sys;print(json.load(open(sys.argv[1]))["name"])' "$ROOT/.claude-plugin/marketplace.json")"
command -v claude >/dev/null || { echo "update: claude CLI not found" >&2; exit 1; }

installed="$(claude plugin list --json 2>/dev/null | python3 -I -c '
import json, sys
want = sys.argv[1]
try:
    data = json.load(sys.stdin)
except ValueError:
    sys.exit(0)
items = data if isinstance(data, list) else data.get("installed", data.get("plugins", []))
for p in items:
    if isinstance(p, dict) and p.get("id", p.get("name")) in (want, want.split("@")[0]):
        print(p.get("version", "?")); break
' "$PLUGIN@$MARKET" || true)"
echo "update: installed $PLUGIN@$MARKET version: ${installed:-unknown}"

if [ "$CHECK" = 1 ]; then
  claude plugin marketplace update "$MARKET" >/dev/null 2>&1 || true
  echo "update: this checkout is version $(python3 -I -c 'import json,sys;print(json.load(open(sys.argv[1]))["version"])' "$ROOT/.claude-plugin/plugin.json")"
  sed -n '1,40p' "$ROOT/CHANGELOG.md" 2>/dev/null || true
  exit 0
fi

claude plugin marketplace update "$MARKET"
claude plugin update "$PLUGIN@$MARKET"
python3 "$ROOT/scripts/lib/merge_settings.py" --source "$ROOT/config/settings.json" --target "$HOME/.claude/settings.json"
if [ -x "$HOME/.claude/cek/statusline.sh" ]; then install -m 755 "$ROOT/scripts/statusline.sh" "$HOME/.claude/cek/statusline.sh"; fi
echo "update: done. Restart Claude Code sessions (or /reload-plugins) to load the new version."
