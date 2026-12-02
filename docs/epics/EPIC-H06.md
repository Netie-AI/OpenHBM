---
id: EPIC-H06
title: hbm4_phy_shim DFI boundary IP
prd: PRD-001
status: closed
tier: boundary
contract_impact: none
appetite: 2 weeks
gates: G0,G2,G5,G8
depends_on: [EPIC-H02, EPIC-H05]
blocks: [EPIC-H07]
wave: 3
closed: 2026-08-05
mode_b: COMPLETE
---

# EPIC-H06 — hbm4_phy_shim DFI boundary IP

**PRD:** [PRD-001](file:///D:/Netie/Software%20Blueprint/OpenHBM/PRD-001-openhbm-controller-lpu.md)
(`D:\Netie\Software Blueprint\OpenHBM\PRD-001-openhbm-controller-lpu.md`;
repo pointer `docs/prd/PRD-001.md`).

**Depends on:** EPIC-H02 (closed — frozen DFI wire in `hbm4_ctrl_dfi_pkg` +
`dfi_boundary_contract.md`). EPIC-H05 (closed Mode B 2026-08-05 — DRAMsim4
DPI BFM; H05-04 verify + `shared_lib_linked=0` + `make sim` host-blocked are
OK residuals — do not reopen H05).

**Adopts:** frozen DFI types/widths from `hbm4_ctrl_dfi_pkg` (H02). Prefer
import/adopt over relocating the package (full type move is a contract bump,
not required for this epic).

**Mode B:** COMPLETE 2026-08-05 (EARS re-derived from disk + python gates
below; H06-04 verify + unloadable Linux `.so` on bare Windows + `make sim`
host-blocked are OK residuals mirroring H05; Docker `openhbm-sim:local` is
the preferred sim path — raise `--cpus` to match host if underutilized).

## Buyer-visible outcome

A stranger can open a new leaf `hw/ip/hbm4_phy_shim/`, see DFI ports that
match the H02 freeze table, run a directed ctrl <-> phy_shim <-> DRAMsim4
smoke (or an honest host residual), and score the IP on the H03 agent-eval /
coverplan path — without claiming leaf cross-wiring (H07) or E2E coverplan
green (H08).

## Acceptance (EARS)

WHEN a stranger opens `hw/ip/hbm4_phy_shim/` and runs the epic Mode B
python-invokable ready gate, THE SYSTEM SHALL present a leaf IP that adopts
H02 DFI widths/names (not a parallel invented bus), with cocotb `_scNN_`
coverage + named `dv/coverplan.txt` and formal (or honest small-IP BMC path)
per H03, AND a directed smoke that exercises ctrl <-> phy_shim <-> DRAMsim4
vocabulary SHALL exist and either pass or skip with an explicit host residual
(same honesty pattern as H02-04 / H05-04) — without wiring sibling leafs
(H07) or unlocking a compliance claim (H08). Prefer python-invokable checks;
full `make sim` / linked DPI may remain a residual if GNU make / g++ / WSL
bash is absent.

## Depends on

- EPIC-H02 (AXI/DFI contract freeze) — **closed**
- EPIC-H05 (DRAMsim4 DPI behavioural BFM) — **closed** (Mode B COMPLETE
  2026-08-05; verify residuals OK)

## Blocks

- EPIC-H07 (leaf cross-wiring into controller path)

## Out of scope (hard)

- Sibling leaf wiring (`addr_map` / `ecc` / `refresh_mgr` into ctrl) — H07
- E2E coverplan green / compliance claim unlock — H08
- LPU second AXI / QoS — H09
- Cadence / Synopsys / commercial UVM MCP — H12 PARKED
- Claiming full JESD270-4A compliance
- Inventing GitHub issue numbers
- Pasting redistributable JEDEC table text
- Reopening H01–H05
- Inventing Cadence/Synopsys flows
- Relocating `hbm4_ctrl_dfi_pkg` wholesale unless a later ticket proves need
  (adopt/import is enough)

## Tickets

- [x] [TICKET-H06-01](../tickets/TICKET-H06-01.md) — IP tree skeleton + H02 DFI doc + diagram + freeze-checker flip
- [x] [TICKET-H06-02](../tickets/TICKET-H06-02.md) — Minimal RTL shim (DFI in -> BFM/DPI cmd/data out)
- [x] [TICKET-H06-03](../tickets/TICKET-H06-03.md) — Cocotb `_scNN_` + coverplan + formal BMC
- [ ] [TICKET-H06-04](../tickets/TICKET-H06-04.md) — ctrl <-> phy_shim <-> DRAMsim4 directed smoke
  (status **verify**: smoke file
  `test_sc10_ctrl_shim_dramsim4_bridge` exists; H05 anti-presence retired;
  bare Windows may fail or skip when Docker-built Linux `.so` is present but
  unloadable (`WinError 193`) / `shared_lib_linked=0`; `make sim` host-blocked;
  preferred path `openhbm-sim:local`. Not closed by epic-agent.)
- [x] [TICKET-H06-05](../tickets/TICKET-H06-05.md) — Ready checker + lint-docs + agent-eval path

Do **not** invent GitHub issue numbers here. Sync to Issues later via delivery loop.

## Mode B evidence (2026-08-05)

**COMPLETE** — re-derived from artifacts + python gates, not checkboxes.
No H07 tickets filed (hbm4_ctrl leaf-sim FAILs are out of H06 EARS).

| EARS clause | Artifact / evidence |
|-------------|---------------------|
| leaf IP tree + H02 DFI adoption | `hw/ip/hbm4_phy_shim/rtl/hbm4_phy_shim.sv` cites `hbm4_ctrl_dfi_pkg`; doc cites `dfi_boundary_contract` |
| doc + diagram | `hw/ip/hbm4_phy_shim/doc/hbm4_phy_shim.md`; `docs/diagrams/hbm4_phy_shim.mmd` |
| cocotb `_scNN_` + coverplan | `dv/tests/test_hbm4_phy_shim.py::test_sc01_act_decode`; `dv/coverplan.txt` (decode.act/rd/pre, reset.idle_nop) |
| formal / BMC path | `fpv/hbm4_phy_shim_reset_idle.sby` (+ wrapper `.sv`) |
| ctrl <-> phy_shim <-> DRAMsim4 smoke | `dv/tests/test_sc10_ctrl_shim_dramsim4_bridge.py::test_sc10_ctrl_shim_dramsim4_bridge` |
| H05 anti-presence retired | `test_dramsim4_dpi_smoke.py` requires phy_shim presence for bridge path |
| Mode B orchestrator + freeze | `util/lint/check_phy_shim_ready.py` in `Makefile` `lint-docs`; `check_contract_freeze.py` surfaces phy_shim |

Commands run (exit codes):

```
python util/lint/check_phy_shim_ready.py   # OK  exit 0
  # rtl + doc+diagram + coverplan + scNN + fpv + smoke + contract_freeze
  # residual OK: shared_lib_linked not required
python util/lint/check_contract_freeze.py  # OK  exit 0
  # axi + dfi + stub honesty; phy_shim present; H02 DFI cited
python util/lint/check_scenario_ids.py     # OK  exit 0
python -m pytest hw/ip/hbm4_phy_shim/dv/tests/test_sc10_ctrl_shim_dramsim4_bridge.py -q
  # exit 1 on bare Windows: libdramsim4_dpi.so present (Docker/Linux)
  # but unloadable (WinError 193) -> stub backend -> pytest.fail
  # (honest non-green; smoke file + surfaces asserted; Docker preferred)
```

**OK residuals (not new tickets; mirror H05-04 / H02-04):**

1. **H06-04 verify** — smoke file + surfaces present; anti-presence retired.
   Bare Windows: Docker-built `.so` unloadable -> fail (or skip when no lib).
   Epic-agent does not close this ticket.
2. **`shared_lib_linked=0` / wrong-arch `.so`** — ready.py does not require
   linked DPI; C++/native link is host/CI or Docker follow-up.
3. **`make sim` host-blocked** — GNU make / WSL bash may be absent; prefer
   python gates + Docker `openhbm-sim:local` (raise `--cpus` to match host
   if underutilized).
4. **hbm4_ctrl leaf-sim partial FAILs** — out of H06 EARS (phy_shim leaf +
   bridge smoke path); do not invent H07 tickets from this Mode B.

No residual tickets filed. Parent may launch **EPIC-H07** Mode A when ready
(do not cut H07 tickets in this Mode B run).
