---
id: EPIC-H10
title: LPU mesh / tile fabric MVP
prd: PRD-001
status: closed
tier: capability
contract_impact: additive
appetite: 2 weeks
gates: G0,G2,G5,G7,G8
depends_on: [EPIC-H09]
blocks: [EPIC-H11]
wave: 5
closed: 2026-08-05
mode_b: COMPLETE
---

# EPIC-H10 — LPU mesh / tile fabric MVP

**PRD:** [PRD-001](file:///D:/Netie/Software%20Blueprint/OpenHBM/PRD-001-openhbm-controller-lpu.md)
(`D:\Netie\Software Blueprint\OpenHBM\PRD-001-openhbm-controller-lpu.md`;
repo pointer `docs/prd/PRD-001.md`).

**Depends on:** EPIC-H09 (closed Mode B 2026-08-05 — dual-AXI + F8 QoS;
no overwrite-queues; Port-1 `lpu_*` + `u_port_arb` green). Do **not**
reopen H01–H09 unless they block H10 EARS. F8 overwrite ban remains
binding via H09 — do **not** invent overwrite-queues.

**Builds on:** H09 Port-1 LPU AXI slave + QoS arb; H02 reduced-full AXI
honesty + RFC 0003 stub W/R; Phase-1 path (H07/H08) unchanged.

**Mode B:** COMPLETE 2026-08-05 (EARS re-derived from disk + python gates
below; mesh MVP contract + stub master + N_TILE=2 generate + coverplan
sc50/sc51 mesh->Port-1 + lint-docs ready; compliance intact — do **not**
claim RedMulE / 16-tile; do **not** cut H11 tickets in this Mode B run).

## Buyer-visible outcome

A stranger can open a published **mesh MVP** contract that names a tiny
tile count (N>=2 stub LPU masters) driving controller **Port-1**, run
named `_scNN_` / coverplan scenarios that prove second-port traffic
arrives **via the mesh** (not only TB-direct Port-1 drive), and read
docs that claim "minimal LPU mesh exercises Port-1" **without**
claiming RedMulE / 4x4 TileLink-C production fabric, PD (H11),
commercial EDA (H12), overwrite-queues, or full JESD270-4A compliance.
Not a Phase-1 DoD item.

## Acceptance (EARS)

WHEN a stranger opens the LPU mesh MVP contract and runs the H10 Mode B
python-invokable ready gate (and, where host allows, Docker
`openhbm-sim:local` cocotb for named mesh->Port-1 scenarios), THE
SYSTEM SHALL present (1) a published MVP contract that freezes what
ships now (N>=2 stub tiles / masters attaching to Port-1; F8 still
binding) vs what is deferred (full RedMulE multi-die / 16-tile
TileLink-C fabric), (2) RTL with a stub LPU master surface that can
drive `hbm4_ctrl` Port-1 AXI (`lpu_*`), (3) a tiny mesh / generate of
N>=2 tiles so "mesh" is not a single master rename, (4) cocotb
`_scNN_` + named coverplan proving second-port exercise **via mesh**,
AND (5) zero weakening of `check_compliance_claims.py`. Prefer
python-invokable checks on bare Windows; full `make sim` / Verilator
may remain a host residual.

Encodes PRD-001 Wave 5: "Minimal LPU mesh that exercises the second
port; not Phase-1 DoD."

## Depends on

- EPIC-H09 (LPU second AXI + QoS) — **closed** (Mode B COMPLETE
  2026-08-05)

## Blocks

- EPIC-H11 (PD signoff path) — sequencing only; H11 depends on H08 in
  PRD and is **not** started here
- Not a Phase-1 DoD item (Phase-1 already COMPLETE via H08)

## Out of scope (hard)

- **Full production mesh** — 16-tile RedMulE + SFPU + baby cores +
  TileLink-C 4x4 NoC (`docs/agent-prompts/accel_core.md` aspirational)
- Overwrite-queue "QoS" / silent drop-stomp (founder F8; H09 binding)
- PD signoff path — **H11**
- Cadence / Synopsys / commercial UVM MCP — **H12** PARKED
- Weakening `util/lint/check_compliance_claims.py` or inventing
  compliance unlock
- Claiming full JESD270-4A compliance
- Inventing GitHub issue numbers
- Pasting redistributable JEDEC table text
- Reopening Phase-1 / H09 residuals (DPI / ctrl 48/50 / make
  host-blocked) unless they block H10 EARS
- Replacing H09 dual-slave / port_arb with a parallel bus that ignores
  H02 / F8 honesty
- Vendoring PULP RedMulE or building `compute_ss` multi-die fabric

## Known residual (do not invent fix tickets unless they block H10)

- H05-04 / H06-04: DPI lib / unloadable Linux `.so` on bare Windows;
  prefer Docker `openhbm-sim:local`
- `hbm4_ctrl` leaf sim historically 48/50 — training / PMU debt
- `make sim` host-blocked when GNU make / WSL bash absent

Document on Mode B close; do **not** invent a compliance or
production-mesh claim from MVP green.

## Tickets

- [x] [TICKET-H10-01](../tickets/TICKET-H10-01.md) — Mesh / tile MVP contract + honesty (MVP vs deferred)
- [x] [TICKET-H10-02](../tickets/TICKET-H10-02.md) — Stub LPU master RTL driving Port-1 AXI
- [x] [TICKET-H10-03](../tickets/TICKET-H10-03.md) — Tiny mesh interconnect (N>=2 tiles)
- [x] [TICKET-H10-04](../tickets/TICKET-H10-04.md) — Cocotb `_scNN_` + coverplan mesh->Port-1
- [x] [TICKET-H10-05](../tickets/TICKET-H10-05.md) — Mode B `check_lpu_mesh_mvp_ready.py` + lint-docs

Do **not** invent GitHub issue numbers here. Sync to Issues later via delivery loop.

## Mode B evidence (2026-08-05)

**COMPLETE** — re-derived from artifacts + python gates, not checkboxes.
Wave 5 mesh MVP met with OK residuals below.
No H11 tickets filed (PD signoff remains parent-owned Mode A).
Not claiming RedMulE / 16-tile TileLink-C.

| EARS clause | Artifact / evidence |
|-------------|---------------------|
| (1) published MVP vs deferred + Port-1 / F8 | `hw/ip/lpu_mesh/doc/lpu_mesh.md` (MVP N>=2 stub tiles; deferred RedMulE / 16-tile); `check_lpu_mesh_mvp_contract.py` |
| (2) stub LPU master -> Port-1 AXI | `hw/ip/lpu_mesh/rtl/lpu_stub_master.sv` (edge AXI master toward `lpu_*`) |
| (3) N>=2 mesh generate (not single-master rename) | `hw/ip/lpu_mesh/rtl/lpu_mesh_top.sv` (`N_TILE=2`, `g_tile` generate + EDGE_TILE mux) |
| (4) coverplan + scNN mesh->Port-1 | `dv/coverplan.txt` (`mesh.sc50`/`mesh.sc51`); `test_lpu_mesh.py` (`test_sc50_*`/`test_sc51_*`; 2 passed) |
| (5) compliance intact + lint-docs | `check_compliance_claims.py`; contract + ready wired in `Makefile` `lint-docs` |

Commands run (exit codes):

```text
python util/lint/check_lpu_mesh_mvp_ready.py
# exit 0
# OK mesh_mvp_contract=OK; stub=hw/ip/lpu_mesh/rtl/lpu_stub_master.sv;
# mesh_top=hw/ip/lpu_mesh/rtl/lpu_mesh_top.sv(N_TILE=2);
# coverplan=hw/ip/lpu_mesh/dv/coverplan.txt;
# scNN=.../test_lpu_mesh.py::test_sc50_two_tile_elaborate; compliance=OK

python util/lint/check_lpu_mesh_mvp_contract.py
# exit 0 — OK (hw/ip/lpu_mesh/doc/lpu_mesh.md)

python util/lint/check_compliance_claims.py
# exit 0 — OK

python -m pytest hw/ip/lpu_mesh/dv/tests/test_lpu_mesh.py -q -k "sc50 or sc51"
# exit 0 — 2 passed
```

### OK residuals (do not invent fix tickets)

1. **H05-04 / H06-04 DPI** — unloadable Linux `.so` on bare Windows;
   prefer Docker `openhbm-sim:local` for linked DPI green.
2. **`make sim` / Verilator host-blocked** — GNU make / WSL bash may be
   absent on bare Windows; Mode B uses python-invokable ready + honesty.
3. **hbm4_ctrl leaf-sim 48/50** — training / PMU debt; not an H10 or
   RedMulE / H11 claim.
4. Full-chip cocotb for mesh bins — prefer Docker; directed pytest
   structural + mesh-edge model is the Mode B proof on bare Windows.

No residual tickets filed. Parent may launch **EPIC-H11** Mode A when
ready (do not cut H11 tickets in this Mode B run). Wave 5 H10 closed.
