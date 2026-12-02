---
id: TICKET-H09-03
epic: EPIC-H09
ip: hbm4_ctrl
status: closed
gates: G0,G2,G5
---

## Problem

Founder F8 hard-rejects **overwrite-queue QoS**: silently dropping or
stomping in-flight traffic when two AXI ports contend. Today the
scheduler has per-bank `qos_class_e` DWRR weights
(`hbm4_ctrl_scheduler.sv`, `QosW0`..`QosW3`), but there is no proven
**multi-port** admission path that backpressures instead of overwriting
shared command/data state when host + LPU both push. A naive last-write
mux would look like "QoS" and fail F8.

Evidence:

- PRD-001 out of scope: "Overwrite-queue QoS that silently drops or
  stomps" / F8 -> EPIC-H09
- `hbm4_ctrl_pkg.sv` — `qos_class_e` + DWRR weights exist for classes,
  not for dual-port anti-stomp proof
- `hbm4_ctrl_scheduler.sv` — class DWRR; no port-id / anti-overwrite
  assertion surface
- After H09-02: two slaves may still share a stomping mux

## Acceptance (EARS)

WHEN host and LPU ports present overlapping traffic with distinct QoS
classes, THE SYSTEM SHALL schedule using real priority / bandwidth
classes **without** silently overwriting an accepted in-flight command
or beat (backpressure via `*ready` low and/or depth-bounded queues that
refuse overwrite). A directed cocotb or formal check SHALL fail if an
overwrite/stomp implementation is reintroduced. Prefer `_scNN_` names
even if full coverplan lands in H09-04.

## Acceptance one-liner (for verify run)

```bash
# Prefer Docker openhbm-sim:local when Verilator/make available:
#   pytest hw/ip/hbm4_ctrl/dv/tests/test_*qos*overwrite*.py -q
# Structural anti-stomp gate (always runnable on Windows):
python -c "from pathlib import Path; import re; roots=[Path('hw/ip/hbm4_ctrl')]; hits=[]; 
for r in roots:
  for p in r.rglob('*'):
    if p.suffix in {'.sv','.py','.md','.txt'} and p.is_file():
      t=p.read_text(encoding='utf-8',errors='replace').lower();
      if ('overwrite' in t or 'stomp' in t) and ('qos' in t or 'axi' in t): hits.append(str(p))
assert hits, 'missing anti-overwrite/stomp QoS evidence (test or doc+rtl)'; print('OK H09-03 anti-stomp surface', *hits[:8])"
```

(Verifier upgrades to the named pytest node once H09-03 lands it;
structural gate must still pass.)

## Why it is not a one-liner

Easy false-green: mux both ports into one FIFO with overwrite-on-full.
Must encode F8 as failing test + RTL backpressure, not a README claim.

## Step: 5 / 5

## Agent prompt

> Implement TICKET-H09-03 for EPIC-H09. Requires H09-01 contract +
> H09-02 dual slave surfaces. Read `hbm4_ctrl_scheduler.sv`,
> `hbm4_ctrl_pkg.sv` QoS weights, EPIC-H09 out-of-scope (overwrite
> ban), and `docs/process/TICKET_CONTRACT.md`. Prefer Docker
> `openhbm-sim:local` for sim. Laptop-ASCII. No H10+. No JEDEC paste.
> Do **not** weaken compliance gate.
>
> 1. Implement multi-port admission / arbitration so Port-0 and Port-1
>    contend via QoS classes (reuse `qos_class_e` / DWRR weights where
>    possible). **Forbidden:** silent overwrite of queued AW/AR/W
>    entries or stomping an accepted transaction.
> 2. When a port cannot be admitted, deassert that port's `*ready`
>    (backpressure) or use an explicit depth-bounded queue that stalls
>    — never drop-without-trace.
> 3. Add at least one directed cocotb `test_scNN_*` (or formal BMC)
>    that **fails** under an overwrite-queue implementation and **passes**
>    with correct backpressure. Name must include `_scNN_` /
>    `test_scNN_`. No `assert True`.
> 4. Document the anti-stomp rule in the dual-AXI contract (one
>    paragraph pointer is enough).
>
> Do **not** finish the full coverplan set (H09-04 may extend bins).
> Do **not** add Mode B ready.py (H09-05). Do **not** build LPU mesh.
>
> Min verify: acceptance one-liner (+ pytest node if sim host allows).
> Do **not** close. Update `Step: N / 5`.
