---
id: TICKET-H01-02
epic: EPIC-H01
ip: docs-only
status: closed
gates: G0
---

## Problem

There is **no** CI or doc-lint gate that fails PRs claiming full JESD270-4A /
full JEDEC compliance. PRD-001 out-of-scope and the Cortex false-green finding
(`2026-08-03_openhbm-jesd-falsegreen.md`) ban that claim until E2E + DRAMsim4
+ phy_shim exist — but `.github/workflows/lint.yml` only runs verible / ruff /
hjson. A PR can merge with "JESD270-4A compliant" in README or docs unchecked.

Evidence: `rg` over `.github` finds zero compliance-claim checks; README
bibtex still says `JEDEC-compliant` (fixed under H01-03, but the **gate** must
exist independently).

## Acceptance (EARS)

WHEN a PR or working tree contains the forbidden claim phrases
`JESD270-4A compliant` or `full JEDEC compliance` (or close variants) outside
an explicit deny/allowlist of negative honesty lines, THE SYSTEM SHALL fail
`make lint` / CI lint with a non-zero exit and a message naming the file:line.

## Acceptance one-liner (for verify run)

```bash
python util/lint/check_compliance_claims.py --self-test && python util/lint/check_compliance_claims.py
```

## Why it is not a one-liner

Need allowlist for honest negatives ("not ... compliant"), fixture proving a
planted false claim fails, and CI wiring — a one-line grep in a PR description
will rot.

## Step: 5 / 5

## Agent prompt

> Implement TICKET-H01-02 for EPIC-H01. Read
> `D:\Cortex\docs\subagents_findings\2026-08-03_openhbm-jesd-falsegreen.md`,
> PRD-001 out-of-scope (no full compliance claim), and
> `docs/process/TICKET_CONTRACT.md` false-green ban.
>
> 1. Create `util/lint/check_compliance_claims.py` that scans tracked text under
>    `README.md`, `docs/**`, `CLAUDE.md`, `AGENTS.md`, `Plan.md` (skip
>    `docs/tickets/`, `docs/epics/`, `docs/subagents_findings/`, and this
>    script's own fixture dir if any).
> 2. **Forbidden** (case-insensitive) unless on an allowlist line:
>    - `JESD270-4A compliant`
>    - `full JEDEC compliance`
>    - `full JESD270-4A compliance`
>    - `JEDEC-compliant` / `JEDEC compliant` as a positive product claim
> 3. **Allowlist** lines that contain honesty negators within ~40 chars:
>    `not`, `never`, `without`, `until`, `no `, `non-`, `un-`, `refuse`,
>    `do not claim`, `scaffold`. Document the rule in a 10-line module docstring.
> 4. `--self-test` mode: write a temp string / fixture that **must** fail, and
>    an honest negative that **must** pass; exit non-zero if the detector is
>    inverted. No `assert True`.
> 5. Wire into `make lint` (after verible or via `lint-docs`) and add a job
>    step in `.github/workflows/lint.yml` that runs the script.
>
> Note: if tree currently fails the scan (e.g. bibtex), either leave the
> failure visible for H01-03 to fix, or temporarily allowlist only with a
> `# TODO(H01-03)` comment that H01-03 removes — prefer leaving red until
> H01-03 if both tickets run in order.
>
> Min verify: acceptance one-liner above. Do **not** close. Do not start H02.
