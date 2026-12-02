---
id: TICKET-H11-03
epic: EPIC-H11
ip: pd
status: closed
gates: G0,G9
---

## Problem

EPIC-H11 EARS clause (3) needs **OpenROAD-vs-iEDA honesty**: a shadow /
delta report path so iEDA is never sole signoff. `cross_flow_delta.py`
and `ieda_sky130.py` already exist, but there is no lint/doc gate that
proves the stranger-facing honesty path (delta vs sole iEDA) and
agents can treat iEDA green as PD complete.

Evidence:

- `pd/sc_flows/cross_flow_delta.py` — walks `**/sc_summary.json`,
  emits markdown delta; soft warn / hard fail thresholds
- `pd/sc_flows/ieda_sky130.py` — Docker second-source; comments cite
  export_control; skip OK if demo scripts missing
- `.github/workflows/asic.yml` — `cross-flow-delta` job after matrix
- H11-01 contract (once landed) must be enforced that delta path is
  the honesty surface — not "iEDA alone signed off"
- No `util/lint/check_pd_cross_flow_honesty.py` (or equivalent)

## Acceptance (EARS)

WHEN a stranger opens the PD honesty surface for OpenROAD vs iEDA, THE
SYSTEM SHALL present (1) a documented shadow / delta path that reuses
`pd/sc_flows/cross_flow_delta.py` (or equivalent) comparing OpenROAD
open-PDK flow(s) vs `ieda_sky130`, (2) explicit statement that iEDA is
**not** sole signoff, AND (3) a python-invokable lint that proves the
delta module + honesty tokens exist — without requiring live iEDA
Docker green on bare Windows, and without claiming commercial shuttle
tapeout.

## Acceptance one-liner (for verify run)

```bash
python util/lint/check_pd_cross_flow_honesty.py
```

## Why it is not a one-liner

Must bind export_control OpenROAD-shadow law to an invokable gate
without false-green on missing Docker, and without inventing a second
delta tool.

## Step: 5 / 5

## Agent prompt

> Implement TICKET-H11-03 for EPIC-H11. Requires H11-01 (and ideally
> H11-02) in tree. Read `docs/epics/EPIC-H11.md`, this ticket,
> `docs/legal/export_control.md`, `pd/sc_flows/cross_flow_delta.py`,
> `pd/sc_flows/ieda_sky130.py`, `.github/workflows/asic.yml`
> cross-flow-delta job, and the H11-01 honesty doc. Laptop-ASCII only.
> No GitHub numbers. No H12. No JEDEC paste. Do **not** weaken
> `check_compliance_claims.py`.
>
> 1. Extend the PD honesty contract with an **OpenROAD shadow / delta**
>    section:
>    - Primary: OpenROAD-driven open-PDK flow (e.g. `sky130`)
>    - Second-source: `ieda_sky130`
>    - Compare via `python pd/sc_flows/cross_flow_delta.py
>      --artifacts <dir> --output <md> [--threshold-pct 10]`
>    - iEDA never sole signoff; commercial PDKs never use iEDA
>    - Skip/absent iEDA demo scripts = OK residual, not a pass for
>      sole-iEDA signoff
> 2. YAGNI: reuse `cross_flow_delta.py`. Do **not** rewrite the
>    reporter. Tiny fix OK if CLI broken; no new parallel delta tool.
> 3. Create `util/lint/check_pd_cross_flow_honesty.py` that exits 0 iff:
>    - `pd/sc_flows/cross_flow_delta.py` exists and is importable /
>      has `main` or CLI entry
>    - `pd/sc_flows/ieda_sky130.py` exists
>    - Honesty doc / contract contains OpenROAD shadow + not-sole-iEDA
>      (or second-source) + `cross_flow_delta` (or delta) vocabulary
>    - Optional: dry-run delta on empty/fixture artefacts must not
>      crash; do **not** require real CI artefacts on bare Windows
>    Fail with path + missing token. No `assert True`.
> 4. Wire into `make lint-docs` after H11-01 contract check (order:
>    contract, open-pdk path, cross-flow honesty, then ready in
>    H11-04).
> 5. Do **not** pull Docker or claim iEDA green in this ticket.
>
> Do **not** add ready.py (H11-04). Do **not** start H12. Do **not**
> vendor iEDA / OSCC code into `hw/vendor/`.
>
> Min verify: acceptance one-liner. Do **not** close. Update
> `Step: N / 5`.
