# Domain pack: design

## Intent

Product, architecture, or industrial design studies with high research value —
executable as docs, models, critiques, and consistency checks (no factory required).

## Grounding

Default: `digital_only`  
Optional prototype photos via Grounding when claiming physical affordances.

## Tools

- Spec docs, diagrams (mermaid/SVG), CAD/sim exports if present
- Design rubric checklist (completeness, consistency, critique response)

## Phase template

| Phase | Goal | Verifier |
|-------|------|----------|
| P1 | Problem framing + constraints | rubric: constraints complete |
| P2 | Concept alternatives + rejected options | ADR/RFC exists |
| P3 | Chosen design + evaluation vs criteria | critique responses closed |

## Verifier

Rubric scored 0–100 (default gate 80):

| Criterion | Weight |
|-----------|-------:|
| Constraints explicit | 20 |
| Alternatives + rejection rationale | 20 |
| Internal consistency (no contradicting reqs) | 25 |
| Evaluation vs success criteria | 25 |
| Limitations honest | 10 |

Write score to `feedback/<project>/design_rubric.json`.

## Facts schema fields

- Rubric scores + rater notes path
- Decided constraints list
- Optional measured prototype notes (capture-backed only)

## Paper venue hints

- Design study / technical report / CHI design papers (when HCI)
- Structure: context → process → design → evaluation → limitations

## Forbidden evidence

Claiming user validation without study; inventing manufacturing costs
