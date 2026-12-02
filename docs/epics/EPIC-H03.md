---
id: EPIC-H03
title: Design+verify co-location + false-green kill
prd: PRD-001
status: closed
tier: boundary
contract_impact: none
appetite: 2 weeks
gates: G0, G5
depends_on: [EPIC-H01]
blocks: []
wave: 2
closed: 2026-08-05
mode_b: COMPLETE
---

# EPIC-H03 — Design+verify co-location + false-green kill

**PRD:** [PRD-001](file:///D:/Netie/Software%20Blueprint/OpenHBM/PRD-001-openhbm-controller-lpu.md)
(`D:\Netie\Software Blueprint\OpenHBM\PRD-001-openhbm-controller-lpu.md`;
repo pointer `docs/prd/PRD-001.md`).

**Depends on:** EPIC-H01 (closed 2026-08-04). EPIC-H02 closed 2026-08-05
(contract freeze); H03 does **not** reopen H02. H02-04 may remain `verify`
(sim host-blocked) — process residual, not in-scope here.

**False-green cite:** Cortex
`docs/subagents_findings/2026-08-03_openhbm-jesd-falsegreen.md`.

**Mode B:** COMPLETE 2026-08-05 (EARS re-derived from disk + commands below;
full `make agent-eval` left as CI-only per epic out-of-scope).

## Buyer-visible outcome

Every ticket under PRD-001 ships cocotb **or** formal **or** a non-vacuous
doc-check; every epic exit requires `make agent-eval` >=80, a named
`dv/coverplan.txt`, and hard-fail on `assert True` / empty-coverplan
false-greens. Scenario IDs appear in cocotb test names. The gate is
provable: an intentional false-green fixture fails; one leaf still scores
>=80 with a real coverplan (harness unit test preferred if local `make`
is blocked).

## Acceptance (EARS)

WHEN an agent closes a ticket or an epic under PRD-001, THE SYSTEM SHALL
require ticket acceptance to name cocotb or formal or a non-vacuous
doc-check (bound in `CLAUDE.md` / `TICKET_CONTRACT.md` / agent-prompt
preamble), SHALL hard-fail agent-eval on `assert True` patterns and empty
`dv/coverplan.txt` (intentional fixture exits non-zero / score 0), SHALL
require scenario IDs in cocotb test names per published convention, AND
SHALL still allow at least one leaf IP with a named coverplan to score
>=80 under the harness scoring path (unit-tested if full `make agent-eval`
is host-blocked).

## Depends on

- EPIC-H01 (clean-room timing + compliance-claim gate) — **closed**

## Blocks

- none as a hard GitHub/file dependency (process binds all later PRD-001
  tickets; H04+ may start after Wave WIP allows — do not invent H04 tickets
  here)

## Out of scope (hard)

- Reopening EPIC-H02 or inventing H02-05
- Implementing phy_shim, DRAMsim4 DPI, or leaf cross-wiring
- Claiming full JESD270-4A compliance
- Inventing GitHub issue numbers
- Full corpus agent-eval re-score of every leaf (one leaf path is enough)

## Tickets

- [x] [TICKET-H03-01](../tickets/TICKET-H03-01.md) — Bind cocotb|formal|doc-check + epic exit gates in CLAUDE / contract / preamble
- [x] [TICKET-H03-02](../tickets/TICKET-H03-02.md) — Harness hard-fail on assert True / empty coverplan + failing fixture
- [x] [TICKET-H03-03](../tickets/TICKET-H03-03.md) — Scenario ID naming convention + lint check
- [x] [TICKET-H03-04](../tickets/TICKET-H03-04.md) — One leaf coverplan scoring path >=80 (harness unit test)

Do **not** invent GitHub issue numbers here. Sync to Issues later via delivery loop.

## Mode B evidence (2026-08-05)

```
python -m pytest tools/agent_eval/tests/test_coverplan_scoring.py -q   # 3 passed
python -m pytest tools/agent_eval/tests/test_false_green_hard_fail.py -q  # 3 passed
python util/lint/check_verify_colocation.py   # OK
python util/lint/check_scenario_ids.py        # OK
```
