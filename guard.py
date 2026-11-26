"""Zero-install launcher.

Run directly from the repository root without installing anything:

    python guard.py /path/to/submission --json
"""

import os
import sys

_ROOT = os.path.dirname(os.path.abspath(__file__))
_SRC = os.path.join(_ROOT, "src")
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)

from hackathon_guard.cli import main  # noqa: E402


if __name__ == "__main__":
    sys.exit(main())
