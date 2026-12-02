#!/usr/bin/env bash
# Run all SymbiYosys jobs for one IP. Optional depth scaling for weekly CI.
#
# Usage:
#   run_sby.sh <ip>
#   FORMAL_DEPTH_MULT=2 run_sby.sh addr_map
#
# Requires: sby, sv2v on PATH (oss-cad-suite + sv2v release).
set -euo pipefail

IP="${1:?usage: run_sby.sh <ip>}"
REPO_ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
FPV_DIR="${REPO_ROOT}/hw/ip/${IP}/fpv"
MULT="${FORMAL_DEPTH_MULT:-1}"
RUN_LIVENESS="${FORMAL_RUN_LIVENESS:-0}"
if [ "${MULT}" != "1" ]; then
  RUN_LIVENESS=1
fi

if ! command -v sby >/dev/null 2>&1; then
  echo "[formal] ERROR: sby not on PATH (source oss-cad-suite/environment)" >&2
  exit 1
fi
if ! command -v sv2v >/dev/null 2>&1; then
  echo "[formal] ERROR: sv2v not on PATH" >&2
  exit 1
fi

shopt -s nullglob
sbys=("${FPV_DIR}"/*.sby)
if [ "${#sbys[@]}" -eq 0 ]; then
  echo "[formal] ERROR: no .sby files under ${FPV_DIR}" >&2
  exit 1
fi

cd "${REPO_ROOT}"

ran=0
for sby in "${sbys[@]}"; do
  base="$(basename "${sby}")"
  if [ "${RUN_LIVENESS}" = "0" ] && [[ "${base}" == *liveness* ]]; then
    echo "[formal] skip optional liveness job ${base} (set FORMAL_RUN_LIVENESS=1 or use weekly schedule)"
    continue
  fi
  ran=$((ran + 1))
  rel="${sby#${REPO_ROOT}/}"
  echo "[formal] ${rel} (depth mult=${MULT})"
  if [ "${MULT}" = "1" ]; then
    sby -f "${rel}"
  else
    tmp="$(mktemp)"
    awk -v m="${MULT}" '
      /^depth[[:space:]]+/ {
        printf "depth %d\n", $2 * m
        next
      }
      { print }
    ' "${sby}" > "${tmp}"
    trap 'rm -f "${tmp}"' EXIT
    sby -f "${tmp}"
    rm -f "${tmp}"
    trap - EXIT
  fi
done

if [ "${ran}" -eq 0 ]; then
  echo "[formal] ERROR: no jobs ran for ${IP} (all skipped or missing)" >&2
  exit 1
fi
