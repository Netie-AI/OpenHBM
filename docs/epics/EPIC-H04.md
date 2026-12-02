---
id: EPIC-H04
title: Per-block specs, diagrams, scenario traceback
prd: PRD-001
status: closed
tier: foundation
contract_impact: none
appetite: 2 weeks
gates: G0
depends_on: [EPIC-H02, EPIC-H03]
blocks: []
wave: 2
closed: 2026-08-05
mode_b: COMPLETE
---

# EPIC-H04 — Per-block specs, diagrams, scenario traceback

**PRD:** [PRD-001](file:///D:/Netie/Software%20Blueprint/OpenHBM/PRD-001-openhbm-controller-lpu.md)
(`D:\Netie\Software Blueprint\OpenHBM\PRD-001-openhbm-controller-lpu.md`;
repo pointer `docs/prd/PRD-001.md`).

**Depends on:** EPIC-H02 (closed 2026-08-05 — frozen AXI/DFI wire names for
ctrl docs). EPIC-H03 (closed 2026-08-05 — `_scNN_` scenario IDs + named
coverplans; traceback builds on that convention).

**Deferred:** `hbm4_phy_shim` docs/diagrams/coverplan traceback land with
**EPIC-H06**. Do not invent `hw/ip/hbm4_phy_shim/` here.

**Mode B:** COMPLETE 2026-08-05 (EARS re-derived from disk + commands below;
phy_shim remains H06-deferred OK residual).

## Buyer-visible outcome

A founder can open one leaf IP `doc/<ip>.md`, its diagram under
`docs/diagrams/`, and `dv/coverplan.txt`, then traceback a failing
coverplan bin to a named scenario ID **without reading RTL first**.

## Acceptance (EARS)

WHEN a founder opens any of the four leaf IP docs
(`addr_map`, `ecc`, `refresh_mgr`, `hbm4_ctrl`) plus the linked diagram
and coverplan, THE SYSTEM SHALL present a port/parameter table, a
cycle-by-cycle happy-path narrative, a diagram under `docs/diagrams/`,
AND a coverplan-bin to scenario-ID traceback table that resolves every
required bin — enforceable by doc-check lint under `make lint-docs` —
without requiring the reader to open RTL. phy_shim is out of scope until
H06.

## Depends on

- EPIC-H02 (AXI/DFI contract freeze) — **closed**
- EPIC-H03 (scenario IDs + coverplan scoring / false-green kill) — **closed**

## Blocks

- none hard (H05/H06 remain Wave-3; do not cut those tickets here)

## Out of scope (hard)

- `hbm4_phy_shim` IP tree, docs, or diagrams (H06)
- DRAMsim4 DPI (H05)
- Leaf cross-wiring / integration (H07)
- Claiming full JESD270-4A compliance
- Inventing GitHub issue numbers
- Reopening H02/H03

## Tickets

- [x] [TICKET-H04-01](../tickets/TICKET-H04-01.md) — IP doc skeleton (ports + cycle narrative) + lint for four leafs
- [x] [TICKET-H04-02](../tickets/TICKET-H04-02.md) — Per-leaf mermaid diagrams under `docs/diagrams/` + link lint
- [x] [TICKET-H04-03](../tickets/TICKET-H04-03.md) — ecc coverplan ↔ scenario traceback exemplar + lint
- [x] [TICKET-H04-04](../tickets/TICKET-H04-04.md) — Extend traceback to addr_map, refresh_mgr, hbm4_ctrl

Do **not** invent GitHub issue numbers here. Sync to Issues later via delivery loop.

## Mode B evidence (2026-08-05)

Disk re-derive (not checkboxes):

- Four leaf docs have `## Port and parameter table`, `## Cycle narrative`,
  `## Diagram` linking `docs/diagrams/<ip>.mmd`, and `## Scenario traceback`
  tables: `addr_map`, `ecc`, `refresh_mgr`, `hbm4_ctrl`.
- Diagrams present: `docs/diagrams/{addr_map,ecc,refresh_mgr,hbm4_ctrl}.mmd`.
- Coverplans present: `hw/ip/{addr_map,ecc,refresh_mgr,hbm4_ctrl}/dv/coverplan.txt`.
- `make lint-docs` wires `check_ip_doc_skeleton.py`, `check_ip_diagrams.py`,
  `check_coverplan_traceback.py` (Makefile lint-docs target).
- OK residual: `hbm4_phy_shim` deferred to EPIC-H06 (stated in epic Deferred /
  Out of scope).

```
python util/lint/check_ip_doc_skeleton.py      # OK  exit 0
python util/lint/check_ip_diagrams.py          # OK  exit 0
python util/lint/check_coverplan_traceback.py  # OK (all four leafs)  exit 0
python util/lint/check_scenario_ids.py         # OK  exit 0
```
