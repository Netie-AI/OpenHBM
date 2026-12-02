---
id: TICKET-H07-02
epic: EPIC-H07
ip: hbm4_ctrl_path
status: closed
gates: G0,G2
---

## Problem

`refresh_mgr` is a complete leaf IP with cocotb + formal, but the
controller path still uses an internal hardcoded 240-cycle DRFM timer
and only exposes `trefi_cycles_o` "for future refresh_mgr integration".
Refresh is present-but-unwired — the H07 buyer-visible gap.

Evidence:

- `hw/ip/hbm4_ctrl/rtl/hbm4_ctrl_chan_top.sv` (~260-278) — comment:
  "When refresh_mgr is instantiated here, connect its trefi_i...";
  DRFM arm uses `cyc_q == 16'd240`
- `hw/ip/refresh_mgr/rtl/refresh_mgr.sv` — real DRFM/PRAC leaf; never
  instantiated under ctrl or any subsystem
- `hw/ip/hbm4_ctrl/doc/hbm4_ctrl.md` TODO — "Plug in refresh_mgr once
  integrated (H07)"
- No `refresh_mgr` instance in `hw/ip/hbm4_ctrl/rtl/*.sv` or
  `hw/subsystems/`

## Acceptance (EARS)

WHEN the controller / subsystem path elaborates after this ticket, THE
SYSTEM SHALL instantiate `refresh_mgr` on that path with `trefi` (or
documented equivalent) driven from the ctrl tREFI source rather than
leaving refresh as an orphan leaf, AND the hardcoded 240-cycle-only
DRFM arm SHALL no longer be the sole documented refresh request path
for the integration top — without wiring `ecc`/`addr_map` yet (H07-03)
and without claiming H08 E2E coverplan green.

## Acceptance one-liner (for verify run)

```bash
python -c "from pathlib import Path; hits=[]; 
for p in list(Path('hw/subsystems').rglob('*.sv'))+list(Path('hw/ip/hbm4_ctrl/rtl').glob('*.sv')):
 t=p.read_text(encoding='utf-8', errors='replace');
 
 if 'refresh_mgr' in t and ('u_' in t or 'inst' in t.lower() or 'refresh_mgr #' in t or 'refresh_mgr (' in t): hits.append(str(p));
assert hits, 'no refresh_mgr instance site'; print('OK refresh wire sites', hits)"
```

(Prefer also: Docker `openhbm-sim:local` compile of the subsystem top if
host lacks make — note residual if blocked.)

## Why it is not a one-liner

Must choose instance site (subsystem top vs inside `hbm4_ctrl` /
chan_top), connect tREFI without inventing a second timer semantics,
keep CLAUDE.md leaf discipline, and avoid silently dual-driving DRFM
ack/pending with the old 240-cycle stub still "winning".

## Step: 5 / 5

## Implementer notes (do not close -- verify run owns close)

- Wired `u_refresh_mgr` + `u_trefi_ctrl` in `hbm4_ctrl_path`.
- Gated leaf 240-cycle stub via `LEGACY_DRFM_TIMER_EN` (default 1 for leaf smoke).
- Acceptance one-liner: OK (see verify).
- Status remains **open** until a different run verifies.

## Agent prompt

> Implement TICKET-H07-02 for EPIC-H07. Requires H07-01 skeleton in tree.
> Read `docs/epics/EPIC-H07.md`, this ticket,
> `hw/ip/refresh_mgr/rtl/refresh_mgr.sv`,
> `hw/ip/hbm4_ctrl/rtl/hbm4_ctrl_chan_top.sv` (tREFI / DRFM stub),
> `docs/agent-prompts/refresh_mgr.md`, and subsystem README from H07-01.
> Laptop-ASCII only. No H08+. No JEDEC paste. No commercial EDA.
>
> 1. Instantiate `refresh_mgr` in `hw/subsystems/hbm4_ctrl_path/` top
>    and/or under ctrl channel path — pick the YAGNI site that can drive
>    DRFM request/ack vocabulary already present on ctrl. Prefer
>    subsystem top wrapping ctrl if that avoids a large ctrl rewrite.
> 2. Connect tREFI / refresh timing input from existing
>    `hbm4_ctrl_trefi_ctrl` / `trefi_cycles` surface (documented in RTL
>    header cycle narrative). Retire or gate the hardcoded 240-cycle-only
>    path so the integration top is not dual-sourced without comment.
> 3. Update `hbm4_ctrl.md` / subsystem doc: refresh is wired (H07); still
>    no compliance claim; ecc/addr_map still H07-03.
> 4. Do **not** wire `ecc` or `addr_map` yet. Do **not** add anti-stub
>    cocotb (H07-04). Do **not** add ready.py (H07-05).
>
> Min verify: acceptance one-liner (+ synth/elab note if tools present).
> Do **not** close. Update `Step: N / 5`.
