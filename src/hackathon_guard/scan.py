"""Scanner that orchestrates checks."""

from __future__ import annotations

import os
from collections import defaultdict

from .config import Config
from .checks.base import CheckContext
from .model import Finding, Report, Severity
from .registry import all_checks


def scan(root: str, config: Config, only: list = None) -> Report:
    """Run all (or selected) checks against a directory."""
    ctx = CheckContext(root, config)

    files = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in set(config.junk_names)]
        for fn in filenames:
            files.append(os.path.join(dirpath, fn))
    ctx.files = files
    ctx.rels = [os.path.relpath(f, root) for f in files]
    ctx.names = {os.path.basename(r): r for r in ctx.rels}
    ctx.total_bytes = sum(os.path.getsize(f) for f in files if os.path.exists(f))

    selected = [m for n, m in __import__("hackathon_guard.registry", fromlist=["CHECKS"]).CHECKS
                if only is None or n in only]
    findings: list = []
    for module in selected:
        findings.extend(module.run(ctx))

    ok = not any(f.severity == Severity.ERROR for f in findings)
    return Report(ok=ok, findings=findings, files=len(files), total_bytes=ctx.total_bytes)

