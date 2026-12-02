---
id: TICKET-H04-03
epic: EPIC-H04
ip: ecc
status: closed
gates: G0
---

## Problem

Coverplan bins exist for `ecc`, and H03 added `_scNN_` naming plus an
allowlist, but a founder still cannot map a failing bin to a scenario
without opening RTL or guessing which cocotb test owns the bin. Only
`test_sc01_clean_roundtrip` is compliant; other ecc tests remain
grandfathered with no doc traceback table.

Evidence:

- `hw/ip/ecc/dv/coverplan.txt` — bins
  `ecc_mode.{clean_roundtrip,single_bit,single_symbol,double_symbol,ecc_parity_bit}`
- `hw/ip/ecc/dv/tests/test_ecc.py` — `test_sc01_clean_roundtrip` touches
  `clean_roundtrip`; `test_single_bit_flip` etc. lack `scNN` and are on
  `util/lint/scenario_id_allowlist.txt`
- `hw/ip/ecc/doc/ecc.md` — no coverplan ↔ scenario table
- No `util/lint/check_coverplan_traceback.py`

## Acceptance (EARS)

WHEN a founder opens `hw/ip/ecc/doc/ecc.md` and
`hw/ip/ecc/dv/coverplan.txt`, THE SYSTEM SHALL present a traceback table
mapping **every** coverplan bin to a scenario ID (`scNN`) and a cocotb
test function name, AND `python util/lint/check_coverplan_traceback.py`
(ecc scope) SHALL exit 0 only if every bin in `coverplan.txt` appears in
that table and every listed scenario ID / test name is consistent with
`dv/tests/` (rename remaining ecc tests to `_scNN_` / `test_scNN_` and
drop their allowlist rows where renamed).

## Acceptance one-liner (for verify run)

```bash
python util/lint/check_coverplan_traceback.py --ip ecc
```

## Why it is not a one-liner

Must define a parseable table format the lint can read, rename tests
without breaking cocotb Makefile discovery, and keep bin names identical
to `coverplan.txt` / `_touch()` strings. Trap: inventing scenario IDs
that do not match any test, or claiming traceback while leaving bins
unmapped.

## Step: 5 / 5

## Agent prompt

> Implement TICKET-H04-03 for EPIC-H04 (ecc exemplar only). Read
> `hw/ip/ecc/dv/coverplan.txt`, `hw/ip/ecc/dv/tests/test_ecc.py`,
> `util/lint/check_scenario_ids.py`, `util/lint/scenario_id_allowlist.txt`,
> `docs/process/TICKET_CONTRACT.md` scenario section, and
> `hw/ip/ecc/doc/ecc.md`. No other IPs. No phy_shim. No H05+.
>
> 1. Add a `## Scenario traceback` (or `## Coverplan traceback`) section
>    to `hw/ip/ecc/doc/ecc.md` with a markdown table columns at least:
>    `bin` | `scenario` | `test` | `notes`
>    - `bin` = exact `coverpoint.bin` from coverplan.txt
>    - `scenario` = `scNN` (two+ digits)
>    - `test` = cocotb function name
>    One row per coverplan bin (all five bins).
> 2. Rename remaining ecc cocotb tests to include `_scNN_` or
>    `test_scNN_` (e.g. sc02 single_bit … sc05 ecc_parity_bit). Keep
>    `_touch` bin names unchanged. Remove renamed entries from
>    `scenario_id_allowlist.txt`. Re-run
>    `python util/lint/check_scenario_ids.py` (must stay green).
> 3. Add `util/lint/check_coverplan_traceback.py`:
>    - `--ip ecc` (default ecc for this ticket) reads
>      `hw/ip/<ip>/dv/coverplan.txt` and `doc/<ip>.md` traceback table.
>    - Fail if any coverplan bin missing from the table.
>    - Fail if a listed `test` is not defined as `async def <test>` /
>      `def <test>` in `dv/tests/*.py`.
>    - Fail if listed `scenario` is not present in the test name
>      (`_scNN_` or `test_scNN_`).
>    - Ignore comment/blank lines in coverplan.txt.
> 4. Wire into `make lint-docs` (ecc-only invocation OK for now;
>    H04-04 widens).
> 5. Do **not** invent addr_map coverplan or other-IP tables. Do not
>    close. Update `Step: N / 5`.
>
> Min verify: acceptance one-liner + `python util/lint/check_scenario_ids.py`.
