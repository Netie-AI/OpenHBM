---
id: TICKET-H08-04
epic: EPIC-H08
ip: docs-only
status: closed
gates: G0
---

## Problem

PRD-001 s4 and Wave 4 H08 allow press to say "E2E simulation path
proven" **without** full JEDEC compliance, while the H01
compliance-claim gate must stay red on premature language. After H08
E2E lands, README / start-here / Blueprint-facing docs may still lack
the explicit "E2E proven / not JEDEC compliant" honesty pair — or
worse, someone may try to soften `check_compliance_claims.py` to make
green marketing text pass.

Evidence:

- `util/lint/check_compliance_claims.py` — forbids positive full-JESD /
  JEDEC compliance claims; must **not** be weakened
- `README.md` — "Not JEDEC-certified" exists; no Phase-1 "E2E
  simulation path proven" line tied to H08 DoD
- Blueprint / PRD press copy allows "E2E simulation path proven"
  without compliance; repo public surface may lag once H08-02 greens

## Acceptance (EARS)

WHEN `python util/lint/check_compliance_claims.py` runs after honesty
doc updates, THE SYSTEM SHALL still exit 0 (gate enforced; self-test
intact) — AND public docs (README and/or docs/spec start-here) SHALL
state that the Phase-1 E2E simulation path is proven (or "landed /
documented" if scenarios only green under Docker residual honesty)
**while** continuing to refuse full JESD270-4A / JEDEC compliance
claims. Forbidden: deleting patterns from the compliance checker,
broadening allowlists to pass false claims, or inventing compliance.

## Acceptance one-liner (for verify run)

```bash
python util/lint/check_compliance_claims.py
```

## Why it is not a one-liner

The trap is marketing copy that accidentally trips the gate, or
"fixing" the gate to allow premature compliance. Honesty language and
gate enforcement must land together without weakening H01.

## Step: 5 / 5

## Notes (implement run; leave open for verify)

- README Status + Getting started: explicit "Phase-1 E2E simulation path
  proven" + Docker residual honesty + still not JEDEC / not JESD270-4A
  compliant.
- `docs/spec/README.md`: honesty pair (E2E proven / compliance still refused).
- `docs/prd/PRD-001.md`: pointer status only (H08-01..03 closed; H08-04 open).
- Checker untouched. `python util/lint/check_compliance_claims.py` exit 0;
  `--self-test` OK. Do **not** close until a different verify run.

## Agent prompt

> Implement TICKET-H08-04 for EPIC-H08. Prefer after H08-01/02 so the
> E2E path exists to describe honestly. Read
> `util/lint/check_compliance_claims.py`, README, `docs/spec/README.md`,
> PRD-001 s4 / Wave 4 H08 wording. Laptop-ASCII. No H09+. No JEDEC
> paste of tables.
>
> 1. Update README and/or docs/spec start-here with explicit honesty:
>    Phase-1 E2E simulation path proven (cite coverplan / Docker recipe)
>    **and** still not JEDEC-certified / not full JESD270-4A compliant.
> 2. Re-run `python util/lint/check_compliance_claims.py` — must stay
>    green. **Do not** weaken the checker (no pattern deletion, no
>    broad new allowlist for positive compliance claims). Self-test
>    must still fail planted false claims.
> 3. Light-touch only on Blueprint pointer `docs/prd/PRD-001.md` if
>    needed for status — do not invent compliance in the Blueprint.
> 4. Do **not** add ready.py (H08-05). Do **not** reopen H01–H07.
>
> Min verify: acceptance one-liner. Do **not** close. Update
> `Step: N / 5`.
