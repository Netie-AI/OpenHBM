# Domain pack: humanities

## Intent

Humanities and social research: corpora, coded themes, argument maps, reports.
Fully digital unless archive photography needs rights-cleared capture.

## Grounding

Default: `digital_only`

## Tools

- Corpus files + coding sheets
- Citation manager / BibTeX
- Claim→evidence matrix

## Phase template

| Phase | Goal | Verifier |
|-------|------|----------|
| P1 | Corpus + research questions | sources resolve |
| P2 | Coding / close reading | inter-code consistency sample |
| P3 | Argument + bibliography | claim→evidence matrix complete |

## Verifier

**Citation integrity + claim→evidence map (gate 80):**

1. Every thesis-facing sentence links to a source excerpt ID.
2. Every bibliography entry resolves or is dropped.
3. Quote accuracy check on a random sample (document in feedback).

Output: `feedback/<project>/claim_evidence.json`

## Facts schema fields

- Coded theme counts (from coding sheet paths)
- Quote IDs used
- Corpus size / sampling method
- No invented interview quotes

## Paper venue hints

- Humanities preprint / working paper / essay
- Structure flexible; still require Limitations and citation hygiene

## Forbidden evidence

Fabricated quotations, unresolved citations, unattributed paraphrase of copyrighted text at length
