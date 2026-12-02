#!/usr/bin/env python3
# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""Stage / verify HBM4 DRAMsim3-compatible VIP timing config.

Canonical numeric provenance: docs/spec/hbm4_timing.adoc (clean-room).
Does not paste JEDEC PDF text. Does not invent exacts for [SEE-SPEC] rows;
ini values are engineering bounds suitable for a behavioural BFM, with
honesty comments naming the adoc symbol and provenance class.

Usage:
  python scripts/patch_dramsim3_for_hbm4.py          # apply (write cfg)
  python scripts/patch_dramsim3_for_hbm4.py --check  # verify cfg matches bind
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
VIP_CFG = REPO_ROOT / "hw" / "vip" / "dramsim4" / "cfg" / "hbm4_8gbps.ini"
TIMING_ADOC = "docs/spec/hbm4_timing.adoc"

# Provenance classes (bind contract). Never claim JEDEC-exact for see_spec.
PROV_ADOC_BOUND = "adoc_bound"  # numeric default present in clean-room adoc
PROV_SEE_SPEC = "see_spec_bound"  # [SEE-SPEC] in adoc; BFM uses eng. bound
PROV_BFM_ONLY = "bfm_only"  # DRAMsim3 key with no adoc row; keep honest


@dataclass(frozen=True)
class TimingBind:
    """One ini timing key bound to clean-room adoc (or explicit bfm-only)."""

    ini_key: str
    value: str
    adoc_symbol: str
    provenance: str
    comment: str


# Declared binding table. Edit here (and re-apply) when adoc or BFM bounds change.
TIMING_BIND: tuple[TimingBind, ...] = (
    TimingBind(
        "tCK",
        "0.250",
        "tCK",
        PROV_ADOC_BOUND,
        f"ns -- SPEED_8000 ~250 ps; {TIMING_ADOC}",
    ),
    TimingBind(
        "CL",
        "24",
        "CL",
        PROV_SEE_SPEC,
        f"[SEE-SPEC] eng. bound (not JEDEC exact); {TIMING_ADOC}",
    ),
    TimingBind(
        "CWL",
        "20",
        "CWL",
        PROV_SEE_SPEC,
        f"[SEE-SPEC] eng. bound (not JEDEC exact); {TIMING_ADOC}",
    ),
    TimingBind(
        "tRCD",
        "14",
        "tRCD",
        PROV_SEE_SPEC,
        f"[SEE-SPEC] typ. HBM3-class bound; {TIMING_ADOC}",
    ),
    TimingBind(
        "tRP",
        "14",
        "tRP",
        PROV_SEE_SPEC,
        f"[SEE-SPEC] typ. HBM3-class bound; {TIMING_ADOC}",
    ),
    TimingBind(
        "tRAS",
        "28",
        "tRAS",
        PROV_SEE_SPEC,
        f"[SEE-SPEC] typ. HBM3-class bound; {TIMING_ADOC}",
    ),
    TimingBind(
        "tRC",
        "42",
        "tRC",
        PROV_SEE_SPEC,
        f"[SEE-SPEC] tRAS+tRP eng. bound; {TIMING_ADOC}",
    ),
    TimingBind(
        "tRFC",
        "200",
        "tRFC_ab",
        PROV_SEE_SPEC,
        f"[SEE-SPEC] all-bank refresh bound; {TIMING_ADOC}",
    ),
    TimingBind(
        "tRFC2",
        "120",
        "tRFC_pb",
        PROV_SEE_SPEC,
        f"[SEE-SPEC] per-bank refresh bound; {TIMING_ADOC}",
    ),
    TimingBind(
        "tRFC4",
        "80",
        "tRFC_sb",
        PROV_SEE_SPEC,
        f"[SEE-SPEC] same-bank refresh bound; {TIMING_ADOC}",
    ),
    TimingBind(
        "tREFI",
        "1950",
        "tREFI_ab",
        PROV_SEE_SPEC,
        f"[SEE-SPEC] typ. ~1.95 us class bound; {TIMING_ADOC}",
    ),
    TimingBind(
        "tFAW",
        "25",
        "tFAW",
        PROV_SEE_SPEC,
        f"[SEE-SPEC] eng. bound; {TIMING_ADOC}",
    ),
    TimingBind(
        "tRRDS",
        "4",
        "tRRD_S",
        PROV_SEE_SPEC,
        f"[SEE-SPEC] eng. bound; {TIMING_ADOC}",
    ),
    TimingBind(
        "tRRDL",
        "6",
        "tRRD_L",
        PROV_SEE_SPEC,
        f"[SEE-SPEC] eng. bound; {TIMING_ADOC}",
    ),
    TimingBind(
        "tCCDS",
        "8",
        "tCCD_S",
        PROV_ADOC_BOUND,
        f"8 tCK floor (SPEED_8000); {TIMING_ADOC}",
    ),
    TimingBind(
        "tCCDL",
        "16",
        "tCCD_L",
        PROV_SEE_SPEC,
        f"[SEE-SPEC] eng. bound; {TIMING_ADOC}",
    ),
    TimingBind(
        "tWR",
        "16",
        "tWR",
        PROV_SEE_SPEC,
        f"[SEE-SPEC] eng. bound; {TIMING_ADOC}",
    ),
    TimingBind(
        "tWTR_S",
        "4",
        "tWTR_S",
        PROV_SEE_SPEC,
        f"[SEE-SPEC] eng. bound; {TIMING_ADOC}",
    ),
    TimingBind(
        "tWTR_L",
        "6",
        "tWTR_L",
        PROV_SEE_SPEC,
        f"[SEE-SPEC] eng. bound; {TIMING_ADOC}",
    ),
    TimingBind(
        "tCKE",
        "5",
        "tCKE",
        PROV_BFM_ONLY,
        "BFM-only DRAMsim3 key; no adoc row yet",
    ),
    TimingBind(
        "tXP",
        "8",
        "tXP",
        PROV_BFM_ONLY,
        "BFM-only DRAMsim3 key; no adoc row yet",
    ),
    TimingBind(
        "tRTRS",
        "1",
        "tRTRS",
        PROV_BFM_ONLY,
        "BFM-only DRAMsim3 key; no adoc row yet",
    ),
)

