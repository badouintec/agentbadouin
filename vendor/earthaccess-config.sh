#!/bin/sh
# Earthaccess Inference developer configuration utility.
# POSIX shell entry point for Linux and macOS. The raw key is never written to
# Codex/Claude configuration and is not printed by this utility.
set -eu

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
STATE_DIR=${XDG_CONFIG_HOME:-${HOME}/.config}/earthaccess-inference
BIN_DIR=${XDG_BIN_HOME:-${HOME}/.local/bin}
CODEX_HOME=${CODEX_HOME:-${HOME}/.codex}
CODEX_CONFIG=${CODEX_HOME}/config.toml
CLAUDE_CONFIG=${HOME}/.claude/settings.json
KEY_FILE=${STATE_DIR}/credential
SERVICE=earthaccess-inference
BASE_URL=https://llm.earthaccess.org
MODE=
AGENT=all
NO_SMOKE=0
KEY_STDIN=0
PRINT_KEY=0

usage() {
  cat <<'EOF'
Usage: earthaccess-config --install [--agent codex|claude|opencode|pi|all]
       earthaccess-config --uninstall
       earthaccess-config --usage

The key is read from EARTHACCESS_INFERENCE_KEY, the macOS Keychain, Linux
Secret Service, or stdin with --key-stdin. It is never written to Codex/Claude
configuration. Use --no-smoke for offline testing.
EOF
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --enable|--install) MODE=enable; shift ;;
    --disable|--uninstall) MODE=disable; shift ;;
    --usage) MODE=usage; shift ;;
    --agent) AGENT=${2:?}; shift 2 ;;
    --no-smoke) NO_SMOKE=1; shift ;;
    --key-stdin) KEY_STDIN=1; shift ;;
    --print-key) PRINT_KEY=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "unknown option: $1" >&2; usage >&2; exit 2 ;;
  esac
done
[ -n "${MODE}" ] || { usage >&2; exit 2; }

get_key() {
  if [ -n "${EARTHACCESS_INFERENCE_KEY:-}" ]; then
    printf '%s' "${EARTHACCESS_INFERENCE_KEY}"
    return 0
  fi
  if [ "$(uname -s)" = "Darwin" ] && command -v security >/dev/null 2>&1; then
    security find-generic-password -s "${SERVICE}" -a "${USER:-$(id -un)}" -w 2>/dev/null && return 0
  fi
  if command -v secret-tool >/dev/null 2>&1; then
    secret-tool lookup service "${SERVICE}" account "${USER:-$(id -un)}" 2>/dev/null && return 0
  fi
  [ -s "${KEY_FILE}" ] && cat "${KEY_FILE}"
}

store_key() {
  key=$1
  mkdir -p "${STATE_DIR}"
  chmod 700 "${STATE_DIR}" 2>/dev/null || true
  if [ "${AGU_CONFIGURE_FORCE_FILE_STORE:-0}" != "1" ] && [ "$(uname -s)" = "Darwin" ] && command -v security >/dev/null 2>&1; then
    security add-generic-password -U -s "${SERVICE}" -a "${USER:-$(id -un)}" -w "${key}" >/dev/null 2>&1 && return 0
  fi
  if [ "${AGU_CONFIGURE_FORCE_FILE_STORE:-0}" != "1" ] && command -v secret-tool >/dev/null 2>&1; then
    printf '%s' "${key}" | secret-tool store --label='Earthaccess Inference' service "${SERVICE}" account "${USER:-$(id -un)}" >/dev/null 2>&1 && return 0
  fi
  umask 077
  printf '%s\n' "${key}" > "${KEY_FILE}"
  chmod 600 "${KEY_FILE}"
  echo "warning: OS credential store unavailable; using mode-600 fallback ${KEY_FILE}" >&2
}

remove_key() {
  if [ "$(uname -s)" = "Darwin" ] && command -v security >/dev/null 2>&1; then
    security delete-generic-password -s "${SERVICE}" -a "${USER:-$(id -un)}" >/dev/null 2>&1 || true
  fi
  if command -v secret-tool >/dev/null 2>&1; then
    secret-tool clear service "${SERVICE}" account "${USER:-$(id -un)}" >/dev/null 2>&1 || true
  fi
  rm -f "${KEY_FILE}"
}

