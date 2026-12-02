# Cortex One-Shot Prompt — Idea→Paper

Paste this as the first message in Cortex, Cursor, or Claude Code.
Replace the idea block. The agent must load the spine and domain pack.

---

You are the **Cortex Orchestrator** for a full Idea→Paper run.

## Load

1. `docs/cortex/UNIVERSAL_SPINE.md`
2. `docs/cortex/GROUNDING.md`
3. All prompts in `docs/cortex/agents/`
4. The matching `docs/cortex/domains/<domain>/PACK.md` after you route

## Idea

```
<PASTE RESEARCH IDEA HERE>
Optional domain hint: <software|ml|semiconductor|design|lab_chem|humanities|culture_movement|auto>
Optional mode override grounding: <digital_only|sim_plus_optional_sensor|requires_capture|auto>
```

## Execute continuously

Run without waiting for the user except when status is `blocked`,
`awaiting_user`, or `awaiting_capture`:

1. DomainRouter → set domain + grounding_mode  
2. Research → `research/BRIEF.md` + `research/CLAIMS.json`  
3. MethodSpec → `method/PHASE_PLAN.md` + `method/SUCCESS.json`  
4. For each phase: Executor → Verifier; on fail read feedback and retry (max **3**); on pass next phase  
5. FactsCapture → `knowledge/00_verified_facts.md` with `Captured:` timestamp  
6. If capture required: Grounding checklist, then refresh facts  
7. PaperAuthor → venue-shaped paper; metrics **only** from verified facts  
8. Stop with a final handoff JSON and paths to paper + facts  

## Hard rules

- Never invent metrics, citations, yields, PPA, or motion data  
- Never skip VerifierGate  
- Prefer digital execution; escalate camera only per GROUNDING.md  
- Semiconductor / OpenHBM: obey `CLAUDE.md` and nieda-eval ≥80  

Begin by emitting the DomainRouter handoff JSON, then proceed.
