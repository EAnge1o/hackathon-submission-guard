"""Workspace-path and secret detection checks."""

from __future__ import annotations

import os

from .base import CheckContext, err, warn


def _workspace_paths(ctx: CheckContext) -> list:
    out = []
    for rel in ctx.rels:
        if not rel.lower().endswith((".py", ".json")):
            continue
        txt = ctx.read_text(os.path.join(ctx.root, rel))
        for m in ctx.config.workspace_markers:
            if m.lower() in txt.lower():
                out.append(err("workspace-path", "工作区路径残留 [%s] 在 %s" % (m, rel), path=rel))
    for rel in ctx.rels:
        if not rel.lower().endswith((".md", ".txt")):
            continue
        txt = ctx.read_text(os.path.join(ctx.root, rel))
        for m in ctx.config.workspace_markers:
            if m.lower() in txt.lower():
                out.append(warn("workspace-path-doc",
                                "文档提到工作区路径 [%s] 在 %s（如属方法说明可忽略）" % (m, rel),
                                path=rel))
    return out


def _secrets(ctx: CheckContext) -> list:
    out = []
    for rel in ctx.rels:
        if not rel.lower().endswith((".py", ".md", ".txt", ".json", ".yml", ".yaml", ".toml", ".env")):
            continue
        txt = ctx.read_text(os.path.join(ctx.root, rel))
        low = txt.lower()
        for m in ctx.config.secret_markers:
            if m in low:
                out.append(warn("secret", "疑似敏感信息 [%s] 在 %s（请人工确认）" % (m, rel), path=rel))
    return out


def run(ctx: CheckContext) -> list:
    return _workspace_paths(ctx) + _secrets(ctx)