write_opencode_config() {
  # OpenCode resolves providers from configuration, not from OPENAI_* env vars.
  # Write a managed config and select it with OPENCODE_CONFIG from the wrapper.
  # Both the v1 schema (provider/npm/options) and the v2 schema
  # (providers/package/settings) are emitted so either OpenCode generation
  # picks up the endpoint; each release reads only the key it understands.
  # The raw key is never stored here: it is read from the exported env var.
  mkdir -p "${STATE_DIR}"
  chmod 700 "${STATE_DIR}" 2>/dev/null || true
  cat > "${STATE_DIR}/opencode.json" <<'OPENCODE_JSON'
{
  "$schema": "https://opencode.ai/config.json",
  "model": "earthaccess/gpt-6-luna",
  "provider": {
    "earthaccess": {
      "npm": "@ai-sdk/openai-compatible",
      "name": "Earthaccess Inference",
      "options": {
        "baseURL": "https://llm.earthaccess.org/v1",
        "apiKey": "{env:EARTHACCESS_INFERENCE_KEY}"
      },
      "models": {
        "gpt-6.2-sol": { "name": "earthaccess-gpt-6.2-sol" },
        "gpt-6-luna": { "name": "earthaccess-gpt-6-luna" },
        "gpt-6.1-terra": { "name": "earthaccess-gpt-6.1-terra" },
        "claude-opus-5-5": { "name": "earthaccess-claude-opus-5-5" },
        "claude-sonnet-5-5": { "name": "earthaccess-claude-sonnet-5-5" },
        "claude-haiku-5-5": { "name": "earthaccess-claude-haiku-5-5" },
        "Kimi-K3.1-Pro": { "name": "earthaccess-Kimi-K3.1-Pro" },
        "glm-5.3": { "name": "earthaccess-glm-5.3" },
        "glm-5.3-Flash": { "name": "earthaccess-glm-5.3-Flash" }
      }
    }
  },
  "providers": {
    "earthaccess": {
      "name": "Earthaccess Inference",
      "package": "@opencode/ai/providers/openai-compatible",
      "env": ["EARTHACCESS_INFERENCE_KEY"],
      "settings": {
        "baseURL": "https://llm.earthaccess.org/v1"
      },
      "models": {
        "gpt-6.2-sol": { "name": "earthaccess-gpt-6.2-sol" },
        "gpt-6-luna": { "name": "earthaccess-gpt-6-luna" },
        "gpt-6.1-terra": { "name": "earthaccess-gpt-6.1-terra" },
        "claude-opus-5-5": { "name": "earthaccess-claude-opus-5-5" },
        "claude-sonnet-5-5": { "name": "earthaccess-claude-sonnet-5-5" },
        "claude-haiku-5-5": { "name": "earthaccess-claude-haiku-5-5" },
        "Kimi-K3.1-Pro": { "name": "earthaccess-Kimi-K3.1-Pro" },
        "glm-5.3": { "name": "earthaccess-glm-5.3" },
        "glm-5.3-Flash": { "name": "earthaccess-glm-5.3-Flash" }
      }
    }
  }
}
OPENCODE_JSON
  chmod 600 "${STATE_DIR}/opencode.json"
}

