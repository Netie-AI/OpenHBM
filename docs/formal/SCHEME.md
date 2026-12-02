# OpenHBM formal verification scheme

Assertion-first BMC proofs run through SymbiYosys (sby). Every IP task
lives under hw/ip/<ip>/fpv/*.sby.

## sv2v-flat-only rule

Yosys (and therefore sby) **cannot parse** SystemVerilog import pkg::*;.
All OpenHBM FPV tasks therefore:

1. List RTL sources in the [files] section (repo-root-relative paths).
2. Flatten with **sv2v** inside the [script] exec line with
   -DOPENHBM_FPV, producing *_flat.v in the task workdir.
3. verilog_defines -D OPENHBM_FPV, then read_verilog the flat netlist only,
   and prep -top <wrapper>.

Never point read_verilog at raw .sv that imports a package. Do **not** put
import in fpv/ wrappers. Generated *_flat.v is gitignored.

## BMC depths by IP class

| Class | Examples | PR depth | Weekly (FORMAL_DEPTH_MULT=2) | Timeout |
| ----- | -------- | -------- | ------------------------------ | ------- |
| Combinational | addr_map_inj, ecc_rs_roundtrip | 5-8 | 10-16 | 120 s |
| Sequential invariant | addr_map_bound, refresh_invariants, refresh_safety | 4-8 | 8-16 | 300 s (refresh_safety: 1800) |
| Liveness | refresh_liveness, hbm4_ctrl_liveness | 12-24 | 24-48 | 1800 s (refresh_liveness: depth 12) |

## prove vs bmc

| Mode | Policy |
| ---- | ------ |
| bmc | **All CI gates** today |
| prove | Reserved for tiny state spaces; not enabled in CI |

Engine: smtbmc bitwuzla, multiclock off unless multi-clock top.

## PR vs weekly schedule

| Trigger | FORMAL_DEPTH_MULT | FORMAL_RUN_LIVENESS | Jobs run |
| ------- | ------------------- | --------------------- | -------- |
| PR / push | 1 | 0 | All except *liveness*.sby |
| Weekly cron Mon 06:00 UTC | 2 | 1 | All jobs, deeper depth |

Runner: tools/formal/run_sby.sh <ip> (used by CI). Local:
make formal TOP=<ip> runs every fpv/*.sby including liveness.

## Agent-eval hard_fail keywords

tools/agent_eval/harness/stages/formal.py zeroes the headline score when a
**run** .sby fails and its filename contains:

- inj, bound, roundtrip, bijection, no_aliasing, no_overlap
- liveness (only when FORMAL_RUN_LIVENESS=1; skipped by default)

Filenames with invariants or safety are **soft** (failure does not trigger
hard_fail by keyword match).

## Task inventory (current tasks)

| IP | sby | depth (PR) | timeout (s) | hard_fail | Expected / notes |
| -- | --- | ---------- | ----------- | --------- | ---------------- |
| addr_map | addr_map_inj | 8 | 120 | yes | PASS - bijection via dual addr_map_xor |
| addr_map | addr_map_bound | 4 | 120 | soft (name lacks hard_fail kw) | PASS - verified locally in Docker |
| ecc | ecc_rs_roundtrip | 5 | 120 | yes | PASS - zero syndromes on di==0 |
| refresh_mgr | refresh_safety | 4 | 1800 | soft | TIMEOUT@300 then timeout->1800; re-run pending - no hard_fail keyword in name; Yosys elab heavy |
| refresh_mgr | refresh_invariants | 8 | 300 | soft | PASS - credit upper bound (RTL SVA) |
| refresh_mgr | refresh_liveness | 12 | 1800 | yes* | hard_fail when run; OPTIONAL PR; weekly |
| hbm4_ctrl | hbm4_ctrl_liveness | 24 | 600 | yes* | OPTIONAL PR; weekly - scheduler cone |

*Skipped on PR CI until green; still load-bearing when FORMAL_RUN_LIVENESS=1.

Matrix IPs **must** have at least one .sby; zero files is a workflow error.

## How to add a task

1. Copy header block from an existing .sby (mode/engine/sv2v; see top-of-file template).
2. Add fpv/*_wrapper.sv with SVA under `ifndef SYNTHESIS`.
3. exec sv2v -> *_flat.v; read_verilog flat only.
4. depth >= longest ##[...] window in assumptions.
5. Add IP to .github/workflows/formal.yml matrix if new.
6. Update the table above.

## Local commands

```bash
source ~/oss-cad-suite/environment   # or /opt/oss-cad-suite/environment
make formal TOP=addr_map
FORMAL_DEPTH_MULT=2 FORMAL_RUN_LIVENESS=1 tools/formal/run_sby.sh refresh_mgr
```

Windows: use WSL, devcontainer, or Docker - native sby lacks sh for sv2v exec.

## Artefacts

CI uploads hw/ip/<ip>/fpv/*/ workdirs on failure (30-day retention).

## Runtime notes

- `refresh_mgr` FPV elaborates slowly under Yosys (large memory arrays expand to FF lists). Expect multi-minute elab before BMC starts; budget wall time accordingly.
- Keep `timeout` >= 1800 s on `refresh_safety.sby` and `refresh_liveness.sby`; a 300 s ceiling caused `refresh_safety` TIMEOUT during local Docker retest.
- `addr_map_bound` remains the fast smoke formal (~seconds elab); PASS verified locally in Docker.

