#!/bin/sh
# Claude Code status line (terminal only): model, effort, context use, prompt-cache hit ratio
# and Claude plan usage windows. Reads the status-line JSON on stdin; needs jq.
# Installed to ~/.claude/cek/statusline.sh by scripts/setup-local.sh --statusline.
command -v jq >/dev/null 2>&1 || { echo "cek: install jq for the status line"; exit 0; }
jq -r '
  def pct(x): if x == null then "–" else ((x | floor | tostring) + "%") end;
  [
    (.model.display_name // .model.id // "?") + (if .effort.level then " · " + .effort.level else "" end),
    "ctx " + pct(.context_window.used_percentage),
    (if .prompt_cache.hit_ratio != null then "cache " + pct(.prompt_cache.hit_ratio * 100) else empty end),
    (if .rate_limits.five_hour then "5h " + pct(.rate_limits.five_hour.used_percentage) else empty end),
    (if .rate_limits.seven_day then "7d " + pct(.rate_limits.seven_day.used_percentage) else empty end),
    (if .agent.name then "agent " + .agent.name else empty end)
  ] | join(" | ")
' 2>/dev/null || echo "cek status line: unreadable input"
