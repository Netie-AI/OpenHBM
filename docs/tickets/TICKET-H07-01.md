---
id: TICKET-H07-01
epic: EPIC-H07
ip: hbm4_ctrl_path
status: closed
gates: G0
---

## Problem

PRD-001 Wave 4 / EPIC-H07 require a real integration home for
`addr_map` / `ecc` / `refresh_mgr` on the controller path. Today
cross-IP wiring is zero: no `hw/subsystems/` tree, SoC diagrams and
`hbm4_ctrl.md` hierarchy still draw sibling leafs as if they were
instantiated, and README / Blueprint still say "four leaf IPs" while
`hbm4_phy_shim` already exists as a fifth leaf.

Evidence:

- `hw/subsystems/` — **missing** (`docs/process/IP_HANDOFF_CHECKLIST.md`
  G7 names this path; still "integration is zero")
- `hw/ip/hbm4_ctrl/doc/hbm4_ctrl.md` Hierarchy — claims
  `addr_map_inst` and defers `refresh_mgr_inst` / `ecc_inst` without a
  subsystem that owns the wire
- `README.md` Status — "four leaf IPs" (phy_shim already landed in H06)
- `docs/diagrams/openhbm-overview.mmd` — `refwire["refresh wired into
  ctrl"]` still under Planned; dotted ecc/ref edges
- No parent module instantiates `addr_map`, `ecc`, or `refresh_mgr`
  under ctrl (leaf RTL only; `ecc_*_i` on ctrl are external ports)

## Acceptance (EARS)

WHEN `hw/subsystems/hbm4_ctrl_path/` exists with a documented top and
honesty updates land, THE SYSTEM SHALL name the integration home for
H07 wiring (ports / intended instances for the three sibling leafs),
AND public leaf/module-count language (README and/or
`docs/arch/overview.md` / Blueprint pointer) SHALL state honest "N leaf
IPs / M modules" including `hbm4_phy_shim` — without claiming the three
siblings are already wired (that is H07-02..04) and without H08 E2E /
compliance language.

## Acceptance one-liner (for verify run)

```bash
python -c "from pathlib import Path; root=Path('hw/subsystems/hbm4_ctrl_path'); assert root.is_dir(), root; doc=list(root.rglob('*.md'))+list(root.rglob('README*')); rtl=list(root.rglob('*.sv')); assert doc or rtl, 'need doc or rtl skeleton'; readme=Path('README.md').read_text(encoding='utf-8', errors='replace'); assert 'hbm4_phy_shim' in readme or 'five leaf' in readme.lower() or '5 leaf' in readme.lower(), 'README leaf-count honesty'; print('OK H07-01 skeleton', root)"
```

## Why it is not a one-liner

Creating the subsystem home and flipping honesty claims are one
irreversible moment: if docs keep saying "four leafs" or hierarchy
implies `addr_map_inst` while the tree is empty, later wiring tickets
inherit a false-green narrative. Must not silently instantiate stubs
that look wired (anti-stub belongs to H07-04).

## Step: 3 / 5

## Agent prompt

> Implement TICKET-H07-01 for EPIC-H07. Read `docs/epics/EPIC-H07.md`,
> this ticket, `docs/process/IP_HANDOFF_CHECKLIST.md` G7,
> `hw/ip/hbm4_ctrl/doc/hbm4_ctrl.md`, `docs/arch/overview.md`, and
> `README.md`. Laptop-ASCII only. No GitHub numbers. No H08+. No JEDEC
> paste. No Cadence/Synopsys (H12). Prefer python-invokable checks.
>
> 1. Create `hw/subsystems/hbm4_ctrl_path/` skeleton: at least a README
>    (or `doc/hbm4_ctrl_path.md`) stating purpose = Phase-1 controller
>    path that will instantiate `addr_map`, `ecc`, `refresh_mgr` beside
>    / above `hbm4_ctrl` (+ optional phy_shim bind later). Optional thin
>    `rtl/hbm4_ctrl_path.sv` placeholder with **explicit** NOT-YET-WIRED
>    comments / parameters — do **not** fake live instances of the three
>    leafs (H07-02/03 own real wires). Do **not** claim G7 green.
> 2. Update honesty docs: README Status leaf count (include
>    `hbm4_phy_shim`; prefer "N leaf IPs / M modules" if counting
>    `^module ` under `hw/ip/*/rtl/`). Fix `hbm4_ctrl.md` Hierarchy so
>    it does not claim `addr_map_inst` as present if RTL does not
>    instantiate it — mark as H07 target / subsystem-owned. Light touch
>    on `docs/arch/overview.md` and/or overview mermaid notes:
>    aspirational vs wired.
> 3. Do **not** wire `refresh_mgr` / `ecc` / `addr_map` behaviour
>    (H07-02/03). Do **not** add cross-IP cocotb (H07-04). Do **not**
>    add ready.py (H07-05). Do **not** fix
>    `test_training_inhibits_traffic` /
>    `test_pmu_throttle_on_high_activity` (pre-existing ctrl debt).
>
> Min verify: acceptance one-liner. Do **not** close. Update
> `Step: N / 5`.
