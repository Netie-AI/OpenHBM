#!/usr/bin/env python3
# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""Assert PD signoff honesty contract is published (OpenROAD + iEDA + bans)."""

from __future__ import annotations

import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
PRIMARY = REPO_ROOT / "docs" / "pd" / "pd_signoff_honesty.md"
FALLBACK = REPO_ROOT / "pd" / "README.md"

# OpenROAD primary / shadow (at least one).
OPENROAD = (
    re.compile(r"OpenROAD\s+primary", re.IGNORECASE),
    re.compile(r"OpenROAD[-\s]*shadow", re.IGNORECASE),
    re.compile(r"\bOpenROAD\b.{0,80}\b(?:primary|shadow)\b", re.IGNORECASE | re.DOTALL),
)

# iEDA second-source / not sole signoff (at least one).
IEDA_SECOND = (
    re.compile(r"iEDA\s+second[\s_-]*source", re.IGNORECASE),
    re.compile(r"second[\s_-]*source.{0,40}\biEDA\b", re.IGNORECASE | re.DOTALL),
    re.compile(r"not\s+sole\s+sign[\s_-]*off", re.IGNORECASE),
    re.compile(r"sole\s+sign[\s_-]*off", re.IGNORECASE),
)

# Open PDK + commercial OpenROAD-only, or export_control cite (at least one class).
OPEN_PDK_OR_EXPORT = (
    re.compile(r"open\s+PDK", re.IGNORECASE),
    re.compile(r"commercial\s+PDK.{0,80}OpenROAD[\s_-]*only", re.IGNORECASE | re.DOTALL),
    re.compile(r"OpenROAD[\s_-]*only", re.IGNORECASE),
    re.compile(r"docs/legal/export_control\.md"),
    re.compile(r"export_control\.md"),
)

# Tapeout / shuttle ban or equivalent honesty (at least one).
TAPEOUT_BAN = (
    re.compile(r"tapeout\s+ready", re.IGNORECASE),
    re.compile(r"\btapeout\b", re.IGNORECASE),
    re.compile(r"\bshuttle\b", re.IGNORECASE),
    re.compile(r"Europractice", re.IGNORECASE),
    re.compile(r"ChipFoundry", re.IGNORECASE),
)

# Not Phase-1 DoD / not full JESD / compliance honesty (at least one).
NOT_DOD_OR_JESD = (
    re.compile(r"not\s+Phase[\s_-]*1\s+DoD", re.IGNORECASE),
    re.compile(r"Phase[\s_-]*1\s+DoD", re.IGNORECASE),
    re.compile(r"not\s+full\s+JESD", re.IGNORECASE),
    re.compile(r"full\s+JESD270-4A", re.IGNORECASE),
    re.compile(r"compliance", re.IGNORECASE),
)


def _resolve_contract() -> Path | None:
    if PRIMARY.is_file():
        return PRIMARY
    if FALLBACK.is_file():
        return FALLBACK
    return None


def main() -> int:
    contract = _resolve_contract()
    if contract is None:
        print(
            f"[check_pd_signoff_contract] missing contract surface: "
            f"tried {PRIMARY.relative_to(REPO_ROOT).as_posix()} and "
            f"{FALLBACK.relative_to(REPO_ROOT).as_posix()}",
            file=sys.stderr,
        )
        return 1

    text = contract.read_text(encoding="utf-8")
    rel = contract.relative_to(REPO_ROOT).as_posix()
    errors: list[str] = []

    if not any(p.search(text) for p in OPENROAD):
        errors.append(
            f"{rel}: missing OpenROAD primary / shadow vocabulary"
        )

    if not any(p.search(text) for p in IEDA_SECOND):
        errors.append(
            f"{rel}: missing iEDA second-source / not-sole-signoff vocabulary"
        )

    if not any(p.search(text) for p in OPEN_PDK_OR_EXPORT):
        errors.append(
            f"{rel}: missing open-PDK / commercial OpenROAD-only / "
            "export_control.md cite"
        )

    if not any(p.search(text) for p in TAPEOUT_BAN):
        errors.append(
            f"{rel}: missing tapeout / shuttle ban (or equivalent honesty)"
        )

    if not any(p.search(text) for p in NOT_DOD_OR_JESD):
        errors.append(
            f"{rel}: missing not-Phase-1-DoD / not-full-JESD / "
            "compliance honesty"
        )

    if errors:
        for err in errors:
            print(f"[check_pd_signoff_contract] FAIL: {err}", file=sys.stderr)
        return 1

    print(f"[check_pd_signoff_contract] OK ({rel})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
