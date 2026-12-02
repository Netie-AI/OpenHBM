# delivery_loop — status only (YAGNI)

No orchestrator daemon. This folder prints **where the wave is** and **what
to run next** in a new Cursor chat.

## Usage

From repo root (Windows or WSL):

```bash
python scripts/delivery_loop/status.py
```

## What it checks

| Signal | Path |
|--------|------|
| Blueprint PRD | `D:\Netie\Software Blueprint\OpenHBM\PRD-*.md` |
| Process docs | `docs/process/*.md` |
| Epics (optional) | `docs/epics/*.md` with `status:` front matter |
| Tickets (optional) | `docs/tickets/*.md` with `status:` front matter |
| IP DV presence | `hw/ip/<ip>/dv/`, `fpv/*.sby` |

## Next-command state machine

1. No Blueprint PRD → founder creates PRD-001
2. PRD exists, no `docs/epics/` → **run prd-agent**
3. Epics exist, no tickets → **run epic-agent** on first open epic
4. Open/verify tickets → **run ticket-runner**
5. All tickets closed, epic open → **run epic-agent** (completeness)
6. All epics complete → **run prd-agent** (residual)

## Agent entry points

Copy-paste prompts live in [`docs/process/DELIVERY_LOOP.md`](../../docs/process/DELIVERY_LOOP.md) §6.

Netie one-shots: `D:\Netie\Internal\Prompts\ONESHOT_NEW_REPO.md` sections 2–3.

## Not included (by design)

- GitHub Issues API
- License-server / MCP hosts
- Auto-spawn of prd-agent / epic-agent / ticket-runner

Those stay separate chats per [`AGENT_SYSTEM.md`](../../../Netie/Internal/Agents/AGENT_SYSTEM.md).
