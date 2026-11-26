"""Encoding / newline / case-collision checks."""

from __future__ import annotations

import os
from collections import defaultdict

from .base import CheckContext, warn


def run(ctx: CheckContext) -> list:
    out = []
    for rel in ctx.rels:
        if not rel.lower().endswith((".py", ".md", ".txt", ".json", ".csv")):
            continue
        p = os.path.join(ctx.root, rel)
        with open(p, "rb") as f:
            head = f.read(4)
        if head.startswith(b"\xef\xbb\xbf"):
            out.append(warn("bom", "UTF-8 BOM 残留: %s" % rel, path=rel))
        with open(p, "rb") as f:
            data = f.read()
        if b"\r\n" in data:
            out.append(warn("crlf", "CRLF 换行（建议统一 LF）: %s" % rel, path=rel))

    lower_names = defaultdict(list)
    for r in ctx.rels:
        lower_names[r.lower()].append(r)
    for low, paths in lower_names.items():
        if len(set(paths)) > 1:
            out.append(warn("case-collision", "大小写近似冲突: %s" % " / ".join(paths)))
    return out

