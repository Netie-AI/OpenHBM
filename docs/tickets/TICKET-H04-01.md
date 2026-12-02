---
id: TICKET-H04-01
epic: EPIC-H04
ip: docs-only
status: closed
gates: G0
---

## Problem

CLAUDE.md s13 and PRD-001 EPIC-H04 require each leaf IP doc to carry a
**port/parameter table** and a **cycle-by-cycle happy-path narrative**. The
four leaf docs exist but are file inventories / ASCII sketches — not
founder-readable specs. A failing coverplan bin cannot be understood from
the doc alone.

Evidence:

- `hw/ip/ecc/doc/ecc.md` — block sketch + file list; no port table; no
  cycle narrative beyond "0 cycles"
- `hw/ip/addr_map/doc/addr_map.md` — ASCII diagram + file list; no port
  table with direction/width/clock/reset
- `hw/ip/refresh_mgr/doc/refresh_mgr.md` — file list only (no diagram,
  ports, or cycle narrative)
- `hw/ip/hbm4_ctrl/doc/hbm4_ctrl.md` — hierarchy + TODO; contracts live in
  sibling files; no leaf-style port table / cycle narrative for the top
- No `util/lint/check_ip_doc_skeleton.py` (or equivalent) under
  `make lint-docs`

## Acceptance (EARS)

WHEN `make lint-docs` runs the IP-doc skeleton checker, THE SYSTEM SHALL
exit 0 only if each of
`hw/ip/{addr_map,ecc,refresh_mgr,hbm4_ctrl}/doc/<ip>.md` contains
named sections for (1) port/parameter table, (2) cycle narrative, and
(3) diagram link placeholder, with a non-empty markdown table of ports
(columns at least: name, dir, width, clock domain, reset value or `-`)
and a cycle narrative of at least three numbered steps describing the
canonical happy path — without inventing phy_shim.

## Acceptance one-liner (for verify run)

```bash
python util/lint/check_ip_doc_skeleton.py
```

## Why it is not a one-liner

Must invent a stable section contract agents cannot drift from, fill four
docs from real RTL ports (not invent names), and keep hbm4_ctrl honest
about stub datapath (H02 contracts) without pasting JEDEC. Diagram *files*
are H04-02 — this ticket only requires a Diagram section that names the
intended `docs/diagrams/<ip>.mmd` path.

## Step: 5 / 5

## Agent prompt

> Implement TICKET-H04-01 for EPIC-H04. Read `CLAUDE.md` s13, this ticket,
> `docs/epics/EPIC-H04.md`, and the four leaf docs under `hw/ip/*/doc/`.
> Read top module ports from `hw/ip/<ip>/rtl/<ip>.sv` (and packages as
> needed). Laptop-ASCII only. No phy_shim. No GitHub numbers. No H05+.
>
> 1. Add `util/lint/check_ip_doc_skeleton.py` that, for each of
>    `addr_map`, `ecc`, `refresh_mgr`, `hbm4_ctrl`:
>    - Requires `hw/ip/<ip>/doc/<ip>.md` to exist.
>    - Requires headings (case-insensitive match OK) roughly:
>      `## Port` / `## Ports` / `## Port and parameter` (or `## Port/parameter`),
>      `## Cycle` (cycle narrative), and `## Diagram`.
>    - Under the port section: at least one markdown table with a header
>      row containing `name` and `dir` (and prefer width / clock / reset).
>    - Under the cycle section: at least 3 lines matching a numbered step
>      pattern (`1.` / `1)` / `- cycle` narrative bullets).
>    - Under Diagram: a markdown link or backtick path containing
>      `docs/diagrams/` (file need not exist yet — H04-02).
>    Exit non-zero with file + missing rule. No vacuous `assert True`.
> 2. Update all four `doc/<ip>.md` files to pass the checker. Port rows
>    must match RTL (direction, width). For `hbm4_ctrl`, point readers to
>    `axi4_frontend_contract.md` / `dfi_boundary_contract.md` for frozen
>    bus detail; still provide a top-level port/parameter summary table.
>    Cycle narrative = happy path only; mark stubs `[STUB]` / cite H02
>    where datapath is fabricated. No pasted JEDEC numbers — use
>    `[SEE-SPEC]` / clean-room timing doc refs.
> 3. Wire the script into `make lint-docs` after the H03 checks.
> 4. Optional one-line note in each Diagram section:
>    `docs/diagrams/<ip>.mmd` (created in H04-02).
>
> Min verify: acceptance one-liner. Do **not** create diagram `.mmd`
> files (H04-02). Do **not** add coverplan traceback tables (H04-03/04).
> Do **not** close. Update `Step: N / 5`.
