#!/usr/bin/env bash
set -euo pipefail

export PATH="$HOME/.local/bin:$PATH"
mkdir -p "$HOME/.local/bin"

npm config set prefix "$HOME/.local"
npm config set fetch-retries 5
npm config set fetch-retry-mintimeout 20000
npm config set fetch-retry-maxtimeout 120000
npm config set fetch-timeout 600000

install_agents() {
  npm install -g --no-fund --no-audit \
    @anthropic-ai/claude-code@2.1.337 \
    @openai/codex@0.174.0 \
    opencode-ai@1.19.6 \
    @earendil-works/pi-coding-agent@1.8.0
}

installed_agents=0
for attempt in 1 2 3; do
  if install_agents; then
    installed_agents=1
    break
  fi
  echo "agent install attempt ${attempt} failed; retrying in 5 seconds" >&2
  sleep 5
done
if [ "${installed_agents}" -ne 1 ]; then
  echo "unable to install agent CLIs after 3 attempts" >&2
  exit 1
fi

for rc in "$HOME/.bashrc" "$HOME/.profile"; do
  if [ -f "$rc" ] && ! grep -q '^# AGU Codespaces PATH$' "$rc"; then
    printf '\n# AGU Codespaces PATH\nexport PATH="%s:$PATH"\n' "$HOME/.local/bin" >> "$rc"
  fi
done

for command in claude codex opencode pi; do
  command -v "$command" >/dev/null 2>&1 || {
    echo "missing agent command after install: $command" >&2
    exit 1
  }
done

echo "AGU Codespace agents installed: claude, codex, opencode, pi"
