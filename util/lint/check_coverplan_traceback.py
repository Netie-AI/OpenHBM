#!/usr/bin/env python3
# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""EPIC-H04 / H08: coverplan bins must traceback to scNN tests in docs.

Leaf mode (H04-04 / H06): reads hw/ip/<ip>/dv/coverplan.txt and the
Scenario/Coverplan traceback table in hw/ip/<ip>/doc/<ip>.md.

E2E mode (H08-03): reads
hw/subsystems/hbm4_ctrl_path/dv/coverplan_e2e.txt and the traceback
table in hw/subsystems/hbm4_ctrl_path/README.md; tests under
hw/subsystems/hbm4_ctrl_path/dv/tests/.

Fails if any coverplan bin is missing from the table, if a listed test
is not defined under dv/tests/, or if the scenario token is absent from
the test name (_scNN_ or test_scNN_).

Default (no --ip): all leaf IPs + Phase-1 E2E.
Use --ip <name> for single-IP leaf debug (skips E2E).
Use --e2e-only to check only the subsystem E2E surface.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]

DEFAULT_IPS = (
    "addr_map",
    "ecc",
    "refresh_mgr",
    "hbm4_ctrl",
    "hbm4_phy_shim",
)

# Phase-1 E2E (EPIC-H08 / TICKET-H08-03)
E2E_LABEL = "hbm4_ctrl_path_e2e"
E2E_COVERPLAN = (
    REPO_ROOT / "hw" / "subsystems" / "hbm4_ctrl_path" / "dv" / "coverplan_e2e.txt"
)
E2E_DOC = REPO_ROOT / "hw" / "subsystems" / "hbm4_ctrl_path" / "README.md"
E2E_TESTS = REPO_ROOT / "hw" / "subsystems" / "hbm4_ctrl_path" / "dv" / "tests"

TRACEBACK_HEAD_RE = re.compile(
    r"^#+\s+(?:scenario|coverplan)\s+traceback\b",
    re.IGNORECASE,
)
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*\S)\s*$")
TABLE_ROW_RE = re.compile(r"^\|(.+)\|$")
TABLE_SEP_RE = re.compile(r"^\|?\s*:?-{3,}")
STRIP_TICK_RE = re.compile(r"^`+|`+$")
DEF_RE = re.compile(r"^(?:async\s+)?def\s+(test_\w+)\s*\(")
SCENARIO_IN_NAME_RE = re.compile(r"(?:^test_sc\d{2,}_|_sc\d{2,}_)")


def load_coverplan_bins(path: Path) -> list[str]:
    bins: list[str] = []
    if not path.is_file():
        return bins
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        bins.append(line)
    return bins


def section_body(text: str, head_re: re.Pattern[str]) -> str | None:
    lines = text.splitlines()
    start: int | None = None
    start_level = 0
    for i, line in enumerate(lines):
        m = HEADING_RE.match(line)
        if m and head_re.match(line.strip()):
            start = i + 1
            start_level = len(m.group(1))
            break
    if start is None:
        return None
    body: list[str] = []
    for line in lines[start:]:
        m = HEADING_RE.match(line)
        if m and len(m.group(1)) <= start_level:
            break
        body.append(line)
    return "\n".join(body)


def _cell(raw: str) -> str:
    return STRIP_TICK_RE.sub("", raw.strip()).strip()


def parse_traceback_table(body: str) -> list[dict[str, str]]:
    """Parse markdown table; require bin/scenario/test columns (notes optional)."""
    rows: list[dict[str, str]] = []
    headers: list[str] | None = None
    for raw in body.splitlines():
        line = raw.strip()
        if not TABLE_ROW_RE.match(line):
            continue
        cells = [_cell(c) for c in line.strip("|").split("|")]
        if headers is None:
            if TABLE_SEP_RE.match(line.replace("|", " ").strip()) or all(
                set(c) <= set("-: ") for c in cells
            ):
                continue
            headers = [c.lower() for c in cells]
            continue
        if all(set(c) <= set("-: ") for c in cells):
            continue
        if len(cells) < len(headers):
            cells.extend([""] * (len(headers) - len(cells)))
        row = {headers[i]: cells[i] for i in range(len(headers))}
        rows.append(row)
    return rows


def collect_tests(tests_dir: Path) -> set[str]:
    names: set[str] = set()
    if not tests_dir.is_dir():
        return names
    for path in sorted(tests_dir.glob("*.py")):
        for raw in path.read_text(encoding="utf-8").splitlines():
            m = DEF_RE.match(raw.strip())
            if m is not None:
                names.add(m.group(1))
    return names


