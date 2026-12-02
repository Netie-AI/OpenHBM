# Domain pack: culture_movement

## Intent

Culture, dance, and movement research. Digital-first (literature, scores,
annotation of existing video). Body evidence uses Grounding + camera when needed.

## Grounding

Default: `sim_plus_optional_sensor`  
Set `requires_capture` when claims need live performance or pose metrics.
Privacy: face/body blur default; identifiable capture requires opt-in.

## Tools

- Literature + score/analysis notes
- Video annotation schema
- Optional pose pipeline (user-provided tools); never fabricate joints/angles

## Phase template

| Phase | Goal | Verifier |
|-------|------|----------|
| P1 | Context + corpus/video inventory | rights/consent notes |
| P2 | Annotation schema + pilot codes | schema completeness rubric |
| P3 | Full coding / optional pose metrics | metrics from capture logs only |

## Verifier

- Annotation schema completeness (gate 80)
- Optional: pose metric file produced by approved pipeline
- Inter-rater sample if two coders available
- **Hard fail:** invented motion measurements

## Facts schema fields

- Annotation counts from sheets
- Capture meta paths + consent flags
- Pose/frame metrics only from pipeline output files
- Explicit “no live capture” if digital-only study

## Paper venue hints

- Arts / HCI / culture studies venues
- Methods must state capture vs archival video
- Limitations: cultural interpretation is not a camera metric

## Forbidden evidence

Fake pose trajectories, covert recording, authenticity claims from models alone
