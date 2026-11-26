"""Result-file (CSV) validation."""

from __future__ import annotations

import hashlib
import os

from .base import CheckContext, err, info


def _sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def run(ctx: CheckContext) -> list:
    out = []
    for fn in ("final_submission.csv", "submission.csv", "predictions.csv"):
        csv_path = os.path.join(ctx.root, fn)
        if not os.path.exists(csv_path):
            continue
        try:
            with open(csv_path, encoding="utf-8-sig", errors="replace") as f:
                lines = f.read().splitlines()
            n = len(lines) - 1
            if ctx.config.expect_rows is not None and n != ctx.config.expect_rows:
                out.append(err("csv-rows", "CSV 数据行数异常: %d（应为 %d）" % (n, ctx.config.expect_rows),
                               path=fn))
            else:
                out.append(info("csv-rows", "%s 行数 %d" % (fn, n), path=fn))
            h = _sha256(csv_path)
            out.append(info("csv-sha", "%s SHA256 %s..." % (fn, h[:16]), path=fn))
            if ctx.config.expect_sha256 and h != ctx.config.expect_sha256:
                out.append(err("csv-sha", "%s SHA 与期望不符" % fn, path=fn))
            for i, ln in enumerate(lines[1:], start=2):
                if not ln.strip():
                    continue
                cells = ln.split(",")
                if not cells:
                    continue
                try:
                    v = float(cells[-1])
                except ValueError:
                    out.append(err("csv-format", "%s 第 %d 行末列非数值: %r" % (fn, i, cells[-1][:40]),
                                   path=fn, line=i))
                    continue
                if v < ctx.config.csv_value_min or v > ctx.config.csv_value_max:
                    out.append(err("csv-range", "%s 第 %d 行折扣档位越界: %s" % (fn, i, cells[-1]),
                                   path=fn, line=i))
        except Exception as e:
            out.append(err("csv-read", "读取 %s 失败: %s" % (fn, e), path=fn))
    return out

