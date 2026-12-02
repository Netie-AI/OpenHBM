#!/usr/bin/env python3
"""Print OpenHBM delivery-loop status and the next human command.

YAGNI: no daemon, no GitHub API. Reads filesystem only.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
BLUEPRINT_ROOT = Path(r"D:\Netie\Software Blueprint\OpenHBM")
PROCESS_DIR = REPO_ROOT / "docs" / "process"
EPICS_DIR = REPO_ROOT / "docs" / "epics"
TICKETS_DIR = REPO_ROOT / "docs" / "tickets"
HW_IP = REPO_ROOT / "hw" / "ip"

STATUS_RE = re.compile(r"^status:\s*(\w+)", re.IGNORECASE | re.MULTILINE)


def _find_blueprint_prds() -> list[Path]:
    if not BLUEPRINT_ROOT.is_dir():
        return []
    return sorted(BLUEPRINT_ROOT.glob("PRD-*.md"))


def _list_process_docs() -> list[Path]:
    if not PROCESS_DIR.is_dir():
        return []
    return sorted(PROCESS_DIR.glob("*.md"))


def _ip_dv_status() -> list[tuple[str, bool, bool]]:
    rows: list[tuple[str, bool, bool]] = []
    if not HW_IP.is_dir():
        return rows
    for ip_dir in sorted(p for p in HW_IP.iterdir() if p.is_dir()):
        dv = ip_dir / "dv"
        fpv = ip_dir / "fpv"
        rows.append((ip_dir.name, dv.is_dir(), any(fpv.glob("*.sby")) if fpv.is_dir() else False))
    return rows


def _markdown_files(directory: Path) -> list[Path]:
    if not directory.is_dir():
        return []
    return sorted(directory.glob("*.md"))


def _file_status(path: Path) -> str | None:
    text = path.read_text(encoding="utf-8", errors="replace")
    m = STATUS_RE.search(text)
    return m.group(1).lower() if m else None


def _count_ticket_states(tickets: list[Path]) -> dict[str, int]:
    counts: dict[str, int] = {"open": 0, "verify": 0, "closed": 0, "unknown": 0}
    for t in tickets:
        st = _file_status(t) or "unknown"
        counts[st] = counts.get(st, 0) + 1
    return counts


def _next_command(
    prds: list[Path],
    epics: list[Path],
    tickets: list[Path],
) -> str:
    if not prds:
        return (
            "NEEDS-YOU: Create PRD-001 at "
            f"{BLUEPRINT_ROOT}\\PRD-001-<slug>.md, then run prd-agent"
        )

    prd_name = prds[0].name
    if not epics:
        # PRD already lists epics in Blueprint; epic-agent materializes docs/epics/
        return (
            f"run epic-agent on EPIC-H01  # materialize docs/epics/ from {prd_name}"
        )

    ticket_counts = _count_ticket_states(tickets)
    if not tickets:
        open_epics = [e for e in epics if _file_status(e) != "closed"]
        target = open_epics[0].stem if open_epics else epics[0].stem
        return f"run epic-agent on {target}  # decompose into docs/tickets/"

    if ticket_counts.get("open", 0) > 0 or ticket_counts.get("verify", 0) > 0:
        # Prefer open tickets; skip verify tickets whose epic file is closed.
        for t in tickets:
            st = _file_status(t) or "unknown"
            if st != "open":
                continue
            return f"run ticket-runner on {t.stem}"
        for t in tickets:
            st = _file_status(t) or "unknown"
            if st != "verify":
                continue
            epic_m = re.search(r"^epic:\s*(\S+)", t.read_text(encoding="utf-8", errors="replace"), re.I | re.M)
            if epic_m:
                epic_path = EPICS_DIR / f"{epic_m.group(1)}.md"
                if epic_path.is_file() and _file_status(epic_path) in ("closed", "complete"):
                    continue  # host residual on closed epic — do not block next wave
            return f"run ticket-runner on {t.stem}"
        return "run ticket-runner on next open ticket"

    open_epics = [e for e in epics if _file_status(e) not in ("closed", "complete")]
    if open_epics:
        return f"run epic-agent on {open_epics[0].stem}  # completeness check (Mode B)"

    # All epics on disk closed — check WAVE.md for next Mode A target.
    wave = PROCESS_DIR / "WAVE.md"
    if wave.is_file():
        wave_txt = wave.read_text(encoding="utf-8", errors="replace")
        m = re.search(r"Next:\s*\*?\*?EPIC-([A-Z0-9-]+)", wave_txt, re.IGNORECASE)
        if m:
            next_id = f"EPIC-{m.group(1)}"
            if not (EPICS_DIR / f"{next_id}.md").is_file():
                return f"run epic-agent on {next_id}  # Mode A ticket slice"

    return f"run prd-agent  # PRD residual check after wave; PRD={prd_name}"


def main() -> int:
    prds = _find_blueprint_prds()
    process_docs = _list_process_docs()
    epics = _markdown_files(EPICS_DIR)
    tickets = _markdown_files(TICKETS_DIR)
    ip_rows = _ip_dv_status()

    print("OpenHBM delivery-loop status")
    print("=" * 40)
    print()

    print("Blueprint PRD:")
    if prds:
        for p in prds:
            print(f"  [found] {p}")
    else:
        print(f"  [missing] {BLUEPRINT_ROOT}\\PRD-*.md")
    print()

    print("docs/process/:")
    if process_docs:
        for p in process_docs:
            print(f"  {p.relative_to(REPO_ROOT)}")
    else:
        print("  (empty — run delivery-loop setup)")
    print()

    print("hw/ip/*/dv:")
    if ip_rows:
        for name, has_dv, has_fpv in ip_rows:
            dv_tag = "dv" if has_dv else "no-dv"
            fpv_tag = "fpv" if has_fpv else "no-fpv"
            print(f"  {name:16} {dv_tag:6} {fpv_tag}")
    else:
        print("  (no IPs under hw/ip/)")
    print()

    if epics:
        print(f"docs/epics/: {len(epics)} file(s)")
    else:
        print("docs/epics/: (not created)")
    if tickets:
        tc = _count_ticket_states(tickets)
        print(f"docs/tickets/: {len(tickets)} file(s) — open={tc.get('open',0)} verify={tc.get('verify',0)} closed={tc.get('closed',0)}")
    else:
        print("docs/tickets/: (not created)")
    print()

    print("Next human command:")
    print(f"  {_next_command(prds, epics, tickets)}")
    print()
    print("Docs: docs/process/DELIVERY_LOOP.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
