"""Lightweight configuration loader for Fange Python tools.

Reads optional key=value pairs from the first existing file among:
  1. $FANGE_CONFIG, if set
  2. ${XDG_CONFIG_HOME:-~/.config}/fange/config
  3. ${XDG_CONFIG_HOME:-~/.config}/fange/config/fange.conf
  4. ${XDG_CONFIG_HOME:-~/.config}/fange/fange.conf

Environment variables always take precedence over the config file.
"""

import os
from pathlib import Path


def _config_home() -> Path:
    xdg = os.environ.get("XDG_CONFIG_HOME")
    return Path(xdg).expanduser() if xdg else Path.home() / ".config"


def config_path() -> Path:
    """Return the config file to read.

    The canonical location is ${XDG_CONFIG_HOME:-~/.config}/fange/config
    (a file, despite the extensionless name). Common alternatives such as
    ~/.config/fange/config/fange.conf are also accepted so a config placed
    in a "config" directory is not silently ignored. When no candidate
    exists, the canonical path is returned for error messages.
    """
    explicit = os.environ.get("FANGE_CONFIG")
    if explicit:
        return Path(explicit).expanduser()
    home = _config_home()
    candidates = (
        home / "fange" / "config",
        home / "fange" / "config" / "fange.conf",
        home / "fange" / "fange.conf",
    )
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return candidates[0]


# Backwards-compatible alias for callers using the private name.
_config_path = config_path


def load_config() -> dict[str, str]:
    values: dict[str, str] = {}
    path = config_path()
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
