# Domain pack: software

## Intent

General coding / systems projects with tests and CI. Full digital execution.

## Grounding

Default: `digital_only`

## Tools

- Language toolchain of the repo (npm, cargo, go, python, …)
- Lint + unit/integration tests
- Optional microbenchmarks

## Phase template

| Phase | Example goal | Verifier |
|-------|--------------|----------|
| P1 | Scaffold + smoke test | lint + 1 smoke test |
| P2 | Core feature | test suite green |
| P3 | Hardening | coverage / fuzz / bench gate |

## Verifier

```bash
# adapt to project
lint && test && (optional) bench
```

**Default gate:** 80/100 weighted as: lint 20, tests 50, coverage/bench 30  
(or binary: all required commands exit 0)

## Facts schema fields

- test_total / test_pass / test_fail
- coverage_pct (if collected)
- bench metrics from log paths only
- toolchain versions

## Paper venue hints

- arXiv cs.SE / cs.DC / tech report
- Structure: problem → design → implementation → evaluation → limitations

## Forbidden evidence

Anecdotes, unreproducible screenshots without logs, invented latency numbers
