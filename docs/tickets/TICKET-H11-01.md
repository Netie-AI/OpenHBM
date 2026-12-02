---
id: TICKET-H11-01
epic: EPIC-H11
ip: pd
status: closed
gates: G0,G8
---

## Problem

PRD-001 Wave 6 / EPIC-H11 require a **published PD honesty / signoff**
contract that freezes OpenROAD-primary + iEDA-as-second-source and bans
tapeout claims from open-PDK PPA alone. Today export rules live only in
`docs/legal/export_control.md`; there is **no** buyer-facing PD signoff
freeze surface, no lint that tokens those rules for H11, and agents can
claim "PD done / tapeout ready" from `sc_summary.json` or sole iEDA.

Evidence:

- `docs/legal/export_control.md` — OpenROAD shadow; open PDKs only for
  iEDA; commercial PDKs OpenROAD-only (exists; not an H11 contract lint)
- No `docs/pd/` or `pd/*/doc/` PD honesty / signoff contract (Glob:
  only `pd/cells/README.md`, `pd/chiplet/ipl3d/README.md`)
- `Makefile` `lint-docs` — ends at H10 `check_lpu_mesh_mvp_ready.py`;
  no PD honesty / signoff gate
- No `util/lint/check_pd_signoff_contract.py` (or equivalent)
- Blueprint PRD-001 Wave 6: EPIC-H11 surface; visible = PPA reports;
  depends on H08
- `tools/agent_eval/README.md` — agent-eval is not the tapeout bar;
  PD signoff is separate (not frozen as H11 buyer surface)

## Acceptance (EARS)

WHEN a stranger opens the PD honesty / signoff contract surface, THE
SYSTEM SHALL present (1) OpenROAD-primary + iEDA-as-second-source
vocabulary with an explicit cite / pointer to
`docs/legal/export_control.md`, (2) open-PDK-only iEDA + commercial
PDKs OpenROAD-only rules, (3) an explicit ban on "tapeout ready" /
commercial shuttle claim from open-PDK PPA alone, AND (4) honesty that
this is **not** Phase-1 DoD and **not** full JESD270-4A compliance —
without running heavy PD (H11-02) or claiming H12 commercial EDA.

## Acceptance one-liner (for verify run)

```bash
python util/lint/check_pd_signoff_contract.py
```

## Why it is not a one-liner

Irreversible narrative: if PD honesty is undefined, H11-02..04 inherit
either "sc_summary exists => tapeout" or sole-iEDA signoff. Must freeze
OpenROAD shadow + no-tapeout-from-open-PPA before wiring flow gates.

## Step: 5 / 5

## Agent prompt

> Implement TICKET-H11-01 for EPIC-H11. Read `docs/epics/EPIC-H11.md`,
> this ticket, `docs/legal/export_control.md`, `pd/sc_flows/ieda_sky130.py`
> header comments, PRD-001 Wave 6 H11 line (Blueprint +
> `docs/prd/PRD-001.md`), and `util/lint/check_lpu_mesh_mvp_contract.py`
> as lint pattern. Laptop-ASCII only. No GitHub numbers. No H12. No
> JEDEC paste. Do **not** weaken `check_compliance_claims.py`. Do **not**
> invent overwrite-queues. Do **not** reopen H05-04/H06-04 DPI or ctrl
> 48/50.
>
> 1. Publish PD honesty / signoff contract. Prefer
>    `docs/pd/pd_signoff_honesty.md` (create `docs/pd/` if needed) **or**
>    a short top-level under `pd/README.md` with a one-line pointer from
>    `docs/arch/overview.md` / README — one canonical freeze surface.
>    Title it **PD signoff honesty** clearly.
> 2. Include:
>    - Freeze banner: Wave-6 surface; depends on H08; not Phase-1 DoD;
>      visible = PPA reports.
>    - OpenROAD-primary; iEDA second-source only; cite
>      `docs/legal/export_control.md`.
>    - Open PDKs only for iEDA (sky130 / ihp130 / asap7 / freepdk45);
>      commercial PDKs OpenROAD-only (no iEDA in loop).
>    - Hard ban: no "tapeout ready" / Europractice / ChipFoundry /
>      commercial shuttle claim from open-PDK PPA alone.
>    - Reuse `pd/sc_flows/` — do not invent a parallel flow tree.
>    - Deferred / out: H12 commercial EDA; full-chip base-die tapeout
>      as H11 gate; vendoring iEDA source without legal review.
> 3. Optional short RFC — YAGNI: skip if the contract doc alone names
>    the freeze + bans.
> 4. Create `util/lint/check_pd_signoff_contract.py` that exits 0 iff
>    the contract surface exists and contains (case-insensitive where
>    noted): OpenROAD primary / shadow; iEDA second-source (or not
>    sole signoff); open PDK + commercial OpenROAD-only (or export
>    control cite); tapeout / shuttle ban or equivalent honesty; not
>    Phase-1 DoD or not full JESD (or compliance honesty). Fail with
>    path + missing token. No `assert True`.
> 5. Wire into `make lint-docs` after H10 mesh ready (keep order
>    stable).
> 6. Light-touch `docs/arch/overview.md` and/or root README: point to
>    PD honesty; do **not** claim tapeout.
>
> Do **not** invent new SC flow modules (H11-02 reuses existing). Do
> **not** add cross_flow_delta gate (H11-03). Do **not** add ready.py
> (H11-04). Do **not** start H12. Do **not** run heavy Docker PD unless
> needed for doc examples (prefer stubs).
>
> Min verify: acceptance one-liner. Do **not** close. Update
> `Step: N / 5`.
