#!/bin/sh
# Optional PreToolUse(Bash) bridge to RTK (rtk-ai/rtk, OSS edition), double opt-in:
#   1. RTK must be installed with the approval-gated scripts/install-tools.sh rtk, and
#   2. the environment must set CEK_RTK=1.
# Otherwise this exits 0 with no output, which leaves the Bash command unchanged.
# RTK's hook prints a PreToolUse decision that rewrites the command (e.g. `git status`
# -> `rtk git status`); it honours deny/ask permission rules and makes no network calls.
[ "${CEK_RTK:-0}" = "1" ] || exit 0
command -v rtk >/dev/null 2>&1 || exit 0
RTK_TELEMETRY_DISABLED=1 exec rtk hook claude
