---
id: TICKET-H08-03
epic: EPIC-H08
ip: docs-only
status: closed
gates: G0
---

## Problem

H04 shipped leaf-IP coverplan traceback under `hw/ip/*/doc/` and
`check_coverplan_traceback.py`. Phase-1 E2E bins (H08-01/02) live on
the subsystem path and have **no** Scenario/Coverplan traceback table,
so a founder cannot map a failing E2E bin to a scenario without reading
RTL — the PRD s4 / H08 acceptance gap F5 called out ("scaffold in H04;
E2E proof in H08").

Evidence:

- `util/lint/check_coverplan_traceback.py` — default IPs are leafs under
  `hw/ip/` only; no `hbm4_ctrl_path` / E2E coverplan path
- `hw/subsystems/hbm4_ctrl_path/README.md` — no Scenario/Coverplan
  traceback table for E2E bins
- H07 `dv/coverplan.txt` is cross-IP only; E2E coverplan (H08-01) has
  no doc traceback once scenarios land

## Acceptance (EARS)

WHEN `python util/lint/check_coverplan_traceback.py` (or an extended
E2E mode / companion check) runs for Phase-1 E2E bins, THE SYSTEM SHALL
exit 0 only if every named E2E coverplan bin appears in a
Scenario/Coverplan traceback table (subsystem README or doc) and each
listed scenario/test pair resolves under `dv/tests/` — so a founder can
traceback a failing E2E bin without reading RTL. Leaf H04 checks remain
green. No compliance claim unlock.

## Acceptance one-liner (for verify run)

```bash
python util/lint/check_coverplan_traceback.py
```

(Plus any E2E extension flag/path the ticket adds — must exit 0 with
E2E bins covered; document the exact command in the ticket Step notes
when implemented.)

## Why it is not a one-liner

Extending H04 lint to subsystem E2E without false-greening empty tables
or inventing bins that no `scNN` test resolves is the trap. Must keep
leaf checks intact and avoid claiming JEDEC from traceback alone.

## Step: 5 / 5

### Step notes
- Step 1: Scenario traceback table in
  `hw/subsystems/hbm4_ctrl_path/README.md` — all four
  `ctrl_path_e2e.sc01`..`sc04` bins map to sc20..sc23 /
  `test_sc20_e2e_*`..`test_sc23_e2e_*`.
- Step 2: `util/lint/check_coverplan_traceback.py` — default = 5 leafs +
  E2E; `--ip` leaf-only; `--e2e-only` subsystem only. Shared
  `check_coverplan_surface`.
- Step 3: `make lint-docs` still invokes the same script (message now
  H04/H08); E2E covered by default invocation (no second recipe).
- Step 4: no compliance / ready.py changes.
- Step 5 verify (exit 0):
  ```bash
  python util/lint/check_coverplan_traceback.py
  ```
  Also confirmed: `--e2e-only` exit 0; `--ip ecc` exit 0 (leaf mode).
- Status remains **open** (do not close; verify run is separate).

## Agent prompt

> Implement TICKET-H08-03 for EPIC-H08. Prefer after H08-01/02 so E2E
> coverplan bins and `_scNN_` tests exist. Read
> `util/lint/check_coverplan_traceback.py`, H04-04 ticket, and
> subsystem docs. Laptop-ASCII. No H09+. No JEDEC paste. Do **not**
> weaken `check_compliance_claims.py`.
>
> 1. Add a Scenario/Coverplan traceback table covering **every** Phase-1
>    E2E coverplan bin (prefer `hbm4_ctrl_path` README or
>    `doc/hbm4_ctrl_path.md`). Map bin -> scenario -> test function.
> 2. Extend `check_coverplan_traceback.py` (or add a thin companion
>    invoked from the same script / lint-docs) so E2E bins are checked
>    the same honesty way as leaf bins. Keep `--ip` leaf mode working.
> 3. Ensure `make lint-docs` still runs the leaf check; wire E2E
>    extension if not already covered by the same invocation.
> 4. Do **not** change press/README compliance honesty beyond traceback
>    (H08-04). Do **not** add ready.py (H08-05). Do **not** invent
>    bins with no resolving test.
>
> Min verify: acceptance one-liner (+ E2E extension command if split).
> Do **not** close. Update `Step: N / 5`.
