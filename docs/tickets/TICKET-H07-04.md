---
id: TICKET-H07-04
epic: EPIC-H07
ip: hbm4_ctrl_path
status: closed
gates: G0,G2,G5,G7
---

## Problem

Even after H07-02/03 instantiate the three leafs, Mode B cannot trust
wiring unless a cross-IP test **fails** when any of `addr_map`, `ecc`,
or `refresh_mgr` is stubbed out / replaced by tie-offs. Today there is
no subsystem cocotb and G7 remains explicitly "integration is zero".

Evidence:

- No `hw/subsystems/**/dv/tests/` cross-IP suite (pre this ticket)
- `docs/process/IP_HANDOFF_CHECKLIST.md` G7 — "Today: cross-IP
  integration is **zero**"
- H06 phy_shim smoke deliberately does **not** wire sibling leafs
- Leaf-only suites (`test_addr_map.py`, `test_ecc.py`,
  `test_refresh_mgr.py`) do not prove parent instantiation

## Acceptance (EARS)

WHEN the cross-IP integration cocotb (or python structural+sim hybrid)
runs, THE SYSTEM SHALL pass only if the integration top exercises the
wired path with all three leafs present as real instances, AND the same
suite (or a paired checker invoked by the test) SHALL fail or refuse
green if any of `addr_map`, `ecc`, or `refresh_mgr` is stubbed /
absent / tie-off-only — with `_scNN_` scenario ID(s) and a named
coverplan entry for the integration path. Prefer Docker
`openhbm-sim:local` for sim; on bare Windows prefer a python-invokable
anti-stub structural check plus honest skip/fail residual for full
Verilator if host-blocked. No `assert True`. No H08 E2E coverplan claim.

## Acceptance one-liner (for verify run)

```bash
python -c "from pathlib import Path; import re
tests=list(Path('hw/subsystems').rglob('test_*.py'))+list(Path('hw').rglob('*cross*ip*.py'))+list(Path('hw').rglob('*ctrl_path*test*.py'))
assert tests, 'missing cross-IP test file'
blob='\\n'.join(p.read_text(encoding='utf-8', errors='replace') for p in tests)
assert re.search(r'_sc\\d{2}_|test_sc\\d{2}_', blob), 'need _scNN_ scenario'
for name in ('addr_map','ecc','refresh_mgr'):
 assert name in blob, name
print('OK cross-IP test surfaces', [str(p) for p in tests])"
```

(Plus, when Docker/sim available: run the named test and confirm a
deliberate stub mutation fails — document command in ticket Step notes.)

## Why it is not a one-liner

Must co-locate verify with the subsystem (H03 law), kill false-greens
from "instance commented out still passes", keep scenario-ID lint, and
stay YAGNI (directed smoke, not full H08 E2E coverplan).

## Step: 5 / 5

## Implementer notes (do not close -- verify run owns close)

- Added `hw/subsystems/hbm4_ctrl_path/dv/`: structural `check_anti_stub.py`,
  pytest `test_sc01..sc03` cross-IP suite, cocotb `test_sc04` + Makefile,
  named `coverplan.txt` (no empty / no H08 claim).
- Anti-stub fails if any of `u_addr_map` / `u_ecc` / `u_refresh_mgr` is
  commented out or ports are constant-tied; `--mutate-stub` proves negative.
- Verify (this run): anti-stub exit 0; mutate u_ecc/u_addr_map/u_refresh_mgr
  exit 0 (negative OK); pytest 5 passed; acceptance one-liner OK.
- Residual: Docker `openhbm-sim:local` / Verilator probe hung on bare
  Windows host -- sc04 cocotb not executed here; commands in `dv/README.md`.
- Status remains **open** until a different run verifies.

## Agent prompt

> Implement TICKET-H07-04 for EPIC-H07. Requires H07-01..03 wiring in
> tree. Read `docs/epics/EPIC-H07.md`, this ticket,
> `docs/process/TICKET_CONTRACT.md`, H03 false-green ban, and one leaf
> cocotb exemplar. Laptop-ASCII only. No H08 Phase-1 E2E coverplan
> claim. No JEDEC paste. No commercial EDA. Prefer Docker
> `openhbm-sim:local` for sim acceptance.
>
> 1. Add cross-IP cocotb under
>    `hw/subsystems/hbm4_ctrl_path/dv/tests/` (preferred) with at least
>    one `test_scNN_*` that elaborates/drives the integration top and
>    checks observable behaviour that depends on all three leafs being
>    real (e.g. refresh pending path + mapped address + ECC sideband /
>    instance probe — YAGNI but non-vacuous).
> 2. Anti-stub: include a python check or parametrized negative path
>    such that removing/stubbing any one of the three instances makes
>    the gate fail (file-level AST/instance scan is OK if full sim is
>    host-blocked — but must not be `assert True`). Document how to
>    prove the negative in Docker.
> 3. Add/extend `dv/coverplan.txt` for the subsystem with bins mapped to
>    the new scenario ID(s). No empty coverplan.
> 4. Do **not** unlock compliance language. Do **not** start H08. Do
>    **not** add ready.py yet (H07-05 may wrap this).
>
> Min verify: acceptance one-liner; capture Docker/sim residual honestly.
> Do **not** close. Update `Step: N / 5`.
