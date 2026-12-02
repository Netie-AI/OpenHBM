#!/usr/bin/env python3
# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""EPIC-H03: verify co-location phrases stay bound in CLAUDE / preamble / contract."""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]

CLAUDE = REPO_ROOT / "CLAUDE.md"
PREAMBLE = REPO_ROOT / "docs" / "agent-prompts" / "_preamble.md"
CONTRACT = REPO_ROOT / "docs" / "process" / "TICKET_CONTRACT.md"

# (path, list of case-insensitive substrings that must appear)
REQUIRED: tuple[tuple[Path, tuple[str, ...]], ...] = (
    (
        CLAUDE,
        ("cocotb", "formal", "coverplan", "assert True", "80"),
    ),
    (
        PREAMBLE,
        ("coverplan", "assert True"),
    ),
    (
        CONTRACT,
        ("cocotb", "False-green"),
    ),
)


def main() -> int:
    errors: list[str] = []

    for path, tokens in REQUIRED:
        rel = path.relative_to(REPO_ROOT).as_posix()
        if not path.is_file():
            errors.append(f"{rel}: file missing")
            continue
        text = path.read_text(encoding="utf-8")
        lower = text.lower()
        for token in tokens:
            if token.lower() not in lower:
                errors.append(f"{rel}: missing required token: {token!r}")

    if errors:
        for err in errors:
            print(f"[check_verify_colocation] FAIL: {err}", file=sys.stderr)
        return 1

    print("[check_verify_colocation] OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
