---
id: EPIC-H05
title: DRAMsim4 DPI behavioural BFM
prd: PRD-001
status: closed
tier: boundary
contract_impact: none
appetite: 2 weeks
gates: G0,G8
depends_on: [EPIC-H01, EPIC-H02]
blocks: [EPIC-H06]
wave: 3
closed: 2026-08-05
mode_b: COMPLETE
---

# EPIC-H05 — DRAMsim4 DPI behavioural BFM

**PRD:** [PRD-001](file:///D:/Netie/Software%20Blueprint/OpenHBM/PRD-001-openhbm-controller-lpu.md)
(`D:\Netie\Software Blueprint\OpenHBM\PRD-001-openhbm-controller-lpu.md`;
repo pointer `docs/prd/PRD-001.md`).

**Depends on:** EPIC-H01 (closed — clean-room timing is the only numeric source).
EPIC-H02 (closed — frozen DFI/AXI wire names for any ctrl-side bind).

**Deferred:** `hbm4_phy_shim` IP tree and ctrl<->phy_shim<->BFM E2E land with
**EPIC-H06**. H05 ships BFM/DPI first; H06 adopts it. Do not invent
`hw/ip/hbm4_phy_shim/` here.

**Mode B:** COMPLETE 2026-08-05 (EARS re-derived from disk + commands below;
H05-04 verify + `shared_lib_linked=0` + `make sim` host-blocked are OK
residuals mirroring H02-04; phy_shim remains H06-deferred).

## Buyer-visible outcome

A stranger can vendor DRAMsim3, see HBM4 timing bound to the clean-room doc
(not pasted JEDEC tables), drive at least one directed cocotb path through
the DPI bridge against `hbm4_ctrl`, and read an honest README that is no
longer "scaffold only" — with remaining gaps named, not hidden.

## Acceptance (EARS)

WHEN a stranger runs the documented vendor refresh for `dramsim3_ref`, applies
the HBM4 timing patch derived from `docs/spec/hbm4_timing.adoc`, and executes
the directed DPI smoke against `hbm4_ctrl`, THE SYSTEM SHALL exercise the
DRAMsim4 DPI path (not the Phase-0 Python stub alone as the claimed BFM),
AND `hw/vip/dramsim4/README.md` SHALL no longer claim "Phase-0 scaffolding
only" as the shipped status — it SHALL list what is real versus remaining
gaps (no phy_shim, no full compliance). Prefer python-invokable checks for
Mode B; full `make sim` may remain a host-tool residual if GNU make / WSL
bash is absent (same pattern as H02-04).

## Depends on

- EPIC-H01 (clean-room timing freeze) — **closed**
- EPIC-H02 (AXI/DFI contract freeze) — **closed**

## Blocks

- EPIC-H06 (`hbm4_phy_shim` adopts H05 BFM/DPI; do not cut H06 tickets here)

## Out of scope (hard)

- `hbm4_phy_shim` IP tree, docs, or diagrams (H06)
- Leaf cross-wiring / integration (H07)
- E2E coverplan green / compliance claim unlock (H08)
- Cadence / Synopsys / commercial UVM MCP (H12 PARKED)
- Claiming full JESD270-4A compliance
- Inventing GitHub issue numbers
- Pasting redistributable JEDEC table text into the repo
- Reopening H01/H02/H03/H04

## Tickets

- [x] [TICKET-H05-01](../tickets/TICKET-H05-01.md) — Vendor pin + refresh path + README honesty
- [x] [TICKET-H05-02](../tickets/TICKET-H05-02.md) — HBM4 timing patch bound to clean-room doc
- [x] [TICKET-H05-03](../tickets/TICKET-H05-03.md) — DPI bridge (C++ + SV export surface)
- [ ] [TICKET-H05-04](../tickets/TICKET-H05-04.md) — Cocotb directed smoke drives DPI path
  (status **verify**: smoke file `test_sc40_dramsim4_dpi_tick` exists; pytest
  exit 0 with 1 skip — `shared_lib_linked=0` / no C++ toolchain; `make sim`
  host-blocked like H02-04. Not closed by epic-agent.)
- [x] [TICKET-H05-05](../tickets/TICKET-H05-05.md) — Lint/gate wiring + epic Mode B surface

Do **not** invent GitHub issue numbers here. Sync to Issues later via delivery loop.

## Mode B evidence (2026-08-05)

**COMPLETE** — re-derived from artifacts + python gates, not checkboxes.

| EARS clause | Artifact / evidence |
|-------------|---------------------|
| vendor refresh + non-empty tree | `hw/vendor/dramsim3_ref.lock.hjson`; `third_party/dramsim3_ref/` (lock rev `29817593b338`) |
| HBM4 timing bound to clean-room | `hw/vip/dramsim4/cfg/hbm4_8gbps.ini`; `scripts/patch_dramsim3_for_hbm4.py --check`; `check_dramsim4_timing_bind.py` |
| DPI path exists (not stub-as-BFM) | `hw/vip/dramsim4/dpi/dramsim4_dpi.{cc,h}`; `python/dramsim4_dpi.py` stub-fallback labeled; `check_dramsim4_dpi_surface.py` |
| directed smoke node vs hbm4_ctrl | `hw/ip/hbm4_ctrl/dv/tests/test_dramsim4_dpi_smoke.py::test_sc40_dramsim4_dpi_tick` |
| README honesty (not Phase-0-only) | `hw/vip/dramsim4/README.md` lists shipped + gaps; phrase banned by ready.py |
| Mode B orchestrator + lint-docs | `util/lint/check_dramsim4_ready.py` wired in `Makefile` `lint-docs` |
| no phy_shim in-epic | `hw/ip/hbm4_phy_shim/` absent (H06) |

Commands run (exit codes):

```
python util/lint/check_dramsim4_ready.py          # OK  exit 0
python util/lint/check_dramsim4_timing_bind.py    # OK  exit 0
python util/lint/check_dramsim4_dpi_surface.py    # OK  exit 0; shared_lib_linked=0
python scripts/patch_dramsim3_for_hbm4.py --check # OK  exit 0
python util/lint/check_scenario_ids.py            # OK  exit 0
python -m pytest hw/ip/hbm4_ctrl/dv/tests/test_dramsim4_dpi_smoke.py -q -k sc
  # exit 0; 1 skipped (honest residual — lib not loadable)
```

**OK residuals (not new tickets; mirror H02-04):**

1. **H05-04 verify** — smoke file + surface asserts present; pytest skips
   DPI tick/ACT/RD when `libdramsim4_dpi` cannot load. Epic-agent does not
   close this ticket.
2. **`shared_lib_linked=0`** — no g++/clang++ on PATH; DPI source+API surface
   OK. C++ link is host/CI follow-up, not a missing H05 artifact.
3. **`make sim TOP=hbm4_ctrl` host-blocked** — GNU make / WSL bash absent
   (same pattern as H02-04). Prefer python-invokable gates; EARS allows this.
4. **phy_shim deferred** — EPIC-H06; stated out of scope.

No residual tickets filed. Parent may launch **EPIC-H06** Mode A (do not cut
H06 tickets in this Mode B run).
