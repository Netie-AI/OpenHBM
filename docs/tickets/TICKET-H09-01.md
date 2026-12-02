---
id: TICKET-H09-01
epic: EPIC-H09
ip: hbm4_ctrl
status: closed
gates: G0
---

## Problem

PRD-001 Wave 5 / F8 and EPIC-H09 require a **published second AXI port**
contract with real QoS classes and an explicit ban on overwrite-queues.
Today only one AXI front-end is frozen (`axi4_frontend_contract.md`);
`hbm4_ctrl_chan_top.sv` instantiates a single `hbm4_ctrl_axi4_slave`;
docs never name an LPU / second-port surface or F8 anti-stomp law.
Agents will invent a parallel bus or claim "QoS" via silent drop.

Evidence:

- `hw/ip/hbm4_ctrl/doc/axi4_frontend_contract.md` — single-port freeze;
  QoS line maps `awqos`/`arqos` -> `qos_class_o` only
- `hw/ip/hbm4_ctrl/rtl/hbm4_ctrl_chan_top.sv` — one `hbm4_ctrl_axi4_slave`
  instance (~line 174)
- `docs/rfcs/0003-axi-dfi-stub-datapath.md` — stub W/R honesty for the
  existing slave; no dual-port amendment
- No `*dual*axi*` / `*lpu*axi*` / overwrite-queue ban in contract docs
- Blueprint F8: "LPU second AXI later with QoS, not overwrite-queues"

## Acceptance (EARS)

WHEN a stranger opens the dual-AXI / LPU-port contract surface, THE
SYSTEM SHALL present (1) a second port named as LPU-facing / port-1
(or equivalent), adopting the same reduced-full subset as H02 (INCR;
WRAP/FIXED -> DECERR; depth-4 FIFOs; widths from `hbm4_ctrl_pkg`),
(2) QoS class vocabulary (priority / bandwidth — at least the existing
`qos_class_e` / `awqos`/`arqos` upper bits), (3) an explicit **ban** on
silent overwrite-queues (drop/stomp of in-flight beats), AND (4) a
statement that stub W/R datapath honesty (RFC 0003) still applies to
both ports until a later datapath bump — without implementing RTL
(H09-02) or claiming LPU mesh (H10).

## Acceptance one-liner (for verify run)

```bash
python util/lint/check_dual_axi_contract.py
```

## Why it is not a one-liner

Irreversible narrative + lint surface: if the second port invents a
different AXI subset or "QoS = overwrite", later RTL tickets inherit a
false contract. Must extend H02 honesty without reopening Phase-1 or
shipping mesh.

## Step: 5 / 5

## Agent prompt

> Implement TICKET-H09-01 for EPIC-H09. Read `docs/epics/EPIC-H09.md`,
> this ticket, `hw/ip/hbm4_ctrl/doc/axi4_frontend_contract.md`,
> `docs/rfcs/0003-axi-dfi-stub-datapath.md`, PRD-001 Wave 5 / F8
> (Blueprint), and `util/lint/check_axi_contract.py`. Laptop-ASCII only.
> No GitHub numbers. No H10+. No JEDEC paste. No Cadence/Synopsys (H12).
> Do **not** weaken `check_compliance_claims.py`. Do **not** reopen
> H05-04/H06-04 DPI or ctrl 48/50.
>
> 1. Publish a dual-AXI / second-port contract. Prefer extending
>    `axi4_frontend_contract.md` with a clearly titled **Port 1 /
>    LPU** section **or** a sibling
>    `hw/ip/hbm4_ctrl/doc/axi4_dual_port_contract.md` with a one-line
>    pointer from `axi4_frontend_contract.md` / `hbm4_ctrl.md` — one
>    canonical freeze surface.
> 2. Include:
>    - Freeze banner: additive Wave-5 contract; wire moves are a
>      contract bump **separate from LPU consumer** (H10).
>    - Port-0 (host) vs Port-1 (LPU) naming; both use reduced-full
>      subset + same width params as H02.
>    - QoS: priority / bandwidth classes (cite `qos_class_e` /
>      `awqos`/`arqos` -> class); **never** silent overwrite-queues.
>    - RFC 0003 stub W/R honesty still applies to both ports.
> 3. Optional short RFC `docs/rfcs/0004-dual-axi-qos.md` (status
>    proposed/accepted) if the sibling doc needs a decision record —
>    YAGNI: skip if the contract doc alone is enough and names F8 ban.
> 4. Create `util/lint/check_dual_axi_contract.py` that exits 0 iff the
>    contract surface exists and contains (case-insensitive where
>    noted): second/LPU/port-1 vocabulary; `INCR` + `DECERR`; QoS /
>    `qos_class`; and an overwrite-queue ban phrase (`overwrite` +
>    `ban`/`never`/`reject` or equivalent). Fail with path + missing
>    token. No `assert True`.
> 5. Wire into `make lint-docs` after existing AXI contract check.
>
> Do **not** change RTL (H09-02). Do **not** add cocotb (H09-04). Do
> **not** add ready.py (H09-05). Do **not** start H10 mesh.
>
> Min verify: acceptance one-liner. Do **not** close. Update
> `Step: N / 5`.
