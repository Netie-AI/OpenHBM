#!/usr/bin/env python3
# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""Assert H11 published open-PDK SC path (one leaf + one flow) is documented."""

from __future__ import annotations

import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
CONTRACT = REPO_ROOT / "docs" / "pd" / "pd_signoff_honesty.md"
RUNNER = REPO_ROOT / "pd" / "sc_flows" / "runner.py"

OPEN_FLOWS = ("sky130", "asap7")
# Prefer documented leaf; allow any real hw/ip/<top>/ that the contract names.
LEAF_CANDIDATES = ("addr_map",)


def _fail(msg: str) -> int:
    print(f"[check_pd_open_pdk_path] FAIL: {msg}", file=sys.stderr)
    return 1


def _named_open_flow(text: str) -> str | None:
    for flow in OPEN_FLOWS:
        # FLOW=sky130 / --flow sky130 / bare sky130 near runner|make pd context
        if re.search(rf"(?:--flow\s+{flow}|FLOW={flow}|\b{flow}\b)", text):
            return flow
    return None


def _named_leaf(text: str) -> str | None:
    for leaf in LEAF_CANDIDATES:
        if re.search(rf"\b{re.escape(leaf)}\b", text):
            ip_dir = REPO_ROOT / "hw" / "ip" / leaf
            if ip_dir.is_dir():
                return leaf
    # Fallback: any hw/ip/<top>/ token the contract mentions with --top / TOP=
    for m in re.finditer(r"(?:--top\s+|TOP=)([A-Za-z_][A-Za-z0-9_]*)", text):
        leaf = m.group(1)
        if (REPO_ROOT / "hw" / "ip" / leaf).is_dir():
            return leaf
    return None


def _has_runner_or_make_pd(text: str) -> bool:
    if re.search(r"pd\.sc_flows\.runner|pd/sc_flows/runner\.py", text):
        return True
    if re.search(r"\bmake\s+pd\b", text):
        return True
    return False


def _has_sc_summary_vocab(text: str) -> bool:
    return bool(re.search(r"sc_summary", text))


def main() -> int:
    rel = CONTRACT.relative_to(REPO_ROOT).as_posix()
    if not CONTRACT.is_file():
        return _fail(f"missing contract: {rel}")

    text = CONTRACT.read_text(encoding="utf-8")
    errors: list[str] = []

    if not _has_runner_or_make_pd(text):
        errors.append(
            f"{rel}: missing documented path tokens "
            "(pd.sc_flows.runner / pd/sc_flows/runner.py or `make pd`)"
        )

    flow = _named_open_flow(text)
    if flow is None:
        errors.append(
            f"{rel}: missing named open flow ({' or '.join(OPEN_FLOWS)})"
        )

    leaf = _named_leaf(text)
    if leaf is None:
        errors.append(
            f"{rel}: missing named leaf IP "
            f"(prefer {LEAF_CANDIDATES[0]}, or --top/TOP= under hw/ip/)"
        )

    if not _has_sc_summary_vocab(text):
        errors.append(f"{rel}: missing sc_summary vocabulary")

    if not RUNNER.is_file():
        errors.append(
            f"missing runner: {RUNNER.relative_to(REPO_ROOT).as_posix()}"
        )

    if flow is not None:
        flow_mod = REPO_ROOT / "pd" / "sc_flows" / f"{flow}.py"
        if not flow_mod.is_file():
            errors.append(
                f"missing flow module: "
                f"{flow_mod.relative_to(REPO_ROOT).as_posix()}"
            )

    if errors:
        for err in errors:
            print(f"[check_pd_open_pdk_path] FAIL: {err}", file=sys.stderr)
        return 1

    # Optional artefact: accept if present; do not require live SC on bare Windows.
    if flow is None or leaf is None:
        return _fail(f"{rel}: internal: flow/leaf unresolved after checks")
    summary = (
        REPO_ROOT / "build" / leaf / flow / "job0" / "sc_summary.json"
    )
    summary_rel = summary.relative_to(REPO_ROOT).as_posix()
    if summary.is_file():
        print(
            f"[check_pd_open_pdk_path] OK ({rel}; flow={flow}; leaf={leaf}; "
            f"artefact={summary_rel})"
        )
    else:
        print(
            f"[check_pd_open_pdk_path] OK ({rel}; flow={flow}; leaf={leaf}; "
            f"residual: {summary_rel} absent -- bare host may skip live SC / "
            "OpenROAD; Docker/CI for heavy PD)"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
