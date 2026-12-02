---
id: TICKET-H10-01
epic: EPIC-H10
ip: lpu_mesh
status: closed
gates: G0
---

## Problem

PRD-001 Wave 5 / EPIC-H10 require a **published LPU mesh MVP** contract
that freezes a tiny Port-1-exercising fabric and names what is deferred.
Today H09 closed dual-AXI + QoS with an explicit "not mesh" ban; there
is **no** `hw/ip/lpu_mesh/` (or sibling) IP, no mesh MVP freeze lint,
and aspirational docs still describe a 16-tile RedMulE / TileLink-C
4x4 NoC. Agents will boil the ocean into full `accel_core` or claim
"mesh done" from H09 dual-port green.

Evidence:

- No `hw/ip/lpu*` / `hw/ip/accel_core/` tree (Glob 0 hits)
- `docs/agent-prompts/accel_core.md` — mission is 16 LPU tiles +
  RedMulE + TileLink-C 4x4 (production shape, not Wave-5 MVP)
- `docs/arch/overview.md` L14 — H09 ready is **not** LPU mesh; L29–30
  still draw `accel_core: 16 LPU tiles` + `NoC: TileLink-C 4x4 mesh`
- `hw/ip/hbm4_ctrl/doc/axi4_frontend_contract.md` Dual-AXI section —
  Port-1 freeze; "Does **not** claim an LPU mesh"
- `Makefile` `lint-docs` — ends at `check_lpu_axi_qos_ready.py`; no
  mesh MVP contract gate
- Blueprint PRD-001 Wave 5: "Minimal LPU mesh that exercises the
  second port; not Phase-1 DoD"

## Acceptance (EARS)

WHEN a stranger opens the LPU mesh MVP contract surface, THE SYSTEM
SHALL present (1) an MVP freeze naming N>=2 stub tiles / LPU masters
that attach to controller Port-1 (`lpu_*` / H09 surface), (2) an
explicit **deferred** list (full RedMulE tile, 16-tile TileLink-C
mesh, multi-die / `compute_ss`, SFPU / baby cores), (3) F8 /
overwrite-queue ban still binding via H09 (no new silent-stomp QoS),
AND (4) honesty that this is **not** Phase-1 DoD and **not** full
JESD270-4A compliance — without implementing stub RTL (H10-02) or
mesh generate (H10-03).

## Acceptance one-liner (for verify run)

```bash
python util/lint/check_lpu_mesh_mvp_contract.py
```

## Why it is not a one-liner

Irreversible narrative: if MVP is undefined, H10-02..04 inherit either
a one-master rename ("fake mesh") or a RedMulE boil-the-ocean scope.
Must freeze MVP vs deferred before any RTL.

## Step: 5 / 5

## Agent prompt

> Implement TICKET-H10-01 for EPIC-H10. Read `docs/epics/EPIC-H10.md`,
> this ticket, `hw/ip/hbm4_ctrl/doc/axi4_frontend_contract.md` (Port-1
> / F8), `docs/agent-prompts/accel_core.md` (aspirational — **do not
> implement**), `docs/arch/overview.md`, PRD-001 Wave 5 H10 line
> (Blueprint), and `util/lint/check_dual_axi_contract.py` as lint
> pattern. Laptop-ASCII only. No GitHub numbers. No H11/H12. No JEDEC
> paste. Do **not** weaken `check_compliance_claims.py`. Do **not**
> invent overwrite-queues. Do **not** reopen H05-04/H06-04 DPI or ctrl
> 48/50.
>
> 1. Publish mesh MVP contract. Prefer new leaf doc
>    `hw/ip/lpu_mesh/doc/lpu_mesh.md` (create `hw/ip/lpu_mesh/doc/` +
>    minimal `data/README.md` stub if needed for IP skeleton) **or** a
>    sibling under `hbm4_ctrl/doc/` with a one-line pointer from
>    `axi4_frontend_contract.md` / `hbm4_ctrl.md` / arch overview —
>    one canonical freeze surface. Title it **LPU mesh MVP** clearly.
> 2. Include:
>    - Freeze banner: Wave-5 additive; exercises H09 Port-1; not
>      Phase-1 DoD; not production accel_core.
>    - MVP shape: N>=2 stub LPU masters / tiles; edge attaches to
>      Port-1 AXI (`lpu_*`); F8 / H09 QoS still binding.
>    - Deferred (hard): RedMulE systolic, SFPU, baby cores, 1.5 MiB
>      scratchpad, TileLink-C 4x4, 16-tile grid, multi-die.
>    - Honesty: stub masters may drive reduced-full AXI only; RFC 0003
>      stub W/R still applies on ctrl side until a later datapath bump.
> 3. Optional short RFC `docs/rfcs/0005-lpu-mesh-mvp.md` — YAGNI: skip
>    if the contract doc alone names MVP vs deferred + F8.
> 4. Create `util/lint/check_lpu_mesh_mvp_contract.py` that exits 0 iff
>    the contract surface exists and contains (case-insensitive where
>    noted): mesh MVP vocabulary; Port-1 / `lpu` / second-port attach;
>    N>=2 or "two or more" tile/master count; deferred / not-RedMulE /
>    not-16-tile (or equivalent honesty); F8 or overwrite ban pointer.
>    Fail with path + missing token. No `assert True`.
> 5. Wire into `make lint-docs` after H09 dual-AXI / QoS ready (or after
>    dual contract — keep order stable).
> 6. Light-touch `docs/arch/overview.md`: mark 16-tile / TileLink-C as
>    aspirational / deferred; point to mesh MVP when present. Do **not**
>    rewrite accel_core prompt into production scope.
>
> Do **not** change ctrl / mesh RTL (H10-02/03). Do **not** add cocotb
> (H10-04). Do **not** add ready.py (H10-05). Do **not** start H11.
>
> Min verify: acceptance one-liner. Do **not** close. Update
> `Step: N / 5`.
