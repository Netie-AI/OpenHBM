# Cortex Universal Idea→Paper Spine

Domain-agnostic research operating system for Cortex, Cursor subagents, and
Claude Code. Swap a **domain pack**; keep the same stages, gates, and paper rules.

OpenHBM v0.2 is the reference proof (semiconductor pack). See
[`examples/openhbm_v0.2.md`](examples/openhbm_v0.2.md).

---

## Modes

| Mode | File | Behavior |
|------|------|----------|
| One-shot | [`ONE_SHOT_PROMPT.md`](ONE_SHOT_PROMPT.md) | Continuous idea→paper; stop on hard blocker or retry budget |
| Step-by-step | [`STEP_BY_STEP.md`](STEP_BY_STEP.md) | Checkpoint card after each stage; wait for user continue/debug/override |

Grounding (digital vs camera/sensor): [`GROUNDING.md`](GROUNDING.md).

---

## Stages

```text
Idea → DomainRouter → PreciseResearch → MethodSpec
    → Executor → VerifierGate ⇄ Diagnose/retry
    → (more phases?) → VerifiedFactsCapture
    → (optional Grounding capture) → PaperAuthor → PaperPackage
```

### 1. DomainRouter

**Owner:** Orchestrator  
**Input:** User idea + optional domain hint  
**Output:** `domain` pack id + `grounding_mode`

| Mode | When |
|------|------|
| `digital_only` | Full auto-execute in software/sim |
| `sim_plus_optional_sensor` | Digital default; camera/sensor if a claim needs it |
| `requires_capture` | Must pause for real-world capture before paper claims |

**Packs:** `software` · `ml` · `semiconductor` · `design` · `lab_chem` · `humanities` · `culture_movement`  
(see [`domains/`](domains/))

### 2. PreciseResearch

**Owner:** Research agent  
**Gate:** Citations resolve (DOI/arXiv/URL) or are dropped; no fabricated IDs  
**Artifacts:**

- `research/BRIEF.md` — questions, source tiers, contradictions, ethics flags
- `research/CLAIMS.json` — claim inventory (`supported` / `inferred` / `unknown`)

Protocol: [`agents/research.md`](agents/research.md).

### 3. MethodSpec

**Owner:** MethodSpec agent  
**Gate:** Success criteria and allowed evidence defined **before** building  
**Artifacts:**

- `method/PHASE_PLAN.md` — phased work (P1…Pn)
- `method/SUCCESS.json` — numeric/rubric gates per phase
- Hypothesis, protocol, non-goals

Analog of OpenHBM “SVA-first”: define how you will know you are wrong first.

### 4. Executor

**Owner:** Executor agent (domain-bound)  
**Scope:** Current phase only  
**Artifacts:** Code, models, analysis, protocols, design docs — per domain pack

### 5. VerifierGate

**Owner:** Verifier agent  
**Gate:** Domain harness score/rubric ≥ threshold (default **80/100** or pack override)  
**On fail:** Structured feedback under `feedback/<project>/`; retry Executor (default budget **3**)  
**On pass:** Orchestrator advances phase or moves to FactsCapture

### 6. VerifiedFactsCapture

**Owner:** Facts agent  
**Rule:** Only numbers/quotes from live runs or approved captures  
**Artifact:** `knowledge/00_verified_facts.md` (single source of truth)  
**Must include:** `Captured: <ISO-8601 UTC>` timestamp

PaperAuthor **refuses** to write metrics if the facts file lacks a fresh capture.

### 7. PaperAuthor

**Owner:** Paper agent  
**Gate:** Every metric has a facts-file line + artifact path; Limitations mandatory  
**Artifacts:** Venue-shaped `paper.tex` / `paper.md` + tables/figures from facts only → PDF/export

---

## Handoff schema

All agents emit (or accept) this JSON envelope:

```json
{
  "stage": "verify",
  "domain": "ml",
  "phase_id": "P3",
  "status": "fail",
  "score": 62,
  "gate": 80,
  "feedback_path": "feedback/...",
  "next_action": "fix_eval_leakage",
  "claims_touched": ["C12", "C14"],
  "grounding_mode": "digital_only",
  "artifacts": []
}
```

| Field | Meaning |
|-------|---------|
| `stage` | `route` · `research` · `method` · `execute` · `verify` · `facts` · `ground` · `paper` |
| `status` | `pass` · `fail` · `blocked` · `awaiting_user` · `awaiting_capture` |
| `score` / `gate` | Numeric when applicable; omit for pure rubric domains |
| `next_action` | Concrete instruction for the next agent or human |

---

## Hard rules (all domains)

1. Prefer digital/sim execution; escalate to camera/sensors only per [`GROUNDING.md`](GROUNDING.md).
2. Never invent metrics, physical measurements, wet-lab yields, or silicon PPA.
3. Never skip VerifierGate without explicit human override recorded in the handoff.
4. Paper cites **only** `knowledge/00_verified_facts.md` for quantitative claims.
5. Resolve-or-drop citations; clean-room / no copyrighted full-text paste.
6. Ethics flags (dual-use, human subjects, export) block Execute until acknowledged.

---

## Layout

```text
docs/cortex/
  UNIVERSAL_SPINE.md      ← this file
  GROUNDING.md
  ONE_SHOT_PROMPT.md
  STEP_BY_STEP.md
  cortex_export.json
  agents/                 ← core role prompts
  domains/                ← per-domain packs
  examples/               ← worked examples (OpenHBM)
tools/cortex_flow/        ← capture/facts helpers (semiconductor reference)
```

## Cortex / Cursor entry

- Paste [`ONE_SHOT_PROMPT.md`](ONE_SHOT_PROMPT.md) or follow [`STEP_BY_STEP.md`](STEP_BY_STEP.md).
- Import [`cortex_export.json`](cortex_export.json) into Cortex.
- Cursor skill: `.cursor/skills/idea-to-paper/SKILL.md`.
