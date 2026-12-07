#!/usr/bin/env python3
"""Small POSIX-side helper for the Earthaccess developer configuration utility.

This module only edits non-secret configuration. The raw key is never passed to
it or written into Codex/Claude configuration.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path

MARK_BEGIN = "# BEGIN EARTHACCESS INFERENCE"
MARK_END = "# END EARTHACCESS INFERENCE"
CODEX_BLOCK = """{begin}
model = "gpt-6-luna"
model_provider = "earthaccess-inference"

[model_providers.earthaccess-inference]
name = "Earthaccess Inference"
base_url = "https://llm.earthaccess.org/v1"
env_key = "EARTHACCESS_INFERENCE_KEY"
wire_api = "responses"
{end}
""".format(begin=MARK_BEGIN, end=MARK_END)
CLAUDE_ENV = {
    "ANTHROPIC_BASE_URL": "https://llm.earthaccess.org",
    "ANTHROPIC_DEFAULT_OPUS_MODEL": "claude-opus-5-5",
    "ANTHROPIC_DEFAULT_SONNET_MODEL": "claude-sonnet-5-5",
    "ANTHROPIC_DEFAULT_HAIKU_MODEL": "claude-haiku-5-5",
    "ANTHROPIC_MODEL": "sonnet",
}


def _backup(path: Path, backup_dir: Path) -> str | None:
    if not path.exists():
        return None
    backup_dir.mkdir(parents=True, exist_ok=True)
    target = backup_dir / f"{path.name}.{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}.bak"
    shutil.copy2(path, target)
    return str(target)


def _strip_block(text: str) -> str:
    return re.sub(rf"(?ms)^{re.escape(MARK_BEGIN)}.*?^{re.escape(MARK_END)}\n?", "", text).lstrip("\n")


def enable(state_path: Path, codex_path: Path, claude_path: Path) -> dict:
    state = {}
    if state_path.exists():
        state = json.loads(state_path.read_text(encoding="utf-8"))
    if not state.get("enabled"):
        state = {
            "enabled": True,
            "codex": {"path": str(codex_path), "backup": _backup(codex_path, state_path.parent / "backups")},
            "claude": {"path": str(claude_path), "backup": _backup(claude_path, state_path.parent / "backups")},
        }
    codex_path.parent.mkdir(parents=True, exist_ok=True)
    original = codex_path.read_text(encoding="utf-8") if codex_path.exists() else ""
    codex_path.write_text(CODEX_BLOCK + "\n" + _strip_block(original), encoding="utf-8")
    claude_path.parent.mkdir(parents=True, exist_ok=True)
    settings = {}
    if claude_path.exists():
        try:
            settings = json.loads(claude_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            settings = {}
    settings.pop("apiKeyHelper", None)
    env = settings.get("env")
    if not isinstance(env, dict):
        env = {}
    for key in list(env):
        if key.startswith("ANTHROPIC_") or key == "CLAUDE_CODE_USE_BEDROCK":
            env.pop(key, None)
    env.update(CLAUDE_ENV)
    settings["env"] = env
    claude_path.write_text(json.dumps(settings, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    state["enabled"] = True
    state_path.parent.mkdir(parents=True, exist_ok=True)
    state_path.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return {"enabled": True, "codex": str(codex_path), "claude": str(claude_path)}


def disable(state_path: Path) -> dict:
    if not state_path.exists():
        return {"enabled": False, "restored": []}
    state = json.loads(state_path.read_text(encoding="utf-8"))
    restored = []
    for name in ("codex", "claude"):
        item = state.get(name, {})
        path = Path(item.get("path", ""))
        backup = item.get("backup")
        if backup:
            shutil.copy2(backup, path)
            restored.append(str(path))
        elif path.exists():
            path.unlink()
            restored.append(str(path))
    state["enabled"] = False
    state_path.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return {"enabled": False, "restored": restored}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["enable", "disable"])
    parser.add_argument("--state", required=True)
    parser.add_argument("--codex", required=True)
    parser.add_argument("--claude", required=True)
    args = parser.parse_args()
    if args.action == "enable":
        print(json.dumps(enable(Path(args.state), Path(args.codex), Path(args.claude))))
    else:
        print(json.dumps(disable(Path(args.state))))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
