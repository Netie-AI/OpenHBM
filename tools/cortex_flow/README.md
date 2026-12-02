# tools/cortex_flow

Reference **FactsCapture** tooling for the Cortex Idea→Paper spine
(`docs/cortex/`). Semiconductor / OpenHBM path first; other domains plug in
their own log parsers later.

## Commands

```bash
# Phase gate (WSL): nieda-eval, fail if score < 80
bash tools/cortex_flow/run_phase_gate.sh hbm4_ctrl

# Copy live RTL/logs into arxiv_package (skips missing sources)
python -m tools.cortex_flow.capture_eval_artifacts --ip hbm4_ctrl --dry-run
python -m tools.cortex_flow.capture_eval_artifacts --ip hbm4_ctrl

# Parse eval_results + rtl LOC; parity-check 00_verified_facts.md
python -m tools.cortex_flow.gen_verified_facts --package arxiv_package --dry-run

# Optional: write knowledge/AUTO_METRICS.md for human merge
python -m tools.cortex_flow.gen_verified_facts --package arxiv_package --write-metrics-section
```

Activate OSS CAD + venv before harness commands (see `AGENTS.md`).
