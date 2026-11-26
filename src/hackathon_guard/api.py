"""Public Python API."""

from __future__ import annotations

import os
from typing import Any, Dict, List, Optional

from .config import Config, load_preset
from .model import Finding, Report
from .scan import scan


def check(
    path: str,
    preset: Optional[str] = None,
    config: Optional[Config] = None,
    only: Optional[List[str]] = None,
    **overrides: Any,
) -> Report:
    """Scan a submission directory and return a Report.

    Args:
        path: Directory to scan.
        preset: Name of a bundled preset (e.g. "general").
        config: Optional explicit Config (takes precedence over preset).
        only: Optional list of check names to run.
        **overrides: Config field overrides (e.g. expect_rows=7000).
    """
    if config is None:
        config = load_preset(preset or "general")
    if overrides:
        config = config.merged_with(overrides)
    return scan(os.path.abspath(path), config, only=only)


def run(path: str, **kwargs: Any) -> Dict[str, Any]:
    """Backward-compatible convenience wrapper returning a dict."""
    return check(path, **kwargs).to_dict()


def fix(
    path: str,
    preset: Optional[str] = None,
    config: Optional[Config] = None,
    only: Optional[List[str]] = None,
    **overrides: Any,
) -> Report:
    """Scan and apply safe auto-fixes (remove caches, scaffolding, BOM)."""
    from .fixer import apply_fixes
    report = check(path, preset=preset, config=config, only=only, **overrides)
    if report.errors or report.warnings:
        apply_fixes(os.path.abspath(path), report)
    return check(path, preset=preset, config=config, only=only, **overrides)

