---
id: TICKET-H03-03
epic: EPIC-H03
ip: docs-only
status: closed
gates: G0, G2
---

## Problem

PRD-001 / EPIC-H03 require scenario IDs in cocotb test names so coverplan
bins and docs can traceback to a named scenario. Current leaf tests use
free-form names (`test_default_mode_passthrough`, `test_region_commit_...`)
with no scenario token. There is no lint or harness check, so agents keep
shipping untraceable tests.

Evidence:

- `hw/ip/addr_map/dv/tests/test_addr_map.py` — `test_default_mode_passthrough`,
  etc.; no `scNN` token
- `hw/ip/ecc/dv/coverplan.txt` — bin names exist; test function names do not
  carry scenario IDs
- No `util/lint/check_scenario_ids.py` (or equivalent)

## Acceptance (EARS)

WHEN `make lint-docs` (or the scenario-id checker) runs, THE SYSTEM SHALL
fail if any non-allowlisted cocotb test function under `hw/ip/*/dv/tests/`
lacks a scenario ID token matching the published convention
(`_scNN_` or `test_scNN_` with two+ digits), AND at least one real leaf
test file SHALL demonstrate a compliant name (rename or add one directed
case — prefer `ecc` or `refresh_mgr`).

## Acceptance one-liner (for verify run)

```bash
python util/lint/check_scenario_ids.py
```

## Why it is not a one-liner

Must invent a stable convention, grandfather existing debt without silent
permanent bypass, and prove the checker catches a missing-ID case. Renaming
every historical test in one run is out of scope — allowlist + one compliant
example is the YAGNI path.

## Step: 4 / 4

## Agent prompt

> Implement TICKET-H03-03 for EPIC-H03. Read PRD-001 H03 text,
> `docs/process/TICKET_CONTRACT.md`, and one leaf test file
> (`hw/ip/ecc/dv/tests/` or `refresh_mgr`).
>
> 1. Document the convention in `TICKET_CONTRACT.md` (short subsection) and
>    one line in `CLAUDE.md` s8: cocotb test function names MUST include
>    `_scNN_` (NN = two+ digits) or start with `test_scNN_`. Example:
>    `test_sc01_clean_roundtrip`. Scenario IDs are repo-local, not JEDEC.
> 2. Create `util/lint/check_scenario_ids.py`:
>    - Scan `hw/ip/*/dv/tests/test_*.py` for `async def test_*` / `def test_*`
>    - Fail on any test name that lacks the scenario token **unless** listed
>      in `util/lint/scenario_id_allowlist.txt` (one `path::test_name` per
>      line; `#` comments OK)
>    - Populate the allowlist with **current** non-compliant names so the
>      checker exits 0 today after step 3
>    - Self-check: if a name is on the allowlist **and** already compliant,
>      warn or fail (prevent stale allowlist growth)
> 3. Make **one** leaf test compliant (rename preferred over duplicate):
>    e.g. ecc `test_*` -> `test_sc01_...` matching a coverplan bin theme.
>    Remove that name from the allowlist.
> 4. Wire into `make lint-docs`.
>
> Do **not** mass-rename all leaf suites. Do **not** invent JEDEC scenario
> numbers. Do **not** close. Update `Step: N / 4`.
>
> Min verify: acceptance one-liner.
