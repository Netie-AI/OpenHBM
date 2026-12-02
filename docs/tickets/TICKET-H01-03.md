---
id: TICKET-H01-03
epic: EPIC-H01
ip: docs-only
status: closed
gates: G0
---

## Problem

External-facing docs still overclaim or bury honesty. README Citation bibtex
title says `JEDEC-compliant HBM4 controller` (`README.md:129`). A stranger
cannot, in under 10 minutes, find a single "start here" path that ties
README honesty -> `hbm4_timing.adoc` -> arrival timeline -> compliance ban.

Evidence: `README.md:129` bibtex; no `docs/spec/README.md` (or equivalent)
index for the 10-minute read.

## Acceptance (EARS)

WHEN a stranger opens the repo README and follows the documented timing/honesty
links, THE SYSTEM SHALL present scaffold / not-certified language, zero positive
`JEDEC-compliant` claims in README or bibtex, and a short start-here path that
reaches `hbm4_timing.adoc` and the compliance-claim policy in under 10 minutes
of reading.

## Acceptance one-liner (for verify run)

```bash
python util/lint/check_compliance_claims.py && python util/lint/check_timing_freeze.py
```

(plus manual: open `docs/spec/README.md` or the linked start-here section —
verifier confirms the three links exist in under 2 minutes of skimming)

## Why it is not a one-liner

Bibtex, README Status, and a new start-here index must stay consistent with
the H01-02 ban script; fixing only one surface leaves the false-green claim
elsewhere.

## Step: 4 / 4

## Agent prompt

> Implement TICKET-H01-03 for EPIC-H01. Depends on H01-01 freeze script and
> H01-02 claim checker existing (or implement after them in the same wave).
>
> 1. Fix `README.md` Citation bibtex: remove `JEDEC-compliant`; use wording
>    like `simulation-first HBM4 controller scaffold (not JEDEC-certified)`.
> 2. Keep / strengthen the Status honesty paragraph (scaffold, not certified,
>    not complete 32x2). Link clearly to `docs/spec/hbm4_timing.adoc`.
> 3. Add `docs/spec/README.md` (start-here, <=40 lines) with exactly three
>    mandatory links: `hbm4_timing.adoc` (numeric source),
>    `arrival_timeline_cleanroom.md` (phase order), and a sentence that full
>    JESD270-4A compliance is **not** claimed until E2E+DRAMsim4+phy_shim
>    (cite PRD-001 / false-green finding path).
> 4. Point README Status or What-this-is at `docs/spec/README.md`.
>
> After edits, `python util/lint/check_compliance_claims.py` must exit 0 on
> the tree. Do not invent JEDEC numbers. Do **not** close. Do not start H02.
