#!/usr/bin/env python3
# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""Assert hbm4_timing.adoc remains the sole numeric timing freeze surface."""

from __future__ import annotations

import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
TIMING_ADOC = REPO_ROOT / "docs" / "spec" / "hbm4_timing.adoc"

FREEZE_RE = re.compile(r"only\s+numeric\s+timing\s+source", re.IGNORECASE)

REQUIRED_EVENTS = (
    "ACT_fire",
    "RCD_done",
    "CAS_fire",
    "PRE_fire",
    "RP_done",
    "RC_ok",
    "WRDATA_launch",
    "RDDATA_first_beat",
    "REF_fire",
    "DRFM_fire",
)


def main() -> int:
    if not TIMING_ADOC.is_file():
        print(f"[check_timing_freeze] missing: {TIMING_ADOC}", file=sys.stderr)
        return 1

    text = TIMING_ADOC.read_text(encoding="utf-8")
    errors: list[str] = []

    if not FREEZE_RE.search(text):
        errors.append(
            "hbm4_timing.adoc must contain freeze phrase "
            "'only numeric timing source' (case-insensitive)"
        )

    if "[SEE-SPEC]" not in text:
        errors.append("hbm4_timing.adoc must still contain [SEE-SPEC] placeholders")

    missing = [name for name in REQUIRED_EVENTS if name not in text]
    if missing:
        errors.append(
            "hbm4_timing.adoc missing required arrival event name(s): "
            + ", ".join(missing)
        )

    if errors:
        for err in errors:
            print(f"[check_timing_freeze] FAIL: {err}", file=sys.stderr)
        return 1

    print("[check_timing_freeze] OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
