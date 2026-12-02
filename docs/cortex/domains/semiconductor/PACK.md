# Domain pack: semiconductor

## Intent

RTL / semiconductor IP developed in **simulation and formal** — no fab required
for Idea→Paper. OpenHBM v0.2 is the reference implementation of this pack.

## Grounding

Default: `digital_only`  
Silicon PPA / tapeout claims require real `sc_summary.json` or lab data — never invent.

## Binding contracts (OpenHBM)

- [`CLAUDE.md`](../../../CLAUDE.md) — SV subset, CDC, assertion-first
- [`AGENTS.md`](../../../AGENTS.md)
- [`docs/agent-prompts/_preamble.md`](../../../agent-prompts/_preamble.md)
- Phase plan example: [`OPENHBM_CURSOR_PLAN_v0.2.md`](../../../../OPENHBM_CURSOR_PLAN_v0.2.md)

## Tools

- OSS CAD Suite (Verilator, SymbiYosys, Verible, sv2v)
- cocotb + Python golden reference
- `python -m tools.agent_eval.harness.run --ip <ip>`
- Capture helpers: `tools/cortex_flow/`

## Phase template (OpenHBM-style)

| Phase | Pattern |
|-------|---------|
| Pn | SVA stubs → RTL → cocotb → sby → nieda-eval ≥80 → commit → next |

## Verifier

```bash
source ~/oss-cad-suite/environment
PATH=~/OpenHBM/.venv/bin:~/oss-cad-suite/bin:/usr/bin:/bin:$PATH \
  python3 -m tools.agent_eval.harness.run --ip <ip> --no-mutation
# or: tools/cortex_flow/run_phase_gate.sh <ip>
```

**Gate:** ≥ **80/100** (release target often 100). Formal hard-fail classes → score 0.

## Facts schema fields

- RTL file count / LOC
- cocotb PASS/FAIL counts
- formal assertion count + BMC depth
- nieda-eval score
- toolchain versions  
Captured via `python -m tools.cortex_flow.gen_verified_facts`

## Paper venue hints

- arXiv **cs.AR**; IEEE two-column
- Frozen package pattern: `arxiv_package/` + `knowledge/00_verified_facts.md`
- Worked example: [`../../examples/openhbm_v0.2.md`](../../examples/openhbm_v0.2.md)

## Forbidden evidence

Invented PPA, JEDEC PDF paste, claiming silicon without artifacts