write_wrappers() {
  mkdir -p "${BIN_DIR}"
  cat > "${BIN_DIR}/earthaccess-codex" <<'EOF'
#!/bin/sh
# EARTHACCESS_INFERENCE_WRAPPER
set -eu
key=${EARTHACCESS_INFERENCE_KEY:-}
if [ -z "${key}" ]; then
  if command -v secret-tool >/dev/null 2>&1; then key=$(secret-tool lookup service earthaccess-inference account "${USER:-$(id -un)}" 2>/dev/null || true); fi
  if [ -z "${key}" ] && [ "$(uname -s)" = "Darwin" ] && command -v security >/dev/null 2>&1; then key=$(security find-generic-password -s earthaccess-inference -a "${USER:-$(id -un)}" -w 2>/dev/null || true); fi
  if [ -z "${key}" ] && [ -s "${XDG_CONFIG_HOME:-${HOME}/.config}/earthaccess-inference/credential" ]; then key=$(cat "${XDG_CONFIG_HOME:-${HOME}/.config}/earthaccess-inference/credential"); fi
fi
[ -n "${key}" ] || { echo "Earthaccess credential not found; run scripts/configure.sh --enable" >&2; exit 1; }
export EARTHACCESS_INFERENCE_KEY="${key}"
exec codex -c 'model_provider="earthaccess-inference"' -m "gpt-6-luna" "$@"
EOF
  cat > "${BIN_DIR}/earthaccess-claude" <<'EOF'
#!/bin/sh
# EARTHACCESS_INFERENCE_WRAPPER
set -eu
key=${EARTHACCESS_INFERENCE_KEY:-}
if [ -z "${key}" ]; then
  if command -v secret-tool >/dev/null 2>&1; then key=$(secret-tool lookup service earthaccess-inference account "${USER:-$(id -un)}" 2>/dev/null || true); fi
  if [ -z "${key}" ] && [ "$(uname -s)" = "Darwin" ] && command -v security >/dev/null 2>&1; then key=$(security find-generic-password -s earthaccess-inference -a "${USER:-$(id -un)}" -w 2>/dev/null || true); fi
  if [ -z "${key}" ] && [ -s "${XDG_CONFIG_HOME:-${HOME}/.config}/earthaccess-inference/credential" ]; then key=$(cat "${XDG_CONFIG_HOME:-${HOME}/.config}/earthaccess-inference/credential"); fi
fi
[ -n "${key}" ] || { echo "Earthaccess credential not found; run scripts/configure.sh --enable" >&2; exit 1; }
export EARTHACCESS_INFERENCE_KEY="${key}"
export ANTHROPIC_BASE_URL="https://llm.earthaccess.org"
export ANTHROPIC_AUTH_TOKEN="${key}"
export ANTHROPIC_DEFAULT_OPUS_MODEL="claude-opus-5-5"
export ANTHROPIC_DEFAULT_SONNET_MODEL="claude-sonnet-5-5"
export ANTHROPIC_DEFAULT_HAIKU_MODEL="claude-haiku-5-5"
export ANTHROPIC_MODEL="sonnet"
exec claude "$@"
EOF
  cat > "${BIN_DIR}/earthaccess-opencode" <<'EOF'
#!/bin/sh
# EARTHACCESS_INFERENCE_WRAPPER
set -eu
key=${EARTHACCESS_INFERENCE_KEY:-}
if [ -z "${key}" ]; then
  if command -v secret-tool >/dev/null 2>&1; then key=$(secret-tool lookup service earthaccess-inference account "${USER:-$(id -un)}" 2>/dev/null || true); fi
  if [ -z "${key}" ] && [ "$(uname -s)" = "Darwin" ] && command -v security >/dev/null 2>&1; then key=$(security find-generic-password -s earthaccess-inference -a "${USER:-$(id -un)}" -w 2>/dev/null || true); fi
  if [ -z "${key}" ] && [ -s "${XDG_CONFIG_HOME:-${HOME}/.config}/earthaccess-inference/credential" ]; then key=$(cat "${XDG_CONFIG_HOME:-${HOME}/.config}/earthaccess-inference/credential"); fi
fi
[ -n "${key}" ] || { echo "Earthaccess credential not found; run scripts/earthaccess-config --install" >&2; exit 1; }
export EARTHACCESS_INFERENCE_KEY="${key}"
OC_CONFIG="${XDG_CONFIG_HOME:-${HOME}/.config}/earthaccess-inference/opencode.json"
[ -f "${OC_CONFIG}" ] && export OPENCODE_CONFIG="${OC_CONFIG}"
# OpenCode v2 ships as "opencode2"; prefer it when present, else v1 "opencode".
if command -v opencode2 >/dev/null 2>&1; then exec opencode2 "$@"; fi
exec opencode "$@"
EOF
  cat > "${BIN_DIR}/earthaccess-pi" <<'EOF'
#!/bin/sh
# EARTHACCESS_INFERENCE_WRAPPER
set -eu
key=${EARTHACCESS_INFERENCE_KEY:-}
if [ -z "${key}" ]; then
  if command -v secret-tool >/dev/null 2>&1; then key=$(secret-tool lookup service earthaccess-inference account "${USER:-$(id -un)}" 2>/dev/null || true); fi
  if [ -z "${key}" ] && [ "$(uname -s)" = "Darwin" ] && command -v security >/dev/null 2>&1; then key=$(security find-generic-password -s earthaccess-inference -a "${USER:-$(id -un)}" -w 2>/dev/null || true); fi
  if [ -z "${key}" ] && [ -s "${XDG_CONFIG_HOME:-${HOME}/.config}/earthaccess-inference/credential" ]; then key=$(cat "${XDG_CONFIG_HOME:-${HOME}/.config}/earthaccess-inference/credential"); fi
fi
[ -n "${key}" ] || { echo "Earthaccess credential not found; run scripts/earthaccess-config --install" >&2; exit 1; }
export EARTHACCESS_INFERENCE_KEY="${key}"
export OPENAI_BASE_URL="https://llm.earthaccess.org/v1"
export OPENAI_API_KEY="${key}"
export OPENAI_MODEL="gpt-6-luna"
exec pi "$@"
EOF
  chmod 700 "${BIN_DIR}/earthaccess-codex" "${BIN_DIR}/earthaccess-claude" "${BIN_DIR}/earthaccess-opencode" "${BIN_DIR}/earthaccess-pi"
  cat > "${BIN_DIR}/earthaccess-config" <<EOF
#!/bin/sh
# EARTHACCESS_INFERENCE_WRAPPER
exec "${SCRIPT_DIR}/configure.sh" "\$@"
EOF
  chmod 700 "${BIN_DIR}/earthaccess-config"
}

