---
id: TICKET-H05-02
epic: EPIC-H05
ip: dramsim4
status: closed
gates: G0,G8
---

## Problem

PRD H05 requires an HBM4 timing patch derived from the clean-room doc.
README plan-of-record names `scripts/patch_dramsim3_for_hbm4.py`, but that
script does not exist; the ini holds numeric bounds with no lint binding
them to `docs/spec/hbm4_timing.adoc`. Agents can invent JEDEC-looking
constants or drift the ini from the clean-room source.

Evidence:

- `scripts/patch_dramsim3_for_hbm4.py` — **missing** (cited by
  `hw/vip/dramsim4/README.md` plan-of-record step 2)
- `hw/vip/dramsim4/cfg/hbm4_8gbps.ini` — timing section present; no checker
  ties CL/CWL/tRCD/... provenance to `docs/spec/hbm4_timing.adoc`
- `docs/spec/hbm4_timing.adoc` — many rows remain `[SEE-SPEC]`; patch must
  not burn false exacts or paste JEDEC tables
- Depends on H05-01 vendored tree under `third_party/dramsim3_ref/`

## Acceptance (EARS)

WHEN the HBM4 timing patch script runs in check or apply mode, THE SYSTEM
SHALL produce (or verify) a patched DRAMsim3/HBM4 config surface under
`hw/vip/dramsim4/` whose timing keys are documented as bounds from
`docs/spec/hbm4_timing.adoc` (and/or explicit `[SEE-SPEC]` / CSR-programmable
notes), AND a python lint SHALL fail if the ini timing block drifts from
the declared binding table without updating the clean-room citation —
without pasting JEDEC PDF text.

## Acceptance one-liner (for verify run)

```bash
python scripts/patch_dramsim3_for_hbm4.py --check && python util/lint/check_dramsim4_timing_bind.py
```

## Why it is not a one-liner

Must invent a stable bind contract between clean-room adoc and ini/patch
output, keep `[SEE-SPEC]` honest, and avoid re-rolling vendor sources by
hand. Patch apply vs check modes need one script agents cannot drift.

## Step: 5 / 5

## Agent prompt

> Implement TICKET-H05-02 for EPIC-H05. Requires H05-01 artifacts in tree
> (`third_party/dramsim3_ref/` + honest README). Read
> `docs/spec/hbm4_timing.adoc`, `hw/vip/dramsim4/cfg/hbm4_8gbps.ini`, and
> this ticket. Laptop-ASCII only. No phy_shim. No JEDEC paste. No H06+.
>
> 1. Add `scripts/patch_dramsim3_for_hbm4.py` with at least:
>    - `--check` (exit 0 if current VIP config matches expected HBM4 bind)
>    - apply/default mode that stages patched config into
>      `hw/vip/dramsim4/` (prefer updating `cfg/hbm4_8gbps.ini` and/or a
>      clearly documented patch under `hw/vip/dramsim4/` — YAGNI: do not
>      fork the entire DRAMsim3 tree unless required for the bind)
> 2. Add `util/lint/check_dramsim4_timing_bind.py` that fails if required
>    timing keys in the ini are missing or if the README/adoc citation
>    tokens for clean-room provenance are absent. Do **not** invent exact
>    JEDEC numbers for `[SEE-SPEC]` rows; keep bounds + honesty comments.
> 3. Update README plan-of-record step 2 to match what the script actually
>    does (paths, flags).
> 4. Do **not** implement DPI `.cc` or cocotb smoke (H05-03/04).
>
> Min verify: acceptance one-liner (python only). Do **not** close. Update
> `Step: N / 5`.
