#!/usr/bin/env bash
set -euo pipefail

cat <<'EOF'
AGU 2026 Earthaccess Codespace

Run:

  ./start

Then choose Claude Code, Codex, OpenCode, or Pi. The launcher will open the
enrollment page, configure your agent, verify inference, and start the agent.

The inference key is stored only in this Codespace's user home. It is never
written into the repository. Use the local workflow instead if you need large
local NASA datasets.
EOF
