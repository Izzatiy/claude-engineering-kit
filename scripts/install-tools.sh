#!/usr/bin/env bash
# Approval-gated installer for the kit's pinned third-party tools (config/third-party.json).
#
#   scripts/install-tools.sh list                         # show pins and status
#   scripts/install-tools.sh verify <tool>                # download + integrity check only, installs nothing
#   scripts/install-tools.sh <tool> [--approved] [opts]   # without --approved: print the plan only
#
# Tools: ccusage | rtk | context-mode | ui-ux-pro-max
# Options:
#   --prefix DIR        install root (default: /opt/cek-tools as root, ~/.local/share/cek-tools otherwise)
#   --bin DIR           where launchers go (default: /usr/local/bin as root, ~/.local/bin otherwise)
#   --project DIR       ui-ux-pro-max only: install the skill into DIR/.claude/skills (commit it there)
#   --user              ui-ux-pro-max only: install the skill into ~/.claude/skills
#
# Guarantees: exact pinned versions; npm tarballs are verified against the pinned sha512 before
# anything is extracted; npm lifecycle scripts are never run; nothing is piped into a shell;
# no settings file is modified (RTK's own `rtk init` is never called). Requires python3.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PINS="$ROOT/config/third-party.json"

die() { echo "install-tools: $*" >&2; exit 1; }
note() { echo "install-tools: $*"; }

pin() { # pin <tool> <dotted.path>   e.g. pin ccusage companions.0.version
  python3 -I - "$PINS" "$1" "$2" <<'PY'
import json, sys
v = json.load(open(sys.argv[1]))["tools"][sys.argv[2]]
for key in sys.argv[3].split("."):
    v = v[int(key)] if isinstance(v, list) else v[key]
print(" ".join(v) if isinstance(v, list) else v)
PY
}

sha512_b64() {
  python3 -I -c 'import base64,hashlib,sys; print("sha512-" + base64.b64encode(hashlib.sha512(open(sys.argv[1],"rb").read()).digest()).decode())' "$1"
}

# npm_fetch <package> <version> <integrity> <destdir>  -> prints tarball path
npm_fetch() {
  local pkg="$1" ver="$2" want="$3" dest="$4" file got
  command -v npm >/dev/null || die "npm is required"
  file="$(cd "$dest" && npm pack "$pkg@$ver" --json --ignore-scripts 2>/dev/null \
    | python3 -I -c 'import json,sys; print(json.load(sys.stdin)[0]["filename"])')" \
    || die "could not download $pkg@$ver from the npm registry"
  got="$(sha512_b64 "$dest/$file")"
  [ "$got" = "$want" ] || die "INTEGRITY MISMATCH for $pkg@$ver: expected $want, got $got. Nothing installed."
  echo "$dest/$file"
}

TOOL="${1:-}"; shift || true
APPROVED=0; PREFIX=""; BIN=""; PROJECT=""; USERSCOPE=0
while [ $# -gt 0 ]; do
  case "$1" in
    --approved) APPROVED=1 ;;
    --prefix) PREFIX="$2"; shift ;;
    --bin) BIN="$2"; shift ;;
    --project) PROJECT="$2"; shift ;;
    --user) USERSCOPE=1 ;;
    *) VERIFY_TARGET="$1" ;;
  esac
  shift
done
if [ "$(id -u)" = 0 ]; then
  PREFIX="${PREFIX:-/opt/cek-tools}"; BIN="${BIN:-/usr/local/bin}"
else
  PREFIX="${PREFIX:-$HOME/.local/share/cek-tools}"; BIN="${BIN:-$HOME/.local/bin}"
fi

plan_or_go() { # plan_or_go <description>
  note "plan: $1"
  if [ "$APPROVED" != 1 ]; then
    note "dry run. Review docs/third-party-evaluation.md, then re-run with --approved to install."
    exit 0
  fi
}

install_ccusage() {
  local ver integ cver cinteg tmp main comp
  ver="$(pin ccusage version)"; integ="$(pin ccusage integrity)"
  cver="$(pin ccusage companions.0.version)"; cinteg="$(pin ccusage companions.0.integrity)"
  [ "$(uname -s)-$(uname -m)" = "Linux-x86_64" ] || note "warning: pinned native companion is linux-x64; other platforms resolve it from the registry"
  plan_or_go "ccusage@$ver (+ @ccusage/ccusage-linux-x64@$cver) into $PREFIX/ccusage, launcher $BIN/ccusage (telemetry off, --ignore-scripts)"
  tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"; trap - RETURN' RETURN
  main="$(npm_fetch ccusage "$ver" "$integ" "$tmp")"
  comp="$(npm_fetch @ccusage/ccusage-linux-x64 "$cver" "$cinteg" "$tmp")"
  mkdir -p "$PREFIX/ccusage" "$BIN"
  npm install --prefix "$PREFIX/ccusage" --ignore-scripts --no-audit --no-fund --omit=dev "$comp" "$main" >/dev/null
  cat > "$BIN/ccusage" <<EOF
#!/bin/sh
# cek launcher: pinned ccusage $ver, telemetry disabled
export DO_NOT_TRACK=1 CCUSAGE_TELEMETRY_DISABLED=1
exec "$PREFIX/ccusage/node_modules/.bin/ccusage" "\$@"
EOF
  chmod 755 "$BIN/ccusage"
  note "installed ccusage $ver. Try: ccusage daily --offline   (dollar figures are API-equivalent estimates)"
}

