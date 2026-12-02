---
id: TICKET-H11-02
epic: EPIC-H11
ip: pd
status: closed
gates: G0,G9
---

## Problem

EPIC-H11 EARS clause (2) needs a **documented, runnable open-PDK SC
path** that can emit a PPA / `sc_summary` artefact for at least one
leaf IP. Flows already exist under `pd/sc_flows/`, but buyer docs do
not freeze "which leaf + which flow + how to get the summary", and
agents invent parallel PD trees or treat missing SiliconCompiler as
failure instead of honest stub/skip.

Evidence:

- `pd/sc_flows/{sky130,asap7,ihp130,freepdk45,runner,common}.py` —
  exist; `write_summary_stub` -> `build/<top>/<flow>/job0/sc_summary.json`
- `make pd FLOW=<pdk> TOP=<ip>` — Makefile target exists
- `.github/workflows/asic.yml` — matrix includes sky130/asap7 +
  `addr_map` (among others)
- No published H11 "one leaf open-PDK path" doc that names the
  stranger-runnable command + artefact path
- Bare Windows may lack SC / OpenROAD — stub/skip must stay honest

## Acceptance (EARS)

WHEN a stranger follows the published open-PDK SC path for one leaf
IP (prefer `addr_map` + `sky130` or `asap7`), THE SYSTEM SHALL present
(1) a documented command via `pd/sc_flows/runner.py` or `make pd`
reusing existing modules (no parallel flow tree), (2) an emitted
`sc_summary.json` (or documented stub/skip status when SC is absent)
under `build/<top>/<flow>/job0/`, AND (3) honesty that this PPA is
**not** tapeout / commercial shuttle signoff — without requiring iEDA
Docker green (H11-03) or full Mode B ready (H11-04).

## Acceptance one-liner (for verify run)

```bash
python util/lint/check_pd_open_pdk_path.py
```

## Why it is not a one-liner

Must bind one leaf + one open PDK to the existing runner without
inventing flows, keep Windows stub honesty, and ban tapeout claims
from a summary file alone.

## Step: 5 / 5

## Agent prompt

> Implement TICKET-H11-02 for EPIC-H11. Requires H11-01 contract in
> tree (or complete it first). Read `docs/epics/EPIC-H11.md`, this
> ticket, `pd/sc_flows/{runner,common,sky130,asap7}.py`, Makefile `pd`
> target, `.github/workflows/asic.yml`, and the H11-01 honesty doc.
> Laptop-ASCII only. No GitHub numbers. No H12. No JEDEC paste. Do
> **not** weaken `check_compliance_claims.py`.
>
> 1. Document the stranger path in the H11-01 contract (or a short
>    sibling section / `pd/README.md` pointer): pick **one** leaf
>    (prefer `addr_map`) and **one** open PDK (`sky130` or `asap7`).
>    Show:
>    - `python -m pd.sc_flows.runner --flow <flow> --top <top>`
>      and/or `make pd FLOW=<flow> TOP=<top>`
>    - Artefact: `build/<top>/<flow>/job0/sc_summary.json`
>    - Host residual: bare Windows may only lint; Docker / CI for
>      heavy PD OK.
> 2. YAGNI: reuse existing `pd/sc_flows/` modules. Do **not** add a
>    new PDK flow. Do **not** invent `pd/orfs_*` commercial paths.
> 3. Create `util/lint/check_pd_open_pdk_path.py` that exits 0 iff:
>    - Documented path exists (tokens: runner or `make pd`; named
>      open flow `sky130` or `asap7`; named leaf `addr_map` or
>      another real `hw/ip/<top>/`; `sc_summary` vocabulary)
>    - `pd/sc_flows/runner.py` + chosen flow module exist
>    - Optional: if a `sc_summary.json` already exists under
>      `build/<top>/<flow>/`, accept; do **not** require a live SC
>      run on bare Windows (print residual if absent)
>    Fail with path + missing token. No `assert True`.
> 4. Optional smoke: if SiliconCompiler importable, may run stub
>    path once; otherwise rely on lint + docs. Do **not** fail CI
>    docs gate on missing Docker/OpenROAD.
> 5. Point H11-01 contract at this path; keep tapeout ban.
>
> Do **not** implement cross_flow_delta gate (H11-03). Do **not** add
> ready.py (H11-04). Do **not** start H12. Do **not** vendor iEDA
> source.
>
> Min verify: acceptance one-liner. Do **not** close. Update
> `Step: N / 5`.
