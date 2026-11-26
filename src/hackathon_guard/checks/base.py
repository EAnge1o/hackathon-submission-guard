"""Base classes for checks."""

from __future__ import annotations

import os
from typing import List

from ..config import Config
from ..model import Finding, Severity


class CheckContext:
    """Shared scan state passed to every check."""

    def __init__(self, root: str, config: Config):
        self.root = root
        self.config = config
        self.files: List[str] = []
        self.rels: List[str] = []
        self.names: dict = {}
        self.total_bytes = 0

    def rel(self, path: str) -> str:
        return os.path.relpath(path, self.root)

    def read_text(self, path: str) -> str:
        for enc in ("utf-8", "utf-8-sig", "gbk", "latin-1"):
            try:
                with open(path, encoding=enc, errors="replace") as f:
                    return f.read()
            except Exception:
                continue
        return ""


def err(rule: str, message: str, path: str = None, line: int = None, **details) -> Finding:
    return Finding(rule, Severity.ERROR, message, path, line, details)


def warn(rule: str, message: str, path: str = None, line: int = None, **details) -> Finding:
    return Finding(rule, Severity.WARNING, message, path, line, details)


def info(rule: str, message: str, path: str = None, **details) -> Finding:
    return Finding(rule, Severity.INFO, message, path, None, details)

