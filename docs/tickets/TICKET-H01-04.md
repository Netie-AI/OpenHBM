---
id: TICKET-H01-04
epic: EPIC-H01
ip: hbm4_ctrl
status: closed
gates: G0, G8
---

## Problem

`hbm4_ctrl_pkg.sv` burns cycle stubs (`T_RCD=4`, `T_RAS=10`, `T_RP=4`,
`T_RC=14`) without labeling them as **engineering stubs**, not JEDEC-derived
constants. Epic H01 acceptance requires "no burned false constants in new
RTL" — present stubs are the template agents copy. Without a freeze label +
doc check, the next agent will treat `4` as truth.

Evidence: `hw/ip/hbm4_ctrl/rtl/hbm4_ctrl_pkg.sv:14` (`T_RCD = 4`) and siblings;
`arrival_timeline_cleanroom.md` RTL parameter audit already calls these
"cycle stub" but RTL itself does not say so.

## Acceptance (EARS)

WHEN an agent reads `hbm4_ctrl_pkg` timing parameters, THE SYSTEM SHALL label
each of `T_RCD`, `T_RAS`, `T_RP`, `T_RC` as cycle stubs (not JEDEC / not
`[SEE-SPEC]` burned values), point to `docs/spec/hbm4_timing.adoc`, AND a
lint script SHALL fail if those parameters lose the stub marker comment.

## Acceptance one-liner (for verify run)

```bash
python util/lint/check_cycle_stub_labels.py && make lint
```

## Why it is not a one-liner

Needs RTL comment discipline plus an automated check agents cannot quietly
delete; a drive-by comment without the script will regress on the next PR.

## Step: 3 / 3

## Agent prompt

> Implement TICKET-H01-04 for EPIC-H01. Read `hbm4_ctrl_pkg.sv` and the RTL
> parameter audit table in `docs/spec/arrival_timeline_cleanroom.md`.
>
> 1. Above `T_RCD` / `T_RAS` / `T_RP` / `T_RC` in `hbm4_ctrl_pkg.sv`, add a
>    short block comment: values are **cycle stubs for bring-up**, not JEDEC
>    parametric truth; production path is CSR from `docs/spec/hbm4_timing.adoc`
>    (`[SEE-SPEC]`). Do not change the numeric values in this ticket.
> 2. Create `util/lint/check_cycle_stub_labels.py` that requires each of those
>    four parameter names in `hbm4_ctrl_pkg.sv` to have a nearby (same or
>    preceding 8 lines) marker matching `cycle stub` or `STUB` (case-
>    insensitive). Exit non-zero with file:line if missing. No `assert True`.
> 3. Wire into `make lint` / `lint-docs` alongside the other H01 lint scripts.
>
> Min verify: acceptance one-liner. Scoped RTL comment only — no FSM rewrite,
> no new timing numbers, no JEDEC paste. Do **not** close. Do not start H02.
