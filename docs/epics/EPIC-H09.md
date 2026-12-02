---
id: EPIC-H09
title: LPU second AXI + QoS (no overwrite-queues)
prd: PRD-001
status: closed
tier: capability
contract_impact: additive
appetite: 2 weeks
gates: G0,G2,G5,G7,G8
depends_on: [EPIC-H08]
blocks: [EPIC-H10]
wave: 5
closed: 2026-08-05
mode_b: COMPLETE
---

# EPIC-H09 — LPU second AXI + QoS (no overwrite-queues)

**PRD:** [PRD-001](file:///D:/Netie/Software%20Blueprint/OpenHBM/PRD-001-openhbm-controller-lpu.md)
(`D:\Netie\Software Blueprint\OpenHBM\PRD-001-openhbm-controller-lpu.md`;
repo pointer `docs/prd/PRD-001.md`).

**Depends on:** EPIC-H08 (closed Mode B 2026-08-05 — Phase-1 E2E
coverplan + still-no-false-compliance; **PRD-001 Phase-1 DoD COMPLETE**
with OK residuals — do not reopen H01–H08 unless they block H09 EARS).

**Builds on:** H02 AXI/DFI contract freeze + RFC 0003 stub datapath
honesty; H08 Phase-1 E2E path. Founder **F8**: second AXI with real QoS
classes, never silent overwrite-queues.

**Mode B:** COMPLETE 2026-08-05 (EARS re-derived from disk + python gates
below; F8 overwrite ban published; dual slave + port_arb anti-stomp +
coverplan_qos / scNN green; compliance intact — do **not** cut H10
tickets in this Mode B run).

## Buyer-visible outcome

A stranger can open the published dual-AXI contract, see a second AXI
port (LPU-facing) with the same reduced-full honesty as the host port,
run QoS class scenarios that prove **priority / bandwidth** scheduling
without silent drop/stomp (anti overwrite-queue), and read docs that
claim second-port QoS attach **without** claiming LPU mesh (H10), PD
(H11), commercial EDA (H12), or full JESD270-4A compliance.

## Acceptance (EARS)

WHEN a stranger opens the dual-AXI / LPU-port contract and runs the
H09 Mode B python-invokable ready gate (and, where host allows, Docker
`openhbm-sim:local` cocotb for named second-port QoS scenarios), THE
SYSTEM SHALL present (1) a published second AXI port adopting the
frozen H02 reduced-full subset + RFC 0003 stub W/R honesty (contract
bump documented if wires move; separate from any LPU consumer),
(2) RTL with two AXI slave surfaces carrying real QoS class fields
(priority / bandwidth), (3) arbitration / scheduling that **backpressures
or queues without silently overwriting** in-flight traffic, proven by
anti overwrite-queue `_scNN_` tests + named coverplan, AND (4) zero
weakening of `check_compliance_claims.py`. Prefer python-invokable
checks; full `make sim` / Verilator may remain a host residual.

Encodes PRD-001 Wave 5 / F8 (second AXI + real QoS; overwrite-queues
explicitly out of scope).

## Depends on

- EPIC-H08 (Phase-1 E2E + still-no-false-compliance) — **closed**
  (Mode B COMPLETE 2026-08-05; Phase-1 DoD met)

## Blocks

- EPIC-H10 (LPU mesh / tile fabric MVP) — after this epic
- Not a Phase-1 DoD item (Phase-1 already COMPLETE)

## Out of scope (hard)

- **Overwrite-queue "QoS"** that silently drops or stomps traffic
  (founder F8 hard reject)
- LPU mesh / multi-tile fabric — **H10**
- PD signoff path — **H11**
- Cadence / Synopsys / commercial UVM MCP — **H12** PARKED
- Weakening `util/lint/check_compliance_claims.py` or inventing
  compliance unlock
- Claiming full JESD270-4A compliance
- Inventing GitHub issue numbers
- Pasting redistributable JEDEC table text
- Reopening Phase-1 residuals (DPI / ctrl 48/50 / make host-blocked)
  unless they block H09 EARS
- Inventing a parallel bus that ignores H02 AXI honesty
- Implementing the LPU consumer / RedMulE tile itself (H10+)

## Known residual (do not invent fix tickets unless they block H09)

- H05-04 / H06-04: DPI lib / unloadable Linux `.so` on bare Windows;
  prefer Docker `openhbm-sim:local`
- `hbm4_ctrl` leaf sim historically 48/50 — training / PMU debt
- `make sim` host-blocked when GNU make / WSL bash absent

Document on Mode B close; do **not** invent a compliance or mesh claim
from dual-port green.

## Tickets

- [x] [TICKET-H09-01](../tickets/TICKET-H09-01.md) — Dual-AXI / LPU-port contract + F8 ban (additive to H02)
- [x] [TICKET-H09-02](../tickets/TICKET-H09-02.md) — RTL second AXI slave surface + QoS class fields
- [x] [TICKET-H09-03](../tickets/TICKET-H09-03.md) — Multi-port QoS arb (no overwrite / stomp)
- [x] [TICKET-H09-04](../tickets/TICKET-H09-04.md) — Cocotb `_scNN_` + coverplan for second-port QoS
- [x] [TICKET-H09-05](../tickets/TICKET-H09-05.md) — Mode B `check_lpu_axi_qos_ready.py` + lint-docs + honesty

Do **not** invent GitHub issue numbers here. Sync to Issues later via delivery loop.

## Mode B evidence (2026-08-05)

**COMPLETE** — re-derived from artifacts + python gates, not checkboxes.
Wave 5 / F8 dual-AXI + real QoS met with OK residuals below.
No H10 tickets filed (LPU mesh remains parent-owned Mode A).

| EARS clause | Artifact / evidence |
|-------------|---------------------|
| (1) published dual-AXI / Port-1 + F8 ban | `hw/ip/hbm4_ctrl/doc/axi4_frontend_contract.md` (Dual-AXI / Port 1; Overwrite-queue ban F8); `check_dual_axi_contract.py` |
| (2) two AXI slaves + QoS class fields | `hbm4_ctrl_chan_top.sv`: `u_axi_host` + `u_axi_lpu` (2x `hbm4_ctrl_axi4_slave`); `awqos`/`arqos` -> `qos_class_o` |
| (3) anti-stomp arb + coverplan / scNN | `hbm4_ctrl_port_arb.sv` (`u_port_arb`); `dv/coverplan_qos.txt` (qos.sc42..sc45); `test_qos_anti_overwrite.py` (sc41..sc45; 7 passed) |
| (4) compliance intact + lint-docs | `check_compliance_claims.py`; ready + dual contract wired in `Makefile` `lint-docs` |

Commands run (exit codes):

```text
python util/lint/check_lpu_axi_qos_ready.py
# exit 0
# OK dual_axi_contract=OK; dual_slave=hw/ip/hbm4_ctrl/rtl/hbm4_ctrl_chan_top.sv(2);
# anti_stomp=.../test_qos_anti_overwrite.py(+3); coverplan=.../coverplan_qos.txt;
# scNN=...::test_sc41_qos_anti_overwrite_model; compliance=OK

python util/lint/check_dual_axi_contract.py
# exit 0 — OK (hw/ip/hbm4_ctrl/doc/axi4_frontend_contract.md)

python util/lint/check_compliance_claims.py
# exit 0 — OK

python -m pytest hw/ip/hbm4_ctrl/dv/tests/test_qos_anti_overwrite.py -q
# exit 0 — 7 passed
```

### OK residuals (do not invent fix tickets)

1. **H05-04 / H06-04 DPI** — unloadable Linux `.so` on bare Windows;
   prefer Docker `openhbm-sim:local` for linked DPI green.
2. **`make sim` / Verilator host-blocked** — GNU make / WSL bash may be
   absent on bare Windows; Mode B uses python-invokable ready + honesty.
3. **hbm4_ctrl leaf-sim 48/50** — training / PMU debt; not an H09 or
   mesh claim.
4. Full-chip cocotb for QoS bins — prefer Docker; directed pytest model
   + RTL surface is the Mode B proof on bare Windows.

No residual tickets filed. Parent may launch **EPIC-H10** Mode A when
ready (do not cut H10 tickets in this Mode B run). Wave 5 H09 closed.
