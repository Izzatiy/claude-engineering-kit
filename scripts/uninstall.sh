#!/usr/bin/env bash
# Remove the Claude Engineering Kit from this machine. Prints the plan unless --yes is given.
#
#   scripts/uninstall.sh [--yes] [--keep-marketplace] [--tools]
#
# Removes: the cek plugin, (optionally) its marketplace, the kit's entries in ~/.claude/settings.json
# (only values identical to config/settings.json; a backup is written), the kit status line,
# a ~/.claude/CLAUDE.md that the kit's setup script wrote (marker line), ~/.claude/cek-setup.json.
# --tools also removes approved third-party tools installed by install-tools.sh.
# Never touches project repositories (their docs/memory belongs to the project).
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
YES=0; KEEP_MARKET=0; TOOLS=0
for a in "$@"; do
  case "$a" in --yes) YES=1 ;; --keep-marketplace) KEEP_MARKET=1 ;; --tools) TOOLS=1 ;; *) echo "unknown option $a" >&2; exit 2 ;; esac
done
PLUGIN="$(python3 -I -c 'import json,sys;print(json.load(open(sys.argv[1]))["name"])' "$ROOT/.claude-plugin/plugin.json")"
MARKET="$(python3 -I -c 'import json,sys;print(json.load(open(sys.argv[1]))["name"])' "$ROOT/.claude-plugin/marketplace.json")"
SETTINGS="$HOME/.claude/settings.json"
do_() { if [ "$YES" = 1 ]; then "$@" || echo "uninstall: '$*' failed (continuing)"; else echo "would run: $*"; fi; }

command -v claude >/dev/null && do_ claude plugin uninstall "$PLUGIN@$MARKET" --scope user
[ "$KEEP_MARKET" = 1 ] || { command -v claude >/dev/null && do_ claude plugin marketplace remove "$MARKET"; }

if [ -f "$SETTINGS" ]; then
  if [ "$YES" = 1 ]; then
    python3 "$ROOT/scripts/lib/merge_settings.py" --source "$ROOT/config/settings.json" --target "$SETTINGS" --unmerge
  else
    python3 "$ROOT/scripts/lib/merge_settings.py" --source "$ROOT/config/settings.json" --target "$SETTINGS" --unmerge --dry-run
  fi
fi
if [ -e "$HOME/.claude/cek/statusline.sh" ]; then
  frag="$(mktemp)"; trap 'rm -f "$frag"' EXIT
  printf '{"statusLine": {"type": "command", "command": "~/.claude/cek/statusline.sh"}}\n' > "$frag"
  if [ "$YES" = 1 ]; then python3 "$ROOT/scripts/lib/merge_settings.py" --source "$frag" --target "$SETTINGS" --unmerge
  else echo "would remove the kit statusLine entry from $SETTINGS"; fi
  do_ rm -rf "$HOME/.claude/cek"
fi
if [ -f "$HOME/.claude/CLAUDE.md" ] && head -1 "$HOME/.claude/CLAUDE.md" | grep -q '^<!-- cek-policy '; then
  do_ rm -f "$HOME/.claude/CLAUDE.md"
fi
[ -f "$HOME/.claude/cek-setup.json" ] && do_ rm -f "$HOME/.claude/cek-setup.json"
if [ "$TOOLS" = 1 ]; then
  for d in /opt/cek-tools "$HOME/.local/share/cek-tools"; do [ -d "$d" ] && do_ rm -rf "$d"; done
  for b in /usr/local/bin/ccusage /usr/local/bin/rtk "$HOME/.local/bin/ccusage" "$HOME/.local/bin/rtk"; do
    [ -L "$b" ] || { [ -f "$b" ] && grep -q 'cek launcher' "$b" 2>/dev/null; } && do_ rm -f "$b"
  done
  echo "uninstall: context-mode (if installed): claude plugin uninstall context-mode@context-mode"
fi
[ "$YES" = 1 ] && echo "uninstall: done" || echo "uninstall: dry run; re-run with --yes to apply"
