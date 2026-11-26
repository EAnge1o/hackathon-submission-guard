"""Check registry."""

from __future__ import annotations

from .checks import (
    encoding,
    paths,
    placeholders,
    repro,
    results,
    size,
    structure,
    zip_consistency,
)

# Ordered list of (name, module).
CHECKS = [
    ("structure", structure),
    ("paths", paths),
    ("placeholders", placeholders),
    ("results", results),
    ("repro", repro),
    ("encoding", encoding),
    ("size", size),
    ("zip_consistency", zip_consistency),
]


def all_checks():
    return [m for _, m in CHECKS]


def names():
    return [n for n, _ in CHECKS]

