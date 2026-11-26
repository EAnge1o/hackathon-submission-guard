"""Size checks."""

from __future__ import annotations

import os

from .base import CheckContext, err, info


def _human(n: float) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return "%.1f %s" % (n, unit)
        n /= 1024.0
    return str(n)


def run(ctx: CheckContext) -> list:
    out = []
    for rel in ctx.rels:
        p = os.path.join(ctx.root, rel)
        try:
            sz = os.path.getsize(p)
        except OSError:
            continue
        if sz > ctx.config.max_file_mb * 1024 * 1024:
            out.append(err("file-size", "单文件过大 %s (%s，阈值 %.0fMB)" % (rel, _human(sz), ctx.config.max_file_mb),
                           path=rel))
    if ctx.total_bytes > ctx.config.max_pkg_mb * 1024 * 1024:
        out.append(err("pkg-size", "提交包总体积过大 (%s，阈值 %.0fMB)" % (_human(ctx.total_bytes), ctx.config.max_pkg_mb)))
    out.append(info("size", "文件总数 %d，总体积 %s" % (len(ctx.files), _human(ctx.total_bytes))))
    return out

