"""Hackathon Submission Guard.

Zero-dependency submission-package hygiene checker for hackathons and
competitions. Exposes a stable Python API plus a CLI.
"""

from .api import run, check
from .model import Finding, Report

__version__ = "0.1.0"

__all__ = [
    "run",
    "check",
    "Finding",
    "Report",
    "__version__",
]

