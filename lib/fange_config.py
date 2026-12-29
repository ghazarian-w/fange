"""Lightweight configuration loader for Fange Python tools.

Reads optional key=value pairs from:
  1. $FANGE_CONFIG, if set
  2. ${XDG_CONFIG_HOME:-~/.config}/fange/config

Environment variables always take precedence over the config file.
"""

import os
from pathlib import Path


def _config_path() -> Path:
    explicit = os.environ.get("FANGE_CONFIG")
    if explicit:
        return Path(explicit).expanduser()
    xdg = os.environ.get("XDG_CONFIG_HOME")
    base = Path(xdg).expanduser() if xdg else Path.home() / ".config"
    return base / "fange" / "config"


def load_config() -> dict[str, str]:
    values: dict[str, str] = {}
    path = _config_path()
    if path.is_file():
        for raw_line in path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            key = key.strip()
            val = val.strip()
            if len(val) >= 2 and val[0] == val[-1] and val[0] in ('"', "'"):
                val = val[1:-1]
            values[key] = os.path.expandvars(val)
    return values


def get_config(key: str, default: str | None = None) -> str | None:
    if key in os.environ and os.environ[key] != "":
        return os.environ[key]
    return load_config().get(key, default)


def get_config_list(key: str) -> tuple[str, ...]:
    raw = get_config(key, "") or ""
    return tuple(item for item in raw.split(":") if item)
