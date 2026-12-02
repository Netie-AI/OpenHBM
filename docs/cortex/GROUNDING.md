# Cortex Grounding — Digital vs Real World

When research can finish in software or simulation, run fully automated.
Attach camera/sensors only when a **claim** requires real-world evidence.
Never invent physical measurements.

---

## Grounding modes

| Mode | Auto-execute? | Paper may claim |
|------|---------------|-----------------|
| `digital_only` | Yes | Software/sim/formal/eval results only |
| `sim_plus_optional_sensor` | Yes until a claim needs capture | Sim results freely; capture metrics only after approved capture |
| `requires_capture` | Pause before Facts/Paper for those claims | Capture-backed metrics only after user connect + consent |

Orchestrator sets the mode at DomainRouter and may **upgrade** (never silently downgrade) when MethodSpec or Verifier detects a claim that needs the world.

---

## When to escalate

Escalate to Grounding agent + user when any claim needs:

- Human or animal movement / dance / gesture performance
- Live vision dataset collection not already on disk
- Lab apparatus state (optional logging; not a substitute for wet-lab yields)
- Physical environment measurements (light, audio, space)

Do **not** escalate for:

- Unit tests, CI, ML training on existing datasets
- RTL simulation / formal proofs
- Computational chemistry / protocol simulation
- Literature coding and citation graphs
- Annotation of **existing** user-provided video already in the project

---

## Capture checklist (Grounding agent)

Before recording:

1. **Purpose** — which claim IDs in `research/CLAIMS.json` need this capture?
2. **Consent** — identifiable humans: explicit opt-in; default blur face/body.
3. **No covert recording** — user must start capture; agents never enable mic/camera silently.
4. **Schema** — annotation or pose schema written before capture (`grounding/SCHEMA.md`).
5. **Retention** — path, duration, redaction plan recorded in facts later.
6. **Safety** — refuse harmful, illegal, or non-consensual capture requests.

Handoff status while waiting: `"status": "awaiting_capture"`.

After capture:

- Store metadata (not raw PII) under `grounding/captures/<id>/meta.json`
- Run domain verifier on annotations/pose metrics if defined
- Facts agent ingests only verified metrics + paths into `00_verified_facts.md`

---

## Never claim from simulation alone

| Claim type | Forbidden without real evidence |
|------------|----------------------------------|
| Wet-lab reaction yields | Lab run + logged result (human-in-loop) |
| Silicon PPA / tapeout | Actual synth/P&R artifact or measured silicon |
| Human motor performance | Capture + annotation |
| Cultural authenticity / live performance quality | Human judgment + optional capture; not model-only |
| Camera “as if” numbers | Fabricated pose/frame metrics |

Limitations section of the paper **must** state what was sim-only vs capture-backed.

---

## Privacy defaults

- Face/body blur on by default for culture/movement.
- Identifiable media requires `identifiable_capture: true` in meta + user confirmation.
- Do not commit raw identifiable video to public repos unless user explicitly requests and license allows.
- Redact names and locations from facts unless essential and consented.

---

## Domain hints

| Domain | Default mode | Typical capture |
|--------|--------------|-----------------|
| software | `digital_only` | — |
| ml | `sim_plus_optional_sensor` | New vision data |
| semiconductor | `digital_only` | — (fab is out of band) |
| design | `digital_only` | Optional photos of prototypes |
| lab_chem | `sim_plus_optional_sensor` | Apparatus logging only; wet lab human-in-loop |
| humanities | `digital_only` | Optional archive photography with rights |
| culture_movement | `sim_plus_optional_sensor` or `requires_capture` | Pose/video when body evidence is in scope |
