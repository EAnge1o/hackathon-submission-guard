"""README reproducibility and scoring-redline checks."""

from __future__ import annotations

import os
import re

from .base import CheckContext, err, warn


GPU_ONLY = re.compile(r"(cuda|gpu)[\s:]+(only|required|must)", re.I)
HARDCODE_TIMEOUT = re.compile(r"timeout\s*=\s*\d{3,}")


def run(ctx: CheckContext) -> list:
    out = []
    readme = os.path.join(ctx.root, "README.md")
    if os.path.exists(readme):
        txt = ctx.read_text(readme).lower()
        for kw in ctx.config.readme_required_keywords:
            if kw not in txt:
                out.append(err("readme", "README 未提到 %s" % kw))
        found = False
        for script in ctx.config.entry_scripts:
            if script in txt:
                found = True
                break
        if not found and ctx.config.entry_scripts:
            out.append(warn("readme-entry",
                            "README 未发现入口脚本（%s）" % " / ".join(ctx.config.entry_scripts)))

    for rel in ctx.rels:
        if not rel.lower().endswith((".py", ".md", ".txt")):
            continue
        txt = ctx.read_text(os.path.join(ctx.root, rel))
        if GPU_ONLY.search(txt):
            out.append(err("gpu-only", "疑似 GPU-only 红线在 %s" % rel, path=rel))
        if HARDCODE_TIMEOUT.search(txt):
            out.append(warn("timeout", "疑似超时红线在 %s" % rel, path=rel))
    return out

