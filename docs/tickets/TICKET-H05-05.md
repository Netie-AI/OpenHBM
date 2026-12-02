---
id: TICKET-H05-05
epic: EPIC-H05
ip: dramsim4
status: closed
gates: G0,G8
---

## Implement note (2026-08-05)

- Added `util/lint/check_dramsim4_ready.py`: lock rev non-zero +
  `third_party/dramsim3_ref/` non-empty + offline `VENDOR.lock.json` match
  (dramsim3_ref only; full `vendor.py --verify` skipped because it walks
  every lock and sibling vendors are not refreshed) + subprocess
  timing-bind + dpi-surface + sc40 smoke file discovery + README ban on
  `Phase-0 scaffolding only`. No `assert True`. Does not require linked
  shared lib (dpi_surface residual OK).
- Wired into `Makefile` `lint-docs` after H04 coverplan check.
- README: H05-05 Mode B gate marked shipped; forthcoming line removed.
- Min verify: `python util/lint/check_dramsim4_ready.py` -> exit **0**.
- Residual (honest, not a Mode B fail): `shared_lib_linked=0` / no
  g++/clang++; `make sim TOP=hbm4_ctrl` host-blocked (H02-04 / H05-04
  pattern). Leave `status: open` for a different verify-close run.

## Problem

Even if H05-01..04 land artifacts, EPIC-H05 Mode B needs one epic-level
python surface that proves vendor + timing bind + DPI surface + smoke file
exist together, wired into `make lint-docs` so agents cannot drop a gate.
Today Makefile `lint-docs` has no dramsim4 checks.

Evidence:

- `Makefile` `lint-docs` — H01..H04 checkers only; no dramsim4 / vendor
  refresh verify for `dramsim3_ref`
- No `util/lint/check_dramsim4_ready.py` (or equivalent orchestrator)
- README may drift again to "scaffold only" without a guard
- Full `make sim` may stay host-blocked; Mode B must still have a runnable
  assertion on Windows without inventing commercial EDA

## Acceptance (EARS)

WHEN `python util/lint/check_dramsim4_ready.py` runs, THE SYSTEM SHALL exit 0
only if (1) `dramsim3_ref` lock is non-zero and `third_party/dramsim3_ref/`
exists, (2) timing-bind and DPI-surface checkers pass, (3) the directed
DPI smoke test file with `_scNN_` exists, and (4) README no longer claims
Phase-0 scaffolding only as shipped status — AND this orchestrator SHALL be
wired into `make lint-docs`.

## Acceptance one-liner (for verify run)

```bash
python util/lint/check_dramsim4_ready.py
```

## Why it is not a one-liner

Must compose H05 surfaces without re-opening RTL, keep false-green ban, and
give Mode B a single command that does not depend on GNU make when the host
is blocked — while still wiring Makefile for CI/WSL.

## Step: 4 / 4

## Agent prompt

> Implement TICKET-H05-05 for EPIC-H05. Requires H05-01..04 artifacts already
> in tree (or complete them first if batched after their verify).
>
> 1. Create `util/lint/check_dramsim4_ready.py` that exits 0 iff **all** of:
>    - `hw/vendor/dramsim3_ref.lock.hjson` rev is not all-zeros
>    - `third_party/dramsim3_ref/` exists and is non-empty
>    - `util/lint/check_dramsim4_timing_bind.py` passes (subprocess)
>    - `util/lint/check_dramsim4_dpi_surface.py` passes (subprocess)
>    - Smoke test path exists under `hw/ip/hbm4_ctrl/dv/tests/` with
>      `_scNN_` / `test_scNN_` in a function name related to dramsim4/dpi
>    - `hw/vip/dramsim4/README.md` does **not** contain the exact status
>      phrase `Phase-0 scaffolding only` (or equivalent sole-scaffold claim)
>    Print a short OK summary. No `assert True`.
> 2. Wire it into `Makefile` `lint-docs` after the H04 checks.
> 3. Optionally invoke `python util/vendor.py --verify` for `dramsim3_ref`
>    if that path is cheap/offline-safe; skip network refresh in lint.
> 4. Run min verify: acceptance one-liner. Capture any `make sim` residual
>    honestly (do not fail Mode B solely on missing GNU make if python
>    gates pass — note residual like H02-04).
>
> Do **not** implement phy_shim or start H06. Do **not** close. Update
> `Step: N / 4`. After verify-close, epic-agent Mode B re-runs this
> one-liner for EPIC-H05 completeness.
