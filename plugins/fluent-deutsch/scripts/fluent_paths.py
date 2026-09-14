"""Codex paths: FLUENT_DATA_DIR override, otherwise ~/Documents/Deutsch/data.
Scripts and resources resolve relative to this installed package, independent of CWD.
"""
from __future__ import annotations

import os
import sys
from functools import lru_cache
from pathlib import Path


def force_utf8_io() -> None:
    """Make stdout/stderr UTF-8 so emoji/CJK output doesn't crash on Windows.

    Windows consoles default to a legacy code page (cp1252/gbk); printing the
    emoji in the hook summaries raises UnicodeEncodeError there. No-op on
    platforms whose streams are already UTF-8 or predate ``reconfigure``.
    Call once at the top of any hook that prints.
    """
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass


@lru_cache(maxsize=1)
def data_dir() -> Path:
    """Keep this learner separate from other projects, Claude and plugin caches."""
    env = os.environ.get("FLUENT_DATA_DIR")
    return Path(env).expanduser().resolve() if env else (Path.home() / "Documents" / "Deutsch" / "data").resolve()


def ensure_data_dir() -> Path:
    """Resolve the data directory and create it if missing. Call before writing."""
    d = data_dir()
    d.mkdir(parents=True, exist_ok=True)
    return d


@lru_cache(maxsize=1)
def plugin_root() -> Path:
    return Path(__file__).resolve().parents[1]


@lru_cache(maxsize=1)
def backups_dir() -> Path:
    """Keep backups with the selected learner database."""
    return data_dir() / ".backups"


def ensure_backups_dir() -> Path:
    """Resolve the backups directory and create it if missing."""
    b = backups_dir()
    b.mkdir(parents=True, exist_ok=True)
    return b
