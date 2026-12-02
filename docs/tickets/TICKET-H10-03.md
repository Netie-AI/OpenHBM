---
id: TICKET-H10-03
epic: EPIC-H10
ip: lpu_mesh
status: closed
gates: G0,G2
---

## Problem

A single stub master is not a **mesh**. PRD-001 H10 acceptance is a
minimal LPU mesh that exercises Port-1. Without a generate / tiny
interconnect of **N>=2** tiles and a documented edge attach to
`hbm4_ctrl` Port-1, agents will rename one master "mesh_top" and Mode B
will false-green.

Evidence:

- H10-02 (once landed) is one stub master leaf — not N>=2
- `docs/agent-prompts/accel_core.md` — production 4x4 is out of scope;
  MVP must be smaller and honest
- No `lpu_mesh_top` / generate-of-tiles under `hw/ip/`
- Arch overview still aspirational 16-tile; MVP RTL must not match that
  diagram as "done"

## Acceptance (EARS)

WHEN a stranger opens the mesh MVP RTL top, THE SYSTEM SHALL present a
synthesisable mesh / tile fabric top that instantiates **N>=2** stub
LPU masters (parameterised generate preferred), with a single edge /
mux / simple interconnect that can attach to controller Port-1 AXI
(`lpu_*`), reset-idle when unused, and doc text that N is MVP (not 16)
— without RedMulE, TileLink-C, or claiming production NoC.

## Acceptance one-liner (for verify run)

```bash
python -c "from pathlib import Path; t=Path('hw/ip/lpu_mesh/rtl').read_text() if False else None; import re; files=list(Path('hw/ip/lpu_mesh/rtl').glob('*.sv')); blob='\n'.join(f.read_text(encoding='utf-8') for f in files); assert re.search(r'generate|for\s*\(.*begin\s*:\s*g_', blob), 'need generate of tiles'; assert re.search(r'N_TILE|NUM_TILE|n_tile', blob, re.I), 'need tile-count param'; print('OK mesh generate surface in', len(files), 'sv files')"
```

(Runner may replace with a dedicated check that asserts param default
N>=2 and Port-1 / `lpu` attach tokens.)

## Why it is not a one-liner

YAGNI interconnect vs fake mesh: generate + edge attach must be real
enough for H10-04 to drive Port-1 **via** mesh, but must refuse 16-tile
TileLink-C scope creep in the same PR.

## Step: 5 / 5

## Agent prompt

> Implement TICKET-H10-03 for EPIC-H10. Requires H10-01 contract +
> H10-02 stub master. Read `docs/epics/EPIC-H10.md`, this ticket,
> H10-01/02 artifacts, Port-1 contract, CLAUDE.md. Laptop-ASCII only.
> No JEDEC paste. No overwrite-queues. No H11/H12. No RedMulE vendor.
>
> 1. Add `hw/ip/lpu_mesh/rtl/lpu_mesh_top.sv` (or name frozen in
>    H10-01) that:
>    - Parameters `N_TILE` (or equivalent) with default **>=2**
>    - `generate` of N stub masters (`lpu_stub_master` / H10-02 module)
>    - Tiny YAGNI interconnect: simple RR/mux or fixed tile-0 edge
>      master toward external Port-1 AXI master port bundle — enough
>      that two tiles exist and one path can reach `lpu_*`
> 2. Do **not** implement TileLink-C, 2D routing, or 16-tile grid.
> 3. Update `lpu_mesh.md` port/param table for the top; state MVP N
>    and deferred production mesh.
> 4. Optional wrapper that binds mesh edge master wires toward
>    `hbm4_ctrl` Port-1 for sim — may live under `hw/ip/lpu_mesh/` or
>    a tiny subsystem folder; YAGNI: skip full SoC reparent.
> 5. Keep F8: no silent overwrite between tiles; backpressure / stall
>    OK; do not invent stomp queues.
>
> Do **not** add cocotb coverplan (H10-04). Do **not** add ready.py
> (H10-05). Do **not** start H11.
>
> Min verify: acceptance one-liner. Do **not** close. Update
> `Step: N / 5`.
