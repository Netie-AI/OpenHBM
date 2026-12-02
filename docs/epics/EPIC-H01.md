---
id: EPIC-H01
title: Clean-room timing freeze + compliance-claim gate
prd: PRD-001
status: closed
tier: foundation
contract_impact: none
appetite: 2 weeks
gates: G0, G8
depends_on: []
blocks: [EPIC-H02]
wave: 1
closed: 2026-08-04
---

# EPIC-H01 — Clean-room timing freeze + compliance-claim gate

**PRD:** [PRD-001](file:///D:/Netie/Software%20Blueprint/OpenHBM/PRD-001-openhbm-controller-lpu.md)
(`D:\Netie\Software Blueprint\OpenHBM\PRD-001-openhbm-controller-lpu.md`;
repo pointer `docs/prd/PRD-001.md`).

**False-green cite:** Cortex
`docs/subagents_findings/2026-08-03_openhbm-jesd-falsegreen.md`.

## Buyer-visible outcome

A stranger can open the timing doc and README, understand that OpenHBM is
**not** full JESD270-4A compliant, and see that every numeric timing source
is clean-room / `[SEE-SPEC]` / CSR — in under 10 minutes. CI refuses PRs that
claim full compliance before E2E + DRAMsim4 + phy_shim.

## Acceptance (EARS)

WHEN a stranger clones `Netie-AI/OpenHBM` and opens `docs/spec/hbm4_timing.adoc`
plus the README honesty line, THE SYSTEM SHALL present `hbm4_timing.adoc` as
the only numeric timing source, keep exact values as `[SEE-SPEC]` or
CSR-programmable, cross-link named arrival events without pasting JEDEC
tables, AND fail CI/doc-lint on phrases that claim full JESD270-4A /
full JEDEC compliance before the E2E+DRAMsim4+phy_shim gate exists.

## Depends on

- none (Wave 1 foundation)

## Blocks

- EPIC-H02 (DFI / AXI contract freeze) — Mode A done; tickets in flight

## Tickets

- [x] [TICKET-H01-01](../tickets/TICKET-H01-01.md) — Timing freeze + arrival cross-links
- [x] [TICKET-H01-02](../tickets/TICKET-H01-02.md) — Compliance-claim ban CI
- [x] [TICKET-H01-03](../tickets/TICKET-H01-03.md) — README / bibtex stranger honesty
- [x] [TICKET-H01-04](../tickets/TICKET-H01-04.md) — Cycle-stub honesty labels

## Mode B completeness (2026-08-04)

**COMPLETE** — re-derived from artifacts, not checkboxes.

| EARS clause | Artifact / evidence |
|-------------|---------------------|
| only numeric timing source | `docs/spec/hbm4_timing.adoc` freeze banner; `check_timing_freeze.py` |
| `[SEE-SPEC]` / CSR-programmable | same adoc tables + CSR notes |
| named arrival cross-links, no JEDEC paste | adoc -> `arrival_timeline_cleanroom.md` event links |
| stranger path <10 min | README Status -> `docs/spec/README.md` |
| CI fails full-compliance claims | `check_compliance_claims.py` (+ `--self-test`); `Makefile` lint-docs; `.github/workflows/lint.yml` docs-lint |

Commands run (all exit 0):

```bash
python util/lint/check_timing_freeze.py
python util/lint/check_compliance_claims.py
python util/lint/check_compliance_claims.py --self-test
python util/lint/check_cycle_stub_labels.py
```

No residual tickets. Next epic: **EPIC-H02** (Mode A slice only).

Do **not** invent GitHub issue numbers here. Sync to Issues later via delivery loop.
