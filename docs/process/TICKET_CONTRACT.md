# Ticket contract — mandatory shipment shape

Every ticket produced by **epic-agent** and executed by **ticket-runner** MUST
ship all four items below. A PR that violates this contract is not closable.

Binding also lives in `CLAUDE.md` s8.4 / s14 and EPIC-H03 (agents that skip
process docs still see the rule).

Netie tier-7 format: [`D:\Netie\Internal\Agents\AGENT_SYSTEM.md`](../../../Netie/Internal/Agents/AGENT_SYSTEM.md) §2.

---

## 1. Required fields (ticket header)

```markdown
---
id: TICKET-###
epic: EPIC-###
ip: <ip_name>          # hw/ip/<ip>/ or docs-only
status: open | verify | closed
gates: G0,G1,G2        # subset of G0-G9
---

## Problem
<file:line evidence>

## Acceptance (EARS)
WHEN <condition> THE SYSTEM SHALL <observable behaviour>

## Acceptance one-liner (for verify run)
<single command or pytest node that proves the assertion>

## Why it is not a one-liner
<1-3 sentences>

## Step: 0 / N

## Agent prompt
<literal instructions>
```

---

## 2. Four mandatory shipments

### A. RTL or doc change

- RTL: `hw/ip/<ip>/rtl/*.sv`, `fpv/`, `dv/`, `data/*.hjson` as needed
- Doc: `docs/`, `docs/rfcs/`, `docs/spec/`, `docs/agent-prompts/`
- No drive-by refactors; diff scoped to ticket

### B. Small verification artifact

At least one of:

| Type | Location | Example |
|------|----------|---------|
| cocotb test | `hw/ip/<ip>/dv/tests/test_*.py` | New directed case for the bug |
| formal | `hw/ip/<ip>/fpv/<name>.sby` + wrapper | BMC for new invariant |
| SVA assert | RTL under `` `ifndef SYNTHESIS `` | Protocol property |
| Doc check | link + excerpt | RFC acceptance criterion |

The verification must exercise the acceptance assertion — not merely import the module.

#### Cocotb scenario ID convention (EPIC-H03)

Cocotb test function names under `hw/ip/*/dv/tests/` MUST include a
repo-local scenario token: `_scNN_` (NN = two or more digits) or a name
starting with `test_scNN_`. Example: `test_sc01_clean_roundtrip`. Scenario
IDs are for coverplan/docs traceback; they are not JEDEC numbers. Enforced
by `util/lint/check_scenario_ids.py` (grandfather via
`util/lint/scenario_id_allowlist.txt`).

### C. Acceptance one-liner

A single command (or pytest node) the **verifier** runs cold:

```bash
make sim TOP=addr_map && pytest hw/ip/addr_map/dv/tests/test_addr_map.py::test_bijection_roundtrip -q
```

or:

```bash
make formal TOP=refresh_mgr
```

The one-liner must appear in the ticket body and in the PR description.

### D. False-green ban

**Forbidden** (non-exhaustive):

- `assert True` / `assert 1` / empty test bodies
- `@pytest.mark.skip` without linked follow-up ticket
- Commenting out failing assertions to green CI
- `assume` without matching `assert` on DUT outputs
- Coverage bins that cannot hit the new behaviour
- Weakening verible rules or agent-eval weights for one IP

If the acceptance assertion cannot be met without violating this section, ticket-runner
**stops** and reports `BLOCKED` with evidence — does not close.

---

## 3. Min verify vs verify run

| Phase | Who | Commands |
|-------|-----|----------|
| Min verify | ticket-runner (same session) | `make lint`; `make sim TOP=<ip>`; `make formal` if fpv touched |
| Verify close | **different** session | Re-run acceptance one-liner; parent epic checklist updated |

---

## 4. Ticket sizing

- One ticket ≈ one agent context + one verify run
- Combine: same `hw/ip/<ip>/`, same failure class, trivial edits
- Split: cross-repo, contract change, or >1 unrelated failure class

---

## 5. Close checklist (verifier)

- [ ] Acceptance one-liner passes (output captured in ticket comment)
- [ ] Min verify commands pass
- [ ] No false-green patterns in diff
- [ ] Parent `docs/epics/EPIC-###.md` task list updated
- [ ] Traceback block filled if any gate failed during fix
- [ ] `status: closed` only after above

---

## 6. Example (minimal)

```markdown
---
id: TICKET-001
epic: EPIC-001
ip: addr_map
status: open
gates: G1,G2,G4
---

## Problem
`hw/ip/addr_map/rtl/addr_map.sv:142` — XOR injectivity not covered by formal task table.

## Acceptance
WHEN two distinct addresses map through the XOR region THE SYSTEM SHALL produce distinct bank indices.

## Acceptance one-liner
make formal TOP=addr_map

## Why it is not a one-liner
Requires sv2v flat formal harness + bounded BMC witness, not a unit pytest alone.

## Step: 0 / 3

## Agent prompt
Add or extend `addr_map_inj.sby` per docs/formal/SCHEME.md. Run make formal TOP=addr_map.
Do not close the ticket.
```
