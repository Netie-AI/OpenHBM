# RFC 0003 -- AXI / DFI stub datapath honesty for Phase-1

| | |
|---|---|
| Status     | Accepted |
| Authors    | EPIC-H02 / TICKET-H02-03 |
| Reviewers  | Founder |
| Created    | 2026-08-04 |
| Supersedes | -- |

## Context

Phase-1 `hbm4_ctrl` already ships a **reduced-full AXI4** front-end
(`axi4_frontend_contract.md`) and a **command-path DFI** bridge
(`dfi_boundary_contract.md`). Command encoding (ACT / RD / WR / PRE / REF)
is real on the DFI CA pins. The write- and read-**data** paths are not:
they are intentionally stubbed so agents can integrate the schedule without
claiming memory-accurate R/W.

Without a decision record, the next agent "fixes" stubbing mid-epic or a
demo claims AXI read/write as DRAM-accurate. This RFC freezes that honesty
as contract until a later datapath / `phy_shim` epic lands real WL/CL
pipelines.

## Decision

The stub W/R datapath is **contractual honesty** for Phase-1. It is not a
bug to patch inside EPIC-H02. Real datapath work is out of scope here and
belongs to a later epic (H06 may adopt DFI types; WL/CL pipelines may still
be staged).

### Explicit facts (enforced today)

1. AXI write data (`wdata` / the AXI W channel) is **not forwarded** to DFI.
2. `dfi_wrdata_o` is tied / held zero in the bridge today
   (`hbm4_ctrl_dfi_bridge.sv`: `dfi_wrdata_o = '0`).
3. AXI `rdata` is **fabricated** (address / beat derived), not returned from
   `dfi_rddata_i` (`hbm4_ctrl_axi4_slave.sv` builds `rdata_o` from row / col /
   beat).
4. `dfi_rddata_i` / `dfi_rddata_valid_i` are tied into an unused sink in the
   bridge (`unused_rdata`); there is no DFI read-return path into AXI R.

### RTL that enforces this honesty

| Fact | File | Location |
|------|------|----------|
| `dfi_wrdata_o` held `'0` | `hw/ip/hbm4_ctrl/rtl/hbm4_ctrl_dfi_bridge.sv` | default assign in comb block |
| `dfi_rddata_*` unused sink | same | `unused_rdata` comb |
| Fabricated `rdata_o` | `hw/ip/hbm4_ctrl/rtl/hbm4_ctrl_axi4_slave.sv` | `S_R_WAIT_CMD` |

## Alternatives rejected

- **Implement real W/R datapath in H02:** rejected; needs WL/CL pipelines and
  PHY timing, which H02 explicitly does not own.
- **Silence the stub in docs only:** rejected; without an RFC + lint, agents
  re-litigate or over-claim in demos.
- **Bootstrap `docs/decisions/DR-0001`:** rejected for this ticket; OpenHBM
  already numbers RFCs under `docs/rfcs/` (see 0001 / 0002).

## Consequences

- Demos and README must **not** claim memory-accurate AXI read/write.
- EPIC-H06 may adopt / move DFI types into `hbm4_phy_shim`; real datapath
  may still be staged after type adoption.
- Changing these facts is a contract bump: supersede or amend this RFC and
  update the confirmation lint.

## Confirmation

The decision stays honoured iff:

```bash
python util/lint/check_stub_datapath_honesty.py
```

exits 0. That script requires this RFC to name `dfi_wrdata_o`, cite
`hbm4_ctrl_dfi_bridge` and `hbm4_ctrl_axi4_slave`, and keep the
not-forwarded / fabricated honesty phrases. Wired via `make lint-docs`.

## References

- `hw/ip/hbm4_ctrl/doc/axi4_frontend_contract.md`
- `hw/ip/hbm4_ctrl/doc/dfi_boundary_contract.md`
- `docs/spec/arrival_timeline_cleanroom.md`
- TICKET-H02-03 / EPIC-H02
