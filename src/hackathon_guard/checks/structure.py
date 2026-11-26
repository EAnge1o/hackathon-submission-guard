"""Structural hygiene checks: required files, blacklist, duplicates, junk."""

from __future__ import annotations

import os
from collections import defaultdict

from .base import CheckContext, err, warn
from ..model import Finding


def _forbidden_strings(ctx: CheckContext) -> list:
    out = []
    for rel in ctx.rels:
        if not rel.lower().endswith((".py", ".md", ".txt", ".json", ".toml", ".yaml", ".yml", ".sh", ".ps1", ".bat", ".cmd")):
            continue
        txt = ctx.read_text(os.path.join(ctx.root, rel))
        low = txt.lower()
        for s in ctx.config.forbidden_strings:
            if s.lower() in low:
                out.append(err("forbidden-string", "出现禁用内容 [%s] 在 %s" % (s, rel), path=rel))
    return out


def _required_files(ctx: CheckContext) -> list:
    out = []
    for r in ctx.config.required_files:
        if r not in ctx.names:
            out.append(err("required-file", "缺少必需文件: %s" % r))
    return out


def _dev_tool_files(ctx: CheckContext) -> list:
    out = []
    for fn, rel in ctx.names.items():
        if fn in ctx.config.dev_tool_files:
            out.append(err("dev-tool", "混入开发脚手架: %s" % rel, path=rel))
    return out


def _duplicate_names(ctx: CheckContext) -> list:
    out = []
    counts = defaultdict(list)
    for r in ctx.rels:
        counts[os.path.basename(r)].append(r)
    for fn, paths in counts.items():
        if len(paths) > 1:
            out.append(err(
                "duplicate-name",
                "同一文件名出现在多处（版本混淆）: %s → %s" % (fn, " / ".join(paths)),
                path=paths[0],
                others=paths[1:],
            ))
    return out


def _junk_files(ctx: CheckContext) -> list:
    out = []
    for rel in ctx.rels:
        ext = os.path.splitext(rel)[1].lower()
        if ext in ctx.config.junk_extensions:
            out.append(err("junk-file", "超大/缓存/权重文件不应进提交包: %s" % rel, path=rel))
        base = os.path.basename(rel)
        if base in ctx.config.junk_names:
            out.append(err("junk-name", "缓存/系统文件不应进提交包: %s" % rel, path=rel))
    return out


def run(ctx: CheckContext) -> list:
    return (
        _required_files(ctx)
        + _dev_tool_files(ctx)
        + _duplicate_names(ctx)
        + _junk_files(ctx)
        + _forbidden_strings(ctx)
    )

