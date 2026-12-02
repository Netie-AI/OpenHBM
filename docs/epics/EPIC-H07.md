---
id: EPIC-H07
title: Wire leaf IPs into controller path
prd: PRD-001
status: closed
tier: capability
contract_impact: none
appetite: 2 weeks
gates: G0,G2,G5,G7
depends_on: [EPIC-H06]
blocks: [EPIC-H08]
wave: 4
closed: 2026-08-05
mode_b: COMPLETE
---

# EPIC-H07 — Wire leaf IPs into controller path

**PRD:** [PRD-001](file:///D:/Netie/Software%20Blueprint/OpenHBM/PRD-001-openhbm-controller-lpu.md)
(`D:\Netie\Software Blueprint\OpenHBM\PRD-001-openhbm-controller-lpu.md`;
repo pointer `docs/prd/PRD-001.md`).

**Depends on:** EPIC-H06 (closed Mode B 2026-08-05 — `hbm4_phy_shim` leaf +
ctrl <-> shim <-> DRAMsim4 smoke path; H06-04 verify + unloadable Linux
`.so` on bare Windows + `make sim` host-blocked are OK residuals — do not
reopen H06).

**Mode B:** COMPLETE 2026-08-05 (EARS re-derived from disk + python gates
below; make/Verilator host-blocked + ctrl leaf-sim 48/50 training/PMU
debt are OK residuals — prefer Docker `openhbm-sim:local`; do not invent
H08 tickets from this close).

## Buyer-visible outcome

A stranger can open a subsystem (or ctrl-path) top that actually
instantiates `addr_map`, `ecc`, and `refresh_mgr` on the controller path,
run a cross-IP cocotb that **fails** if any of those three is stubbed /
tie-off-only, and read honest leaf/module-count language — without
claiming Phase-1 E2E coverplan green (H08) or LPU attach (H09).

## Acceptance (EARS)

WHEN a stranger runs the epic Mode B python-invokable ready gate (and,
where host allows, Docker `openhbm-sim:local` sim), THE SYSTEM SHALL
present a controller / subsystem path that instantiates `addr_map`,
`ecc`, and `refresh_mgr` (refresh and ECC no longer "present but
unwired"), AND a cross-IP cocotb integration test SHALL fail if any of
those three is stubbed out or replaced by silent tie-offs — without
unlocking H08 E2E coverplan / compliance language or starting H09 LPU
work. Module-count / leaf-count claims SHALL stay honest ("N leaf IPs /
M modules"); update counts only if new modules land. Prefer
python-invokable structural checks; full `make sim` may remain a host
residual if GNU make / WSL bash is absent (same honesty as H05/H06).

## Depends on

- EPIC-H06 (`hbm4_phy_shim` DFI boundary IP) — **closed** (Mode B
  COMPLETE 2026-08-05; verify residuals OK)

## Blocks

- EPIC-H08 (E2E coverplan + still-no-false-compliance)

## Out of scope (hard)

- Phase-1 E2E coverplan green / compliance-claim unlock — H08
- LPU second AXI / QoS / mesh — H09 / H10
- PD signoff path — H11
- Cadence / Synopsys / commercial UVM MCP — H12 PARKED
- Claiming full JESD270-4A compliance
- Inventing GitHub issue numbers
- Pasting redistributable JEDEC table text
- Reopening H01–H06
- Inventing Cadence/Synopsys flows
- Relocating `hbm4_ctrl_dfi_pkg` wholesale

## Known residual (do not block Mode A)

- `hbm4_ctrl` leaf sim historically 48/50 — fails
  `test_training_inhibits_traffic`, `test_pmu_throttle_on_high_activity`.
  Pre-existing debt; wiring tickets do not touch training/PMU paths.
  Document on Mode B close; do **not** invent a compliance claim from
  leaf-sim green. Optional YAGNI fix only if a later ticket proves
  wiring regresses those paths.

## Tickets

- [x] [TICKET-H07-01](../tickets/TICKET-H07-01.md) — Subsystem top skeleton + honesty docs (leaf/module count)
- [x] [TICKET-H07-02](../tickets/TICKET-H07-02.md) — Wire `refresh_mgr` into ctrl path
- [x] [TICKET-H07-03](../tickets/TICKET-H07-03.md) — Wire `ecc` + `addr_map` into ctrl path
- [x] [TICKET-H07-04](../tickets/TICKET-H07-04.md) — Cross-IP cocotb fails if any of three stubbed
- [x] [TICKET-H07-05](../tickets/TICKET-H07-05.md) — Ready checker + lint-docs + Mode B surface

Do **not** invent GitHub issue numbers here. Sync to Issues later via delivery loop.

## Mode B evidence (2026-08-05)

**COMPLETE** — re-derived from artifacts + python gates, not checkboxes.
No H08 tickets filed (E2E coverplan / compliance remain H08).

| EARS clause | Artifact / evidence |
|-------------|---------------------|
| subsystem top instantiates three leafs | `hw/subsystems/hbm4_ctrl_path/rtl/hbm4_ctrl_path.sv`: `u_refresh_mgr`, `u_addr_map`, `u_ecc` (`NOT_YET_WIRED=0`) |
| honesty docs / leaf count | `hw/subsystems/hbm4_ctrl_path/README.md`; `docs/arch/overview.md` (5 leaf IPs; path hosts three instances) |
| cross-IP anti-stub + coverplan | `dv/check_anti_stub.py`; `dv/coverplan.txt` (sc01..sc04 bins); `dv/tests/test_hbm4_ctrl_path_cross_ip.py` |
| Mode B orchestrator + lint-docs | `util/lint/check_leaf_wire_ready.py` in `Makefile` `lint-docs` |
| G7 handoff note | `docs/process/IP_HANDOFF_CHECKLIST.md` G7: H07 owns `hbm4_ctrl_path` wire; no SoC-wide G7 claim |

Commands run (exit codes):

```
python util/lint/check_leaf_wire_ready.py
  # OK exit 0
  # top=.../hbm4_ctrl_path.sv; instances=addr_map,ecc,refresh_mgr;
  # coverplan=...; scNN=...::test_sc01_ctrl_path_anti_stub_instances;
  # anti_stub=OK
  # residual OK: make sim / Verilator host-blocked (prefer Docker)
  # residual OK: hbm4_ctrl leaf-sim 48/50 training/PMU debt
python hw/subsystems/hbm4_ctrl_path/dv/check_anti_stub.py
  # OK exit 0 — refresh_mgr / addr_map / ecc instance sites
python -m pytest hw/subsystems/hbm4_ctrl_path/dv/tests/test_hbm4_ctrl_path_cross_ip.py -q
  # 5 passed exit 0
```

**OK residuals (not new tickets; mirror H05/H06 honesty):**

1. **`make sim` / Verilator host-blocked** — GNU make / WSL bash may be
   absent on bare Windows; prefer python gates + Docker
   `openhbm-sim:local` for cocotb sc04 sim path.
2. **hbm4_ctrl leaf-sim 48/50** — `test_training_inhibits_traffic` /
   `test_pmu_throttle_on_high_activity` pre-existing debt; out of H07
   EARS (wiring does not touch training/PMU); not an H08 compliance
   claim.

No residual tickets filed. Parent may launch **EPIC-H08** Mode A when
ready (do not cut H08 tickets in this Mode B run).
