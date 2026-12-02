---
id: TICKET-H07-03
epic: EPIC-H07
ip: hbm4_ctrl_path
status: closed
gates: G0,G2
---

## Problem

`addr_map` and `ecc` are complete leaf IPs, but neither is instantiated
on the controller / subsystem path. Ctrl already has external
`ecc_ce_i` / `ecc_ue_i` / err sidebands and docs still sketch
`addr_map_inst` — so the SoC story says "ECC + address map" while the
netlist does not.

Evidence:

- No `addr_map` / `ecc` / `ecc_encode` instance under
  `hw/ip/hbm4_ctrl/rtl/` or `hw/subsystems/` (pre H07-03)
- `hw/ip/hbm4_ctrl/rtl/hbm4_ctrl.sv` — `ecc_*_i` ports are **inputs**
  from outside; nothing drives them from `hw/ip/ecc`
- `hw/ip/hbm4_ctrl/doc/hbm4_ctrl.md` Hierarchy / TODO — addr_map /
  ecc called out as Phase-1 / H07 work
- `docs/diagrams/openhbm-overview.mmd` — ecc/ref still dotted into bank
  machines

## Acceptance (EARS)

WHEN the controller / subsystem path elaborates after this ticket, THE
SYSTEM SHALL instantiate both `addr_map` and `ecc` (or `ecc` encode/
decode suite via the leaf `ecc` top) on that path so address mapping
and ECC are no longer orphan leafs, AND those instances SHALL connect
to ctrl-facing request / err / datapath sidebands documented in the
subsystem or ctrl port table — without claiming H08 E2E coverplan green
or full ChipKill compliance.

## Acceptance one-liner (for verify run)

```bash
python -c "from pathlib import Path
roots=list(Path('hw/subsystems').rglob('*.sv'))
text='\\n'.join(p.read_text(encoding='utf-8', errors='replace') for p in roots) if roots else ''
# also allow instances inside ctrl rtl if that was the chosen site
ctrl='\\n'.join(p.read_text(encoding='utf-8', errors='replace') for p in Path('hw/ip/hbm4_ctrl/rtl').glob('*.sv'))
blob=text+'\\n'+ctrl
assert 'addr_map' in blob and ('ecc ' in blob or 'ecc(' in blob or 'ecc #' in blob or 'u_ecc' in blob or 'ecc_inst' in blob), 'missing addr_map/ecc instance'
print('OK addr_map+ecc wire scan')"
```

## Why it is not a one-liner

Two leafs with different port shapes (addr_map SA/PA handshake + flat
CSR; ecc 128b+16b registered codec) must land on one path without
inventing a second bus, without silent tie-offs that look like ECC is
active, and without breaking H07-02 refresh wiring.

## Step: 5 / 5

## Implementer notes (do not close -- verify run owns close)

- Wired `u_addr_map` + `u_ecc` in `hbm4_ctrl_path` (SA/PA decode +
  codec CE/UE sidebands; err_bank/addr passthrough tags).
- `NOT_YET_WIRED=0`. RFC 0003 stub datapath honesty kept in module header.
- Docs/README/overview/mmd + ctrl hierarchy updated; no H08 claim.
- Acceptance one-liner: OK addr_map+ecc wire scan.
- Status remains **open** until a different run verifies.

## Agent prompt

> Implement TICKET-H07-03 for EPIC-H07. Requires H07-01 + H07-02 in tree.
> Read `docs/epics/EPIC-H07.md`, this ticket,
> `hw/ip/addr_map/rtl/addr_map.sv`, `hw/ip/ecc/rtl/ecc.sv`,
> `hw/ip/hbm4_ctrl/rtl/hbm4_ctrl.sv` (ecc_*_i), subsystem top from
> H07-01/02, and RFC 0003 stub-datapath honesty. Laptop-ASCII only.
> No H08+. No JEDEC paste. No commercial EDA.
>
> 1. Instantiate `addr_map` and `ecc` on `hbm4_ctrl_path` (preferred) or
>    inside ctrl if YAGNI demands it. Wire minimal Phase-1 connections:
>    address map on the AXI/request decode path; ECC codec on the data /
>    err sidebands that already exist (`ecc_*_i` or documented
>    stubs-with-instance). If datapath remains partially stubbed per
>    RFC 0003, say so in the module header — but the **modules must be
>    real instances**, not comments.
> 2. Update subsystem + ctrl docs / diagram notes: both leafs wired;
>    refresh already from H07-02; still no compliance / H08 claim.
> 3. Keep CLAUDE.md synthesisable subset. Do not relocate packages.
> 4. Do **not** add the anti-stub cocotb yet (H07-04). Do **not** add
>    ready.py (H07-05).
>
> Min verify: acceptance one-liner (+ elab if tools present). Do **not**
> close. Update `Step: N / 5`.
