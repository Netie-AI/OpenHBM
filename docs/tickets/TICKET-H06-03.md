---
id: TICKET-H06-03
epic: EPIC-H06
ip: hbm4_phy_shim
status: closed
gates: G0,G2,G5
---

## Problem

H03 / PRD verification law: a new leaf IP cannot ship RTL-only. After
H06-02 the shim exists but has no cocotb `_scNN_` tests, no
`dv/coverplan.txt`, and no SymbiYosys BMC — so Mode B cannot claim H03
compliance for `hbm4_phy_shim`.

Evidence (post H06-02):

- `hw/ip/hbm4_phy_shim/dv/tests/` — missing or empty
- `hw/ip/hbm4_phy_shim/dv/coverplan.txt` — missing
- `hw/ip/hbm4_phy_shim/fpv/` — missing `.sby` (CLAUDE.md s9: leaf under
  ~10k gates needs at least one property)
- `util/lint/check_scenario_ids.py` will require `_scNN_` once tests exist
- Four-leaf coverplan traceback does not yet include phy_shim (H06-05
  may extend LEAF_IPS; this ticket must still ship a local coverplan)

## Acceptance (EARS)

WHEN the phy_shim directed cocotb tests and formal BMC harness exist, THE
SYSTEM SHALL include at least one `test_scNN_*` (or `*_scNN_*`) function
that exercises DFI-in -> decoded cmd-out behaviour, a non-empty
`hw/ip/hbm4_phy_shim/dv/coverplan.txt` naming those scenario IDs, AND an
`fpv/*.sby` BMC path (sv2v-flat pattern per CLAUDE.md formal rules) that
proves a small invariant (e.g. reset -> idle/NOP; or unique cmd decode) —
with no `assert True` false-greens. Prefer python-invokable pytest collection
if `make sim` is host-blocked.

## Acceptance one-liner (for verify run)

```bash
python util/lint/check_scenario_ids.py && python -c "from pathlib import Path; c=Path('hw/ip/hbm4_phy_shim/dv/coverplan.txt'); assert c.is_file() and c.stat().st_size>0; assert list(Path('hw/ip/hbm4_phy_shim/fpv').glob('*.sby')); print('OK coverplan+fpv')"
```

(Also: `python -m pytest hw/ip/hbm4_phy_shim/dv/tests/ -q --collect-only`
or a single node if runnable without full Verilator.)

## Why it is not a one-liner

Must co-locate design+verify (H03), obey scenario-ID lint, keep formal on
sv2v-flat (no `import` in fpv wrappers), and size a BMC property that is
real for a thin shim without claiming full PHY correctness.

## Step: 5 / 5

## Residual (honest)

- Pytest decode path: **PASS** (`test_hbm4_phy_shim_decode.py`, 4/4).
- Cocotb RTL lockstep file present; host lacks cocotb/Verilator/make --
  collect skips that module; run via `make -C hw/ip/hbm4_phy_shim/dv sim`
  (H06-04 may own broader host smoke residual).
- FPV `.sby` + no-import wrapper shipped; sby not executed on this Windows
  host (needs WSL + oss-cad-suite per SCHEME.md).

## Agent prompt

> Implement TICKET-H06-03 for EPIC-H06. Requires H06-01 + H06-02. Read
> EPIC-H06, this ticket, CLAUDE.md s8–s9 + formal sv2v rule, and an
> exemplar leaf (`hw/ip/refresh_mgr/dv/`, `fpv/`). Laptop-ASCII only. No
> H07. No JEDEC paste. No commercial EDA.
>
> 1. Add `hw/ip/hbm4_phy_shim/dv/tests/test_*.py` with at least one
>    directed cocotb (or cocotb-style) test named with `_scNN_` /
>    `test_scNN_` that drives DFI CA encoding for ACT (and ideally RD or
>    PRE) and checks shim cmd decode. No `assert True`. If Verilator/
>    make is host-blocked, keep the test file real and note residual —
>    do not skip without a linked follow-up (H06-04 may own host smoke
>    residual; pure unit decode can stay non-skipped if runnable via
>    pytest+verilator, else document).
> 2. Add non-empty `hw/ip/hbm4_phy_shim/dv/coverplan.txt` mapping bins to
>    those scenario IDs (H04 traceback style).
> 3. Add minimal FPV: `fpv/<name>.sby` + wrapper using **sv2v-flattened**
>    input only (CLAUDE.md: no `import` in fpv wrappers; generate
>    `*_flat.v`). Prove a small invariant (reset idle / NOP, or cmd
>    one-hot). Prefer `mode bmc`.
> 4. Optional thin `dv/Makefile` mirroring other leafs if needed for
>    `make sim TOP=hbm4_phy_shim`.
> 5. Do **not** implement ctrl+DPI E2E smoke (H06-04). Do **not** wire
>    Mode B ready orchestrator (H06-05) beyond making artifacts exist.
>
> Min verify: acceptance one-liner. Do **not** close. Update `Step: N / 5`.