def scenario_in_test(scenario: str, test: str) -> bool:
    sc = scenario.strip().lower()
    if not re.fullmatch(r"sc\d{2,}", sc):
        return False
    # Accept _scNN_ anywhere or test_scNN_ prefix.
    return (
        f"_{sc}_" in test
        or test.startswith(f"test_{sc}_")
        or bool(re.search(rf"(?:^test_{sc}_|_{sc}_)", test))
    )


def check_coverplan_surface(
    label: str,
    coverplan: Path,
    doc: Path,
    tests_dir: Path,
) -> list[str]:
    """Shared honesty check: every coverplan bin in traceback + resolving test."""
    errors: list[str] = []

    if not coverplan.is_file():
        return [f"{label}: missing {coverplan.relative_to(REPO_ROOT).as_posix()}"]
    if not doc.is_file():
        return [f"{label}: missing {doc.relative_to(REPO_ROOT).as_posix()}"]

    bins = load_coverplan_bins(coverplan)
    if not bins:
        return [f"{label}: {coverplan.name} has no bins"]

    body = section_body(doc.read_text(encoding="utf-8"), TRACEBACK_HEAD_RE)
    if body is None:
        return [
            f"{label}: no ## Scenario traceback / ## Coverplan traceback in "
            f"{doc.relative_to(REPO_ROOT).as_posix()}"
        ]

    table = parse_traceback_table(body)
    if not table:
        return [f"{label}: traceback section has no markdown table rows"]

    for col in ("bin", "scenario", "test"):
        if col not in table[0]:
            return [f"{label}: traceback table missing required column `{col}`"]

    by_bin: dict[str, dict[str, str]] = {}
    for row in table:
        b = row.get("bin", "").strip()
        if not b:
            errors.append(f"{label}: traceback row with empty bin")
            continue
        if b in by_bin:
            errors.append(f"{label}: duplicate traceback bin `{b}`")
        by_bin[b] = row

    defined = collect_tests(tests_dir)
    tests_rel = tests_dir.relative_to(REPO_ROOT).as_posix()

    for b in bins:
        if b not in by_bin:
            errors.append(f"{label}: coverplan bin missing from traceback: `{b}`")
            continue
        row = by_bin[b]
        scenario = row.get("scenario", "").strip()
        test = row.get("test", "").strip()
        if not scenario:
            errors.append(f"{label}: bin `{b}` has empty scenario")
        if not test:
            errors.append(f"{label}: bin `{b}` has empty test")
            continue
        if test not in defined:
            errors.append(
                f"{label}: bin `{b}` lists test `{test}` not defined under "
                f"{tests_rel}/"
            )
        elif not scenario_in_test(scenario, test):
            errors.append(
                f"{label}: bin `{b}` scenario `{scenario}` not in test name "
                f"`{test}`"
            )

    return errors


def check_ip(ip: str) -> list[str]:
    coverplan = REPO_ROOT / "hw" / "ip" / ip / "dv" / "coverplan.txt"
    doc = REPO_ROOT / "hw" / "ip" / ip / "doc" / f"{ip}.md"
    tests_dir = REPO_ROOT / "hw" / "ip" / ip / "dv" / "tests"
    return check_coverplan_surface(ip, coverplan, doc, tests_dir)


def check_e2e() -> list[str]:
    return check_coverplan_surface(E2E_LABEL, E2E_COVERPLAN, E2E_DOC, E2E_TESTS)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--ip",
        default=None,
        help=(
            "single leaf IP under hw/ip/ for debug; skips E2E. Default checks "
            f"all leafs ({', '.join(DEFAULT_IPS)}) plus Phase-1 E2E"
        ),
    )
    parser.add_argument(
        "--e2e-only",
        action="store_true",
        help="check only hbm4_ctrl_path Phase-1 E2E coverplan traceback",
    )
    args = parser.parse_args(argv)

    if args.ip and args.e2e_only:
        print(
            "[check_coverplan_traceback] FAIL: --ip and --e2e-only are mutually "
            "exclusive",
            file=sys.stderr,
        )
        return 1

    errors: list[str] = []
    if args.e2e_only:
        errors.extend(check_e2e())
        label = "e2e-only"
    elif args.ip:
        errors.extend(check_ip(args.ip))
        label = args.ip
    else:
        for ip in DEFAULT_IPS:
            errors.extend(check_ip(ip))
        errors.extend(check_e2e())
        label = f"all {len(DEFAULT_IPS)} leafs + e2e"

    if errors:
        for err in errors:
            print(f"[check_coverplan_traceback] FAIL: {err}", file=sys.stderr)
        return 1

    print(f"[check_coverplan_traceback] OK ({label})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