REQUIRED_TIMING_KEYS: tuple[str, ...] = tuple(b.ini_key for b in TIMING_BIND)
EXPECTED_TIMING: dict[str, str] = {b.ini_key: b.value for b in TIMING_BIND}

_KV_RE = re.compile(
    r"^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*([^;\s]+)",
)


def render_ini() -> str:
    """Render canonical VIP ini from the bind table + fixed geometry."""
    lines: list[str] = [
        "; HBM4 8 Gb/s configuration for DRAMsim3-compatible BFMs.",
        "; Geometry numbers come from the JEDEC press release (Dec 2025).",
        "; Timing numbers are bounds, NOT spec assertions. Provenance:",
        f";   {TIMING_ADOC}",
        "; Regenerated by: python scripts/patch_dramsim3_for_hbm4.py",
        "; Do not invent JEDEC exacts for [SEE-SPEC] rows; edit TIMING_BIND",
        "; in scripts/patch_dramsim3_for_hbm4.py and re-apply.",
        "",
        "[dram_structure]",
        "protocol               = HBM4",
        "bankgroups             = 4",
        "banks_per_group        = 4",
        "rows                   = 131072",
        "columns                = 64",
        "device_width           = 64",
        "BL                     = 8",
        "",
        "[timing]",
    ]
    key_width = max(len(b.ini_key) for b in TIMING_BIND)
    for b in TIMING_BIND:
        pad = " " * (key_width - len(b.ini_key) + 2)
        lines.append(f"{b.ini_key}{pad}= {b.value}          ; {b.comment}")
    lines.extend(
        [
            "",
            "[power]",
            "VDD                    = 1.0",
            "IDD0                   = 60",
            "IDD2P                  = 32",
            "IDD2N                  = 50",
            "IDD3P                  = 40",
            "IDD3N                  = 55",
            "IDD4W                  = 250",
            "IDD4R                  = 230",
            "IDD5AB                 = 250",
            "",
            "[system]",
            "channel_size           = 2048           ; MB per channel",
            "channels               = 32",
            "bus_width              = 64",
            "address_mapping        = chan_pseudo_bg_ba_row_col"
            "   ; matches addr_map MODE_CH_STRIPED default",
            "queue_structure        = PER_BANK",
            "row_buf_policy         = OPEN_PAGE",
            "refresh_policy         = RANK_LEVEL_STAGGERED",
            "write_buf_size         = 16",
            "read_buf_size          = 16",
            "",
            "[other]",
            "epoch_period           = 666666",
            "output_level           = 1",
            "",
        ]
    )
    return "\n".join(lines)


