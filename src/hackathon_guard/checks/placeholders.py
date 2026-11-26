"""Placeholder and template-marker detection."""

from __future__ import annotations

import os

from .base import CheckContext, err, warn


def run(ctx: CheckContext) -> list:
    out = []
    for rel in ctx.rels:
        if not rel.lower().endswith((".md", ".txt")):
            continue
        txt = ctx.read_text(os.path.join(ctx.root, rel))
        for ph in ctx.config.placeholders:
            if ph in txt:
                out.append(err("placeholder", "占位符残留 [%s] 在 %s" % (ph, rel), path=rel))
        for tm in ctx.config.template_markers:
            if tm in txt:
                out.append(warn("template-marker", "疑似模板残留 [%s] 在 %s" % (tm, rel), path=rel))
    return out

