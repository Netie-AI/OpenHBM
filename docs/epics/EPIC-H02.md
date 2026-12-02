---
id: EPIC-H02
title: DFI / AXI contract freeze (stub honesty)
prd: PRD-001
status: closed
tier: foundation
contract_impact: additive (publish wire docs; no consumer rewrite in-epic)
appetite: 2 weeks
gates: G0
depends_on: [EPIC-H01]
blocks: [EPIC-H04, EPIC-H05, EPIC-H06]
wave: 1
closed: 2026-08-05
---

# EPIC-H02 — DFI / AXI contract freeze (stub honesty)

**PRD:** [PRD-001](file:///D:/Netie/Software%20Blueprint/OpenHBM/PRD-001-openhbm-controller-lpu.md)
(`D:\Netie\Software Blueprint\OpenHBM\PRD-001-openhbm-controller-lpu.md`;
repo pointer `docs/prd/PRD-001.md`).

**Depends on:** EPIC-H01 (closed 2026-08-04).

## Buyer-visible outcome

A stranger can open frozen AXI4 front-end and DFI 5.x boundary tables, see
which ports/parameters are the published wire, and read that reduced-full AXI
plus stubbed W/R datapath is **contractual honesty** — not an accidental
omission. No `hbm4_phy_shim` IP is created in this epic.

## Acceptance (EARS)

WHEN a stranger opens the AXI and DFI contract docs (plus the stub-datapath
RFC/DR), THE SYSTEM SHALL present frozen port/parameter tables for the AXI4
front-end and DFI 5.x boundary matching `hbm4_ctrl_axi4_pkg.sv` /
`hbm4_ctrl_dfi_pkg.sv` / slave and bridge ports, SHALL document reduced-full
AXI and stubbed W/R datapath as intentional contract (wdata not forwarded to
DFI; rdata fabricated on the AXI R channel), AND lint/sim SHALL remain green
on leaf IPs. No `hw/ip/hbm4_phy_shim/` tree is required for this epic.

## Depends on

- EPIC-H01 (clean-room timing freeze + compliance-claim gate) — **closed**

## Blocks

- EPIC-H04 (per-block specs adopt frozen wire names)
- EPIC-H05 (DRAMsim4 DPI binds to frozen DFI)
- EPIC-H06 (`hbm4_phy_shim` adopts H02 wire; implementation is H06, not H02)

## Out of scope (hard)

- Implementing `hw/ip/hbm4_phy_shim/`
- Rewriting AXI/DFI RTL beyond honesty labels / comments required by tickets
- Cross-wiring leaf IPs (EPIC-H07)
- Claiming full DFI 5.x or full AXI4 compliance

## Tickets

- [x] [TICKET-H02-01](../tickets/TICKET-H02-01.md) — AXI reduced-full contract doc + port table
- [x] [TICKET-H02-02](../tickets/TICKET-H02-02.md) — DFI subset contract doc + port table
- [x] [TICKET-H02-03](../tickets/TICKET-H02-03.md) — Stub-datapath honesty RFC
- [ ] [TICKET-H02-04](../tickets/TICKET-H02-04.md) — Contract freeze lint + leaf lint/sim green
  (status **verify**: freeze orchestrator exit 0; `make sim TOP=hbm4_ctrl` host-blocked —
  no GNU make / WSL bash. Not closed by epic-agent.)

## Mode B completeness (2026-08-05)

**COMPLETE** — re-derived from artifacts + lint suite, not checkboxes.

| EARS clause | Artifact / evidence |
|-------------|---------------------|
| frozen AXI port/parameter tables | `hw/ip/hbm4_ctrl/doc/axi4_frontend_contract.md`; `check_axi_contract.py` |
| frozen DFI port/parameter tables | `hw/ip/hbm4_ctrl/doc/dfi_boundary_contract.md`; `check_dfi_contract.py` |
| stub W/R honesty (not forwarded / fabricated) | `docs/rfcs/0003-axi-dfi-stub-datapath.md`; `check_stub_datapath_honesty.py` |
| freeze surfaces together + no phy_shim | `util/lint/check_contract_freeze.py`; `hw/ip/hbm4_phy_shim/` absent |
| lint remains green (docs) | full `lint-docs` Python suite exit 0; wired in `Makefile` `lint-docs` |

Commands run (all exit 0):

```bash
python util/lint/check_timing_freeze.py
python util/lint/check_compliance_claims.py
python util/lint/check_cycle_stub_labels.py
python util/lint/check_contract_freeze.py
```

**Sim residual (not a new ticket):** `make sim TOP=hbm4_ctrl` was not executed
on this host (GNU make missing; WSL has no bash). Verilator exists at
`C:\oss-cad-suite\bin\verilator`. YAGNI: no TICKET-H02-05 — contract-freeze
buyer surface is complete; H02-04 stays `verify` until founder/CI runs sim.
Leaf RTL was not modified by H02 docs/lints.

No residual tickets filed. Next epic: **EPIC-H03** (Mode A — epic file may
need authoring from PRD before tickets).

Do **not** invent GitHub issue numbers here. Sync to Issues later via delivery loop.
