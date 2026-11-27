#!/usr/bin/env bash
# Run the CDSS backend + clinician UI without Docker.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"

PORT="${PORT:-8000}"
HOST="${HOST:-127.0.0.1}"

# Prefer 3.11–3.13; system python3 may be too new for current pydantic wheels.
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
  echo "Creating virtualenv with ${PYTHON_BIN}..."
  "$PYTHON_BIN" -m venv .venv
fi

# shellcheck disable=SC1091
source .venv/bin/activate

python -m pip install --upgrade pip >/dev/null
pip install -r requirements.txt

export FHIR_BASE_URL="${FHIR_BASE_URL:-embedded}"
export PYTHONPATH="$ROOT${PYTHONPATH:+:$PYTHONPATH}"

echo "Starting Awuku CDSS on http://${HOST}:${PORT}"
echo "  UI:        http://${HOST}:${PORT}/"
echo "  OpenAPI:   http://${HOST}:${PORT}/docs"
echo "  FHIR:      http://${HOST}:${PORT}/fhir/Patient/syn-001"
echo "  Health:    http://${HOST}:${PORT}/health"

exec uvicorn app.main:app --host "$HOST" --port "$PORT" --reload
