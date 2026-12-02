---
id: TICKET-H02-03
epic: EPIC-H02
ip: hbm4_ctrl
status: closed
gates: G0
---

## Problem

W/R datapath stubbing is **behavioural fact** in RTL and arrival timeline, but
not a **decision record / RFC** agents are bound to treat as contractual
honesty. Without it, the next agent "fixes" stubbing mid-epic or demos AXI
read/write as memory-accurate.

Evidence:

- `hbm4_ctrl_dfi_bridge.sv:79` — `dfi_wrdata_o = '0` (AXI `wdata` never
  reaches DFI)
- `hbm4_ctrl_axi4_slave.sv:409-410` — `rdata_o` fabricated from row/col/beat
  (not from `dfi_rddata_i`)
- `hbm4_ctrl_dfi_bridge.sv:164-165` — `dfi_rddata_i` / `dfi_rddata_valid_i`
  tied into unused sink
- `docs/spec/arrival_timeline_cleanroom.md` — "dfi_wrdata_o tied zero; AXI W
  not forwarded"; "rdata fabricated"
- PRD EPIC-H02: document stubbed W/R as contractual honesty

Existing RFCs: `docs/rfcs/0001-*.md`, `0002-*.md`. Next free number: **0003**.

## Acceptance (EARS)

WHEN an agent or stranger opens the stub-datapath decision surface, THE SYSTEM
SHALL state as accepted contract that Phase-1 intentionally does not forward
AXI write data to DFI (`dfi_wrdata_o` held zero / not driven from `wdata_i`)
and fabricates AXI `rdata_o` without a DFI read-return path, AND SHALL name
the RTL files that enforce that honesty today.

## Acceptance one-liner (for verify run)

```bash
python util/lint/check_stub_datapath_honesty.py
```

## Why it is not a one-liner

This is an irreversible *language* contract (what we may claim in demos and
README). Needs RFC shape (context / decision / consequences / confirmation)
plus a lint that the honesty phrases and RTL cites stay present — not a
comment-only drive-by.

## Step: 4 / 4

## Agent prompt

> Implement TICKET-H02-03 for EPIC-H02. Read DOCUMENT_SYSTEM Tier 5 (DR) and
> existing `docs/rfcs/0001-addr-map-policy.md` for RFC tone. Prefer **RFC 0003**
> under `docs/rfcs/` (OpenHBM already uses RFCs; no `docs/decisions/` yet —
> do not bootstrap DR-0001 in this ticket unless you must).
>
> 1. Create `docs/rfcs/0003-axi-dfi-stub-datapath.md` with Status **Accepted**
>    (or `proposed` only if you open a PR and leave merge to founder — default
>    Accepted for in-tree freeze matching H02 appetite). Sections:
>    - Context: reduced-full AXI + command-path DFI today
>    - Decision: stub W/R datapath is **contractual honesty** until a later
>      datapath / phy_shim epic lands real WL/CL pipelines
>    - Explicit facts (must appear verbatim or near-verbatim for the lint):
>      - `wdata` / AXI W data is **not** forwarded to DFI
>      - `dfi_wrdata_o` is tied/held zero in the bridge today
>      - AXI `rdata` is **fabricated** (address/beat derived), not from
>        `dfi_rddata_i`
>    - Consequences: demos must not claim memory-accurate R/W; H06 adopts
>      DFI types but real datapath may still be staged
>    - Confirmation: names `util/lint/check_stub_datapath_honesty.py` and
>      cites `hbm4_ctrl_dfi_bridge.sv`, `hbm4_ctrl_axi4_slave.sv`
> 2. Cross-link from AXI and DFI contract docs (one line each) to RFC 0003.
> 3. Create `util/lint/check_stub_datapath_honesty.py` that exits 0 iff RFC
>    0003 exists and contains (case-insensitive) all of:
>    - `not forwarded` or `not forward` (write path)
>    - `fabricat` (read path)
>    - `dfi_wrdata_o`
>    - `hbm4_ctrl_dfi_bridge`
>    - `hbm4_ctrl_axi4_slave`
>    Fail with missing token. No vacuous pass.
> 4. Wire into `make lint-docs`.
>
> Min verify: acceptance one-liner. Do **not** implement real W/R datapath.
> Do **not** create phy_shim. Do **not** close. Update `Step: N / 4`.
