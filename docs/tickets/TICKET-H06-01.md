---
id: TICKET-H06-01
epic: EPIC-H06
ip: hbm4_phy_shim
status: closed
gates: G0
---

## Problem

PRD-001 Wave 3 / EPIC-H06 require a new leaf `hw/ip/hbm4_phy_shim/` that
adopts the frozen H02 DFI boundary. Today the tree is absent by design
(H02/H04/H05 deferred it), and `check_contract_freeze.py` **hard-fails if
the directory appears** — so creating the IP without flipping that clause
breaks `make lint-docs` immediately.

Evidence:

- `hw/ip/hbm4_phy_shim/` — **missing** (H05 Mode B confirmed absent)
- `hw/ip/hbm4_ctrl/doc/dfi_boundary_contract.md:5-8` — types stay in
  `hbm4_ctrl_dfi_pkg` until phy_shim exists; H06 owns the leaf
- `util/lint/check_contract_freeze.py:49-55` — `PHY_SHIM_DIR.exists()` ->
  FAIL (H02 "publish contracts only")
- `util/lint/check_ip_doc_skeleton.py` / `check_ip_diagrams.py` —
  `LEAF_IPS` is four leafs only; phy_shim not listed
- No `docs/diagrams/hbm4_phy_shim.mmd`

## Acceptance (EARS)

WHEN `hw/ip/hbm4_phy_shim/` exists with `doc/hbm4_phy_shim.md` and
`docs/diagrams/hbm4_phy_shim.mmd`, THE SYSTEM SHALL document DFI ports that
match H02 widths/names from `dfi_boundary_contract.md` /
`hbm4_ctrl_dfi_pkg` (no parallel invented bus), AND
`python util/lint/check_contract_freeze.py` SHALL exit 0 with phy_shim
**present** (clause flipped from "must be absent" to "must exist and cite
H02 DFI adoption") without breaking AXI/DFI/stub honesty checks.

## Acceptance one-liner (for verify run)

```bash
python util/lint/check_contract_freeze.py && python -c "from pathlib import Path; p=Path('hw/ip/hbm4_phy_shim/doc/hbm4_phy_shim.md'); d=Path('docs/diagrams/hbm4_phy_shim.mmd'); assert p.is_file() and d.is_file(), (p,d); print('OK skeleton', p, d)"
```

## Why it is not a one-liner

Creating the leaf and flipping the H02 freeze gate are one irreversible
moment; docs must adopt real H02 port rows (not invent widths); diagram +
doc skeleton must match H04 section contract so later tickets can extend
LEAF_IPS without rewriting history.

## Step: 5 / 5

## Agent prompt

> Implement TICKET-H06-01 for EPIC-H06. Read `docs/epics/EPIC-H06.md`, this
> ticket, `hw/ip/hbm4_ctrl/doc/dfi_boundary_contract.md`,
> `hw/ip/hbm4_ctrl/rtl/hbm4_ctrl_dfi_pkg.sv`, and one H04 leaf doc exemplar
> (e.g. `hw/ip/refresh_mgr/doc/refresh_mgr.md`). Laptop-ASCII only. No
> GitHub numbers. No H07+. No JEDEC paste. No Cadence/Synopsys (H12).
> Do **not** implement RTL behaviour beyond optional empty/stub module
> placeholders if a file is required for tree shape — real shim RTL is
> H06-02.
>
> 1. Create `hw/ip/hbm4_phy_shim/` skeleton: at least
>    `doc/hbm4_phy_shim.md`, and directories `rtl/`, `dv/`, `fpv/`, `data/`
>    (may be empty or hold a README placeholder). Optional thin
>    `hbm4_phy_shim.core` if other leafs have one — YAGNI if unused.
> 2. Fill `doc/hbm4_phy_shim.md` with H04-style sections: Port/parameter
>    table (DFI subset matching H02: name, dir from **shim** view —
>    ctrl outs become shim inputs), Cycle narrative (>=3 steps for
>    canonical happy path ctrl->shim->BFM vocabulary), Diagram link to
>    `docs/diagrams/hbm4_phy_shim.mmd`. State clearly: adopts
>    `hbm4_ctrl_dfi_pkg` widths; no compliance claim; no H07 leaf wiring.
> 3. Add `docs/diagrams/hbm4_phy_shim.mmd` (mermaid) showing
>    hbm4_ctrl --DFI--> hbm4_phy_shim --cmd/data--> dramsim4 DPI/BFM.
> 4. Update `util/lint/check_contract_freeze.py`: remove "phy_shim must
>    not exist" FAIL. Require `hw/ip/hbm4_phy_shim/` present and that
>    `doc/hbm4_phy_shim.md` cites `hbm4_ctrl_dfi_pkg` or
>    `dfi_boundary_contract` (and preferably `DFI_ADDR_W` / `DFI_DATA_W`).
>    Keep AXI/DFI/stub subprocess checks. Print honest OK line.
> 5. Do **not** add phy_shim to `LEAF_IPS` in doc/diagram/coverplan
>    checkers yet if that would fail without RTL/coverplan — leave that
>    to H06-03/H06-05. Do **not** write behavioural RTL (H06-02).
>    Do **not** add cocotb smoke (H06-03/04).
>
> Min verify: acceptance one-liner. Prefer python-invokable. Do **not**
> close. Update `Step: N / 5`.
