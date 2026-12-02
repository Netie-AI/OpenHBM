# Worked example: OpenHBM v0.2 → arXiv package

Maps the universal spine onto the real OpenHBM semiconductor project.

| Spine stage | What happened in OpenHBM |
|-------------|--------------------------|
| DomainRouter | `semiconductor`, `digital_only` |
| PreciseResearch | Clean-room timing `docs/spec/`; JEDEC not pasted; RFCs under `docs/rfcs/` |
| MethodSpec | Assertion-first (`CLAUDE.md` §13); phase map `OPENHBM_CURSOR_PLAN_v0.2.md` P1–P10 |
| Executor | Cursor/agents implemented RTL + cocotb per phase |
| VerifierGate | `nieda-eval` ≥80 (release **100/100**); feedback under `tools/agent_eval/feedback/hbm4_ctrl/` |
| FactsCapture | Frozen into `arxiv_package/knowledge/00_verified_facts.md` + `eval_results/` |
| PaperAuthor | `arxiv_package/paper.tex` → `make pdf`; metrics only from verified facts |

## P6 loop (canonical debug)

1. Spec/SVA for training sequencer before RTL  
2. Implement `hbm4_ctrl_training`  
3. Harness failed (&lt;80): missing TRAIN_ERR; overlapping req latches  
4. Fix + five cocotb tests  
5. Re-score **100/100**; advance  

Documented in `arxiv_package/paper.tex` (AI-Assisted Development Methodology).

## Reproduce capture (Cortex tools)

```bash
source ~/oss-cad-suite/environment
PATH=~/OpenHBM/.venv/bin:~/oss-cad-suite/bin:/usr/bin:/bin:$PATH \
  python3 -m tools.agent_eval.harness.run --ip hbm4_ctrl --no-mutation
python3 -m tools.cortex_flow.capture_eval_artifacts --ip hbm4_ctrl
python3 -m tools.cortex_flow.gen_verified_facts --package arxiv_package --dry-run
```

## Artifacts

- Canonical RTL: `hw/ip/hbm4_ctrl/`
- Frozen paper snapshot: `arxiv_package/`
- Domain pack: [`../domains/semiconductor/PACK.md`](../domains/semiconductor/PACK.md)
