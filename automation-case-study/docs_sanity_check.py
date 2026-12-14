#!/usr/bin/env python3
"""
Lightweight Docs-as-Code Sanity Checker.

Scans Markdown files in a documentation repository for:
1. Missing top-level H1 headings
2. Broken relative Markdown links
3. Unresolved authoring placeholders (e.g., [VERIFY WITH SME], TODO:, TBD)

Code blocks and inline code spans are ignored to prevent false positives.
Optionally exports findings to a CSV risk report for writer review.
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from dataclasses import dataclass
from pathlib import Path

SKIP_DIRS = {".git", ".github", "site", "node_modules", "__pycache__", ".venv"}
LINK_PATTERN = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
INLINE_CODE_PATTERN = re.compile(r"`[^`]+`")
PLACEHOLDER_PATTERN = re.compile(r"([VERIFY WITH SME]|\bTODO:|\bTBD\b)")


@dataclass
class Finding:
    severity: str  # ERROR or WARNING
    file_path: str
    line_number: int
    check: str
    message: str


def iter_non_code_lines(text: str) -> list[tuple[int, str]]:
    """Return (line_number, line) pairs excluding fenced code blocks."""
    lines: list[tuple[int, str]] = []
    in_fence = False
    for idx, raw_line in enumerate(text.splitlines(), start=1):
        stripped = raw_line.strip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
            continue
        if not in_fence:
            lines.append((idx, raw_line))
    return lines


def check_markdown_file(md_file: Path, repo_root: Path) -> list[Finding]:
    findings: list[Finding] = []
    rel_path = md_file.relative_to(repo_root).as_posix()
    text = md_file.read_text(encoding="utf-8", errors="replace")
    non_code_lines = iter_non_code_lines(text)

    # 1. Check for a top-level H1 heading
    has_h1 = any(re.match(r"^#\s+\S", line) for _, line in non_code_lines)
    if not has_h1:
        findings.append(
            Finding(
                severity="ERROR",
                file_path=rel_path,
                line_number=1,
                check="missing-h1",
                message="File is missing a top-level H1 heading ('# Title').",
            )
        )

    # 2. Check relative links and unresolved placeholders
    for line_no, line in non_code_lines:
        clean_line = INLINE_CODE_PATTERN.sub("", line)

        for match in LINK_PATTERN.finditer(clean_line):
            raw_target = match.group(1).strip()
            if not raw_target:
                continue
            # Strip optional Markdown link title: (path/file.md "Title")
            target = raw_target.split()[0].strip("<>")
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue

            target_path_str = target.split("#", 1)[0]
            if not target_path_str:
                continue

            resolved = (md_file.parent / target_path_str).resolve()
            if not resolved.exists():
                findings.append(
                    Finding(
                        severity="ERROR",
                        file_path=rel_path,
                        line_number=line_no,
                        check="broken-link",
                        message=f"Relative link target does not exist: '{target_path_str}'",
                    )
                )

        placeholder_match = PLACEHOLDER_PATTERN.search(clean_line)
        if placeholder_match:
            findings.append(
                Finding(
                    severity="WARNING",
                    file_path=rel_path,
                    line_number=line_no,
                    check="unresolved-placeholder",
                    message=f"Unresolved placeholder found: '{placeholder_match.group(1)}'",
                )
            )

    return findings


def write_csv_report(findings: list[Finding], report_path: Path) -> None:
    with report_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["Severity", "File", "Line", "Check", "Message"])
        for item in findings:
            writer.writerow(
                [item.severity, item.file_path, item.line_number, item.check, item.message]
            )


def main() -> int:
    parser = argparse.ArgumentParser(description="Run sanity checks on Markdown documentation.")
    parser.add_argument("--root", default=".", help="Repository root directory to scan.")
    parser.add_argument("--report", default="", help="Optional path to export a CSV risk report.")
    args = parser.parse_args()

    repo_root = Path(args.root).resolve()
    md_files = sorted(
        path
        for path in repo_root.rglob("*.md")
        if not any(part in SKIP_DIRS for part in path.relative_to(repo_root).parts)
    )

    all_findings: list[Finding] = []
    for md_file in md_files:
        all_findings.extend(check_markdown_file(md_file, repo_root))

    errors = [f for f in all_findings if f.severity == "ERROR"]
    warnings = [f for f in all_findings if f.severity == "WARNING"]

    print(f"Scanned {len(md_files)} Markdown files.")
    print(f"Errors: {len(errors)} | Warnings: {len(warnings)}\n")

    for finding in all_findings:
        print(
            f"[{finding.severity}] {finding.file_path}:{finding.line_number} "
            f"({finding.check}) - {finding.message}"
        )

    if args.report:
        report_path = Path(args.report)
        write_csv_report(all_findings, report_path)
        print(f"\nCSV risk report written to: {report_path}")

    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
