---
id: TICKET-H07-05
epic: EPIC-H07
ip: hbm4_ctrl_path
status: closed
gates: G0,G5,G7
---

## Problem

Even if H07-01..04 land artifacts, EPIC-H07 Mode B needs one epic-level
python surface that proves subsystem top + three leaf instances +
cross-IP anti-stub test + coverplan exist together, wired into
`make lint-docs`. Today lint-docs stops at H06 `check_phy_shim_ready.py`
and G7 has no orchestrator.

Evidence:

- `Makefile` `lint-docs` — no H07 / leaf-wire ready orchestrator
- No `util/lint/check_leaf_wire_ready.py` (or equivalent)
- IP_HANDOFF G7 still describes integration as zero until this gate flips
- Pre-existing `hbm4_ctrl` leaf-sim debt (training / PMU two fails) has
  no documented residual on an H07 Mode B surface

## Acceptance (EARS)

WHEN `python util/lint/check_leaf_wire_ready.py` runs, THE SYSTEM SHALL
exit 0 only if (1) `hw/subsystems/hbm4_ctrl_path/` exists with a top that
references instances of `addr_map`, `ecc`, and `refresh_mgr`, (2) a
cross-IP `_scNN_` test file + non-empty coverplan exist, (3) a
structural anti-stub check fails the script when any of the three names
is absent from the integration RTL, AND this orchestrator SHALL be
wired into `make lint-docs` — without requiring GNU make / linked DPI
on blocked hosts (honest residual print OK). Document ctrl leaf-sim
48/50 training/PMU debt as OK residual (do not block Mode B). No H08
claim. No `assert True`.

## Acceptance one-liner (for verify run)

```bash
python util/lint/check_leaf_wire_ready.py
```

## Why it is not a one-liner

Must compose H07 surfaces without false-green, keep Makefile/CI honesty
on Windows, and give Mode B a single command that re-derives wiring
from disk — while leaving H08 E2E coverplan and ctrl training/PMU fixes
out of scope unless wiring regresses them.

## Step: 5 / 5

## Agent prompt

> Implement TICKET-H07-05 for EPIC-H07. Requires H07-01..04 artifacts in
> tree (or complete any missing ones first).
>
> 1. Create `util/lint/check_leaf_wire_ready.py` that exits 0 iff **all**
>    of:
>    - `hw/subsystems/hbm4_ctrl_path/` present with RTL/doc naming the
>      integration top
>    - Integration RTL text contains real instance sites for
>      `addr_map`, `ecc` (module), and `refresh_mgr`
>    - Cross-IP dv test with `_scNN_` / `test_scNN_` exists; coverplan
>      non-empty
>    - Anti-stub: if any of the three instance markers is missing,
>      exit non-zero (no vacuous pass)
>    Print short OK summary + honest residuals (make sim host-blocked;
>    ctrl `test_training_inhibits_traffic` /
>    `test_pmu_throttle_on_high_activity` pre-existing debt — do not
>    require those green for this gate).
> 2. Wire into `Makefile` `lint-docs` after H06 phy_shim ready.
> 3. Light-update `docs/process/IP_HANDOFF_CHECKLIST.md` G7 note: H07
>    owns the wire; do not claim SoC-wide G7 beyond ctrl_path.
> 4. Optional only: if a one-liner YAGNI fix for the two ctrl fails is
>    truly local and proven not to expand scope, may land here —
>    default is **document residual**, do not boil the ocean.
> 5. Run min verify: acceptance one-liner.
>
> Do **not** start H08. Do **not** close. Update `Step: N / 5`. After
> verify-close, epic-agent Mode B re-runs this one-liner for EPIC-H07
> completeness.
