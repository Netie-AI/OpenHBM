# Domain pack: ml

## Intent

Machine learning / AI projects: train, eval, ablations — seed-reproducible.

## Grounding

Default: `sim_plus_optional_sensor`  
Camera only when collecting new vision/audio data not already on disk.

## Tools

- Python training/eval scripts
- Fixed seeds; logged `metrics.json`
- Holdout / test-set discipline (no peeking during tuning)

## Phase template

| Phase | Goal | Verifier |
|-------|------|----------|
| P1 | Data + baseline train | metrics.json exists; seed fixed |
| P2 | Method improvement | beat baseline on val only |
| P3 | Ablations + test once | ablation table + final test metrics |

## Verifier

```bash
python eval.py --metrics-out build/metrics.json
# gate: required keys present; val metric >= SUCCESS.json threshold
```

**Rules:** test set evaluated only in final phase; leakage → hard fail.

**Default gate:** 80 (rubric: repro 25, val target 40, ablation completeness 35)

## Facts schema fields

- seed, dataset ids/splits
- val/test metrics from `build/metrics.json` only
- ablation rows with artifact paths
- hardware note (GPU type) if logged

## Paper venue hints

- arXiv cs.LG / cs.AI / cs.CV
- Method → Experiments → Ablations → Limitations (compute, data, leakage risks)

## Forbidden evidence

Unseeded “best of N” without reporting, test-set tuning, fabricated AUROC/accuracy
