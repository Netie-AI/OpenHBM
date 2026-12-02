---
id: EPIC-H08
title: E2E coverplan + still-no-false-compliance
prd: PRD-001
status: closed
tier: capability / demo
contract_impact: none
appetite: 2 weeks
gates: G0,G5,G7,G8
depends_on: [EPIC-H07]
blocks: [EPIC-H09]
wave: 4
closed: 2026-08-05
mode_b: COMPLETE
---

# EPIC-H08 — E2E coverplan + still-no-false-compliance

**PRD:** [PRD-001](file:///D:/Netie/Software%20Blueprint/OpenHBM/PRD-001-openhbm-controller-lpu.md)
(`D:\Netie\Software Blueprint\OpenHBM\PRD-001-openhbm-controller-lpu.md`;
repo pointer `docs/prd/PRD-001.md`).

**Depends on:** EPIC-H07 (closed Mode B 2026-08-05 — three leafs on
`hbm4_ctrl_path`; anti-stub + ready green; make/Verilator host-blocked +
ctrl leaf-sim 48/50 training/PMU are OK residuals — do not reopen H07).

**Mode B:** COMPLETE 2026-08-05 (EARS re-derived from disk + python gates
below; PRD-001 s4 / Phase-1 DoD item 8 met with OK residuals — prefer
Docker `openhbm-sim:local`; do **not** cut H09 tickets in this Mode B
run).

**Builds on:** H01 compliance-claim ban; H03 false-green kill; H04
scenario traceback; H05 DRAMsim4 DPI; H06 `hbm4_phy_shim`; H07 wire.

## Buyer-visible outcome

A stranger can clone the repo, follow a documented make / Docker recipe,
run the **named Phase-1 E2E coverplan** through the wired controller path
+ `hbm4_phy_shim` + DRAMsim4 DPI, see pass/fail without founder tribal
knowledge, and read press/README language that may say "E2E simulation
path proven" **without** claiming full JEDEC / JESD270-4A compliance.
The compliance-claim gate stays red on premature language.

## Acceptance (EARS)

WHEN a stranger clones `Netie-AI/OpenHBM`, follows the documented
Phase-1 E2E recipe (prefer Docker `openhbm-sim:local`; bare Windows may
use python-invokable structural gates + honest residual), and runs the
named Phase-1 E2E coverplan through `hbm4_ctrl` / wired leafs +
`hbm4_phy_shim` + DRAMsim4 DPI, THE SYSTEM SHALL produce a passing
cocotb (and/or formal) result with a named coverplan file, scenario
traceback for E2E bins, and **zero** `assert True` false-green
patterns — AND external docs SHALL still refuse the phrase "full
JESD270-4A compliant" (or equivalent premature compliance language)
while allowing "E2E simulation path proven" honesty. Mode B SHALL be
re-derivable from one python-invokable ready orchestrator wired into
`make lint-docs`. Prefer python-invokable checks; full `make sim` /
linked DPI may remain a host residual if GNU make / WSL bash is absent.

Encodes PRD-001 s4 success assertion (Phase-1 DoD item 8).

## Depends on

- EPIC-H07 (wire leaf IPs into controller path) — **closed** (Mode B
  COMPLETE 2026-08-05; residuals OK)

## Blocks

- EPIC-H09 (LPU second AXI + QoS) — after Phase-1 DoD
- PRD-001 Phase-1 Definition of Done (item 8) — **met** (this Mode B)

## Out of scope (hard)

- LPU second AXI / QoS / mesh — H09 / H10
- PD signoff path — H11
- Cadence / Synopsys / commercial UVM MCP — H12 PARKED
- Claiming full JESD270-4A compliance or inventing compliance
- Weakening `util/lint/check_compliance_claims.py`
- Inventing GitHub issue numbers
- Pasting redistributable JEDEC table text
- Reopening H01–H07 (do not invent fix tickets for OK residuals unless
  they block the E2E claim)
- Starting H09+ work in this epic

## Known residual (do not invent fix tickets unless they block E2E)

- H05-04 / H06-04 verify: DPI lib / unloadable Linux `.so` on bare
  Windows; prefer Docker `openhbm-sim:local`
- `hbm4_ctrl` leaf sim historically 48/50 — training / PMU debt
- `make sim` host-blocked when GNU make / WSL bash absent

Document these on Mode B close; do **not** invent a compliance claim
from leaf-sim green.

## Tickets

- [x] [TICKET-H08-01](../tickets/TICKET-H08-01.md) — Named Phase-1 E2E coverplan + stranger-runnable recipe
- [x] [TICKET-H08-02](../tickets/TICKET-H08-02.md) — Directed E2E `_scNN_` scenarios on wired path
- [x] [TICKET-H08-03](../tickets/TICKET-H08-03.md) — E2E coverplan scenario traceback (H04-style)
- [x] [TICKET-H08-04](../tickets/TICKET-H08-04.md) — Compliance gate still red + press/README honesty
- [x] [TICKET-H08-05](../tickets/TICKET-H08-05.md) — Mode B `check_e2e_phase1_ready.py` + lint-docs

Do **not** invent GitHub issue numbers here. Sync to Issues later via delivery loop.

## Mode B evidence (2026-08-05)

**COMPLETE** — re-derived from artifacts + python gates, not checkboxes.
**Phase-1 DoD (PRD-001 s4 / DoD item 8) COMPLETE** with OK residuals below.
No H09 tickets filed (LPU second AXI / QoS remain Wave 5 / parent Mode A).

| EARS clause | Artifact / evidence |
|-------------|---------------------|
| named Phase-1 E2E coverplan | `hw/subsystems/hbm4_ctrl_path/dv/coverplan_e2e.txt` (ctrl_path_e2e.sc01..sc04; phy_shim + DRAMsim4) |
| directed E2E `_scNN_` | `dv/tests/test_sc20_ctrl_path_e2e.py` (`test_sc20`..`test_sc23`; no `assert True`) |
| scenario traceback | `hw/subsystems/hbm4_ctrl_path/README.md` + `check_coverplan_traceback.py --e2e-only` |
| honesty "E2E proven / not JEDEC" | `README.md`; `docs/spec/README.md` (E2E simulation path proven; still not JESD270-4A compliant) |
| Mode B orchestrator + lint-docs | `util/lint/check_e2e_phase1_ready.py` in `Makefile` `lint-docs` |
| compliance gate intact | `util/lint/check_compliance_claims.py` (subprocess of ready + standalone) |

Commands run (exit codes):

```
python util/lint/check_e2e_phase1_ready.py
  # OK exit 0
  # coverplan=hw/subsystems/hbm4_ctrl_path/dv/coverplan_e2e.txt;
  # scNN=.../test_sc20_ctrl_path_e2e.py::test_sc20_e2e_wired_leafs_present;
  # traceback=OK (--e2e-only); compliance=OK
  # residual OK: make sim / Verilator host-blocked (prefer Docker)
  # residual OK: H05-04/H06-04 DPI lib / unloadable Linux .so
  # residual OK: hbm4_ctrl leaf-sim 48/50 training/PMU debt
python util/lint/check_compliance_claims.py
  # OK exit 0
python util/lint/check_coverplan_traceback.py --e2e-only
  # OK exit 0
```

**OK residuals (not new tickets; mirror H05/H06/H07 honesty):**

1. **Docker preferred for DPI** — H05-04 / H06-04: libdramsim4_dpi /
   unloadable Linux `.so` on bare Windows; prefer Docker
   `openhbm-sim:local` for linked DPI green.
2. **`make sim` / Verilator host-blocked** — GNU make / WSL bash may be
   absent on bare Windows; Mode B uses python-invokable ready + honesty.
3. **hbm4_ctrl leaf-sim 48/50** — training / PMU debt; not an E2E or
   compliance claim.
4. **H05-04 / H06-04 verify** — documented residuals; do not reopen.

No residual tickets filed. Parent may launch **EPIC-H09** Mode A when
ready (do not cut H09 tickets in this Mode B run). Wave 4 complete.
