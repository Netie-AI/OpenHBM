---
keywords: delivery-loop, prd-agent, epic-agent, ticket-runner, G0-G9, status.py, gates, traceback
main_idea: docs/process defines PRD→epic→ticket→verify loop with G0-G9 handoff gates; scripts/delivery_loop/status.py prints next human command — no daemon.
---

# Finding: delivery-loop automation (2026-08-04)

## Agents

- Design task: automated run system for OpenHBM PRD→epic→ticket→verify loop

## Golden rules

1. **Separate contexts** — prd-agent, epic-agent, ticket-runner each get a new chat; verifier is always a different run (R-0003).
2. **Gates are real** — `make lint|sim|formal|agent-eval`; no fake orchestrator.
3. **Per-ticket min verify** — lint + sim (+ formal if fpv touched); **per-epic hard verify** — sim-all, formal, agent-eval ≥80.
4. **Traceback** — gate failure → IP → ticket → epic → PRD section (table in DELIVERY_LOOP.md).
5. **OSS never blocked** — commercial EDA is PARK plug points in TOOL_PLUGINS.md only.
6. **status.py is YAGNI** — filesystem scan + next command; no GitHub API yet.

## Artifacts created

| Path | Role |
|------|------|
| `docs/process/DELIVERY_LOOP.md` | Full loop + min/hard verify + traceback |
| `docs/process/IP_HANDOFF_CHECKLIST.md` | G0–G9 gates |
| `docs/process/TICKET_CONTRACT.md` | RTL/doc + check + one-liner + false-green ban |
| `docs/process/TOOL_PLUGINS.md` | Verilator/cocotb/sby today; Cadence/Synopsys PARK |
| `scripts/delivery_loop/status.py` | Status printer |
| `scripts/delivery_loop/README.md` | Usage |

## Repo state at design time

- Blueprint `OpenHBM/` folder **does not exist yet** under `D:\Netie\Software Blueprint\`
- No `docs/epics/` or `docs/tickets/` yet — status.py handles missing dirs
- 4 leaf IPs: addr_map, ecc, hbm4_ctrl, refresh_mgr — all have `dv/`; fpv on all

## Founder first wave (tomorrow)

1. Create `D:\Netie\Software Blueprint\OpenHBM\PRD-001-<slug>.md` (copy structure from Cortex/DMS PRDs).
2. `python scripts/delivery_loop/status.py` → should say **run prd-agent**.
3. New chat: prd-agent one-shot (DELIVERY_LOOP.md §6) → files `docs/epics/EPIC-###.md`.
4. New chat: epic-agent on EPIC-001 → `docs/tickets/TICKET-###.md` per TICKET_CONTRACT.
5. New chat: ticket-runner → implement; **another** chat: verify + close.
6. epic-agent Mode B → prd-agent residual when wave complete.

## Follow-ups

- Add `docs/process/WAVE.md` at wave start (template in DELIVERY_LOOP.md).
- Wire `gh issue` when OpenHBM GitHub epics replace markdown files.
- Implement `tools/plugins/` only when license MCP host exists.
