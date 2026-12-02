---
keywords: prd, epic, ticket, delivery-loop, jesd, clean-room, arrival-timeline, automation, gates
main_idea: Founding PRD-001 sliced H01-H12; clean-room arrival timeline named; docs/process delivery loop + status.py; Wave1 epic-agent next — no false JEDEC compliance.
---

# Finding: OpenHBM PRD + delivery orchestration invoke

## Agents
- Orchestration design [Delivery loop docs](f283cb14-1356-4beb-b784-04c404358e6e)
- PRD slice [PRD-001](3d116dc3-fb0b-4550-ab43-d8e7a838c084)
- JEDEC clean-room timing [Arrival timeline](0e720bc6-c852-416a-a745-df6400969a8d)
- Epic H01 [in flight](pending)

## Golden rules
1. Blueprint PRD is canonical; repo `docs/prd/PRD-001.md` is pointer only.
2. No full JESD270-4A claim until E2E + DRAMsim4 + phy_shim (false-green finding).
3. Loop: prd-agent -> epic-agent -> ticket-runner (new chat) -> verifier (different run) -> epic residual -> PRD residual.
4. Ticket = cocotb/formal/doc-check; epic = agent-eval >=80 + coverplan + no assert True.
5. Cadence/Synopsys MCP = EPIC-H12 parked; OSS gates remain spine.

## Artifact
- `D:\Netie\Software Blueprint\OpenHBM\PRD-001-openhbm-controller-lpu.md`
- `docs/process/DELIVERY_LOOP.md`
- `docs/spec/arrival_timeline_cleanroom.md`
- `python scripts/delivery_loop/status.py`