install_rtk() {
  local repo tag args
  repo="$(pin rtk repository)"; tag="$(pin rtk tag)"; args="$(pin rtk cargoArgs)"
  command -v cargo >/dev/null || die "cargo is required (rustup.rs or distro package)"
  plan_or_go "cargo install --git $repo --tag $tag $args --root $PREFIX/rtk rtk  (OSS edition; never rtk-proxy, never 'rtk init')"
  # shellcheck disable=SC2086
  RTK_TELEMETRY_DISABLED=1 cargo install --git "$repo" --tag "$tag" $args --root "$PREFIX/rtk" rtk \
    || die "cargo install failed. In cloud sessions github.com/rtk-ai/rtk must be reachable (attach it read-only or mirror it)."
  mkdir -p "$BIN"; ln -sf "$PREFIX/rtk/bin/rtk" "$BIN/rtk"
  note "installed rtk $tag. Enable the kit's hook with CEK_RTK=1 (environment variable). Check savings with: rtk gain"
}

install_context_mode() {
  local ver integ tmp tgz dir
  ver="$(pin context-mode version)"; integ="$(pin context-mode integrity)"
  command -v claude >/dev/null || die "the claude CLI is required"
  node -e 'const [a,b]=process.versions.node.split(".").map(Number); process.exit(a>24||(a===24&&b>=15)?0:1)' 2>/dev/null \
    || note "warning: context-mode needs Node >= 24.15 on PATH for its hooks; current: $(node -v 2>/dev/null || echo none)"
  plan_or_go "context-mode@$ver as a local marketplace in $PREFIX/context-mode-$ver, then 'claude plugin install context-mode@context-mode' (user scope). Never the Gateway CLI."
  tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"; trap - RETURN' RETURN
  tgz="$(npm_fetch context-mode "$ver" "$integ" "$tmp")"
  dir="$PREFIX/context-mode-$ver"; mkdir -p "$dir"
  tar -xzf "$tgz" -C "$dir" --strip-components=1 --no-same-owner
  claude plugin marketplace add "$dir"
  claude plugin install context-mode@context-mode --scope user
  note "installed context-mode $ver. Disable: claude plugin disable context-mode@context-mode"
}

install_uupm() {
  local ver integ keep tmp tgz target
  ver="$(pin ui-ux-pro-max version)"; integ="$(pin ui-ux-pro-max integrity)"; keep="$(pin ui-ux-pro-max keepSkill)"
  if [ -n "$PROJECT" ]; then target="$PROJECT/.claude/skills"
  elif [ "$USERSCOPE" = 1 ]; then target="$HOME/.claude/skills"
  else die "ui-ux-pro-max: pass --project DIR (recommended, committed with the project) or --user"; fi
  [ -e "$target/$keep" ] && die "$target/$keep already exists; remove it first to reinstall"
  plan_or_go "ui-ux-pro-max-cli@$ver: run its bundled 'init --ai claude --offline' in a scratch dir, keep only .claude/skills/$keep, copy to $target/$keep"
  tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"; trap - RETURN' RETURN
  tgz="$(npm_fetch ui-ux-pro-max-cli "$ver" "$integ" "$tmp")"
  mkdir -p "$tmp/pkg" "$tmp/scratch"
  tar -xzf "$tgz" -C "$tmp/pkg" --strip-components=1 --no-same-owner
  (cd "$tmp/scratch" && node "$tmp/pkg/dist/index.js" init --ai claude --offline >/dev/null)
  [ -f "$tmp/scratch/.claude/skills/$keep/SKILL.md" ] || die "expected .claude/skills/$keep/SKILL.md was not produced; nothing installed"
  mkdir -p "$target"; cp -R "$tmp/scratch/.claude/skills/$keep" "$target/$keep"
  (cd "$target/$keep" && find . -type f -print0 | sort -z | xargs -0 sha256sum > ../"$keep".sha256)
  note "installed skill '$keep' into $target (manifest: $target/$keep.sha256). Extra bundled skills were discarded."
}

verify_only() {
  local t="$1" tmp
  tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"; trap - RETURN' RETURN
  case "$t" in
    ccusage)
      npm_fetch ccusage "$(pin ccusage version)" "$(pin ccusage integrity)" "$tmp" >/dev/null
      npm_fetch @ccusage/ccusage-linux-x64 "$(pin ccusage companions.0.version)" "$(pin ccusage companions.0.integrity)" "$tmp" >/dev/null ;;
    context-mode|ui-ux-pro-max)
      npm_fetch "$(pin "$t" package)" "$(pin "$t" version)" "$(pin "$t" integrity)" "$tmp" >/dev/null ;;
    rtk) die "rtk is built from a git tag; there is no tarball hash to verify (see docs/third-party-evaluation.md)" ;;
    *) die "unknown tool '$t'" ;;
  esac
  note "$t: integrity OK (downloaded to a temp dir and deleted; nothing installed)"
}

case "$TOOL" in
  list)
    python3 -I - "$PINS" <<'PY'
import json, sys
for name, t in json.load(open(sys.argv[1]))["tools"].items():
    print(f"{name:15} {t['status']:26} {t.get('version') or t.get('tag')}  {t['license']}")
PY
    ;;
  verify) verify_only "${VERIFY_TARGET:-}" ;;
  ccusage) install_ccusage ;;
  rtk) install_rtk ;;
  context-mode) install_context_mode ;;
  ui-ux-pro-max) install_uupm ;;
  frontend-design) note "frontend-design is an official plugin: install it at claude.ai/customize/plugins (Anthropic marketplace) or: claude plugin install frontend-design@claude-plugins-official" ;;
  *) sed -n '2,20p' "$0"; exit 2 ;;
esac
