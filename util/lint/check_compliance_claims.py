#!/usr/bin/env python3
# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""Fail CI on positive full-JESD / JEDEC compliance claims in docs.

Scans README.md, docs/** (minus tickets/epics/findings), CLAUDE.md, AGENTS.md,
and Plan.md. Forbidden phrases are case-insensitive. A hit is allowlisted only
when an honesty negator sits within ~40 chars of the match, or the line carries
an explicit temporary `# TODO(H01-03)` marker (H01-03 must remove those).
Prefer fixing honesty text over growing the allowlist. Self-test plants a false
claim that must fail and an honest negative that must pass.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]

SCAN_ROOT_FILES = (
    REPO_ROOT / "README.md",
    REPO_ROOT / "CLAUDE.md",
    REPO_ROOT / "AGENTS.md",
    REPO_ROOT / "Plan.md",
)

DOCS_ROOT = REPO_ROOT / "docs"
SKIP_DOC_PREFIXES = (
    DOCS_ROOT / "tickets",
    DOCS_ROOT / "epics",
    DOCS_ROOT / "subagents_findings",
)

TEXT_SUFFIXES = {".md", ".adoc", ".txt", ".yml", ".yaml", ".rst"}

# Close variants: optional ASCII/Unicode dash between token and "compliant".
_DASH = r"[\s\-\u2010-\u2015]*"
FORBIDDEN_RES = (
    re.compile(rf"jesd270-4a{_DASH}compliant", re.IGNORECASE),
    re.compile(r"full\s+jedec\s+compliance", re.IGNORECASE),
    re.compile(r"full\s+jesd270-4a\s+compliance", re.IGNORECASE),
    re.compile(rf"jedec{_DASH}compliant", re.IGNORECASE),
)

# Honesty negators; short tokens use boundaries / trailing space as listed.
NEGATOR_RES = (
    re.compile(r"\bnot\b", re.IGNORECASE),
    re.compile(r"\bnever\b", re.IGNORECASE),
    re.compile(r"\bwithout\b", re.IGNORECASE),
    re.compile(r"\buntil\b", re.IGNORECASE),
    re.compile(r"\bno\s", re.IGNORECASE),
    re.compile(r"\bnon-", re.IGNORECASE),
    re.compile(r"\bun-", re.IGNORECASE),
    re.compile(r"\brefuse\b", re.IGNORECASE),
    re.compile(r"do\s+not\s+claim", re.IGNORECASE),
    re.compile(r"\bscaffold\b", re.IGNORECASE),
)

TODO_H01_03_RE = re.compile(r"#\s*TODO\(H01-03\)")
NEAR_CHARS = 40


def _is_skipped_docs_path(path: Path) -> bool:
    try:
        path.resolve().relative_to(DOCS_ROOT.resolve())
    except ValueError:
        return False
    for prefix in SKIP_DOC_PREFIXES:
        try:
            path.resolve().relative_to(prefix.resolve())
            return True
        except ValueError:
            continue
    return False


def iter_scan_files() -> list[Path]:
    files: list[Path] = []
    for path in SCAN_ROOT_FILES:
        if path.is_file():
            files.append(path)
    if DOCS_ROOT.is_dir():
        for path in sorted(DOCS_ROOT.rglob("*")):
            if not path.is_file():
                continue
            if path.suffix.lower() not in TEXT_SUFFIXES:
                continue
            if _is_skipped_docs_path(path):
                continue
            files.append(path)
    return files


def _negator_nearby(line: str, start: int, end: int) -> bool:
    lo = max(0, start - NEAR_CHARS)
    hi = min(len(line), end + NEAR_CHARS)
    window = line[lo:hi]
    return any(rx.search(window) for rx in NEGATOR_RES)


def find_line_violations(line: str) -> list[tuple[int, str]]:
    """Return (column, matched_text) for non-allowlisted hits on one line."""
    if TODO_H01_03_RE.search(line):
        return []
    hits: list[tuple[int, str]] = []
    for rx in FORBIDDEN_RES:
        for m in rx.finditer(line):
            if _negator_nearby(line, m.start(), m.end()):
                continue
            hits.append((m.start() + 1, m.group(0)))
    return hits


def scan_text(text: str, label: str) -> list[str]:
    errors: list[str] = []
    for lineno, line in enumerate(text.splitlines(), start=1):
        for col, matched in find_line_violations(line):
            errors.append(f"{label}:{lineno}:{col}: forbidden compliance claim: {matched!r}")
    return errors


def scan_file(path: Path) -> list[str]:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        return [f"{path}: read error: {exc}"]
    try:
        rel = path.resolve().relative_to(REPO_ROOT.resolve())
        label = rel.as_posix()
    except ValueError:
        label = str(path)
    return scan_text(text, label)


def run_self_test() -> int:
    """Planted false claim must fail; honest negative must pass."""
    planted = "Netie Open HBM is JESD270-4A compliant and JEDEC-compliant today."
    honest = "OpenHBM is not JESD270-4A compliant until E2E + DRAMsim4 + phy_shim."
    planted_hits = find_line_violations(planted)
    honest_hits = find_line_violations(honest)
    rc = 0
    if not planted_hits:
        print(
            "[check_compliance_claims] SELF-TEST FAIL: planted false claim did not fail",
            file=sys.stderr,
        )
        rc = 1
    if honest_hits:
        print(
            "[check_compliance_claims] SELF-TEST FAIL: honest negative incorrectly failed: "
            + ", ".join(repr(h[1]) for h in honest_hits),
            file=sys.stderr,
        )
        rc = 1
    if rc == 0:
        print("[check_compliance_claims] SELF-TEST OK")
    return rc


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="verify detector polarity on planted strings; exit non-zero if inverted",
    )
    args = parser.parse_args(argv)

    if args.self_test:
        return run_self_test()

    errors: list[str] = []
    for path in iter_scan_files():
        errors.extend(scan_file(path))

    if errors:
        for err in errors:
            print(f"[check_compliance_claims] FAIL: {err}", file=sys.stderr)
        print(
            f"[check_compliance_claims] {len(errors)} forbidden claim(s); "
            "fix honesty wording or mark a temporary # TODO(H01-03) line",
            file=sys.stderr,
        )
        return 1

    print("[check_compliance_claims] OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
