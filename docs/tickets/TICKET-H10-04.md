---
id: TICKET-H10-04
epic: EPIC-H10
ip: lpu_mesh
status: closed
gates: G0,G5,G8
---

## Problem

H09 `_scNN_` / `coverplan_qos.txt` prove Port-1 QoS and anti-stomp when
the **testbench** drives `lpu_*`. EPIC-H10 EARS requires second-port
exercise **via the mesh**. Without a named mesh coverplan and
`_scNN_` / `test_scNN_` scenarios, Mode B cannot distinguish "H09 still
green" from "mesh MVP proven."

Evidence:

- `hw/ip/hbm4_ctrl/dv/coverplan_qos.txt` — qos.sc42..sc45; Port-1 from
  TB / model, not mesh
- `hw/ip/hbm4_ctrl/dv/tests/test_qos_anti_overwrite.py` — no mesh DUT
- No `hw/ip/lpu_mesh/dv/` coverplan or `test_scNN_` mesh path
- `util/lint/check_scenario_ids.py` — will reject cocotb without
  `_scNN_` / `test_scNN_`
- Prefer Docker `openhbm-sim:local`; bare Windows may use python
  structural + directed model if Verilator host-blocked (honest
  residual, not silent skip of the coverplan file)

## Acceptance (EARS)

WHEN the named LPU mesh MVP coverplan is run (prefer Docker
`openhbm-sim:local`; bare Windows may use python-invokable directed
tests that still bind to mesh RTL tokens), THE SYSTEM SHALL present
(1) a named coverplan under `hw/ip/lpu_mesh/dv/` (or documented sibling)
with bins that require mesh->Port-1 traffic, (2) at least one cocotb /
pytest scenario whose name includes `_scNN_` or starts with
`test_scNN_` proving a stub tile request reaches / exercises Port-1
via the mesh top (not TB-only Port-1 poke as the sole proof), AND
(3) zero `assert True` false-greens — without claiming RedMulE fabric
or weakening compliance.

## Acceptance one-liner (for verify run)

```bash
python -m pytest hw/ip/lpu_mesh/dv/tests/ -q -k sc
```

(If host lacks Verilator/make: a python structural test module that
still imports mesh ref / parses RTL + coverplan and contains
`test_scNN_` may be the Windows-honest gate; document residual and
prefer Docker for full sim.)

## Why it is not a one-liner

Must co-locate verify with mesh RTL (H03 law), reuse H09 Port-1 honesty
without double-counting QoS bins as mesh proof, and keep scenario IDs
lint-clean — while staying YAGNI on tile count.

## Step: 5 / 5

## Agent prompt

> Implement TICKET-H10-04 for EPIC-H10. Requires H10-01..03 in tree.
> Read `docs/epics/EPIC-H10.md`, this ticket, H03 scenario-ID rule
> (`util/lint/check_scenario_ids.py`), H09 `coverplan_qos.txt` as
> format exemplar (do **not** claim those bins are mesh proof),
> CLAUDE.md s8. Prefer Docker `openhbm-sim:local`. Laptop-ASCII only.
> No JEDEC paste. No H11/H12. No overwrite-queues. Do **not** weaken
> `check_compliance_claims.py`.
>
> 1. Create `hw/ip/lpu_mesh/dv/coverplan.txt` with named bins e.g.
>    mesh.sc50_two_tile_elaborate, mesh.sc51_tile_drives_port1 (IDs
>    illustrative — pick free scNN not colliding with qos.sc41..45).
> 2. Add `hw/ip/lpu_mesh/dv/tests/test_lpu_mesh.py` (or split) with
>    `_scNN_` / `test_scNN_` functions. At least one scenario must
>    exercise Port-1 **via** mesh top / stub tile (DUT or structural
>    ref that binds mesh RTL). Reuse H09 QoS classes only if needed;
>    do not silently stomp.
> 3. Optional tiny `dv/env/lpu_mesh_ref.py` golden if scoreboarding
>    helps — YAGNI if directed checks suffice.
> 4. Makefile / README under `hw/ip/lpu_mesh/dv/` with stranger-runnable
>    recipe; note Docker preference + Windows residual.
> 5. Ensure `check_scenario_ids.py` would pass on new tests. No
>    `assert True`.
>
> Do **not** add Mode B ready.py (H10-05). Do **not** start H11.
>
> Min verify: acceptance one-liner (or documented Windows structural
> equivalent that still fails if coverplan/scNN missing). Do **not**
> close. Update `Step: N / 5`.
