---
id: TICKET-H04-04
epic: EPIC-H04
ip: docs-only
status: closed
gates: G0
---

## Problem

EPIC-H04 acceptance is **all four** leaf IPs, not ecc alone. After H04-03,
only ecc has a coverplan ↔ scenario traceback table and lint coverage.
`refresh_mgr` and `hbm4_ctrl` have coverplans but no doc traceback;
`addr_map` has **no** `dv/coverplan.txt` at all, so a founder cannot
traceback a failing bin for that leaf.

Evidence:

- `hw/ip/refresh_mgr/dv/coverplan.txt` — bins exist; `doc/refresh_mgr.md`
  has no traceback table; tests still allowlisted without `scNN`
- `hw/ip/hbm4_ctrl/dv/coverplan.txt` — three bins; no doc traceback
- `hw/ip/addr_map/dv/` — tests exist; **no** `coverplan.txt`
- `check_coverplan_traceback.py` (from H04-03) scoped to ecc only

## Acceptance (EARS)

WHEN `python util/lint/check_coverplan_traceback.py` runs with no IP
filter (all four leafs), THE SYSTEM SHALL exit 0 only if each of
`addr_map`, `ecc`, `refresh_mgr`, and `hbm4_ctrl` has a non-empty
`dv/coverplan.txt`, a Scenario/Coverplan traceback table in
`doc/<ip>.md` covering every bin, and every listed scenario/test pair
resolves in `dv/tests/` — so a founder can traceback a failing bin for
any leaf without reading RTL. phy_shim remains out of scope.

## Acceptance one-liner (for verify run)

```bash
python util/lint/check_coverplan_traceback.py
```

## Why it is not a one-liner

Must add a minimal honest addr_map coverplan (bins that existing tests
already hit or will hit after small `_touch` / rename), rename or map
enough tests to `scNN` for the other leafs without boiling the ocean
(prefer: rename one test per bin or document mapping then rename the
mapped ones; leave unrelated allowlisted tests alone), and widen the
lint without false-greening empty tables. Trap: inventing bins that no
test can hit.

## Step: 5 / 5

## Agent prompt

> Implement TICKET-H04-04 for EPIC-H04. Prefer after H04-03 so
> `check_coverplan_traceback.py` and ecc exemplar exist. Read existing
> coverplans, allowlist, and the three remaining leaf docs/tests. No
> phy_shim. No H05+. YAGNI: do not rename every grandfathered hbm4_ctrl
> test — only those needed to cover each coverplan bin with a `scNN`
> scenario.
>
> 1. **addr_map:** create `hw/ip/addr_map/dv/coverplan.txt` with a small
>    set of real bins (e.g. default passthrough, region commit, handshake
>    backpressure) matching behaviour already tested. Add `_touch` (or
>    equivalent) in the mapped tests if coverage.xml is how bins are
>    produced; if addr_map has no coverage writer yet, minimal writer
>    patterned on ecc is OK. Add traceback table to
>    `hw/ip/addr_map/doc/addr_map.md`. Rename mapped tests to `scNN`.
> 2. **refresh_mgr:** add traceback table mapping every coverplan.bin;
>    rename or add `scNN` tests so each bin has a resolving scenario;
>    remove those rows from the allowlist.
> 3. **hbm4_ctrl:** same for the three bins in coverplan.txt (map to
>    existing directed tests that already name those coverpoints if
>    present; else rename the closest tests). Traceback in
>    `hbm4_ctrl.md`. Keep stub honesty (H02) in notes.
> 4. Widen `check_coverplan_traceback.py` default to all four leafs;
>    keep `--ip` for single-IP debug. Ensure `make lint-docs` runs the
>    all-four check.
> 5. Re-run `python util/lint/check_scenario_ids.py` (green). Do not
>    close. Update `Step: N / 5`.
>
> Min verify: acceptance one-liner + `python util/lint/check_scenario_ids.py`.
> Do not invent phy_shim coverplan. Do not start H05/H06 tickets.
