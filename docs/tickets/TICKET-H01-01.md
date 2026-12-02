---
id: TICKET-H01-01
epic: EPIC-H01
ip: docs-only
status: closed
gates: G0, G8
---

## Problem

`docs/spec/hbm4_timing.adoc` holds public geometry and `[SEE-SPEC]` / CSR
placeholders but does **not** declare itself the sole numeric timing source,
and does not cross-link the named arrival events already defined in
`docs/spec/arrival_timeline_cleanroom.md` (e.g. `ACT_fire`, `CAS_fire`,
`RDDATA_first_beat`, `WRDATA_launch`). Agents can invent timing tables or
paste JEDEC numbers into RTL without a single freeze surface.

Evidence: `hbm4_timing.adoc` ends at DRFM / open questions with no arrival
event section; arrival timeline exists as a sibling with no reverse link from
the adoc into those event names.

## Acceptance (EARS)

WHEN an agent or stranger opens `docs/spec/hbm4_timing.adoc`, THE SYSTEM SHALL
state that this file is the only numeric timing source, keep exact values as
`[SEE-SPEC]` or `[CSR-DEFAULT]`, and list the named arrival events from
`arrival_timeline_cleanroom.md` as cross-links (event names + path only —
no JEDEC numeric tables pasted).

## Acceptance one-liner (for verify run)

```bash
python util/lint/check_timing_freeze.py
```

## Why it is not a one-liner

Must add a freeze banner, a bidirectional link policy, and an arrival-event
xref section without smuggling PDF numbers; needs a script that asserts the
required event names appear as links, not a hand-wavy README edit.

## Step: 4 / 4

## Agent prompt

> Implement TICKET-H01-01 for EPIC-H01. Read `CLAUDE.md` s14 (no JEDEC paste),
> `docs/spec/hbm4_timing.adoc`, and `docs/spec/arrival_timeline_cleanroom.md`.
>
> 1. Add a top-of-doc **Canonical numeric source** warning to `hbm4_timing.adoc`:
>    this file is the only numeric timing source; exact values stay `[SEE-SPEC]`
>    or CSR; cite arrival timeline for phase order.
> 2. Add an `== Named arrival events` section that cross-links (AsciiDoc links
>    or explicit paths) at least these event names from the arrival timeline:
>    `ACT_fire`, `RCD_done`, `CAS_fire`, `PRE_fire`, `RP_done`, `RC_ok`,
>    `WRDATA_launch`, `RDDATA_first_beat`, `REF_fire`, `DRFM_fire`.
>    Link text = event name; target = `arrival_timeline_cleanroom.md` anchors
>    or the file + event name. **Do not paste JEDEC numbers.**
> 3. Add a short reciprocal pointer in `arrival_timeline_cleanroom.md` that
>    numeric values live only in `hbm4_timing.adoc`.
> 4. Create `util/lint/check_timing_freeze.py` that exits 0 iff:
>    - `hbm4_timing.adoc` contains a freeze phrase matching
>      `only numeric timing source` (case-insensitive), and
>    - each required event name appears in `hbm4_timing.adoc`, and
>    - the file still contains `[SEE-SPEC]`.
>    Fail with a clear message otherwise. No `assert True` vacuous pass.
> 5. Wire the script into `make lint` (or a `make lint-docs` target that lint
>    invokes) so local + CI can run it.
>
> Min verify: `python util/lint/check_timing_freeze.py` and `make lint` (or
> `make lint-docs`). Do **not** close this ticket; leave `status: open` for a
> different verify run. Update `Step: N / 4` as you go. Do not start EPIC-H02.
