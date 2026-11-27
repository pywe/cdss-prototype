#!/usr/bin/env bash
# Run the Chapter 4 technical test suite.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"

PYTHON_BIN="${PYTHON_BIN:-}"
if [[ -z "$PYTHON_BIN" ]]; then
  for candidate in python3.13 python3.12 python3.11 python3; do
    if command -v "$candidate" >/dev/null 2>&1; then
      PYTHON_BIN="$candidate"
      break
    fi
  done
fi

if [[ ! -d .venv ]]; then
  "$PYTHON_BIN" -m venv .venv
fi

# shellcheck disable=SC1091
source .venv/bin/activate
pip install -r requirements.txt >/dev/null
export FHIR_BASE_URL="${FHIR_BASE_URL:-embedded}"
export PYTHONPATH="$ROOT${PYTHONPATH:+:$PYTHONPATH}"

pytest -v "$@"
