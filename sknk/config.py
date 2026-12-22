"""Local credential and defaults store for `sknk` (`~/.config/sknk/config.json`)."""

from __future__ import annotations

import contextlib
import json
import os
import tempfile
import warnings
from pathlib import Path
from typing import Any

DEFAULT_BASE_URL = "https://sknk.ai"


def config_path() -> Path:
    override = os.environ.get("SKNK_CONFIG_PATH", "").strip()
    if override:
        return Path(override).expanduser()
    xdg = os.environ.get("XDG_CONFIG_HOME", "").strip()
    base = Path(xdg).expanduser() if xdg else Path.home() / ".config"
    return base / "sknk" / "config.json"


def _read_config_file(path: Path) -> dict[str, str] | None:
    """The saved settings, or None if the file can't be read or isn't a JSON object."""
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(raw, dict):
        return None
    return {str(k): str(v) for k, v in raw.items() if v is not None}


def load_config() -> dict[str, str]:
    path = config_path()
    if not path.exists():
        return {}
    data = _read_config_file(path)
    if data is None:
        warnings.warn(
            f"Ignoring unreadable sknk config at {path}; fix it, or run `sknk login` to replace it.",
            RuntimeWarning,
            stacklevel=2,
        )
        return {}
    return data


def _write_private(path: Path, text: str) -> None:
    """Write `text` to `path` atomically, readable by the owner only from the first byte.

    The temp file comes from mkstemp, which creates it with mode 0600, so the key
    is never on disk with umask permissions, and a crash mid-write can't leave a
    truncated config behind.
    """
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(text)
        os.replace(tmp, path)
    except BaseException:
        with contextlib.suppress(OSError):
            os.unlink(tmp)
        raise
    with contextlib.suppress(OSError):
        os.chmod(path, 0o600)


def save_config(
    *,
    base_url: str | None = None,
    api_key: str | None = None,
    session: str | None = None,
    swarm_id: str | None = None,
    agent_id: str | None = None,
    agent_role: str | None = None,
    default_tree: str | None = None,
) -> Path:
    path = config_path()
    data: dict[str, str] = {}
    if path.exists():
        existing = _read_config_file(path)
        if existing is None:
            # Don't silently replace a file we can't read: keep it for the user.
            backup = path.with_name(path.name + ".corrupt")
            os.replace(path, backup)
            warnings.warn(
                f"sknk config at {path} was unreadable; moved it to {backup}", RuntimeWarning, stacklevel=2
            )
        else:
            data = existing
    updates: dict[str, str | None] = {
        "base_url": base_url,
        "api_key": api_key,
        "session": session,
        "swarm_id": swarm_id,
        "agent_id": agent_id,
        "agent_role": agent_role,
        "default_tree": default_tree,
    }
    for key, value in updates.items():
        if value is not None:
            cleaned = value.strip()
            if cleaned:
                data[key] = cleaned
            else:
                data.pop(key, None)

    _write_private(path, json.dumps(data, indent=2) + "\n")
    return path


def clear_config() -> bool:
    path = config_path()
    if path.exists():
        path.unlink()
        return True
    return False


def resolve_settings(
    *,
    base_url: str = "",
    api_key: str = "",
    session: str = "",
    swarm_id: str = "",
    agent_id: str = "",
    agent_role: str = "",
) -> dict[str, str]:
    """Resolve settings with priority: explicit arg > env var > ~/.config/sknk/config.json > default."""
    saved = load_config()

    def _pick(explicit: str, env_names: tuple[str, ...], cfg_key: str, default: str = "") -> str:
        if explicit and explicit.strip():
            return explicit.strip()
        for ename in env_names:
            val = os.environ.get(ename, "").strip()
            if val:
                return val
        if saved.get(cfg_key):
            return saved[cfg_key].strip()
        return default

    return {
        "base_url": _pick(base_url, ("SKUNKWORKS_URL", "SKNK_URL"), "base_url", DEFAULT_BASE_URL).rstrip("/"),
        "api_key": _pick(api_key, ("SKUNKWORKS_API_KEY", "SKNK_API_KEY"), "api_key", ""),
        "session": _pick(session, ("SKUNKWORKS_SESSION", "SKNK_SESSION"), "session", ""),
        "swarm_id": _pick(swarm_id, ("SKUNKWORKS_SWARM_ID", "SKNK_SWARM_ID"), "swarm_id", ""),
        "agent_id": _pick(agent_id, ("SKUNKWORKS_AGENT_ID", "SKNK_AGENT_ID"), "agent_id", ""),
        "agent_role": _pick(agent_role, ("SKUNKWORKS_AGENT_ROLE", "SKNK_AGENT_ROLE"), "agent_role", ""),
    }


def redact_secret(secret: str) -> str:
    s = (secret or "").strip()
    if not s:
        return ""
    if len(s) < 24:  # too short to show 14 characters without revealing most of it
        return "***"
    return f"{s[:10]}…{s[-4:]}"


def inspect_config_summary() -> dict[str, Any]:
    resolved = resolve_settings()
    return {
        "config_path": str(config_path()),
        "config_exists": config_path().exists(),
        "base_url": resolved["base_url"],
        "api_key_preview": redact_secret(resolved["api_key"]),
        "session_configured": bool(resolved["session"]),
        "swarm_id": resolved["swarm_id"],
        "agent_id": resolved["agent_id"],
        "agent_role": resolved["agent_role"],
    }
