---
id: TICKET-H09-02
epic: EPIC-H09
ip: hbm4_ctrl
status: closed
gates: G0,G2
---

## Problem

Even with a dual-port contract (H09-01), RTL still exposes **one** AXI
slave. LPU attach cannot land without a second slave surface on
`hbm4_ctrl` / `hbm4_ctrl_chan_top` (or an honest ctrl_path wrapper)
carrying the same reduced-full channels and QoS class fields. Without
RTL, H09-03 arbitration has nothing to multiplex.

Evidence:

- `hw/ip/hbm4_ctrl/rtl/hbm4_ctrl_chan_top.sv` — single
  `hbm4_ctrl_axi4_slave` (~line 174); one `axi_qos_class` fanout
- `hbm4_ctrl_axi4_slave.sv` — ports include `awqos_i` / `arqos_i` /
  `qos_class_o` but only one instance
- Top-level ctrl / path docs still describe a single host AXI

## Acceptance (EARS)

WHEN a stranger inspects the channel / ctrl RTL after this ticket, THE
SYSTEM SHALL expose two AXI slave port bundles (host + LPU) matching
the H09-01 contract names/widths, each producing a QoS class toward
the scheduler path, AND SHALL keep RFC 0003 stub W/R honesty on both
ports (no invented memory-accurate datapath). Synthesisable code SHALL
follow `CLAUDE.md` (logic, `always_ff`/`always_comb`, named endmodule).
Do **not** yet claim anti-stomp multi-port arb complete (H09-03) if arb
is still naive single-winner without tests — but both surfaces must
exist and elaborate.

## Acceptance one-liner (for verify run)

```bash
python -c "from pathlib import Path; t=(Path('hw/ip/hbm4_ctrl/rtl/hbm4_ctrl_chan_top.sv').read_text(encoding='utf-8',errors='replace')+Path('hw/ip/hbm4_ctrl/rtl').joinpath('hbm4_ctrl.sv').read_text(encoding='utf-8',errors='replace') if Path('hw/ip/hbm4_ctrl/rtl/hbm4_ctrl.sv').is_file() else Path('hw/ip/hbm4_ctrl/rtl/hbm4_ctrl_chan_top.sv').read_text(encoding='utf-8',errors='replace')); import re; n=len(re.findall(r'hbm4_ctrl_axi4_slave', t)); assert n>=2, f'need >=2 axi4_slave instances, found {n}'; assert 'qos' in t.lower(); print('OK H09-02 dual AXI slave surface', n)"
```

(Adjust paths if dual surface lands in a named wrapper; verify run must
still prove **two** slave instances or an equivalent generate of two.)

## Why it is not a one-liner

Second port is a contract-visible wire move: ID/QoS routing, reset
defaults, and stub honesty must stay consistent with H02. Easy to
accidentally invent a Lite port or stomp-mux "for now".

## Step: 5 / 5

## Agent prompt

> Implement TICKET-H09-02 for EPIC-H09. Requires H09-01 contract in
> tree (or complete it first). Read `CLAUDE.md`,
> `hbm4_ctrl_axi4_slave.sv`, `hbm4_ctrl_chan_top.sv`, H09-01 contract
> doc, RFC 0003. Prefer Docker `openhbm-sim:local` if you run sim;
> structural yosys/elab optional. Laptop-ASCII. No H10+. No JEDEC paste.
> Do **not** weaken compliance gate. Do **not** reopen Phase-1 DPI /
> 48/50 residuals.
>
> 1. Add a second AXI slave surface (reuse `hbm4_ctrl_axi4_slave` —
>    do **not** invent a parallel bus). Expose Port-0 (host) and
>    Port-1 (LPU) at chan_top and/or ctrl top per H09-01 names.
> 2. Wire each slave's `qos_class_o` into the QoS / bank_qos path so
>    both ports can express `qos_class_e`. Temporary single-port-wins
>    mux is OK **only if** documented as incomplete pending H09-03
>    (must not silently overwrite FIFO contents).
> 3. Keep stub datapath honesty (RFC 0003) on both ports.
> 4. Light-update port tables in the dual-AXI contract to match RTL
>    names (contract bump note if wires moved).
> 5. Min verify: acceptance one-liner; optional `make synth-check`
>    TOP=hbm4_ctrl if host allows.
>
> Do **not** implement full anti-stomp DWRR multi-port arb tests
> (H09-03). Do **not** add coverplan scenarios (H09-04). Do **not**
> add ready.py (H09-05). Do **not** build LPU mesh (H10).
>
> Do **not** close. Update `Step: N / 5`.
