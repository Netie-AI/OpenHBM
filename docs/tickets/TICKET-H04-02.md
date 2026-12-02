---
id: TICKET-H04-02
epic: EPIC-H04
ip: docs-only
status: closed
gates: G0
---

## Problem

EPIC-H04 acceptance requires a diagram under `docs/diagrams/` per leaf IP.
Today `docs/diagrams/` has only overview assets; timing sequence sources
live under `docs/spec/diagrams_src/*.mmd` and are not linked from leaf
docs. Leaf `doc/<ip>.md` Diagram sections (after H04-01) will point at
missing files.

Evidence:

- `docs/diagrams/` — `openhbm-overview.mmd`, architecture drawio,
  `refresh_mgr-eval.md`; **no** `addr_map.mmd` / `ecc.mmd` /
  `refresh_mgr.mmd` / `hbm4_ctrl.mmd`
- `docs/spec/diagrams_src/` — `single_read.mmd`, `single_write.mmd`,
  `awlen3_write_burst.mmd`, `bank_conflict_pre_act.mmd`,
  `refresh_interrupt.mmd` (ctrl-level; not leaf-linked)
- Arrival timeline: `docs/spec/arrival_timeline_cleanroom.md` (cite for
  ctrl happy path; do not invent JEDEC labels)

## Acceptance (EARS)

WHEN `make lint-docs` runs the diagram-link checker, THE SYSTEM SHALL
exit 0 only if each of the four leaf IP docs links an existing
`docs/diagrams/<ip>.mmd` (or `.md` mermaid wrapper) file, AND each of
those four diagram files exists and is non-empty mermaid (starts with a
`flowchart` / `sequenceDiagram` / `graph` / `%%` mermaid header).

## Acceptance one-liner (for verify run)

```bash
python util/lint/check_ip_diagrams.py
```

## Why it is not a one-liner

Must choose mermaid (not invent drawio/excalidraw unless already needed),
reuse `diagrams_src` for hbm4_ctrl without claiming phy_shim exists as
real IP, and keep diagram content honest about stubs. Trap: copying
`phy_shim (missing)` into a leaf "shipped" diagram without labeling it
deferred to H06.

## Step: 4 / 4

## Agent prompt

> Implement TICKET-H04-02 for EPIC-H04. Prefer after H04-01 so Diagram
> sections already name `docs/diagrams/<ip>.mmd`. Read
> `docs/spec/diagrams_src/*.mmd`, `docs/spec/arrival_timeline_cleanroom.md`,
> and the four leaf docs. Mermaid only under `docs/diagrams/`. Do **not**
> require drawio/excalidraw MCP. No phy_shim IP tree. No H05+.
>
> 1. Create four mermaid sources:
>    - `docs/diagrams/addr_map.mmd` — block / dataflow of region table +
>      XOR map + outreg (from `addr_map` doc / RTL).
>    - `docs/diagrams/ecc.mmd` — encode/decode path.
>    - `docs/diagrams/refresh_mgr.mmd` — refresh / DRFM / PRAC handshake
>      at block level (no JEDEC numeric paste).
>    - `docs/diagrams/hbm4_ctrl.mmd` — prefer adapting
>      `docs/spec/diagrams_src/single_read.mmd` (or single_write) into
>      `docs/diagrams/`; label phy_shim as **deferred H06** / missing, not
>      as shipped IP. Keep `[SEE-SPEC]` / stub notes.
> 2. Ensure each leaf `doc/<ip>.md` Diagram section links the matching
>    file with a relative markdown link that resolves.
> 3. Add `util/lint/check_ip_diagrams.py`: for each of the four IPs,
>    resolve the first `docs/diagrams/...` path mentioned in the Diagram
>    section; require the file exists and size > 0; optionally require
>    mermaid keyword. Wire into `make lint-docs` after H04-01 skeleton
>    check (if present).
> 4. Do not invent coverplan traceback (H04-03/04). Do not close.
>    Update `Step: N / 4`.
>
> Min verify: acceptance one-liner. Depends on H04-01 Diagram section
> paths; if H04-01 not landed, create diagrams and still add the link
> lint so H04-01 fill can point at real files.