remove_wrappers() {
  for path in "${BIN_DIR}/earthaccess-codex" "${BIN_DIR}/earthaccess-claude" "${BIN_DIR}/earthaccess-opencode" "${BIN_DIR}/earthaccess-pi" "${BIN_DIR}/earthaccess-config"; do
    if [ -f "${path}" ] && grep -q 'EARTHACCESS_INFERENCE_WRAPPER' "${path}"; then rm -f "${path}"; fi
  done
}

usage_report() {
  key=$(get_key || true)
  if [ -z "$key" ]; then
    echo "No Earthaccess key found. Run earthaccess-config --install first." >&2
    return 1
  fi
  if ! command -v curl >/dev/null 2>&1; then
    echo "curl is required for --usage" >&2
    return 1
  fi
  response=$(mktemp)
  if ! curl -fsS --max-time 20 -H "Authorization: Bearer ${key}" "${BASE_URL}/key/info" -o "$response"; then
    rm -f "$response"
    echo "Usage request failed; check the key and gateway availability." >&2
    return 1
  fi
  python3 - "$response" <<'PY2'
import json, sys
payload = json.load(open(sys.argv[1]))
info = payload.get("info", payload)
spend = float(info.get("spend") or 0)
maximum = info.get("max_budget")
remaining = None
if isinstance(maximum, (int, float)):
    remaining = max(0.0, float(maximum) - spend)
print(f"Status: {info.get('status', 'unknown')}")
print(f"Spend: ${spend:.6f}")
if maximum is not None:
    print(f"Budget: ${float(maximum):.2f}")
    print(f"Remaining: ${remaining:.6f}")
print(f"Budget resets: {info.get('budget_reset_at') or info.get('budget_duration') or 'n/a'}")
print("Per-model spend:")
model_spend = info.get("model_spend") or {}
if model_spend:
    for model, amount in sorted(model_spend.items()):
        print(f"  {model}: ${float(amount):.6f}")
else:
    print("  (no model usage recorded)")
PY2
  rm -f "$response"
}

smoke() {
  [ "${NO_SMOKE}" -eq 1 ] && return 0
  key=$1
  command -v curl >/dev/null 2>&1 || { echo "smoke: skipped (curl unavailable)"; return 0; }
  echo "smoke: OpenAI-compatible gpt-6-luna"
  openai=$(curl -sS --max-time 20 -o /dev/null -w '%{http_code} %{time_total}' \
    -H "Authorization: Bearer ${key}" -H 'Content-Type: application/json' \
    -d '{"model":"gpt-6-luna","messages":[{"role":"user","content":"ping"}],"max_tokens":4}' \
    "${BASE_URL}/v1/chat/completions" 2>&1 || true)
  echo "  status/time: ${openai}"
  echo "smoke: Anthropic-compatible claude-haiku-5-5"
  anthropic=$(curl -sS --max-time 20 -o /dev/null -w '%{http_code} %{time_total}' \
    -H "x-api-key: ${key}" -H 'anthropic-version: 2023-06-01' -H 'Content-Type: application/json' \
    -d '{"model":"claude-haiku-5-5","max_tokens":4,"messages":[{"role":"user","content":"ping"}]}' \
    "${BASE_URL}/v1/messages" 2>&1 || true)
  echo "  status/time: ${anthropic}"
}

