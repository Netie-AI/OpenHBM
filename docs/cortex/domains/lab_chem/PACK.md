# Domain pack: lab_chem

## Intent

Chemistry / lab research with **computational and protocol-simulation first**.
Agents do not claim autonomous wet-lab execution.

## Grounding

Default: `sim_plus_optional_sensor`  
Wet lab: **human-in-loop only** — agents produce SOPs, analysis, ELN drafts.
Camera optional for apparatus logging with consent — not a substitute for yields.

## Tools

- Computational chemistry / simulation scripts as available in the project
- Protocol checklists + ELN markdown
- Dual-use ethics review before Execute

## Phase template

| Phase | Goal | Verifier |
|-------|------|----------|
| P1 | Literature + hazard/ethics flags | ethics checklist complete |
| P2 | Computational / protocol sim | sim log reproducibility |
| P3 | SOP for human wet-lab (optional) | protocol rubric; no fake yields |

## Verifier

- Protocol completeness rubric (gate 80)
- Sim: same seed/inputs → same logged outputs
- **Hard fail:** any invented reaction yield or unverifiable lab claim

## Facts schema fields

- Sim metrics from logs only
- Protocol version hash
- Wet-lab results only if human-provided log path exists
- Hazard flags acknowledged

## Paper venue hints

- Domain preprints / computational chemistry venues
- Clear split: computational results vs experimental (human) results

## Forbidden evidence

Fabricated NMR/yields, autonomous “robot chemist” claims without infrastructure,
skipping dual-use review
