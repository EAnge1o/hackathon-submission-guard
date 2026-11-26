"""Human, JSON, Markdown, and SARIF output formatting."""

from __future__ import annotations

import json
from typing import List

from .model import Finding, Report


def human(report: Report) -> str:
    lines = []
    for f in report.infos:
        lines.append("[INFO ] %s" % f.message)
    for f in report.errors:
        lines.append("[ERROR] %s" % f.message)
    for f in report.warnings:
        lines.append("[WARN ] %s" % f.message)
    if report.errors:
        lines.append("\n[RESULT] %d 个错误，提交前必须修复。" % len(report.errors))
    else:
        lines.append("\n[RESULT] 全绿，可以打包提交。")
    return "\n".join(lines)


def json_out(report: Report) -> str:
    return json.dumps(report.to_dict(), ensure_ascii=False, indent=1)


def markdown(report: Report) -> str:
    lines = ["# Submission Guard Report", "", "| 状态 |", "|---|---|",
             "| %s |" % ("✅ 通过" if report.ok else "❌ 存在错误")]
    if report.errors:
        lines += ["", "## Errors", ""]
        for f in report.errors:
            lines.append("- **%s** %s" % (f.rule, f.message))
    if report.warnings:
        lines += ["", "## Warnings", ""]
        for f in report.warnings:
            lines.append("- **%s** %s" % (f.rule, f.message))
    lines += ["", "## Summary", "",
              "- 文件数: %d" % report.files,
              "- 总体积: %d bytes" % report.total_bytes]
    return "\n".join(lines)


def sarif(report: Report) -> str:
    rules = []
    results = []
    seen_rules = {}
    for f in report.findings:
        if f.rule not in seen_rules:
            seen_rules[f.rule] = len(rules)
            rules.append({
                "id": f.rule,
                "name": f.rule,
                "shortDescription": {"text": f.rule},
            })
        results.append({
            "ruleId": f.rule,
            "level": "error" if f.severity.value == "error" else "warning",
            "message": {"text": f.message},
            "locations": [{"physicalLocation": {
                "artifactLocation": {"uri": f.path or ""},
            }}] if f.path else [],
        })
    doc = {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [{
            "tool": {"driver": {"name": "hackathon-submission-guard", "rules": rules}},
            "results": results,
        }],
    }
    return json.dumps(doc, ensure_ascii=False, indent=1)


def render(report: Report, fmt: str) -> str:
    if fmt == "json":
        return json_out(report)
    if fmt == "markdown":
        return markdown(report)
    if fmt == "sarif":
        return sarif(report)
    return human(report)