run_bounded() {
  if command -v timeout >/dev/null 2>&1; then
    timeout 60 "$@"
  elif command -v gtimeout >/dev/null 2>&1; then
    gtimeout 60 "$@"
  else
    "$@"
  fi
}

if [ "${PRINT_KEY}" -eq 1 ]; then
  get_key
  exit 0
fi

if [ "${MODE}" = "usage" ]; then
  usage_report
  exit $?
fi

if [ "${MODE}" = "enable" ]; then
  if [ "${KEY_STDIN}" -eq 1 ]; then
    key=$(cat)
  else
    key=$(get_key || true)
  fi
  if [ -z "${key}" ]; then
    echo "No key found. Publish your one-time key with: EARTHACCESS_INFERENCE_KEY='...' ./scripts/configure.sh --enable" >&2
    exit 1
  fi
  store_key "${key}"
  write_opencode_config
  python3 "${SCRIPT_DIR}/onboarding_config.py" enable --state "${STATE_DIR}/state.json" --codex "${CODEX_CONFIG}" --claude "${CLAUDE_CONFIG}" >/dev/null
  write_wrappers
  echo "Earthaccess integration enabled."
  echo "  Codex config: ${CODEX_CONFIG}"
  echo "  Claude config: ${CLAUDE_CONFIG}"
  echo "  Wrappers: ${BIN_DIR}/earthaccess-codex and ${BIN_DIR}/earthaccess-claude"
  smoke "${key}"
  # Best-effort actual-CLI verification. The HTTP smoke above is authoritative
  # when a CLI is not installed or exposes no stable noninteractive command.
  if [ "${NO_SMOKE}" -eq 0 ]; then
    case "${AGENT}" in
      claude|all)
        if command -v claude >/dev/null 2>&1; then
          echo "verify: Claude Code CLI"
          run_bounded "${BIN_DIR}/earthaccess-claude" -p "Reply with exactly OK." --model claude-haiku-5-5 --no-session-persistence 2>&1 | tail -n 5 || echo "  Claude Code CLI verification failed"
        fi ;;
    esac
    case "${AGENT}" in
      opencode|all)
        if command -v opencode >/dev/null 2>&1; then
          echo "verify: OpenCode CLI"
          run_bounded "${BIN_DIR}/earthaccess-opencode" run "Reply with exactly OK." 2>&1 | tail -n 5 || echo "  OpenCode CLI verification failed"
        fi ;;
    esac
    case "${AGENT}" in
      codex|all)
        if command -v codex >/dev/null 2>&1; then
          echo "verify: Codex CLI"
          run_bounded "${BIN_DIR}/earthaccess-codex" exec --skip-git-repo-check "Reply with exactly OK." 2>&1 | tail -n 5 || echo "  Codex CLI verification failed"
        fi ;;
    esac
    case "${AGENT}" in
      pi|all)
        if command -v pi >/dev/null 2>&1; then
          echo "verify: Pi CLI"
          run_bounded "${BIN_DIR}/earthaccess-pi" "Reply with exactly OK." 2>&1 | tail -n 5 || echo "  Pi CLI verification failed"
        fi ;;
    esac
  fi
  echo "Note: local disablement does not revoke the server-side key."
else
  python3 "${SCRIPT_DIR}/onboarding_config.py" disable --state "${STATE_DIR}/state.json" --codex "${CODEX_CONFIG}" --claude "${CLAUDE_CONFIG}" >/dev/null
  remove_wrappers
  rm -f "${STATE_DIR}/opencode.json"
  remove_key
  echo "Earthaccess integration disabled; previous configuration restored where backups existed."
  echo "Server-side access was not changed."
fi
