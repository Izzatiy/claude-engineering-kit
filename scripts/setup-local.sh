#!/usr/bin/env bash
# Install the Claude Engineering Kit for Claude Code on THIS machine (macOS / Linux / WSL).
# A local install does not reach cloud sessions; for those, add the marketplace at claude.ai
# (docs/installation.md, "Account level").
#
#   scripts/setup-local.sh [--source github|local] [--statusline] [--frontend-design] [--dry-run]
#
#   --source github   (default) add the private GitHub marketplace <owner>/<repo>; uses your own git
#                     credentials (gh auth / SSH / credential helper). No token is stored by this script.
#   --source local    add this checkout as a directory marketplace (development; update with git pull)
#   --statusline      install the kit status line (model, effort, context %, cache, 5h/7d plan usage)
#                     unless you already have a statusLine configured
#   --frontend-design also install Anthropic's official frontend-design plugin
#   --dry-run         print what would happen
#
# Idempotent: re-running is safe. Settings are merged (scripts/lib/merge_settings.py): lists unioned,
# existing values never overwritten, backup written first.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SOURCE=github; STATUSLINE=0; FRONTEND=0; DRY=0
while [ $# -gt 0 ]; do
  case "$1" in
    --source) SOURCE="$2"; shift ;;
    --statusline) STATUSLINE=1 ;;
    --frontend-design) FRONTEND=1 ;;
    --dry-run) DRY=1 ;;
    -h|--help) sed -n '2,20p' "$0"; exit 0 ;;
    *) echo "unknown option $1" >&2; exit 2 ;;
  esac
  shift
done

say() { printf 'cek-setup: %s\n' "$*"; }
run() { if [ "$DRY" = 1 ]; then say "would run: $*"; else "$@"; fi; }

command -v python3 >/dev/null || { say "python3 is required (the kit's hooks use it)"; exit 1; }
command -v claude >/dev/null || { say "the claude CLI is required: https://code.claude.com/docs/en/setup"; exit 1; }

PLUGIN_NAME="$(python3 -I -c 'import json,sys;print(json.load(open(sys.argv[1]))["name"])' "$ROOT/.claude-plugin/plugin.json")"
MARKET_NAME="$(python3 -I -c 'import json,sys;print(json.load(open(sys.argv[1]))["name"])' "$ROOT/.claude-plugin/marketplace.json")"
MIN_CC="$(python3 -I -c 'import json,sys,re;print(re.sub(r"[^0-9.]","",json.load(open(sys.argv[1]))["engines"]["claude-code"]))' "$ROOT/.claude-plugin/plugin.json")"
REPO="$(python3 -I -c 'import json,sys,re;u=json.load(open(sys.argv[1]))["repository"];print(re.sub(r"^https://github.com/|\.git$","",u))' "$ROOT/.claude-plugin/plugin.json")"

CC_VERSION="$(claude --version 2>/dev/null | awk '{print $1}')"
if ! python3 -I -c 'import sys; a=[int(x) for x in sys.argv[1].split(".")]; b=[int(x) for x in sys.argv[2].split(".")]; sys.exit(0 if a>=b else 1)' "$CC_VERSION" "$MIN_CC"; then
  say "Claude Code $CC_VERSION is older than the required $MIN_CC; run 'claude update' first"; exit 1
fi
say "Claude Code $CC_VERSION, installing $PLUGIN_NAME@$MARKET_NAME from $SOURCE"

case "$SOURCE" in
  github) run claude plugin marketplace add "$REPO" ;;
  local)  run claude plugin marketplace add "$ROOT" ;;
  *) say "--source must be github or local"; exit 2 ;;
esac
run claude plugin install "$PLUGIN_NAME@$MARKET_NAME" --scope user

if [ "$FRONTEND" = 1 ]; then
  run claude plugin marketplace add anthropics/claude-plugins-official
  run claude plugin install frontend-design@claude-plugins-official --scope user
fi

MERGE=(python3 "$ROOT/scripts/lib/merge_settings.py" --source "$ROOT/config/settings.json" --target "$HOME/.claude/settings.json")
[ "$DRY" = 1 ] && MERGE+=(--dry-run)
"${MERGE[@]}"

if [ "$STATUSLINE" = 1 ]; then
  if [ "$DRY" = 1 ]; then
    say "would install $HOME/.claude/cek/statusline.sh and set statusLine if unset"
  else
    mkdir -p "$HOME/.claude/cek"
    install -m 755 "$ROOT/scripts/statusline.sh" "$HOME/.claude/cek/statusline.sh"
    frag="$(mktemp)"; trap 'rm -f "$frag"' EXIT
    printf '{"statusLine": {"type": "command", "command": "~/.claude/cek/statusline.sh"}}\n' > "$frag"
    python3 "$ROOT/scripts/lib/merge_settings.py" --source "$frag" --target "$HOME/.claude/settings.json"
    command -v jq >/dev/null || say "note: the status line needs jq"
  fi
fi

cat <<EOF
cek-setup: done.
  Verify:   claude plugin details $PLUGIN_NAME@$MARKET_NAME
  Profile:  set CEK_PROFILE=eco|balanced|deep in your shell or in ~/.claude/settings.json "env" (default balanced)
  Update:   scripts/update.sh      Remove: scripts/uninstall.sh --yes
  Cloud:    enable the marketplace at claude.ai/customize/plugins (docs/installation.md); local installs do not sync to cloud.
EOF