def parse_timing_section(text: str) -> dict[str, str]:
    """Parse key=value pairs under [timing] until the next section."""
    in_timing = False
    out: dict[str, str] = {}
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith(";"):
            continue
        if line.startswith("[") and line.endswith("]"):
            section = line[1:-1].strip().lower()
            in_timing = section == "timing"
            continue
        if not in_timing:
            continue
        m = _KV_RE.match(raw)
        if m:
            out[m.group(1)] = m.group(2).strip()
    return out


def check_ini(path: Path = VIP_CFG) -> list[str]:
    """Return list of drift / missing-key errors (empty => OK)."""
    errors: list[str] = []
    if not path.is_file():
        return [f"missing VIP config: {path}"]

    text = path.read_text(encoding="utf-8")
    got = parse_timing_section(text)

    for key in REQUIRED_TIMING_KEYS:
        if key not in got:
            errors.append(f"missing timing key: {key}")
        elif got[key] != EXPECTED_TIMING[key]:
            errors.append(
                f"timing drift on {key}: got {got[key]!r}, "
                f"expected {EXPECTED_TIMING[key]!r} "
                f"(update TIMING_BIND + {TIMING_ADOC} citation, then re-apply)"
            )

    # Extra keys in ini are allowed only if not contradicting required set;
    # flag unknowns so agents cannot silently invent parallel timing names.
    known = set(REQUIRED_TIMING_KEYS)
    for key in sorted(got.keys()):
        if key not in known:
            errors.append(
                f"undeclared timing key {key!r} (add to TIMING_BIND or remove)"
            )

    if TIMING_ADOC not in text and "hbm4_timing.adoc" not in text:
        errors.append(
            f"ini must cite clean-room timing source ({TIMING_ADOC})"
        )

    if "[SEE-SPEC]" not in text:
        errors.append(
            "ini must retain [SEE-SPEC] honesty markers on see-spec bounds"
        )

    return errors


def apply_ini(path: Path = VIP_CFG) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_ini(), encoding="utf-8", newline="\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Apply or check HBM4 DRAMsim3 VIP timing bind"
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="verify cfg/hbm4_8gbps.ini matches TIMING_BIND (no write)",
    )
    args = parser.parse_args(argv)

    if args.check:
        errors = check_ini()
        if errors:
            for err in errors:
                print(f"[patch_dramsim3_for_hbm4] FAIL: {err}", file=sys.stderr)
            return 1
        print(f"[patch_dramsim3_for_hbm4] OK --check ({VIP_CFG.as_posix()})")
        return 0

    apply_ini()
    errors = check_ini()
    if errors:
        for err in errors:
            print(f"[patch_dramsim3_for_hbm4] FAIL after apply: {err}", file=sys.stderr)
        return 1
    print(f"[patch_dramsim3_for_hbm4] applied {VIP_CFG.as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
