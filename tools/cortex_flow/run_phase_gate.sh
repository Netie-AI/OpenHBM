#!/usr/bin/env bash
# Semiconductor phase gate: run nieda-eval and exit non-zero if score < 80.
# Usage: tools/cortex_flow/run_phase_gate.sh [ip_name]
set -euo pipefail

IP="${1:-hbm4_ctrl}"
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$REPO_ROOT"

# OSS CAD + venv (WSL). Do not reinstall tools.
if [[ -f "${HOME}/oss-cad-suite/environment" ]]; then
  # shellcheck source=/dev/null
  source "${HOME}/oss-cad-suite/environment"
fi

export PATH="${REPO_ROOT}/.venv/bin:${HOME}/oss-cad-suite/bin:/usr/bin:/bin:${PATH:-}"
unexport PYTHONHOME 2>/dev/null || unset PYTHONHOME || true
unexport PYTHONPATH 2>/dev/null || unset PYTHONPATH || true

GATE="${CORTEX_GATE:-80}"
OUT="$(mktemp)"
trap 'rm -f "$OUT"' EXIT

set +e
python3 -m tools.agent_eval.harness.run --ip "$IP" --no-mutation 2>&1 | tee "$OUT"
RC=${PIPESTATUS[0]}
set -e

SCORE="$(grep -oE 'PASS [^:]+: [0-9.]+/100|│ [^│]+ │[[:space:]]*[0-9.]+[[:space:]]*│' "$OUT" | head -1 || true)"
# Prefer explicit "X.Y/100"
NUM="$(grep -oE '[0-9]+(\.[0-9]+)?/100' "$OUT" | head -1 | cut -d/ -f1 || true)"

if [[ -z "${NUM}" ]]; then
  echo "CORTEX_GATE: could not parse score; harness rc=$RC" >&2
  exit "${RC:-1}"
fi

python3 - "$NUM" "$GATE" <<'PY'
import sys
score = float(sys.argv[1])
gate = float(sys.argv[2])
print(f"CORTEX_GATE: score={score} gate={gate}")
sys.exit(0 if score >= gate else 2)
PY
