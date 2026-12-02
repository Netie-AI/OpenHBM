---
id: TICKET-H03-04
epic: EPIC-H03
ip: ecc
status: closed
gates: G5
---

## Problem

EPIC-H03 acceptance requires **one leaf** re-scored >=80 with a named
`dv/coverplan.txt`. Coverplan matching exists in `stage_func_cov`, and
`hw/ip/ecc/dv/coverplan.txt` already lists required bins, but there is no
automated proof that (a) coverplan matching awards full `func_cov` when bins
hit, and (b) the weighted total can still clear 80 under honest stages.
Full `make agent-eval PROMPT=...` is often host-blocked (no GNU make / WSL
bash — same class of residual as H02-04). Prefer a harness unit test over
claiming a local leaf eval that cannot run.

Evidence:

- `hw/ip/ecc/dv/coverplan.txt` — named bins exist
- `tools/agent_eval/harness/stages/sim.py:128-144` — coverplan fraction
- No `tools/agent_eval/tests/` proving coverplan hit -> high func_cov /
  total >=80 with stubbed sibling stages
- H02-04 note: sim host-blocked on Windows without make — do not reopen H02

## Acceptance (EARS)

WHEN the harness coverplan unit tests run, THE SYSTEM SHALL prove that a
synthetic coverage.xml hitting all bins listed in a named coverplan yields
`func_cov` score_unit 1.0, AND that an `IpScoring` built with that result
plus passing stub stages reaches total >=80 — without requiring Verilator.
IF the host can run `make agent-eval PROMPT=docs/agent-prompts/ecc.md`,
capture the score; if not, document CI-only for the full leaf path in the
ticket verify note (unit test remains the closable gate).

## Acceptance one-liner (for verify run)

```bash
python -m pytest tools/agent_eval/tests/test_coverplan_scoring.py -q
```

## Why it is not a one-liner

Must synthesize coverage XML matching real coverplan name shape, compose
IpScoring without lying about hard_fail (H03-02 must land first or this
ticket stubs hard_fail-clean fixtures), and keep a clear CI vs unit-test
split so Mode B is not UNVERIFIABLE on a make-less host.

## Step: 4 / 4

## Host note

Full leaf `make agent-eval PROMPT=docs/agent-prompts/ecc.md` is CI-only on this host (no GNU make / oss-cad-suite); acceptance is `python -m pytest tools/agent_eval/tests/test_coverplan_scoring.py -q` (see `.github/workflows/agent-eval.yml` for the full leaf path).

## Agent prompt

> Implement TICKET-H03-04 for EPIC-H03. Prefer after H03-02 is verify-ready
> so empty-coverplan hard_fail does not surprise this test. Read
> `sim.py` `stage_func_cov`, `scoring.py`, `hw/ip/ecc/dv/coverplan.txt`.
>
> 1. Add `tools/agent_eval/tests/test_coverplan_scoring.py`:
>    - Build a temp dir with `dv/coverplan.txt` copied from ecc (or inline
>      the same bin names) and a minimal `coverage.xml` where every
>      required `coverpoint.bin` has hits>0
>    - Call `stage_func_cov` with a `StageContext` pointing at that tree
>    - Assert score_unit == 1.0 and detail mentions coverplan match count
>    - Build `IpScoring(ip_name="ecc")`, add func_cov result plus stub
>      lint/elab/sim_pass/formal at 1.0 (mutation optional / omit), assert
>      `total() >= 80` and `passed()`
>    - Negative case: omit one required bin from XML -> func_cov < 1.0
> 2. If `addr_map` lacks `dv/coverplan.txt`, do **not** invent a full
>    coverplan in this ticket unless needed for the unit test fixture —
>    ecc's existing file is enough.
> 3. Optional best-effort: if `make` + oss-cad-suite work on the host, run
>    `make agent-eval PROMPT=docs/agent-prompts/ecc.md` and paste score into
>    a verify note; if blocked, write one sentence in the ticket body
>    under `## Host note` that full leaf eval is CI-only
>    (`.github/workflows/agent-eval.yml`) and unit test is the acceptance.
> 4. Do not weaken the gate threshold. Do not close. Update `Step: N / 4`.
>
> Min verify: acceptance one-liner (pytest). Depends on H03-02 semantics
> for hard_fail; if H03-02 not merged yet, keep fixtures free of
> `assert True` and non-empty coverplans.
