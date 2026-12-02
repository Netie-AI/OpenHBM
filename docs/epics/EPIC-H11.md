---
id: EPIC-H11
title: PD signoff path (OpenROAD / iEDA honesty)
prd: PRD-001
status: closed
tier: surface
contract_impact: none
appetite: 2 weeks
gates: G0,G8,G9
depends_on: [EPIC-H08]
blocks: [EPIC-H12]
wave: 6
closed: 2026-08-05
mode_b: COMPLETE
---

# EPIC-H11 — PD signoff path (OpenROAD / iEDA honesty)

**PRD:** [PRD-001](file:///D:/Netie/Software%20Blueprint/OpenHBM/PRD-001-openhbm-controller-lpu.md)
(`D:\Netie\Software Blueprint\OpenHBM\PRD-001-openhbm-controller-lpu.md`;
repo pointer `docs/prd/PRD-001.md`).

**Depends on:** EPIC-H08 (closed Mode B 2026-08-05 — Phase-1 E2E
coverplan + still-no-false-compliance; **PRD-001 Phase-1 DoD COMPLETE**).
H09/H10 Wave-5 LPU work is closed and orthogonal; do **not** reopen
H01–H10 unless they block H11 EARS. PRD Wave 6 depends on H08 for the
PD surface.

**Builds on:** existing `pd/sc_flows/` (sky130 / ihp130 / asap7 /
freepdk45 / ieda_sky130 / runner / cross_flow_delta / common),
`docs/legal/export_control.md` (OpenROAD shadow; open PDKs only for
iEDA; commercial PDKs OpenROAD-only), `.github/workflows/asic.yml`,
`make pd FLOW=<pdk> TOP=<ip>`.

**Mode B:** COMPLETE 2026-08-05 (EARS re-derived from disk + python
gates below; PD honesty contract + open-PDK SC path addr_map+sky130 +
OpenROAD-vs-iEDA cross_flow_delta honesty + ready.py in lint-docs +
compliance intact — do **not** claim tapeout / shuttle / H12 commercial
EDA / full JESD; do **not** cut H12 tickets).

## Buyer-visible outcome

A stranger can open a published **PD honesty / signoff** contract that
freezes OpenROAD-primary + iEDA-as-second-source rules, run (or point
to) an open-PDK SC flow that emits a PPA / `sc_summary` artefact for at
least one leaf IP, see an OpenROAD-vs-iEDA shadow / delta honesty path
(not sole-iEDA signoff), and read docs that claim "open-PDK PPA reports
available" **without** claiming commercial shuttle tapeout, Cadence /
Synopsys / UVM (H12), overwrite-queues, or full JESD270-4A compliance.
Not a Phase-1 DoD item. Visible = PPA reports (PRD Wave 6).

## Acceptance (EARS)

WHEN a stranger opens the PD honesty docs and runs the H11 Mode B
python-invokable ready gate, THE SYSTEM SHALL present (1) a published
PD signoff / honesty contract that freezes OpenROAD-primary +
iEDA-as-second-source rules (cite `docs/legal/export_control.md`; open
PDKs only for iEDA; commercial PDKs OpenROAD-only), (2) a runnable
open-PDK SC flow path that can emit a PPA / summary artefact for at
least one leaf IP (reuse `pd/sc_flows/`), (3) OpenROAD-vs-iEDA honesty
(shadow / delta report path via `cross_flow_delta` or equivalent — not
sole iEDA signoff), (4) lint/docs gate + compliance intact (no JEDEC
false claim; no "tapeout ready" / commercial shuttle claim from
open-PDK PPA alone), AND (5) zero weakening of
`check_compliance_claims.py`. Prefer python-invokable checks on bare
Windows; Docker / CI for heavy PD may remain a host residual.

Encodes PRD-001 Wave 6: "PD signoff path (OpenROAD / iEDA honesty);
surface; depends on H08; visible = PPA reports."

## Depends on

- EPIC-H08 (Phase-1 E2E + still-no-false-compliance) — **closed**
  (Mode B COMPLETE 2026-08-05; Phase-1 DoD met)
- Sequencing: EPIC-H10 closed (Wave 5 mesh MVP); H11 starts after
  parent Mode A (this run)

## Blocks

- EPIC-H12 (Cadence / Synopsys / UVM MCP) — **PARKED**; do **not**
  start or cut tickets here
- Not a Phase-1 DoD item (Phase-1 already COMPLETE via H08)

## Out of scope (hard)

- Cadence / Synopsys / commercial UVM MCP — **H12** PARKED
- Claiming commercial shuttle / Europractice / ChipFoundry **tapeout
  ready** from open-PDK PPA alone
- Sole-iEDA signoff (OpenROAD shadow rule stays binding)
- iEDA on commercial PDKs (TSMC / Intel / GF NDA paths)
- Vendoring iEDA / OSCC source into `hw/vendor/` without legal review
- Weakening `util/lint/check_compliance_claims.py` or inventing
  compliance unlock
- Claiming full JESD270-4A compliance
- Inventing GitHub issue numbers
- Pasting redistributable JEDEC table text
- Overwrite-queue "QoS" / silent drop-stomp (founder F8; H09 binding)
- Reopening Phase-1 / H09 / H10 residuals (DPI / ctrl 48/50 / make
  host-blocked) unless they block H11 EARS
- Inventing a parallel PD flow tree that ignores `pd/sc_flows/`
- Full-chip / base-die tapeout PPA as an H11 gate

## Known residual (do not invent fix tickets unless they block H11)

- Heavy PD (SiliconCompiler / OpenROAD / iEDA Docker) may be
  host-blocked on bare Windows; prefer Docker / CI `asic.yml`; Mode B
  uses python-invokable path + honesty lint
- H05-04 / H06-04: DPI lib / unloadable Linux `.so` on bare Windows
- `hbm4_ctrl` leaf sim historically 48/50 — training / PMU debt
- `make sim` host-blocked when GNU make / WSL bash absent
- iEDA sky130 demo scripts may be absent in some Docker image
  revisions (`ieda_sky130` skip is OK residual, not sole-signoff)

Document on Mode B close; do **not** invent a tapeout or compliance
claim from open-PDK PPA green.

## Tickets

- [x] [TICKET-H11-01](../tickets/TICKET-H11-01.md) — PD honesty / signoff contract + lint
- [x] [TICKET-H11-02](../tickets/TICKET-H11-02.md) — Open-PDK SC flow path + sc_summary/PPA for one leaf
- [x] [TICKET-H11-03](../tickets/TICKET-H11-03.md) — OpenROAD shadow vs iEDA delta honesty
- [x] [TICKET-H11-04](../tickets/TICKET-H11-04.md) — Mode B `check_pd_signoff_ready.py` + lint-docs + honesty

Do **not** invent GitHub issue numbers here. Sync to Issues later via delivery loop.

## Mode B evidence (2026-08-05)

**COMPLETE** — re-derived from artifacts + python gates, not checkboxes.
Wave 6 PD signoff honesty / open-PDK PPA surface met with OK residuals
below.
No H12 tickets filed (Cadence / Synopsys / UVM MCP remains PARKED).
Not claiming tapeout / commercial shuttle / full JESD270-4A.

| EARS clause | Artifact / evidence |
|-------------|---------------------|
| (1) PD honesty contract + export rules | `docs/pd/pd_signoff_honesty.md` (OpenROAD primary + iEDA second-source; cite `export_control.md`; tapeout/shuttle/H12 bans); `check_pd_signoff_contract.py` |
| (2) open-PDK SC path one leaf | `addr_map` + `sky130` via `pd/sc_flows/`; `check_pd_open_pdk_path.py` (sc_summary absent on bare host = OK residual) |
| (3) OpenROAD-vs-iEDA honesty | `pd/sc_flows/cross_flow_delta.py` + `ieda_sky130.py`; `check_pd_cross_flow_honesty.py` (empty dry-run ok; not sole-iEDA) |
| (4) lint-docs + no tapeout false claim | `Makefile` `lint-docs` wires contract + open_pdk + cross_flow + ready; honesty doc hard-bans tapeout/shuttle |
| (5) compliance intact | `check_compliance_claims.py` exit 0 (subprocess of ready) |

Commands run (exit codes):

```text
python util/lint/check_pd_signoff_ready.py
# exit 0
# OK pd_signoff_contract=OK; pd_open_pdk_path=OK;
# pd_cross_flow_honesty=OK; compliance=OK
# residual OK: Docker PD / SC / OpenROAD live; iEDA demo skip;
# DPI; make sim; ctrl 48/50

python util/lint/check_pd_signoff_contract.py
# exit 0 — OK (docs/pd/pd_signoff_honesty.md)

python util/lint/check_pd_open_pdk_path.py
# exit 0 — OK (flow=sky130; leaf=addr_map;
# residual: sc_summary.json absent -- bare host OK)

python util/lint/check_pd_cross_flow_honesty.py
# exit 0 — OK (delta=cross_flow_delta.py; ieda=ieda_sky130.py;
# empty dry-run ok)

python util/lint/check_compliance_claims.py
# exit 0 — OK
```

### OK residuals (do not invent fix tickets)

1. **Docker / SiliconCompiler / OpenROAD live** — absent on bare
   Windows; prefer Docker / CI `asic.yml`; not required for Mode B.
2. **iEDA demo skip** — second-source not sole signoff; skip OK on
   bare host; not an H12 commercial claim.
3. **H05-04 / H06-04 DPI** — unloadable Linux `.so` on bare Windows;
   prefer Docker.
4. **`make sim` / Verilator host-blocked** — prefer Docker
   `openhbm-sim:local`.
5. **hbm4_ctrl leaf-sim 48/50** — training / PMU debt; not a tapeout
   claim.

No residual tickets filed. Do **not** start **EPIC-H12** Mode A or cut
H12 tickets (PARKED). Wave 6 H11 closed.
