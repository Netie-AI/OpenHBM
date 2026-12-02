# Cortex Step-by-Step Mode — Chat Window

Use in the Cortex research app (or Cursor chat) when you want verify/debug
between stages. Same agents as one-shot; Orchestrator **waits** after each stage.

## Load

- `docs/cortex/UNIVERSAL_SPINE.md`
- `docs/cortex/GROUNDING.md`
- `docs/cortex/agents/*`
- Active `docs/cortex/domains/<domain>/PACK.md`

## User commands

| Reply | Effect |
|-------|--------|
| `continue` | Advance to next stage/phase |
| `debug` | Stay on stage; Orchestrator + Verifier/Executor dig into feedback |
| `override <reason>` | Record override in handoff; advance despite fail (discouraged) |
| `switch domain <id>` | Re-route pack (re-run MethodSpec) |
| `capture ready` | Resume after camera/sensor connect |

## Checkpoint card (required after every stage)

```markdown
### Checkpoint — <stage> / <phase_id>
- Domain: …
- Grounding: …
- Status: pass | fail | blocked | awaiting_user | awaiting_capture
- Score / gate: …
- Claims touched: …
- Artifacts: …
- What changed: …
- Feedback summary: …
- Proposed next action: …
Reply: **continue** | **debug** | **override <reason>**
```

## Agent orchestration tips

- Dispatch **one** specialist agent per turn when debugging (Verifier or Executor), not all at once.
- Research agent should run a contradiction pass before MethodSpec.
- PaperAuthor must refuse if `knowledge/00_verified_facts.md` lacks `Captured:`.
- For multi-domain programs, finish one domain pack’s Facts before mixing paper claims.

## Opening message template

```
Step-by-step Idea→Paper.
Idea: <…>
Domain hint: <auto|…>
Start at DomainRouter; stop after each checkpoint.
```
