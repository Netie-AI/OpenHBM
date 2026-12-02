---
id: TICKET-H03-01
epic: EPIC-H03
ip: docs-only
status: closed
gates: G0, G5
---

## Problem

PRD-001 verification law and `docs/process/TICKET_CONTRACT.md` already say
every ticket ships cocotb **or** formal **or** a doc-check, and every epic
exit needs agent-eval >=80 + named coverplan + no `assert True` false-greens.
Agents that only read `CLAUDE.md` s8/s14 and `docs/agent-prompts/_preamble.md`
do **not** see that binding: s14 says run agent-eval >=80 but does not require
per-ticket verify co-location; the preamble never mentions coverplan,
`assert True` ban, or epic-exit hard verify.

Evidence:

- `CLAUDE.md` s8 — DV layout / coverage; no ticket-shipment rule
- `CLAUDE.md` s14 — agent-eval >=80 only; no coverplan / false-green / co-location
- `docs/agent-prompts/_preamble.md:49-51` — score >=80; no coverplan / assert ban
- `docs/process/TICKET_CONTRACT.md` — has the rule, but agents skip process docs
- False-green cite: Cortex `2026-08-03_openhbm-jesd-falsegreen.md`

## Acceptance (EARS)

WHEN an agent reads `CLAUDE.md` s8 or s14 and the shared agent-prompt
preamble, THE SYSTEM SHALL state that every ticket acceptance includes
cocotb or formal or a non-vacuous doc-check, that epic exit requires
agent-eval >=80 with a named `dv/coverplan.txt`, and that `assert True` /
empty-coverplan patterns are forbidden false-greens — AND a lint script
SHALL fail if those required phrases are removed.

## Acceptance one-liner (for verify run)

```bash
python util/lint/check_verify_colocation.py
```

## Why it is not a one-liner

Must keep three surfaces (`CLAUDE.md`, `TICKET_CONTRACT.md`, `_preamble.md`)
aligned without duplicating the whole contract, and add a non-vacuous
doc-check agents cannot delete quietly. Phrase drift across files is the trap.

## Step: 4 / 4

## Agent prompt

> Implement TICKET-H03-01 for EPIC-H03. Read `CLAUDE.md` s8/s14,
> `docs/process/TICKET_CONTRACT.md`, `docs/agent-prompts/_preamble.md`,
> and PRD-001 s7 verification law.
>
> 1. Extend `CLAUDE.md` s8 (or a short s8.4) and s14 with explicit rules:
>    - Ticket acceptance **must** include cocotb **or** formal **or** a
>      non-vacuous doc-check (cite `TICKET_CONTRACT.md`).
>    - Epic exit / PR: `make agent-eval` score >=80, **named**
>      `hw/ip/<ip>/dv/coverplan.txt`, hard-fail on `assert True` and empty
>      coverplan (cite EPIC-H03 / false-green finding).
>    Laptop-ASCII only.
> 2. Extend `docs/agent-prompts/_preamble.md` with the same three bullets
>    (ticket co-location, named coverplan, assert-True / empty-coverplan ban).
> 3. If `TICKET_CONTRACT.md` already states these, add a one-line cross-link
>    to CLAUDE s14 / EPIC-H03 — do not rewrite the whole contract.
> 4. Create `util/lint/check_verify_colocation.py` that exits 0 iff:
>    - `CLAUDE.md` contains (case-insensitive) tokens roughly:
>      `cocotb`, `formal`, `coverplan`, `assert True` (as a banned pattern
>      mention), and `80`
>    - `_preamble.md` contains `coverplan` and `assert True` (ban mention)
>    - `TICKET_CONTRACT.md` still contains `cocotb` and `False-green`
>    Fail with file + missing token. No `assert True` vacuous pass in the
>    script itself.
> 5. Wire into `make lint-docs` after the H02 contract-freeze check.
>
> Min verify: acceptance one-liner. Do **not** change harness behaviour
> (that is H03-02). Do **not** close. Update `Step: N / 4`.
