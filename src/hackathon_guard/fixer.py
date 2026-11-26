"""Safe auto-fix helpers."""

from __future__ import annotations

import os
import shutil

from .model import Report


def apply_fixes(root: str, report: Report) -> list:
    """Apply safe fixes and return a list of actions taken."""
    actions = []
    # Remove BOM from text files flagged by encoding check.
    for f in report.warnings:
        if f.rule == "bom" and f.path:
            p = os.path.join(root, f.path)
            if os.path.exists(p):
                with open(p, "rb") as fh:
                    data = fh.read()
                if data.startswith(b"\xef\xbb\xbf"):
                    with open(p, "wb") as fh:
                        fh.write(data[3:])
                    actions.append("removed BOM: %s" % f.path)
    # Remove __pycache__ and junk names.
    for dirpath, dirnames, filenames in os.walk(root):
        for d in list(dirnames):
            if d in ("__pycache__", ".git", ".venv"):
                p = os.path.join(dirpath, d)
                shutil.rmtree(p, ignore_errors=True)
                actions.append("removed dir: %s" % os.path.relpath(p, root))
    return actions

