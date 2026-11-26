"""Command-line interface."""

from __future__ import annotations

import argparse
import os
import sys

from .api import check, fix
from .config import list_presets
from .output import render


def _prepare_stdio() -> None:
    """Force UTF-8 output so Chinese messages never crash or mojibake.

    Keeps the tool working on Windows consoles whose default codepage is not
    UTF-8. Safe no-op on streams without ``reconfigure``.
    """
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="hackathon-guard",
        description="Hackathon submission-package hygiene checker (zero dependencies).",
    )
    p.add_argument("root", nargs="?", help="提交目录")
    p.add_argument("--preset", default="general", help="预设名（general / kaggle / csv ...）")
    p.add_argument("--list-presets", action="store_true", help="列出可用预设")
    p.add_argument("--format", choices=["text", "json", "markdown", "sarif"], default="text",
                   help="输出格式")
    p.add_argument("--json", action="store_true", help="等价于 --format json")
    p.add_argument("--only", help="逗号分隔的检查项名（见 --list-checks）")
    p.add_argument("--list-checks", action="store_true", help="列出可用检查项")
    p.add_argument("--fix", action="store_true", help="应用安全自动修复")
    p.add_argument("--required", nargs="*", help="覆盖必需文件清单")
    p.add_argument("--expect-rows", type=int, help="期望的 CSV 数据行数")
    p.add_argument("--expect-sha256", help="期望的 CSV SHA256")
    p.add_argument("--max-file-mb", type=float, help="单文件体积上限 MB")
    p.add_argument("--max-pkg-mb", type=float, help="包总体积上限 MB")
    p.add_argument("--csv-min", type=float, help="CSV 末列数值下限（默认 0）")
    p.add_argument("--csv-max", type=float, help="CSV 末列数值上限（默认 100）")
    p.add_argument("--forbid", action="append", help="禁用内容字符串（可多次）")
    return p


def main(argv=None) -> int:
    _prepare_stdio()
    args = build_parser().parse_args(argv)

    if args.list_presets:
        print("\n".join(list_presets()))
        return 0
    if args.list_checks:
        from .registry import names
        print("\n".join(names()))
        return 0
    if not args.root:
        build_parser().print_help()
        return 2

    overrides = {}
    if args.required is not None:
        overrides["required_files"] = list(args.required)
    if args.expect_rows is not None:
        overrides["expect_rows"] = args.expect_rows
    if args.expect_sha256 is not None:
        overrides["expect_sha256"] = args.expect_sha256
    if args.max_file_mb is not None:
        overrides["max_file_mb"] = args.max_file_mb
    if args.max_pkg_mb is not None:
        overrides["max_pkg_mb"] = args.max_pkg_mb
    if args.csv_min is not None:
        overrides["csv_value_min"] = args.csv_min
    if args.csv_max is not None:
        overrides["csv_value_max"] = args.csv_max
    if args.forbid:
        overrides["forbidden_strings"] = list(args.forbid)

    only = args.only.split(",") if args.only else None
    fmt = "json" if args.json else args.format

    if args.fix:
        report = fix(args.root, preset=args.preset, only=only, **overrides)
    else:
        report = check(args.root, preset=args.preset, only=only, **overrides)

    print(render(report, fmt))
    return 1 if report.errors else 0


if __name__ == "__main__":
    sys.exit(main())

